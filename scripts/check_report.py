#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = [
#   "pyyaml>=6",
# ]
# ///
"""
Gate 1 checker for idea-research reports.

Runs every acceptance criterion tagged [S] in the idea-research spec — the ones
a script can settle without a model. Reads the YAML front-matter and parses the
body tables; makes no network calls.

    ./scripts/check_report.py runs/2026-08-04-slotrescue.md

Exits 0 when every check passes, 1 otherwise. Failures go to stdout, so
redirect to keep a review file:

    ./scripts/check_report.py report.md > review.md

Checks that need a model ([J]) or a person ([H]) are listed at the end of the
output rather than silently skipped.
"""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass, field

import yaml

STATUSES = {"Survived", "Died", "Contested", "Untested"}
GRADES = {"A", "B", "C"}
PASSES = {"broad", "scoped", "counter_factual"}
CLASSES = {"coverage gap", "contradiction", "genuine absence"}

# Section number -> front-matter key, for the six criterion sections. §7
# (Wedge and positioning) is deliberately absent: it's a synthesis of §3/§5/§6
# with no new evidence, so it carries no must-be-true/status to check.
CRITERION_SECTIONS = {
    3: "icp", 4: "market_size", 5: "pain", 6: "competition",
    8: "distribution", 9: "feasibility",
}

SECTION_TITLES = {
    1: "Header", 2: "The bet", 3: "ICP", 4: "Market size", 5: "Pain",
    6: "Competition and differentiation", 7: "Wedge and positioning",
    8: "Distribution and GTM", 9: "Feasibility", 10: "Where to look",
    11: "Structural findings", 12: "Confidence diagnosis", 13: "Out of scope",
    14: "Verdict", 15: "Primary research handoff",
}

DEFERRED = [
    "[J] must-be-true statements are falsifiable, not truisms",
    "[J] each source says what its row claims",
    "[J] no figure imported from another ICP/geography/segment unmarked",
    "[J] percentages carry absolutes; growth rates carry start and period",
    "[J] at least one section contains something unwelcome",
    "[J] the verdict rests on no C-grade evidence",
    "[H] a new reader can make the stated decision from this document",
    "[H] red-team: can someone argue the opposite verdict from this evidence?",
]

# Look sections up by name, never by a hardcoded number — renumbering the
# format must not silently desync the checks.
SECTION_NO = {t: n for n, t in SECTION_TITLES.items()}
DIAG = SECTION_NO["Confidence diagnosis"]
HANDOFF = SECTION_NO["Primary research handoff"]
SCOPE = SECTION_NO["Out of scope"]

PLACEHOLDER = re.compile(r"^[_\s]*$")


@dataclass
class Table:
    header: list[str]
    rows: list[list[str]]


@dataclass
class Section:
    number: int
    title: str
    body: str
    tables: list[Table] = field(default_factory=list)


# ---------------------------------------------------------------- parsing


def split_front_matter(text: str) -> tuple[dict, str]:
    if not text.startswith("---"):
        raise ValueError("no YAML front-matter: file does not start with ---")
    end = text.find("\n---", 3)
    if end == -1:
        raise ValueError("front-matter opened with --- but never closed")
    raw = text[3:end]
    meta = yaml.safe_load(raw)
    if not isinstance(meta, dict):
        raise ValueError("front-matter did not parse to a mapping")
    return meta, text[end + 4:]


def parse_tables(body: str) -> list[Table]:
    tables, block = [], []
    for line in body.splitlines() + [""]:
        if line.strip().startswith("|"):
            block.append(line)
            continue
        if len(block) >= 2:
            cells = [[c.strip() for c in r.strip().strip("|").split("|")] for r in block]
            # cells[1] is the ---|--- separator
            tables.append(Table(header=cells[0], rows=cells[2:]))
        block = []
    return tables


def parse_sections(body: str) -> dict[int, Section]:
    heading = re.compile(r"^#{1,6}\s+(\d{1,2})\.\s+(.*?)\s*$", re.M)
    marks = list(heading.finditer(body))
    sections: dict[int, Section] = {}
    for i, m in enumerate(marks):
        num = int(m.group(1))
        end = marks[i + 1].start() if i + 1 < len(marks) else len(body)
        text = body[m.end():end]
        sections[num] = Section(num, m.group(2), text, parse_tables(text))
    return sections


def cite_of(cell: str) -> tuple[list[str], str | None]:
    """Split a source cell into its source labels and its grade.

    Format: `label` or `label-a; label-b`, then ` · GRADE`. Labels must be
    declared in the front-matter `sources:` map. A row citing several sources
    carries the weakest of their grades.
    """
    m = re.search(r"·\s*([ABC])\s*$", cell.strip())
    grade = m.group(1) if m else None
    head = cell.strip()[: m.start()] if m else cell
    labels = [s.strip() for s in head.split(";") if s.strip()]
    return labels, grade


