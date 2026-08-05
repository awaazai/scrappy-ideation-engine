# Add Distribution as a Fourth Go/No-Go Criterion — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add Distribution as a fourth falsifiable criterion (alongside ICP,
market size, pain) to the single-idea go/no-go research pass, so a committed
idea's path to its stated revenue goal gets the same evidence-graded scrutiny
its customer and market already get.

**Architecture:** Pure content/logic extension of an existing 3-criterion
format to 4. `prompts/idea-research-prompt.md` is the format's source of
truth; `scripts/check_report.py` mechanically enforces it and already
generalizes over a `CRITERION_SECTIONS` dict, so the checker change is small.
`README.md` and `prompts/final-summary-prompt.md` describe the format in prose
and need matching updates.

**Tech Stack:** Markdown prompts; Python 3.11 stdlib + PyYAML for the checker
(`uv run --script`, no other install step).

## Global Constraints

- Design source of truth: `docs/superpowers/specs/2026-08-05-distribution-criterion-design.md`.
- Scope is the single-idea go/no-go pass only. Do **not** touch
  `prompts/pivot-idea-research-prompt.md`, `templates/scrappy-idea-scorecard.md`,
  or `templates/scrappy-idea-brief.md` — the earlier screening pass's P3 rating
  stays as-is.
- Distribution follows the same "never Survived from secondary evidence alone"
  rule Pain already carries.
