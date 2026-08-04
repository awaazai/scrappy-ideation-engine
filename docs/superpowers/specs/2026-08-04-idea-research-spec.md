# Idea research: output format and acceptance criteria

Date: 2026-08-04
Status: approved, not yet implemented

Organised around the four criteria the go/no-go actually rests on: **ICP,
market size, pain, team fit.** The framework and the pitfalls it guards against
come from *Smarter Secondary Research in the Age of AI* (The Momentum Studio,
April 2026).

Three parts:

- Part 1 — the report every idea produces
- Part 2 — the acceptance criteria, each traced to the pitfall it catches
- Part 3 — the enforcement layer, so the criteria can be checked by machine

## Scope

This report is a test, not a survey. Each criterion carries a statement that
specific evidence could disprove, and a status recording whether it did. A
finding that cannot come back false does not belong in it.

Competitive landscape, platform and technical feasibility, prior attempts, and
regulatory exposure are **deliberately deferred** to a later pass on
whatever survives. They are real research areas — prior attempts in particular
is often the single most valuable thing a run produces — but they do not decide
the go/no-go, and loading them in front of it buys coverage at the cost of
depth on the four things that do.

## Evidence grades

Every finding row carries its source and a grade:

| Grade | Definition |
|---|---|
| **A** | Two or more independent primary sources, dated inside the window, matching this ICP and geography |
| **B** | Credible secondary, or primary requiring inference to apply here |
| **C** | Single source, undated, adjacent segment, or an uncited model assertion |

The grade bundles independence, recency, and ICP-match into one judgement
rather than splitting them across columns. A vendor's own pricing page is
primary for *what they charge* and C for *how big the market is*: grade
against the claim, not the publisher.

---

# Part 1 — The output format

## 1. Header

"I need to know ___ so I can decide ___" goes at the top. A report without a
decision attached is a reading assignment.

| Field | Fill in |
|---|---|
| Idea | |
| Thesis (one line) | |
| Decision this informs | |
| Geography | |
| Data window | |
| Researcher / date | |

## 2. The bet

One sentence in plain language. If a reader stops here, this is what they carry
away.

## 3. ICP

A single line saying "mid-market fintech" is not an ICP.

| Field | Finding | Source · grade |
|---|---|---|
| Buyer — role and title | | |
| Buyer — company size, vertical | | |
| User — if different from buyer | | |
| Who holds budget | | |
| Reachable account count | | |
| **Can you name 20 real companies today?** | Yes / No | |
| Reachable how | | |
| Trigger event that starts a purchase | | |

**Must be true:** ______ · **Status:** Survived / Died / Contested / Untested

*The 20-company test.* If you cannot list twenty named companies matching the
ICP, it is a category, not a customer — and nothing downstream is measurable,
because you will size the wrong market and ask the wrong people about pain. Fix
it before researching further.

## 4. Market size

Sized wrong, this number is worse than no number. The trucking case is the
warning: what looked like one market was three, and two were rounding errors.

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

*Two rules.* Report the bottom-up cross-check alongside the top-down figure — if
they diverge by more than roughly 10×, one is measuring something else. And an
existing budget line beats a bigger market without one: money already flowing
to a worse solution is the strongest market evidence available.

## 5. Pain

The hardest of the four to get from secondary research, and the one that
decides the outcome. Expect most cells here to sit at grade C until customer
conversations happen — a true signal, not a failure.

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

*The workaround question is the real test.* If the honest answer is "they live
with it," pain is green regardless of how loudly the problem is discussed
online. People build spreadsheets, hire contractors, and run manual processes
around pain that actually hurts.

*Unprompted beats asked-about.* A complaint volunteered in a G2 review or a
Reddit thread is evidence. A yes to "would this be useful?" is not.

**Pain may never be marked Survived from secondary evidence alone.** Desk
research can move pain to Contested or Died. Only a human conversation can move
it to Survived. This is a property of the question, not a limitation of the
researcher.

## 6. Team fit

Not "could this team participate" — every competent team can participate. The
question is whether this team reaches a paying customer before the money runs
out.

| Field | Finding | Source · grade |
|---|---|---|
| Named asset this idea reuses | | |
| How rare — how many teams have it | | |
| Domain credibility with *this* buyer | | |
| Channel to this ICP — existing, or to be built | | |
| **Can you name 3 people in this ICP who would take a meeting this week?** | Yes / No | |
| Capability gap — what must be hired, partnered, or acquired | | |
| Time and cash to close that gap | | |
| Time to first payment vs. runway remaining | | |

