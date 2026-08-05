#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = [
#   "pyyaml>=6",
#   "anthropic>=0.69",
#   "openai>=1.60",
#   "google-genai>=1.0",
#   "python-dotenv>=1.0",
# ]
# ///
"""
Gate 2 judge for idea-research reports.

Runs the acceptance criteria tagged [J] in the idea-research spec — the ones a
script cannot settle because they need reading comprehension. Two passes:

  1. Section judge   each criterion section, judged against the [J] criteria
  2. Source verify   every non-internal source fetched and compared with the
                     rows that cite it — the check that catches fabricated
                     citations, which gate 1 structurally cannot

    ./scripts/judge_report.py runs/report.md --judge-model openai:gpt-5

The judge must run on a different model family from the one that wrote the
report; a model checking its own work for stretched sources is the failure this
gate exists to detect. Refuses to run otherwise unless --allow-same-model.

Emits the same `FAIL [code] message` lines as check_report.py, so a review file
can hold both gates. Exits 0 when nothing failed, 1 otherwise. Reports; never
repairs.
"""

from __future__ import annotations

import argparse
import re
import sys
import textwrap
import time
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from check_report import (  # noqa: E402
    CRITERION_SECTIONS, Section, cite_of, is_named_test, parse_sections,
    split_front_matter,
)
from critic_loop import (  # noqa: E402
    PRICING, Budget, SystemBlock, call_model, parse_model_spec,
)

UA = "Mozilla/5.0 (compatible; idea-research-judge/1.0)"
FETCH_CHARS = 6000

SECTION_CRITERIA = """\
J-01  The must-be-true statement is falsifiable. Some findable evidence could
      contradict it. A truism ("companies want efficiency") fails.
J-02  The synthesis follows from the rows above it and adds nothing not present
      in them.
J-03  No figure is imported from a different ICP, geography, or segment without
      an explicit note saying so.
J-04  Adjacent-market trends are labelled adjacent, not folded into the narrative.
J-05  Buyer-side and user-side evidence are not used interchangeably.
J-06  Every percentage carries its absolute numbers.
J-07  Every growth rate states its starting point and period.
J-08  Every survey figure carries its sample size.
J-09  Entities are named — real companies and titles — not categories such as
      "enterprise buyers".
J-10  Nothing in the findings sits outside the stated ICP without being marked.
J-11  Where this section argues a path to $50K MRR, it is arithmetic — ACV,
      customer count, and timeline all present — not assertion. CAC and
      sales-cycle figures are sourced, not estimated from feel. If the section
      is not Distribution and GTM, PASS.
J-12  Where this section names competitor weaknesses, they come from user
      reviews or user forums, not from reading competitor marketing. If the
      section is not Competition and differentiation, PASS.
"""

REPORT_CRITERIA = """\
J-30  At least one section contains something the researcher did not want to find.
J-31  Not every finding supports the thesis. If they all do, this is an
      unexamined idea, not a validated one — fail.
J-32  "What would reverse this" names something specific and obtainable, not a
      general call for more research.
"""

JUDGE_SYSTEM = """\
You are an adversarial reviewer of a desk-research report. Your job is to find
violations, not to confirm the report is fine. Assume the report may contain
fabricated sources, stretched evidence, and conclusions that outrun what was
found. A reviewer who returns all-PASS on a flawed report has failed.

Output rules, followed exactly:

- One line per criterion, nothing else. No preamble, no summary, no markdown.
- Format:  PASS <code>
       or  FAIL <code> | <verbatim quote from the text> | <one-sentence reason>
- You may only FAIL a criterion if you can quote the offending text verbatim.
  If you cannot quote it, it is a PASS.
- If a criterion does not apply to this text, emit  PASS <code>.
"""

VERDICT_RE = re.compile(r"^\s*(PASS|FAIL)\s+([A-Z]-\d\d)\s*(?:\|(.*))?$", re.M)


# ---------------------------------------------------------------- fetching