- `scripts/check_report.py`'s existing checks must keep generalizing by name,
  never a hardcoded section number (see its own comment: "Look sections up by
  name, never by a hardcoded number").
- Run `./scripts/test_check_report.py` after touching the checker; it must
  print `N/N passed` with exit 0.

---

### Task 1: Rewrite `prompts/idea-research-prompt.md` with the fourth criterion

**Files:**
- Modify: `prompts/idea-research-prompt.md` (full-file replace — the changes
  touch the Run configuration block, the front-matter schema, section
  numbering 6 through 12, and several prose references to "three")

**Interfaces:**
- Consumes: nothing (this is the source-of-truth document).
- Produces: the 12-section report format that `scripts/check_report.py`
  (Task 2) validates, and the criteria vocabulary `README.md` (Task 3) and
  `prompts/final-summary-prompt.md` (Task 4) describe.

- [ ] **Step 1: Write the new file**

Replace the entire contents of `prompts/idea-research-prompt.md` with:

```markdown
# Idea Research Prompt

Governing instructions for researching a single chosen idea and returning a
go/no-go report.

This prompt is self-contained. It does not require the spec, the scorecard, or
the SOP files to be present.

---

## Run configuration

- **Idea:** [INSERT]
- **Decision this informs:** [INSERT — e.g. "whether to spend four weeks on paid pilots"]
- **Geography:** [INSERT]
- **Data window:** [INSERT — e.g. "2023-01-01 to today"]
- **Revenue goal and timeline:** [INSERT — e.g. "$50K MRR within 6 months"]

Complete the run without asking for clarification. Where information is
unavailable, record `Unknown`, classify it in the confidence diagnosis, and
continue.

**This pass takes no company file.** All four criteria are settled from public
sources. Do not reach for internal evidence, and do not grade the opportunity
against how well suited any particular team is to it — that is a separate
question and this report does not answer it.

---

## What this report is

A test, not a survey. The go/no-go rests on four criteria — **ICP, market size,
pain, and distribution** — and each one carries a statement that specific
evidence could disprove, plus a status recording whether it did.

A finding that cannot come back false does not belong in the report.

**Deliberately out of scope:** competitive landscape, platform and technical
feasibility, prior attempts, regulatory exposure. These are real research areas
and they get a later pass on whatever survives. They do not decide the
go/no-go, and researching them first buys coverage at the cost of depth on the
four things that do.

---

## Evidence grades

Every finding row carries its source and a grade.

| Grade | Definition |
|---|---|
| **A** | Two or more independent primary sources, dated inside the window, matching this ICP and geography |
| **B** | Credible secondary, or primary requiring inference to apply here |
| **C** | Single source, undated, adjacent segment, or an uncited model assertion |

Grade against the claim, not the publisher. A vendor's own pricing page is
primary for *what they charge* and C for *how big the market is*.

Never grade A on the strength of two sources that trace to the same original.
Check whether the second source is citing the first.

---

## Generation: three passes

Run all three. Do not merge them.

### Pass 1 — Broad

Establish the shape of each criterion. Find the obvious sources, the published
figures, the named companies. Populate every field you can.

### Pass 2 — Scoped

Narrow to this exact ICP, geography, and data window. Re-check every figure
carried from pass 1: does it actually describe this segment, or an adjacent one?
Discard or re-grade anything that does not survive the narrowing. Most
downgrades happen here.

### Pass 3 — Counter-factual

Search **only** for evidence that contradicts what passes 1 and 2 established.
Do not restate the case. Append what you find to the findings tables and record
it in §8.

This pass exists because a model that has just assembled a case for a claim is
anchored against disconfirming it. Treat it as a separate act with a separate
goal.

**If pass 3 finds nothing, say so explicitly and treat it as a warning sign, not
a result.** An idea against which no disconfirming evidence exists has usually
been researched too narrowly.

---

## Output

Emit YAML front-matter, then the twelve sections in order.

### Front-matter

```yaml
---
idea: string
thesis: string
decision_informs: string
geography: string
data_window: { from: YYYY-MM-DD, to: YYYY-MM-DD }
revenue_goal: string
researcher: string
generator_model: string
judge_model: string
criteria:
  icp:          { must_be_true: string, status: Survived|Died|Contested|Untested, named_companies: int }
  market_size:  { must_be_true: string, status: …, top_down: number, bottom_up: number, divergence: number }
  pain:         { must_be_true: string, status: …, unprompted_sources: int }
  distribution: { must_be_true: string, status: …, channel: string, months_to_revenue_goal: number }
grades: { a: int, b: int, c: int }
passes: [broad, scoped, counter_factual]
primary_contacts: int
primary_contact_waiver: string
out_of_scope: [string]
verdict: string
reverses_if: string
---
```

`divergence` is `max(top_down, bottom_up) / min(top_down, bottom_up)`.
`months_to_revenue_goal` is the bottom-up months-to-target computed in §6; hold
it to the same standard as any other derived figure — show the arithmetic
behind it.
`grades` counts must equal the graded rows in the body.
If `primary_contacts` is 0, `primary_contact_waiver` must say why.

### 1. Header

| Field | Value |
|---|---|
| Idea | |
| Thesis (one line) | |
| Decision this informs | |
| Geography | |
| Data window | |
| Researcher / date | |

### 2. The bet

One sentence in plain language. If a reader stops here, this is what they carry
away.

### 3. ICP

| Field | Finding | Source · grade |
|---|---|---|
| Buyer — role and title | | |
| Buyer — company size, vertical | | |
| User — if different from buyer | | |
| Who holds budget | | |
| Reachable account count | | |
| Can you name 20 real companies today? | Yes / No | |
| Reachable how | | |
| Trigger event that starts a purchase | | |

**Must be true:** ______ · **Status:** Survived / Died / Contested / Untested

A single line saying "mid-market fintech" is not an ICP.

**The 20-company test.** If you cannot list twenty named companies matching the
ICP, answer No. It is then a category, not a customer, and nothing downstream is
measurable — you will size the wrong market and ask the wrong people about pain.
Say so and stop researching the other criteria until it is fixed.

### 4. Market size

| Field | Finding | Source · grade |
|---|---|---|
| Segment definition — what is counted | | |
| What is explicitly excluded | | |
| Size figure and what it measures (revenue / spend / seats) | | |
| Source date | | |
| Growth rate, with starting point and period | | |
| Existing budget line — what they pay for today | | |
| Who currently receives that spend | | |
| Bottom-up cross-check: accounts × realistic ACV | | |

**Must be true:** ______ · **Status:** Survived / Died / Contested / Untested

Report the bottom-up cross-check alongside the top-down figure. If they diverge
by more than roughly 10×, one is measuring something else — say which, or record
the criterion as Contested.

An existing budget line beats a bigger market without one. Money already flowing
to a worse solution is the strongest market evidence available.

Sized wrong, this number is worse than no number.

### 5. Pain

| Field | Finding | Source · grade |
|---|---|---|
| The pain, in the customer's own words | | |
| Frequency — how often it bites | | |
| Severity — cost of the status quo in money or hours | | |
| Current workaround | | |
| Are they already paying to solve it | | |
| Evidence type — unprompted / observed / asked-about | | |
| Intensity — red / amber / green | | |
| Who feels it — buyer, user, or both | | |

**Must be true:** ______ · **Status:** Survived / Died / Contested / Untested

Expect most cells here to sit at grade C until customer conversations happen.
That is a true signal, not a failure.

**The workaround question is the real test.** If the honest answer is "they live
with it", pain is green regardless of how loudly the problem is discussed
online. People build spreadsheets, hire contractors, and run manual processes
around pain that actually hurts.

**Unprompted beats asked-about.** A complaint volunteered in a G2 review or a
Reddit thread is evidence. A yes to "would this be useful?" is not.

**Pain may never be marked Survived from secondary evidence alone.** Desk
research can move pain to Contested or Died. Only a human conversation can move
it to Survived. This is a property of the question, not a limitation of the
researcher.

### 6. Distribution

| Field | Finding | Source · grade |
|---|---|---|
| Channel — named, not a category | | |
| Evidence this channel worked for a comparable product or ICP | | |
| Cost per lead / CAC, sourced | | |
| Sales or signup cycle time | | |
| Accounts reachable through this channel | | |
| Bottom-up: accounts × realistic ACV × close rate × cycle time → months to revenue goal | | |
| Who owns this channel today — existing relationship, or does it need building | | |

**Must be true:** ______ · **Status:** Survived / Died / Contested / Untested

**Naming the channel is the real test.** "Outbound" or "content marketing" is
not a channel; "cold email to VP Ops at companies matching the ICP, via
[named list source]" is. If the honest answer is a category, this criterion is
Untested, not a technicality pass.

State the revenue goal and timeline from Run configuration explicitly, then
show the bottom-up math against it: at this channel's cost and cycle time, does
the reachable account count actually get there in the time given? If not, say
by how much it misses and what would close the gap — more spend, a better close
rate, or an additional channel.

**Distribution may never be marked Survived from secondary evidence alone.**
Case studies and analogs can move it to Contested or Died. Only a primary
signal — an actual test send that got responses, a channel-partner
conversation, an observed CAC of your own — can move it to Survived.

### 7. Where to look

A coverage check, not a checklist to exhaust.

| Criterion | Sources |
|---|---|
| ICP | LinkedIn, industry association member lists, trade publications, conference attendee lists |
| Market size | Industry reports, government data, trade publications; search volume by buying-journey stage |
| Pain | Reddit, Blind, G2/Capterra one-star and "wish it had" reviews, LinkedIn posts, video walkthroughs |
| Distribution | Comparable products' pricing/GTM pages, case studies documenting CAC or channel performance, communities where this ICP already buys similar tools, cold-outreach or paid-acquisition benchmark data |

### 8. Structural findings

Where research changed the shape of the question rather than answering it. Often
the most valuable box on the page. Leave it empty only if nothing surprised you,
and be suspicious when that happens.

### 9. Confidence diagnosis

Every Untested and C-grade item gets classified. The class determines the
action.

| Item | Why weak | Class | Action |
|---|---|---|---|

- **Coverage gap** — we did not look in the right places → re-run against different sources
- **Contradiction** — credible sources disagree → one scoped re-run to resolve which applies to our ICP
- **Genuine absence** — nobody has published this → stop. Move it to primary research

Only the first two justify another pass. The third is where extra passes
manufacture false confidence.

### 10. Out of scope

Written down so scope drift is visible rather than gradual. Never leave blank.

### 11. Verdict

> **Verdict:** ___ because ___
>
> **What would reverse this:** ___

The verdict may not rest on C-grade evidence. "What would reverse this" must
name something specific and obtainable.

### 12. Primary research handoff

| Question to ask a customer | Which criterion it tests |
|---|---|

Every report ends by generating the questions it could not answer.

---

## Constraints

These are the conditions the report is checked against. Satisfy them while
writing rather than repairing afterwards.

**Falsifiability.** Each of the four criteria carries a must-be-true statement
that specific evidence could disprove. No truisms — "companies want efficiency"
is not falsifiable. Record Untested honestly.

**Traceability.** Every finding row carries a working source link. Never write
"according to [analyst firm]" without the underlying document. Never let a claim
trace only to your own output or to a blog summarising a summary. If you cannot
produce a link, the row is `Unknown`, not a lower grade.

**Segment integrity.** Do not import a figure from a different ICP, geography,
or segment without saying so. State which sub-segments market sizing includes
and excludes. Label adjacent-market trends as adjacent. Do not use buyer-side
and user-side evidence interchangeably.

**Baseline integrity.** Every percentage carries its absolute numbers. Every
growth rate states its starting point and period. Every survey figure carries
its sample size. Top-down and bottom-up market figures both appear.

**Recency and geography.** Stamp every key figure with its date and region. Flag
anything outside the data window rather than including it silently.

**Scope discipline.** Fill in §10. Mark anything in the findings that sits
outside the stated ICP.


**Falsification effort.** Pass 3 is mandatory and documented. At least one
section must contain something you did not want to find. **If every finding
supports the thesis, the report fails** — that is an unexamined idea, not a
validated one.

**Iteration discipline.** All three passes run. Every weak item is classified in
§9 with an action. No item is re-run more than once without new sources entering
the report. Confidence never rises without new evidence.

**Primary contact.** Record the number of human conversations, or state
explicitly why none happened. Pain and distribution are not Survived on
secondary evidence alone. Fill in §12.

**Decision sufficiency.** A reader new to the idea must be able to make the
stated decision from this document alone.

---

## Completion test

Before returning: could someone who did not write this report argue the opposite
verdict using only the evidence inside it? If yes, the report does not support
its own conclusion — the evidence is thin, or the verdict was decided before the
research started. Fix it rather than returning it.
```

- [ ] **Step 2: Verify section numbering and criteria count are consistent**

Run:
```bash
grep -n '^### ' prompts/idea-research-prompt.md
```
Expected: exactly twelve headings, numbered `1.` through `12.` in order, with
`6. Distribution` between `5. Pain` and `7. Where to look`.

Run:
```bash
grep -n 'three criteria\|three things\|eleven sections' prompts/idea-research-prompt.md
```
Expected: no output (all three must have been replaced with "four"/"twelve").

- [ ] **Step 3: Commit**

```bash
git add prompts/idea-research-prompt.md
git commit -m "Add Distribution as a fourth go/no-go criterion

Co-Authored-By: Claude Sonnet 5 <noreply@anthropic.com>"
```

---

### Task 2: Extend `scripts/check_report.py` to validate the Distribution section

**Files:**
- Modify: `scripts/check_report.py:40-47` (CRITERION_SECTIONS, SECTION_TITLES),
  `scripts/check_report.py:176-181` (check_required_fields),
  `scripts/check_report.py:261-267` (new check after check_pain_needs_conversation)
- Modify: `scripts/test_check_report.py` (GOOD fixture, CASES list) — full-file
  replace

**Interfaces:**
- Consumes: the 12-section, 4-criterion format from Task 1.
- Produces: `CRITERION_SECTIONS = {3: "icp", 4: "market_size", 5: "pain",
  6: "distribution"}` and `SECTION_TITLES` (1–12), which `judge_report.py`
  already imports and iterates generically — no change needed there.

This task is TDD in the order the failure actually happens: the test fixture
is updated first (to describe the new 12-section format), which fails against
the *old* checker because section numbers no longer line up; then the checker
is updated to match, and the same run passes.

- [ ] **Step 1: Replace the test fixture and add the failing case**

Replace the entire contents of `scripts/test_check_report.py` with:

```python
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
revenue_goal: "$50,000 MRR within 6 months"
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
  distribution: { must_be_true: "A named channel reaches independent groups within the revenue-goal timeline",
                 status: Contested, channel: "Outbound to MGMA-listed practice administrators", months_to_revenue_goal: 9 }
sources:
  cms:          { url: https://data.cms.gov/provider-data, publisher: CMS, date: 2026-06-01 }
  mgma:         { url: https://www.mgma.com/data-and-insights, publisher: MGMA, date: 2025-11-01 }
  bls:          { url: https://www.bls.gov/oes/current/oes436013.htm, publisher: BLS, date: 2025-05-01 }
  derived:      { internal: true, ref: "6,000 groups x $20,000, see row", publisher: This report, date: 2026-08-04 }
grades: { a: 2, b: 3, c: 2 }
passes: [broad, scoped, counter_factual]
primary_contacts: 0
primary_contact_waiver: No conversations yet; questions handed off in section 12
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

## 6. Distribution

| Field | Finding | Source · grade |
|---|---|---|
| Channel | Outbound to MGMA-listed practice administrators | mgma · B |
| Cost per lead / CAC | Comparable scheduling SaaS reports ~$180 CAC | derived · C |

**Must be true:** A named channel reaches independent groups within the revenue-goal timeline · **Status:** Contested

## 7. Where to look

Reddit, G2 one-star reviews, CMS, AMGA.

## 8. Structural findings

Language need concentrates in two states, not nationally.

## 9. Confidence diagnosis

| Item | Why weak | Class | Action |
|---|---|---|---|
| Group count | CMS not deduplicated | coverage gap | Re-run against the AMGA directory |

## 10. Out of scope

Hospital systems and the EU.

## 11. Verdict

Proceed to paid pilots.

## 12. Primary research handoff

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
    ("front-matter grade counts disagree with the body",
     mutate("grades: { a: 2,", "grades: { a: 5,"), "BD-04"),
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
     mutate("grades: { a: 2, b: 3, c: 2 }",
            "  orphan:       { url: https://example.com/x, publisher: X, date: 2026-01-01 }\ngrades: { a: 2, b: 3, c: 2 }"), "SR-04"),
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
```

- [ ] **Step 2: Run the tests and confirm they fail for the expected reason**

Run: `./scripts/test_check_report.py`

Expected: `FAIL` on the clean fixture and on most cases — the checker doesn't
yet know about `criteria.distribution` or a 12-section layout (e.g. it will
report `BD-01` for section 6/`Distribution` not matching its own `SECTION_TITLES`,
and section-number mismatches throughout). This confirms the fixture is
correctly ahead of the implementation, not silently broken.

- [ ] **Step 3: Update `check_report.py`**

In `scripts/check_report.py`, replace:

```python
# Section number -> front-matter key, for the three criterion sections.
CRITERION_SECTIONS = {3: "icp", 4: "market_size", 5: "pain"}

SECTION_TITLES = {
    1: "Header", 2: "The bet", 3: "ICP", 4: "Market size", 5: "Pain",
    6: "Where to look", 7: "Structural findings", 8: "Confidence diagnosis",
    9: "Out of scope", 10: "Verdict", 11: "Primary research handoff",
}
```

with:

```python
# Section number -> front-matter key, for the four criterion sections.
CRITERION_SECTIONS = {3: "icp", 4: "market_size", 5: "pain", 6: "distribution"}

SECTION_TITLES = {
    1: "Header", 2: "The bet", 3: "ICP", 4: "Market size", 5: "Pain",
    6: "Distribution", 7: "Where to look", 8: "Structural findings",
    9: "Confidence diagnosis", 10: "Out of scope", 11: "Verdict",
    12: "Primary research handoff",
}
```

Replace:

```python
    def check_required_fields(self) -> None:
        for key in ("idea", "thesis", "decision_informs", "geography",
                    "researcher", "generator_model", "judge_model",
                    "verdict", "reverses_if"):
```

with:

```python
    def check_required_fields(self) -> None:
        for key in ("idea", "thesis", "decision_informs", "geography",
                    "revenue_goal", "researcher", "generator_model",
                    "judge_model", "verdict", "reverses_if"):
```

Replace:

```python
    def check_pain_needs_conversation(self) -> None:
        if "pain" in self.skip:
            return
        if self.get("criteria.pain.status") == "Survived" and not (self.get("primary_contacts") or 0):
            self.fail("PC-02", "pain.status is Survived with 0 primary contacts. "
                               "Desk research can move pain to Contested or Died, never to Survived")

    # -- body ---------------------------------------------------------
```

with:

```python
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
```

- [ ] **Step 4: Run the tests and confirm they pass**

Run: `./scripts/test_check_report.py`

Expected: `ok` on every line, ending `17/17 passed` (16 mutation cases plus
the clean fixture), exit code 0.

- [ ] **Step 5: Run the checker's own CLI against the fixture-shaped smoke check**

Run: `./scripts/check_report.py --help`

Expected: help text prints without error (confirms no syntax error was
introduced; `test_check_report.py` already exercises the real logic).

- [ ] **Step 6: Commit**

```bash
git add scripts/check_report.py scripts/test_check_report.py
git commit -m "Validate Distribution criterion in check_report.py

Co-Authored-By: Claude Sonnet 5 <noreply@anthropic.com>"
```

---

### Task 3: Update `README.md`

**Files:**
- Modify: `README.md:596-609` ("Researching a chosen idea" section)

**Interfaces:**
- Consumes: the four-criteria vocabulary from Task 1 (ICP, market size, pain,
  distribution).
- Produces: nothing consumed elsewhere in this plan — README is documentation
  only.

- [ ] **Step 1: Edit the criteria description and table**

Find this exact block in `README.md`:

```markdown
**It is a test, not a survey.** The verdict rests on three criteria, and each one
carries a statement that specific evidence could disprove plus a status of
`Survived` / `Died` / `Contested` / `Untested`. A finding that cannot come back
false does not belong in the report.

| Criterion | The gate it has to pass |
|---|---|
| **ICP** | **The 20-company test.** Cannot name twenty real companies matching the ICP? It is a category, not a customer. Stop and fix it before researching anything else |
| **Market size** | Top-down and bottom-up both required. Diverge by more than ~10× and one of them is measuring something else |
| **Pain** | The workaround test. If they live with it, pain is green however loud the online complaining. Unprompted beats asked-about |

One rule that will annoy you, which is why it is a rule: **pain can never be
marked `Survived` from desk research alone.** Only a conversation moves it
there — desk research can reach Contested or Died and no further.
```

Replace it with:

```markdown
**It is a test, not a survey.** The verdict rests on four criteria, and each one
carries a statement that specific evidence could disprove plus a status of
`Survived` / `Died` / `Contested` / `Untested`. A finding that cannot come back
false does not belong in the report.

| Criterion | The gate it has to pass |
|---|---|
| **ICP** | **The 20-company test.** Cannot name twenty real companies matching the ICP? It is a category, not a customer. Stop and fix it before researching anything else |
| **Market size** | Top-down and bottom-up both required. Diverge by more than ~10× and one of them is measuring something else |
| **Pain** | The workaround test. If they live with it, pain is green however loud the online complaining. Unprompted beats asked-about |
| **Distribution** | The named-channel test. "Outbound" is a category, not a channel — needs a name, a sourced CAC and cycle time, and a bottom-up path to the stated revenue goal |

One rule that will annoy you, which is why it is a rule: **pain and distribution
can never be marked `Survived` from desk research alone.** Only a primary
signal — a conversation, a real test, an observed CAC — moves either one
there; desk research can reach Contested or Died and no further.
```

(The following paragraph, "Deliberately out of scope: ... the four things
that do", already says "four" — leave it untouched.)

- [ ] **Step 2: Verify**

Run:
```bash
grep -n 'three criteria\|Distribution.*named-channel' README.md
```
Expected: no match for "three criteria"; one match for the new Distribution
table row.

- [ ] **Step 3: Commit**

```bash
git add README.md
git commit -m "Document Distribution as a fourth go/no-go criterion

Co-Authored-By: Claude Sonnet 5 <noreply@anthropic.com>"
```

---

### Task 4: Update `prompts/final-summary-prompt.md`

**Files:**
- Modify: `prompts/final-summary-prompt.md:33` and `:68`

**Interfaces:**
- Consumes: the four-criteria vocabulary from Task 1.
- Produces: nothing consumed elsewhere in this plan.

- [ ] **Step 1: Edit the required-inputs table row**

Find:
```markdown
| The go/no-go report | Required | the verdict, thesis, and the three criteria findings this summary translates |
```

Replace with:
```markdown
| The go/no-go report | Required | the verdict, thesis, and the four criteria findings this summary translates |
```

- [ ] **Step 2: Edit the output structure's "Why" step**

Find:
```markdown
2. **Why.** One short paragraph per criterion — ICP, market size, pain — each
   stating what was found and its plain-language status.
```

Replace with:
```markdown
2. **Why.** One short paragraph per criterion — ICP, market size, pain, and
   distribution — each stating what was found and its plain-language status.
```

- [ ] **Step 3: Verify**

Run:
```bash
grep -n 'three criteria\|distribution' prompts/final-summary-prompt.md
```
Expected: no match for "three criteria"; the new "distribution" mentions
appear.

- [ ] **Step 4: Commit**

```bash
git add prompts/final-summary-prompt.md
git commit -m "Add distribution to final-summary criteria translation

Co-Authored-By: Claude Sonnet 5 <noreply@anthropic.com>"
```

---

## Post-plan sanity check (manual, not a task)

`judge_report.py` imports `CRITERION_SECTIONS` from `check_report.py` and
iterates it generically (`scripts/judge_report.py:47-53`, `:189-201`, `:229`,
`:252-254`, `:259`), so it needs no code change from this plan. After Task 2
lands, confirm the import still resolves cleanly:

```bash
./scripts/judge_report.py --help
```

Expected: help text prints without error. No existing `runs/*.md` report
uses the new 4-criterion format yet — the first idea researched after this
lands will be the first real one, so there is no live report to smoke-test
`judge_report.py` against.