**Must be true:** ______ · **Status:** Survived / Died / Contested / Untested

*The 3-meeting test.* Named routes that are "plausible but not yet secured" are
a hypothesis about a channel, not a channel. If you cannot name three people who
would take a meeting from you this week, the channel is unbuilt and its
construction cost belongs in the timeline.

*The runway rule.* State time to first payment against runway remaining and
name the fail condition. An idea whose first payment lands after the runway ends
is dead regardless of how well it scores everywhere else — record it as Died,
not as a risk bullet.

*A résumé is not a company capability, and adjacent regulated experience is not
domain credibility.* Grade this section against what the company has
demonstrably done, not what its people have seen.

## 7. Where to look

A coverage check, not a checklist to exhaust.

| Criterion | Sources |
|---|---|
| ICP | LinkedIn, industry association member lists, trade publications, conference attendee lists |
| Market size | Industry reports, government data, trade publications; search volume by buying-journey stage |
| Pain | Reddit, Blind, G2/Capterra one-star and "wish it had" reviews, LinkedIn posts, video walkthroughs |
| Team fit | Internal company file only — supplied assets, customers, prior results. Never inferred from public profiles |

Competitive and feasibility sources — Crunchbase, Product Hunt, Wayback Machine
for positioning drift, API docs, terms of service, platform policies — sit
outside the go/no-go and belong in that later pass.

## 8. Structural findings

Where research changed the shape of the question rather than answering it.
Often the most valuable box on the page. Leave it empty only if nothing
surprised you, and be suspicious when that happens.

## 9. Confidence diagnosis

Every Untested and C-grade item gets classified, and the class determines the
action. This replaces re-running until the model sounds sure.

| Item | Why weak | Class | Action |
|---|---|---|---|

- **Coverage gap** — we did not look in the right places → re-run against different sources
- **Contradiction** — credible sources disagree → one scoped re-run to resolve which applies to our ICP
- **Genuine absence** — nobody has published this → stop. Move it to primary research

Only the first two justify another pass. The third is where extra passes
manufacture false confidence.

## 10. Out of scope

Written down so scope drift is visible rather than gradual.

## 11. Verdict

Plus the single piece of evidence that would reverse it.

> **Verdict:** ___ because ___
>
> **What would reverse this:** ___

## 12. Primary research handoff

Secondary research shapes customer conversations, which sharpen the next round.
Every report ends by generating the questions it could not answer.

| Question to ask a customer | Which criterion it tests |
|---|---|

Structure those transcripts the same way: pain points tagged unprompted /
observed / asked-about, intensity coded red / amber / green, exact quotes
preserved. The unprompted-versus-asked-about split is the one that matters — it
separates real pain from pain you suggested.

---

# Part 2 — Acceptance criteria

Apply before circulating. Each line is pass/fail; any fail sends the report
back. The right-hand note names the pitfall the criterion exists to catch.

Each line is tagged by who can check it: **[S]** script, **[J]** LLM judge,
**[H]** human. See Part 3.

### Falsifiability

- [J] Each of the four criteria carries a must-be-true statement that specific evidence could disprove
- [J] No must-be-true is a truism ("companies want efficiency") that no finding could contradict
- [S] Status is recorded for all four criteria, including Untested

### Traceability — catches the confidence trap

- [S] Every finding row has a working source link
- [J] The source says what the row claims
- [J] No "according to [analyst firm]" without the underlying document
- [J] No claim traces only to a model output or a blog summarising a summary

### Segment integrity — catches segment conflation

- [J] No figure imported from a different ICP, geography, or segment without an explicit note
- [S] Market sizing states which sub-segments are in and out
- [J] Adjacent-market trends labelled as adjacent, not folded into the narrative
- [J] Buyer-side and user-side evidence not used interchangeably

### Baseline integrity — catches baseline confusion

- [J] Every percentage carries its absolute numbers
- [J] Every growth rate states its starting point and period
- [J] Sample size given for any survey figure
- [S] Top-down and bottom-up market figures both present
- [S] Their divergence is stated, and flagged if beyond ~10×

### Recency and geography — catches data staleness

- [S] Every key figure stamped with date and region
- [S] Anything outside the data window flagged, not silently included

### Scope discipline — catches scope drift