def grade_of(cell: str) -> str | None:
    return cite_of(cell)[1]


URL_RE = re.compile(r"^https?://\S+$")


def is_named_test(field_cell: str) -> bool:
    return "can you name" in field_cell.lower()


# ---------------------------------------------------------------- checks


class Checker:
    def __init__(self, meta: dict, sections: dict[int, Section], skip: set[str] | None = None):
        self.meta = meta
        self.sections = sections
        self.skip = skip or set()
        # Criterion sections still in scope for this run.
        self.criteria = {n: k for n, k in CRITERION_SECTIONS.items() if k not in self.skip}
        self.failures: list[str] = []

    def fail(self, code: str, msg: str) -> None:
        self.failures.append(f"FAIL  [{code}]  {msg}")

    def get(self, path: str, default=None):
        node = self.meta
        for part in path.split("."):
            if not isinstance(node, dict) or part not in node:
                return default
            node = node[part]
        return node

    # -- front-matter -------------------------------------------------

    def check_required_fields(self) -> None:
        for key in ("idea", "thesis", "decision_informs", "geography",
                    "researcher", "generator_model", "judge_model",
                    "verdict", "reverses_if"):
            if not str(self.get(key) or "").strip():
                self.fail("FM-01", f"front-matter `{key}` is missing or empty")

    def check_models_differ(self) -> None:
        gen, judge = self.get("generator_model"), self.get("judge_model")
        if gen and judge and str(gen).strip() == str(judge).strip():
            self.fail("FM-02", f"generator_model and judge_model are both '{gen}'; "
                               "the judge must be a different model family")

    def check_data_window(self) -> None:
        lo, hi = self.get("data_window.from"), self.get("data_window.to")
        if not lo or not hi:
            self.fail("FM-03", "data_window needs both `from` and `to`")
        elif str(lo) >= str(hi):
            self.fail("FM-03", f"data_window.from ({lo}) is not before .to ({hi})")

    def check_passes(self) -> None:
        got = set(self.get("passes") or [])
        missing = PASSES - got
        if missing:
            self.fail("IT-01", f"passes is missing {sorted(missing)}; "
                               "all three of broad, scoped, counter_factual must run")

    def check_out_of_scope(self) -> None:
        if not (self.get("out_of_scope") or []):
            self.fail("SC-01", "out_of_scope is empty; scope drift is invisible without it")

    def check_primary_contact(self) -> None:
        n = self.get("primary_contacts")
        if n is None:
            self.fail("PC-01", "primary_contacts is missing")
            return
        if n == 0 and not str(self.get("primary_contact_waiver") or "").strip():
            self.fail("PC-01", "primary_contacts is 0 and no primary_contact_waiver explains why")

    def check_criteria_block(self) -> None:
        for num, key in self.criteria.items():
            node = self.get(f"criteria.{key}")
            if not isinstance(node, dict):
                self.fail("FA-01", f"criteria.{key} is missing")
                continue
            mbt = str(node.get("must_be_true") or "")
            if PLACEHOLDER.match(mbt):
                self.fail("FA-01", f"criteria.{key}.must_be_true is blank")
            status = node.get("status")
            if status not in STATUSES:
                self.fail("FA-02", f"criteria.{key}.status is '{status}'; "
                                   f"must be one of {sorted(STATUSES)}")

    def check_twenty_companies(self) -> None:
        if "icp" in self.skip:
            return
        n = self.get("criteria.icp.named_companies")
        if n is None:
            self.fail("IC-01", "criteria.icp.named_companies is missing")
        elif n < 20:
            self.fail("IC-01", f"named_companies is {n}; the 20-company test requires >= 20. "
                               "This is a category, not a customer — fix before researching further")



    def check_competitor_range(self) -> None:
        if "competition" in self.skip:
            return
        n = self.get("criteria.competition.named_competitors")
        if n is None:
            self.fail("CP-01", "criteria.competition.named_competitors is missing")
        elif not (3 <= n <= 5):
            self.fail("CP-01", f"named_competitors is {n}; track three to five, not "
                               "everyone in the category and not fewer than three")

    def check_divergence(self) -> None:
        if "market_size" in self.skip:
            return
        td, bu = self.get("criteria.market_size.top_down"), self.get("criteria.market_size.bottom_up")
        if td is None or bu is None:
            self.fail("MS-01", "market_size needs both top_down and bottom_up figures")
            return
        if td <= 0 or bu <= 0:
            self.fail("MS-01", f"market_size figures must be positive (got {td}, {bu})")
            return
        actual = max(td, bu) / min(td, bu)
        stated = self.get("criteria.market_size.divergence")
        if stated is None:
            self.fail("MS-02", f"market_size.divergence is missing (computed {actual:.1f}x)")
        elif abs(stated - actual) > 0.1 * actual:
            self.fail("MS-02", f"market_size.divergence says {stated} but the figures give {actual:.1f}x")
        if actual > 10 and self.get("criteria.market_size.status") == "Survived":
            self.fail("MS-03", f"top-down and bottom-up diverge {actual:.1f}x (>10x) — one is measuring "
                               "something else — yet market_size.status is Survived")

    def check_pain_needs_conversation(self) -> None:
        if "pain" in self.skip:
            return
        if self.get("criteria.pain.status") == "Survived" and not (self.get("primary_contacts") or 0):
            self.fail("PC-02", "pain.status is Survived with 0 primary contacts. "
                               "Desk research can move pain to Contested or Died, never to Survived")

    def check_distribution_needs_primary(self) -> None:
        if "distribution" in self.skip:
            return
        if self.get("criteria.distribution.status") == "Survived" and not (self.get("primary_contacts") or 0):
            self.fail("DC-01", "distribution.status is Survived with 0 primary contacts. "
                               "Case studies and analogs can move distribution to Contested or "
                               "Died, never to Survived")

    # -- body ---------------------------------------------------------

    def check_sections_present(self) -> None:
        skipped_sections = {n for n, k in CRITERION_SECTIONS.items() if k in self.skip}
        for num, title in SECTION_TITLES.items():
            if num in skipped_sections:
                continue
            if num not in self.sections:
                self.fail("BD-01", f"section {num} ({title}) is missing")

    def check_findings_rows(self) -> None:
        for num, key in self.criteria.items():
            sec = self.sections.get(num)
            if not sec or not sec.tables:
                self.fail("BD-02", f"section {num} has no findings table")
                continue
            for row in sec.tables[0].rows:
                if len(row) < 3:
                    self.fail("BD-02", f"§{num} row {row!r} does not have 3 columns")
                    continue
                name, finding, source = row[0], row[1], row[2]
                if PLACEHOLDER.match(finding) or not finding.strip():
                    self.fail("BD-03", f"§{num} '{name}' has no finding")
                if is_named_test(name):
                    if finding.strip().rstrip(".") not in ("Yes", "No"):
                        self.fail("NT-01", f"§{num} '{name}' is '{finding}' — answer Yes or No, do not narrate")
                    continue
                if grade_of(source) is None:
                    self.fail("TR-01", f"§{num} '{name}' has no A/B/C grade in its source cell")

    def check_status_lines_match(self) -> None:
        pat = re.compile(r"Status:\**\s*(\w+)")
        for num, key in self.criteria.items():
            sec = self.sections.get(num)
            if not sec:
                continue
            found = [m.group(1) for m in pat.finditer(sec.body) if m.group(1) in STATUSES]
            if not found:
                self.fail("FA-03", f"§{num} has no Status line")
            elif found[0] != self.get(f"criteria.{key}.status"):
                self.fail("FA-03", f"§{num} body says Status: {found[0]} but front-matter says "
                                   f"{self.get(f'criteria.{key}.status')}")

    def check_grade_counts(self) -> None:
        counted = {"A": 0, "B": 0, "C": 0}
        for num in self.criteria:
            sec = self.sections.get(num)
            if not sec or not sec.tables:
                continue
            for row in sec.tables[0].rows:
                if len(row) >= 3 and not is_named_test(row[0]):
                    g = grade_of(row[2])
                    if g:
                        counted[g] += 1
        for g in GRADES:
            stated = self.get(f"grades.{g.lower()}")
            if stated is None:
                self.fail("BD-04", f"grades.{g.lower()} is missing from front-matter")
            elif stated != counted[g]:
                self.fail("BD-04", f"grades.{g.lower()} says {stated}; body has {counted[g]}")

    def check_sources_declared(self) -> None:
        """Every cited label is declared with a URL; every declaration is used."""
        declared = self.get("sources") or {}
        if not isinstance(declared, dict) or not declared:
            self.fail("SR-01", "front-matter `sources` map is missing or empty; "
                               "without it no source link can be verified")
            return
        for label, entry in declared.items():
            if not isinstance(entry, dict):
                self.fail("SR-02", f"sources.{label} must be a mapping with url, publisher, date")
                continue
            if entry.get("internal"):
                # Internal evidence and derivations have no URL. They must name
                # what they rest on instead, so they cannot pass as web-checkable.
                if not str(entry.get("ref") or "").strip():
                    self.fail("SR-02", f"sources.{label} is internal and needs a `ref` "
                                       "naming the file or derivation it rests on")
            else:
                url = str(entry.get("url") or "")
                if not URL_RE.match(url):
                    self.fail("SR-02", f"sources.{label}.url is not a URL: {url!r}")
            for k in ("publisher", "date"):
                if not str(entry.get(k) or "").strip():
                    self.fail("SR-02", f"sources.{label}.{k} is missing")

        cited: set[str] = set()
        for num in self.criteria:
            sec = self.sections.get(num)
            if not sec or not sec.tables:
                continue
            for row in sec.tables[0].rows:
                if len(row) >= 3 and not is_named_test(row[0]):
                    labels, _ = cite_of(row[2])
                    cited.update(labels)
                    for lbl in labels:
                        if lbl not in declared:
                            self.fail("SR-03", f"§{num} '{row[0]}' cites undeclared source "
                                               f"'{lbl}'; add it to the front-matter sources map")
        # A source may legitimately be cited outside a criterion table — the
        # structural-findings section routinely does. Only flag labels that
        # appear nowhere in the body at all.
        whole = "\n".join(s.body for s in self.sections.values())
        for unused in sorted(set(declared) - cited):
            if unused not in whole:
                self.fail("SR-04", f"sources.{unused} is declared but never cited")

    def check_confidence_diagnosis(self) -> None:
        sec = self.sections.get(DIAG)
        if not sec or not sec.tables:
            self.fail("IT-02", f"§{DIAG} confidence diagnosis has no table")
            return
        rows = sec.tables[0].rows
        if not rows:
            self.fail("IT-02", f"§{DIAG} confidence diagnosis is empty; every Untested and "
                               "C-grade item must be classified")
            return
        for row in rows:
            if len(row) < 4:
                self.fail("IT-02", f"§{DIAG} row {row!r} needs item, why weak, class, action")
                continue
            cls, action = row[2].strip().lower(), row[3].strip()
            if not any(c in cls for c in CLASSES):
                self.fail("IT-03", f"§{DIAG} '{row[0]}' has class '{row[2]}'; must be one of {sorted(CLASSES)}")
            if not action:
                self.fail("IT-03", f"§{DIAG} '{row[0]}' has no action")

    def check_handoff(self) -> None:
        sec = self.sections.get(HANDOFF)
        if not sec or not sec.tables or not sec.tables[0].rows:
            self.fail("PC-03", f"§{HANDOFF} primary research handoff is empty; every report ends by "
                               "generating the questions it could not answer")

    def check_out_of_scope_body(self) -> None:
        sec = self.sections.get(SCOPE)
        if sec and not sec.body.strip():
            self.fail("SC-02", f"§{SCOPE} out of scope is blank in the body")

    def run(self) -> list[str]:
        for name in dir(self):
            if name.startswith("check_"):
                getattr(self, name)()
        return self.failures