def fetch_text(url: str, timeout: int) -> tuple[str | None, str | None]:
    """Return (text, error). Text is tag-stripped and truncated."""
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            raw = r.read(400_000).decode(r.headers.get_content_charset() or "utf-8",
                                         errors="replace")
    except (urllib.error.URLError, urllib.error.HTTPError, OSError, ValueError) as e:
        return None, str(e)
    body = re.sub(r"(?is)<(script|style|nav|footer)[^>]*>.*?</\1>", " ", raw)
    body = re.sub(r"(?s)<[^>]+>", " ", body)
    body = re.sub(r"\s+", " ", body).strip()
    return body[:FETCH_CHARS], None


# ---------------------------------------------------------------- judging


def parse_verdicts(text: str, prefix: str) -> list[str]:
    """Turn the model's verdict lines into `FAIL [code] msg` strings."""
    failures = []
    for outcome, code, rest in VERDICT_RE.findall(text or ""):
        if outcome != "FAIL":
            continue
        parts = [p.strip() for p in (rest or "").split("|") if p.strip()]
        quote = parts[0] if parts else "(no quote given)"
        reason = parts[1] if len(parts) > 1 else ""
        failures.append(f"FAIL  [{code}]  {prefix} {reason} — quoted: \"{quote}\"")
    return failures


def ask(spec: str, user: str, *, cfg: dict, budget: Budget, label: str,
        max_tokens: int, effort: str, stub: str | None) -> str:
    if stub is not None:
        return stub
    return call_model(spec, [SystemBlock(JUDGE_SYSTEM, cacheable=True)], user,
                      max_tokens=max_tokens, effort=effort, cfg=cfg,
                      budget=budget, label=label).text


def judge_section(sec: Section, spec: str, **kw) -> list[str]:
    user = (f"Criteria:\n{SECTION_CRITERIA}\n"
            f"Text to review — section {sec.number}, {sec.title}:\n\n"
            f"{sec.body.strip()}\n\n"
            f"Emit one verdict line per criterion J-01 through J-12.")
    out = ask(spec, user, label=f"judge-s{sec.number}", **kw)
    return parse_verdicts(out, f"§{sec.number}")


def judge_report_level(body: str, spec: str, **kw) -> list[str]:
    user = (f"Criteria:\n{REPORT_CRITERIA}\n"
            f"Full report:\n\n{body.strip()[:40000]}\n\n"
            f"Emit one verdict line per criterion J-30 through J-32.")
    out = ask(spec, user, label="judge-report", **kw)
    return parse_verdicts(out, "report")


def judge_source(label: str, entry: dict, rows: list[tuple[int, str, str]],
                 spec: str, *, timeout: int, **kw) -> list[str]:
    """Fetch one source and ask whether it supports the rows citing it."""
    url = entry.get("url", "")
    page, err = fetch_text(url, timeout)
    if err:
        return [f"FAIL  [J-20]  source '{label}' ({url}) did not resolve: {err}"]

    claims = ("\n".join(f"- §{n} '{field}': {finding}" for n, field, finding in rows)
              or "(none in the criterion tables; this source is cited elsewhere in "
                 "the report, so judge J-21 only and PASS J-20)")
    user = (
        f"Source: {label} — {url}\n"
        f"Publisher as declared: {entry.get('publisher')}, date {entry.get('date')}\n\n"
        f"Page content (truncated):\n{page}\n\n"
        f"Rows in the report citing this source:\n{claims}\n\n"
        "Criteria:\n"
        "J-20  The page supports every claim listed above. FAIL if any claim is "
        "absent from the page, contradicted by it, or materially overstated.\n"
        "J-21  The page is what the report says it is — the declared publisher "
        "and date match.\n\n"
        "Emit one verdict line for J-20 and one for J-21."
    )
    out = ask(spec, user, label=f"judge-src-{label}", **kw)
    return parse_verdicts(out, f"source '{label}'")


def rows_by_source(sections: dict[int, Section], criteria: dict[int, str]
                   ) -> dict[str, list[tuple[int, str, str]]]:
    index: dict[str, list[tuple[int, str, str]]] = {}
    for num in criteria:
        sec = sections.get(num)
        if not sec or not sec.tables:
            continue
        for row in sec.tables[0].rows:
            if len(row) < 3 or is_named_test(row[0]):
                continue
            for lbl in cite_of(row[2])[0]:
                index.setdefault(lbl, []).append((num, row[0], row[1]))
    return index