- [S] "Out of scope" is filled in, not left blank
- [J] Nothing in the findings sits outside the stated ICP without being marked

### Team-fit integrity — catches founder-fit inflation

- [S] The 3-meeting test is answered Yes or No, not narrated
- [J] Every claimed advantage traces to the internal company file, never to a public profile or a résumé
- [J] Channels described as "plausible", "potential", or "not yet secured" are recorded as gaps with a cost, not as assets
- [S] Time to first payment is stated against runway remaining, with a fail condition
- [J] Adjacent regulated or technical experience is not presented as domain credibility

### Falsification effort — catches the echo chamber

- [S] At least one documented pass spent hunting for disconfirming evidence
- [J] At least one section contains something the researcher did not want to find
- [J] Reject if every finding supports the thesis — that is an unexamined idea, not a validated one

### Iteration discipline — catches not iterating enough

- [S] At least three passes: broad, scoped, counter-factual
- [S] Every weak item classified in the confidence diagnosis with an action
- [S] No item re-run more than once without new sources entering the report
- [S] Confidence did not rise between drafts without new evidence

### Primary contact

- [S] At least one human conversation, or an explicit statement of why none happened
- [S] Pain is not marked Survived on secondary evidence alone
- [S] The primary research handoff table is filled in

### Decision sufficiency

- [H] A reader new to the idea can make the stated decision from this document alone
- [S] The verdict rests on no C-grade evidence
- [J] "What would reverse this" names something specific and obtainable

### Red-team check

- [H] Hand the report to someone who did not write it. Ask them to argue the opposite verdict using only the evidence inside it.

If they can build a credible case, the report does not support its own
conclusion — the evidence is thin, or the verdict was decided before the
research started. Send it back.

---

# Part 3 — Enforcement layer

The criteria above are written to be checked. This part says by what.

### Three gates

| Gate | Checker | On failure |
|---|---|---|
| **[S]** | Script over front-matter and table structure. No model. | Report is not circulated |
| **[J]** | LLM judge, run per section | Flagged in the review file |
| **[H]** | Human | Flagged in the review file |

**The judge must run on a different model family from the generator.** A model
checking its own output for stretched sources and straw-man counterevidence is
the failure it is meant to detect. The red-team check in Part 2 is the human
analogue of the same rule.

### Failure policy

Gates run, failures are written to a review file, **nothing regenerates
automatically**. A human reads the failures and decides.

This keeps the automation to a generator plus a checker with no retry state,
and surfaces what actually breaks before effort is spent automating the fix.
The rule governs *error correction* only. The three research passes in Part 2
are part of generation and always run.

### Front-matter schema

Carries what the **[S]** checks need. The body is what a human reads.

```yaml
---
idea: string
thesis: string
decision_informs: string
geography: string
data_window: { from: YYYY-MM-DD, to: YYYY-MM-DD }
researcher: string
generator_model: string
judge_model: string              # must be a different family
criteria:                        # one entry per criterion in §3–§6
  icp:         { must_be_true: string, status: Survived|Died|Contested|Untested, named_companies: int }
  market_size: { must_be_true: string, status: …, top_down: number, bottom_up: number, divergence: number }
  pain:        { must_be_true: string, status: …, unprompted_sources: int }
  team_fit:    { must_be_true: string, status: …, meeting_ready_contacts: int,
                 months_to_first_payment: number, months_runway: number }
grades: { a: int, b: int, c: int }
passes: [broad, scoped, counter_factual]
primary_contacts: int            # 0 requires primary_contact_waiver
primary_contact_waiver: string
out_of_scope: [string]
verdict: string
reverses_if: string
---
```

Derived checks a script can run directly from this: `named_companies >= 20`
gates §3; `meeting_ready_contacts >= 3` and `months_to_first_payment <
months_runway` gate §6; `divergence > 10` raises a flag; `pain.status ==
Survived` requires `primary_contacts > 0`; the verdict may not cite a C-grade
row.

### On section shape

The four criterion tables differ in their field lists but share one shape:
`field | finding | source · grade`, followed by a must-be-true and a status.
That makes the checker one function parameterised by field list — not four
bespoke validators.

---

## Implementation boundary

This spec covers the output format, the acceptance criteria, and how each is
enforced.

Generating the research prompt from this spec, and building the **[S]** checker,
are implementation and belong to a separate plan.

Out of scope entirely: the later pass (competitive, feasibility, prior
attempts, regulatory), retry loops, and any numeric scoring of reports.