# ---------------------------------------------------------------- cli


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("report", help="path to the report markdown file")
    ap.add_argument("--quiet", action="store_true", help="suppress the deferred-checks list")
    ap.add_argument("--skip", default="", metavar="CRITERIA",
                    help="comma-separated criteria to exclude, e.g. --skip pain. "
                         "Use only when a criterion is deliberately out of scope; "
                         "the skip is printed in the review.")
    args = ap.parse_args()

    skip = {s.strip() for s in args.skip.split(",") if s.strip()}
    unknown = skip - set(CRITERION_SECTIONS.values())
    if unknown:
        print(f"FAIL  [FM-00]  unknown --skip criteria {sorted(unknown)}; "
              f"valid: {sorted(CRITERION_SECTIONS.values())}")
        return 1

    text = open(args.report, encoding="utf-8").read()
    try:
        meta, body = split_front_matter(text)
    except ValueError as e:
        print(f"FAIL  [FM-00]  {e}")
        return 1

    failures = Checker(meta, parse_sections(body), skip).run()

    print(f"# Gate 1 review — {args.report}\n")
    if skip:
        print(f"**Criteria excluded from this run: {', '.join(sorted(skip))}.** "
              f"The report is incomplete by construction, not by accident.\n")
    if failures:
        for f in sorted(failures):
            print(f)
        print(f"\n{len(failures)} failure(s). The report is not circulated.")
    else:
        print("All [S] checks passed.")

    if not args.quiet:
        print("\n## Not checked here\n")
        for d in DEFERRED:
            print(f"  {d}")

    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
