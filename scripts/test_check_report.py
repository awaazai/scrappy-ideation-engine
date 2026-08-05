#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = [
#   "pyyaml>=6",
# ]
# ///
"""
Self-check for check_report.py.

    ./scripts/test_check_report.py

One clean report that must pass, then one mutation per gate that must trip
exactly that gate. No framework; asserts and an exit code.
"""

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import check_report  # noqa: E402

GOOD = """---
idea: SlotRescue
thesis: Multilingual cancellation-fill for independent specialty groups
decision_informs: whether to run four weeks of paid pilots
geography: US
data_window: { from: 2023-01-01, to: 2026-08-04 }
researcher: test-harness
generator_model: model-a
judge_model: model-b
criteria:
  icp:          { must_be_true: "20+ independent groups run centralised scheduling",
                 status: Survived, named_companies: 24 }
  market_size:  { must_be_true: "Groups already pay for scheduling labour",
                 status: Contested, top_down: 600000000, bottom_up: 120000000, divergence: 5.0 }
  pain:         { must_be_true: "Late cancellations go unfilled at material volume",
                 status: Contested, unprompted_sources: 6 }
  competition:  { must_be_true: "No incumbent already owns multilingual cancellation-fill for this segment",
                 status: Contested, named_competitors: 4 }
  distribution: { must_be_true: "A named channel reaches independent groups at a workable CAC and cycle time",
                 status: Contested, channel: "Outbound to MGMA-listed practice administrators",
                 target_acv: 20000, customers_needed: 3 }
  feasibility:  { must_be_true: "Waitlist calling can be automated within the scheduling platform's API limits",
                 status: Contested }
sources:
  cms:          { url: https://data.cms.gov/provider-data, publisher: CMS, date: 2026-06-01 }
  mgma:         { url: https://www.mgma.com/data-and-insights, publisher: MGMA, date: 2025-11-01 }
  bls:          { url: https://www.bls.gov/oes/current/oes436013.htm, publisher: BLS, date: 2025-05-01 }
  derived:      { internal: true, ref: "6,000 groups x $20,000, see row", publisher: This report, date: 2026-08-04 }
  api_docs:     { url: https://developer.example-scheduling.com/docs, publisher: Example Scheduling Platform, date: 2026-04-01 }
grades: { a: 3, b: 5, c: 3 }
passes: [broad, scoped, counter_factual]
primary_contacts: 0
primary_contact_waiver: No conversations yet; questions handed off in section 15
out_of_scope: [hospital systems, EU]
verdict: Proceed to paid pilots
reverses_if: Fewer than 3 of 20 groups share 90 days of scheduling data
---

## 1. Header

## 2. The bet

Refill late cancellations by calling the waitlist in the patient's language.

## 3. ICP

| Field | Finding | Source · grade |
|---|---|---|
| Buyer | Director of patient access | cms · A |
| Can you name 20 real companies today? | Yes | internal list |

**Must be true:** 20+ independent groups run centralised scheduling · **Status:** Survived

## 4. Market size

| Field | Finding | Source · grade |
|---|---|---|
| Segment definition | Independent specialty groups, 20-200 providers | cms · A |
| Bottom-up cross-check | 6,000 groups x $20,000 | derived · B |

**Must be true:** Groups already pay for scheduling labour · **Status:** Contested

## 5. Pain

| Field | Finding | Source · grade |
|---|---|---|
| Current workaround | Schedulers phone the waitlist by hand | mgma · B |
| Are they already paying | Partly, as scheduler labour | bls · C |

**Must be true:** Late cancellations go unfilled at material volume · **Status:** Contested

## 6. Competition and differentiation

| Field | Finding | Source · grade |
|---|---|---|
| Direct competitors | Two regional call-center vendors serve MGMA-listed groups | mgma · B |
| Where they are weak | Reviews cite slow multilingual support as the top complaint | bls · C |

**Must be true:** No incumbent already owns multilingual cancellation-fill for this segment · **Status:** Contested

## 7. Wedge and positioning

| Field | Fill in |
|---|---|
| The wedge | Spanish-speaking waitlist calling for independent specialty groups |
| Positioning | For independent specialty groups who lose revenue to unfilled cancellations, SlotRescue speaks the patient's language, unlike generic scheduling software |

## 8. Distribution and GTM

| Field | Finding | Source · grade |
|---|---|---|
| Primary channel, and why this one | Outbound to MGMA-listed practice administrators | mgma · B |
| Estimated CAC | Comparable scheduling SaaS reports ~$180 CAC | derived · C |

#### Pricing and packaging

| Field | Finding | Source · grade |
|---|---|---|
| What they pay today, and to whom | Scheduler labour cost, per §4 | bls · C |

**Must be true:** A named channel reaches independent groups at a workable CAC and cycle time · **Status:** Contested

## 9. Feasibility

| Field | Finding | Source · grade |
|---|---|---|
| Core technical dependency | Requires outbound calling API with SMS fallback | api_docs · A |
| API / platform availability and limits | Rate-limited to 100 calls/min on the standard tier | api_docs · B |

**Must be true:** Waitlist calling can be automated within the scheduling platform's API limits · **Status:** Contested

## 10. Where to look

Reddit, G2 one-star reviews, CMS, AMGA.

## 11. Structural findings

Language need concentrates in two states, not nationally.

## 12. Confidence diagnosis

| Item | Why weak | Class | Action |
|---|---|---|---|
| Group count | CMS not deduplicated | coverage gap | Re-run against the AMGA directory |

## 13. Out of scope

Hospital systems and the EU.

## 14. Verdict

Proceed to paid pilots.

## 15. Primary research handoff

| Question to ask a customer | Which criterion it tests |
|---|---|
| How do you fill a late cancellation today? | pain |
"""


