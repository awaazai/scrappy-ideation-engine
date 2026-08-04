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

# Section number -> front-matter key, for the four criterion sections.
CRITERION_SECTIONS = {3: "icp", 4: "market_size", 5: "pain", 6: "team_fit"}

SECTION_TITLES = {
    1: "Header", 2: "The bet", 3: "ICP", 4: "Market size", 5: "Pain",
    6: "Team fit", 7: "Where to look", 8: "Structural findings",
    9: "Confidence diagnosis", 10: "Out of scope", 11: "Verdict",
    12: "Primary research handoff",
}

DEFERRED = [
    "[J] must-be-true statements are falsifiable, not truisms",
    "[J] each source says what its row claims",
    "[J] no figure imported from another ICP/geography/segment unmarked",
    "[J] percentages carry absolutes; growth rates carry start and period",
    "[J] advantages trace to the company file, not a resume",
    "[J] unsecured channels recorded as gaps with a cost, not assets",
    "[J] at least one section contains something unwelcome",
    "[J] the verdict rests on no C-grade evidence",
    "[H] a new reader can make the stated decision from this document",
    "[H] red-team: can someone argue the opposite verdict from this evidence?",
]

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


def grade_of(cell: str) -> str | None:
    m = re.search(r"·\s*([ABC])\b", cell) or re.search(r"\b([ABC])\s*$", cell)
    return m.group(1) if m else None


def is_named_test(field_cell: str) -> bool:
    return "can you name" in field_cell.lower()


# ---------------------------------------------------------------- checks


class Checker:
    def __init__(self, meta: dict, sections: dict[int, Section]):
        self.meta = meta
        self.sections = sections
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
        for num, key in CRITERION_SECTIONS.items():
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
        n = self.get("criteria.icp.named_companies")
        if n is None:
            self.fail("IC-01", "criteria.icp.named_companies is missing")
        elif n < 20:
            self.fail("IC-01", f"named_companies is {n}; the 20-company test requires >= 20. "
                               "This is a category, not a customer — fix before researching further")

    def check_three_meetings(self) -> None:
        n = self.get("criteria.team_fit.meeting_ready_contacts")
        if n is None:
            self.fail("TF-01", "criteria.team_fit.meeting_ready_contacts is missing")
        elif n < 3:
            self.fail("TF-01", f"meeting_ready_contacts is {n}; the 3-meeting test requires >= 3. "
                               "The channel is unbuilt — its construction cost belongs in the timeline")

    def check_runway(self) -> None:
        pay = self.get("criteria.team_fit.months_to_first_payment")
        runway = self.get("criteria.team_fit.months_runway")
        if pay is None or runway is None:
            self.fail("TF-02", "team_fit needs both months_to_first_payment and months_runway")
            return
        if pay >= runway:
            status = self.get("criteria.team_fit.status")
            if status != "Died":
                self.fail("TF-02", f"first payment at {pay} months vs {runway} months runway, "
                                   f"but team_fit.status is '{status}'. The runway rule makes this Died")

    def check_divergence(self) -> None:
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
        if self.get("criteria.pain.status") == "Survived" and not (self.get("primary_contacts") or 0):
            self.fail("PC-02", "pain.status is Survived with 0 primary contacts. "
                               "Desk research can move pain to Contested or Died, never to Survived")

    # -- body ---------------------------------------------------------

    def check_sections_present(self) -> None:
        for num, title in SECTION_TITLES.items():
            if num not in self.sections:
                self.fail("BD-01", f"section {num} ({title}) is missing")

    def check_findings_rows(self) -> None:
        for num, key in CRITERION_SECTIONS.items():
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
                        self.fail("TF-03", f"§{num} '{name}' is '{finding}' — answer Yes or No, do not narrate")
                    continue
                if grade_of(source) is None:
                    self.fail("TR-01", f"§{num} '{name}' has no A/B/C grade in its source cell")

    def check_status_lines_match(self) -> None:
        pat = re.compile(r"Status:\**\s*(\w+)")
        for num, key in CRITERION_SECTIONS.items():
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
        for num in CRITERION_SECTIONS:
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

    def check_confidence_diagnosis(self) -> None:
        sec = self.sections.get(9)
        if not sec or not sec.tables:
            self.fail("IT-02", "§9 confidence diagnosis has no table")
            return
        rows = sec.tables[0].rows
        if not rows:
            self.fail("IT-02", "§9 confidence diagnosis is empty; every Untested and "
                               "C-grade item must be classified")
            return
        for row in rows:
            if len(row) < 4:
                self.fail("IT-02", f"§9 row {row!r} needs item, why weak, class, action")
                continue
            cls, action = row[2].strip().lower(), row[3].strip()
            if not any(c in cls for c in CLASSES):
                self.fail("IT-03", f"§9 '{row[0]}' has class '{row[2]}'; must be one of {sorted(CLASSES)}")
            if not action:
                self.fail("IT-03", f"§9 '{row[0]}' has no action")

    def check_handoff(self) -> None:
        sec = self.sections.get(12)
        if not sec or not sec.tables or not sec.tables[0].rows:
            self.fail("PC-03", "§12 primary research handoff is empty; every report ends by "
                               "generating the questions it could not answer")

    def check_out_of_scope_body(self) -> None:
        sec = self.sections.get(10)
        if sec and not sec.body.strip():
            self.fail("SC-02", "§10 out of scope is blank in the body")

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
    args = ap.parse_args()

    text = open(args.report, encoding="utf-8").read()
    try:
        meta, body = split_front_matter(text)
    except ValueError as e:
        print(f"FAIL  [FM-00]  {e}")
        return 1

    failures = Checker(meta, parse_sections(body)).run()

    print(f"# Gate 1 review — {args.report}\n")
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