# ---------------------------------------------------------------- cli


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("report")
    ap.add_argument("--judge-model", default="openai:gpt-5",
                    help="provider:model for the judge (default openai:gpt-5)")
    ap.add_argument("--effort", default="medium")
    ap.add_argument("--max-tokens", type=int, default=2000)
    ap.add_argument("--skip", default="", help="criteria to exclude, e.g. pain")
    ap.add_argument("--no-sources", action="store_true",
                    help="skip source fetching and verification")
    ap.add_argument("--allow-same-model", action="store_true")
    ap.add_argument("--max-cost-usd", type=float, default=5.0)
    ap.add_argument("--max-minutes", type=float, default=20.0)
    ap.add_argument("--request-timeout", type=int, default=120)
    ap.add_argument("--stub", help="canned model response; for testing without an API key")
    args = ap.parse_args()

    text = Path(args.report).read_text(encoding="utf-8")
    meta, body = split_front_matter(text)
    sections = parse_sections(body)
    skip = {s.strip() for s in args.skip.split(",") if s.strip()}
    criteria = {n: k for n, k in CRITERION_SECTIONS.items() if k not in skip}

    gen = str(meta.get("generator_model") or "")
    judge_family, judge_name = parse_model_spec(args.judge_model)
    # Normalise both sides: a bare model name resolves to its provider, so
    # `claude-opus-5` and `anthropic:claude-opus-5` compare equal.
    gen_family, gen_name = parse_model_spec(gen) if gen else ("", "")
    if gen and (gen_family == judge_family or gen_name == judge_name) \
            and not args.allow_same_model:
        print(f"FAIL  [J-00]  judge ({args.judge_model}) resolves to the same family "
              f"as generator_model ({gen} -> {gen_family}:{gen_name}). A model checking "
              f"its own output for stretched sources is the failure this gate exists "
              f"to detect. Use a different provider, or pass --allow-same-model.")
        return 1

    cfg = {"dry_run": False, "max_retries": 2,
           "request_timeout": args.request_timeout, "verbose": False}
    budget = Budget(deadline=time.time() + args.max_minutes * 60,
                    max_cost_usd=args.max_cost_usd, pricing=dict(PRICING))
    kw = dict(cfg=cfg, budget=budget, max_tokens=args.max_tokens,
              effort=args.effort, stub=args.stub)

    failures: list[str] = []
    for num in sorted(criteria):
        if num in sections:
            failures += judge_section(sections[num], args.judge_model, **kw)
    failures += judge_report_level(body, args.judge_model, **kw)

    checked = skipped_internal = 0
    if not args.no_sources:
        index = rows_by_source(sections, criteria)
        for label, entry in (meta.get("sources") or {}).items():
            if entry.get("internal"):
                skipped_internal += 1
                continue
            # Sources cited outside the criterion tables — structural findings,
            # for instance — still get verified; they just carry no row claims.
            failures += judge_source(label, entry, index.get(label, []),
                                     args.judge_model,
                                     timeout=args.request_timeout, **kw)
            checked += 1

    print(f"# Gate 2 review — {args.report}\n")
    print(f"Judge: `{args.judge_model}` · generator: `{gen or 'unrecorded'}`")
    if skip:
        print(f"Criteria excluded: {', '.join(sorted(skip))}.")
    if args.no_sources:
        print("**Source verification skipped** — fabricated citations would not be caught.")
    else:
        print(f"Sources fetched and verified: {checked}. "
              f"Internal sources not fetchable: {skipped_internal}.")
    print(f"Estimated spend: ${budget.spent_usd:.2f}\n")

    if failures:
        for f in failures:
            print(textwrap.fill(f, 100, subsequent_indent="          "))
        print(f"\n{len(failures)} failure(s).")
    else:
        print("All [J] checks passed.")

    print("\n## Not checked here\n")
    print("  [H] a new reader can make the stated decision from this document")
    print("  [H] red-team: can someone argue the opposite verdict from this evidence?")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