def codes(report: str) -> set[str]:
    meta, body = check_report.split_front_matter(report)
    failures = check_report.Checker(meta, check_report.parse_sections(body)).run()
    return {re.search(r"\[([A-Z]{2}-\d\d)\]", f).group(1) for f in failures}


def mutate(old: str, new: str) -> str:
    assert old in GOOD, f"fixture drift: {old!r} not found"
    return GOOD.replace(old, new, 1)


CASES = [
    # (description, mutated report, code that must fire)
    ("under 20 named companies",
     mutate("named_companies: 24", "named_companies: 12"), "IC-01"),
    ("judge is the same model as the generator",
     mutate("judge_model: model-b", "judge_model: model-a"), "FM-02"),
    ("pain marked Survived with no conversations",
     mutate('status: Contested, unprompted_sources: 6',
            'status: Survived, unprompted_sources: 6'), "PC-02"),
    ("distribution marked Survived with no conversations",
     mutate('status: Contested, channel: "Outbound to MGMA-listed practice administrators"',
            'status: Survived, channel: "Outbound to MGMA-listed practice administrators"'), "DC-01"),
    ("named_competitors outside the three-to-five range",
     mutate("named_competitors: 4", "named_competitors: 8"), "CP-01"),
    ("front-matter grade counts disagree with the body",
     mutate("grades: { a: 3,", "grades: { a: 6,"), "BD-04"),
    ("stated divergence does not match the figures",
     mutate("top_down: 600000000", "top_down: 6000000000"), "MS-02"),
    ("body status contradicts front-matter",
     mutate("· **Status:** Survived", "· **Status:** Died"), "FA-03"),
    ("named test narrated instead of answered",
     mutate("| Can you name 20 real companies today? | Yes |",
            "| Can you name 20 real companies today? | We believe so |"), "NT-01"),
    ("out_of_scope left empty",
     mutate("out_of_scope: [hospital systems, EU]", "out_of_scope: []"), "SC-01"),
    ("a pass was skipped",
     mutate("passes: [broad, scoped, counter_factual]", "passes: [broad, scoped]"), "IT-01"),
    ("confidence diagnosis uses an unknown class",
     mutate("| coverage gap |", "| needs more work |"), "IT-03"),
    ("a row cites an undeclared source",
     mutate("| Buyer | Director of patient access | cms · A |",
            "| Buyer | Director of patient access | nowhere · A |"), "SR-03"),
    ("a declared source has no URL",
     mutate("cms:          { url: https://data.cms.gov/provider-data,",
            "cms:          { url: not-a-url,"), "SR-02"),
    ("an internal source has no ref",
     mutate('derived:      { internal: true, ref: "6,000 groups x $20,000, see row"',
            'derived:      { internal: true, ref: ""'), "SR-02"),
    ("a declared source is never cited",
     mutate("grades: { a: 3, b: 5, c: 3 }",
            "  orphan:       { url: https://example.com/x, publisher: X, date: 2026-01-01 }\ngrades: { a: 3, b: 5, c: 3 }"), "SR-04"),
    ("a findings row carries no grade",
     mutate("| Buyer | Director of patient access | cms · A |",
            "| Buyer | Director of patient access | cms |"), "TR-01"),
]


def main() -> int:
    failed = 0

    clean = codes(GOOD)
    if clean:
        print(f"FAIL  clean fixture should pass, got {sorted(clean)}")
        failed += 1
    else:
        print("ok    clean report passes all [S] checks")

    for desc, report, want in CASES:
        got = codes(report)
        if want in got:
            print(f"ok    {desc} -> {want}")
        else:
            print(f"FAIL  {desc}: expected {want}, got {sorted(got) or 'nothing'}")
            failed += 1

    print()
    print(f"{len(CASES) + 1 - failed}/{len(CASES) + 1} passed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
