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

Complete the run without asking for clarification. Where information is
unavailable, record `Unknown`, classify it in the confidence diagnosis, and
continue.

**This pass takes no company file.** All six criteria are settled from public
sources. Do not reach for internal evidence, and do not grade the opportunity
against how well suited any particular team is to it — that is a separate
question and this report does not answer it.

---

## What this report is

A test, not a survey. The go/no-go rests on six criteria — **ICP, market size,
pain, competition and differentiation, distribution and GTM, and
feasibility** — and each one carries a statement that specific evidence could
disprove, plus a status recording whether it did.

A finding that cannot come back false does not belong in the report.

**Deliberately out of scope:** prior attempts, regulatory exposure. These are
real research areas and they get a later pass on whatever survives. They do
not decide the go/no-go, and researching them first buys coverage at the cost
of depth on the six things that do.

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
it in §12.

This pass exists because a model that has just assembled a case for a claim is
anchored against disconfirming it. Treat it as a separate act with a separate
goal.

**If pass 3 finds nothing, say so explicitly and treat it as a warning sign, not
a result.** An idea against which no disconfirming evidence exists has usually
been researched too narrowly.

---

## Output

Emit YAML front-matter, then the fifteen sections in order.

### Front-matter

```yaml
---
idea: string
thesis: string
decision_informs: string
geography: string
data_window: { from: YYYY-MM-DD, to: YYYY-MM-DD }
researcher: string
generator_model: string
judge_model: string
criteria:
  icp:          { must_be_true: string, status: Survived|Died|Contested|Untested, named_companies: int }
  market_size:  { must_be_true: string, status: …, top_down: number, bottom_up: number, divergence: number }
  pain:         { must_be_true: string, status: …, unprompted_sources: int }
  competition:  { must_be_true: string, status: …, named_competitors: int }
  distribution: { must_be_true: string, status: …, channel: string, target_acv: number, customers_needed: number }
  feasibility:  { must_be_true: string, status: … }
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
`named_competitors` is the count of competitors named as ones to track in §6
(three to five — not everyone in the category).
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

*Which industry or segment should we focus on, and which customer segment
should we target?*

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

*Is this opportunity big enough and growing enough to pursue?*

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

Sized wrong, this number is worse than no number. The trucking case is the
warning: what looked like one market was three, and two were rounding errors.

Report the bottom-up cross-check alongside the top-down figure. If they diverge
by more than roughly 10×, one is measuring something else — say which, or record
the criterion as Contested.

An existing budget line beats a bigger market without one. Money already flowing
to a worse solution is the strongest market evidence available.

### 5. Pain

*Which pain point is most important to solve?*

The hardest criterion to get from secondary research, and the one that decides
the outcome.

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

Where several pains surface, rank them and state which one to solve first, with
the reasoning.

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

### 6. Competition and differentiation

*Which competitors matter most to track?*

| Field | Finding | Source · grade |
|---|---|---|
| Direct competitors — who sells to this exact ICP for this exact pain | | |
| Funding, headcount, traction of each | | |
| Where they are weak — from one-star reviews and "wish it had" comments | | |
| Positioning drift over time (Wayback Machine) | | |
| Indirect alternatives, including the status quo — spreadsheets, manual process, doing nothing | | |
| New entrants — recent funding in this problem area | | |
| The gap we would occupy | | |
| Why now — what changed that makes this possible today | | |

Name three to five competitors as the ones to track, with a reason for each,
rather than listing everyone in the category.

**Weakness evidence must come from users, not from us.** A competitor gap
identified by reading their marketing site is a guess. One identified from
twenty one-star reviews saying the same thing is a finding.

**Must be true:** ______ · **Status:** Survived / Died / Contested / Untested

### 7. Wedge and positioning

*What should be our wedge, and how should we position the product?*

Draws on §3, §5 and §6 rather than introducing new research.

| Field | Fill in |
|---|---|
| The wedge — narrowest entry point: which sub-segment × which pain × which alternative displaced | |
| Why this wedge first | |
| What we deliberately don't do at the start | |
| Positioning: for [ICP] who [pain], we are [category] that [differentiator], unlike [alternative] | |
| Expansion path once the wedge lands | |

### 8. Distribution and GTM

*What should we prioritise in outreach or GTM?*

The team's bar: how easily and quickly do we reach the first **$50K MRR**.

| Field | Finding | Source · grade |
|---|---|---|
| Target ACV | | |
| Customers needed for $50K MRR | | |
| Realistic time to first 10 customers | | |
| Primary channel, and why this one | | |
| Evidence this channel reaches this ICP | | |
| Estimated CAC | | |
| Typical sales cycle length for this ICP | | |
| Who we already have access to | | |

**Naming the channel is the real test.** "Outbound" or "content marketing" is
not a channel; "cold email to VP Ops at companies matching the ICP, via
[named list source]" is. If the honest answer is a category, this criterion is
Untested, not a technicality pass.

#### Pricing and packaging

*How should we shape pricing or packaging based on alternatives and current
spend?*

| Field | Finding | Source · grade |
|---|---|---|
| What they pay today, and to whom | | |
| Pricing model of the alternatives (seat / usage / outcome) | | |
| Proposed model and unit | | |
| Evidence of willingness to pay at that level | | |
| What the status quo effectively costs them | | |

**Price against the alternative's budget line, not against a cost-plus
figure.** The existing spend in §4 is the anchor.

**Must be true:** ______ · **Status:** Survived / Died / Contested / Untested

This single status covers Distribution/GTM and Pricing and packaging together.
**Distribution may never be marked Survived from secondary evidence alone.**
Case studies and analogs can move it to Contested or Died. Only a primary
signal — an actual test send that got responses, a channel-partner
conversation, an observed CAC of your own — can move it to Survived.

### 9. Feasibility

*Is this product idea technically feasible?*

| Field | Finding | Source · grade |
|---|---|---|
| Core technical dependency | | |
| API / platform availability and limits | | |
| Terms of service or policy constraints | | |
| Build estimate to a testable version | | |
| Hardest unsolved part | | |
| What we'd need that we don't currently have | | |

**Must be true:** ______ · **Status:** Survived / Died / Contested / Untested

### 10. Where to look

A coverage check, not a checklist to exhaust.

| Criterion | Sources |
|---|---|
| ICP | LinkedIn, industry association member lists, trade publications, conference attendee lists |
| Market size | Industry reports, government data, trade publications; search volume by buying-journey stage |
| Pain | Reddit, Blind, G2/Capterra one-star and "wish it had" reviews, LinkedIn posts, video walkthroughs |
| Competition | G2/Capterra, Crunchbase funding, Product Hunt, Wayback Machine, VC portfolio pages |
| GTM and pricing | Competitor pricing pages, job postings for sales roles, community threads on procurement |
| Feasibility | API docs, terms of service, developer forums, platform policies, security reports |

### 11. Structural findings

Where research changed the shape of the question rather than answering it. Often
the most valuable box on the page. Leave it empty only if nothing surprised you,
and be suspicious when that happens.

### 12. Confidence diagnosis

Every Untested and C-grade item gets classified. The class determines the
action. This replaces re-running until the model sounds sure.

| Item | Why weak | Class | Action |
|---|---|---|---|

- **Coverage gap** — we did not look in the right places → re-run against different sources
- **Contradiction** — credible sources disagree → one scoped re-run to resolve which applies to our ICP
- **Genuine absence** — nobody has published this → stop. Move it to primary research

Only the first two justify another pass. The third is where extra passes
manufacture false confidence.

### 13. Out of scope

Written down so scope drift is visible rather than gradual. Never leave blank.

### 14. Verdict

Plus the single piece of evidence that would reverse it.

> **Verdict:** ___ because ___
>
> **What would reverse this:** ___

The verdict may not rest on C-grade evidence. "What would reverse this" must
name something specific and obtainable.

### 15. Primary research handoff

The flywheel: secondary research shapes customer conversations, which sharpen
the next round. Every report ends by generating the questions it could not
answer.

| Question to ask a customer | Which criterion it tests |
|---|---|

Structure those transcripts consistently: pain points tagged **unprompted /
observed / asked-about**, intensity coded red / amber / green, exact quotes
preserved. The unprompted-versus-asked-about split is the one that matters —
it separates real pain from pain you suggested.

---

## Constraints

These are the conditions the report is checked against. Satisfy them while
writing rather than repairing afterwards.

**Falsifiability.** Each of the six criteria carries a must-be-true statement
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

**GTM realism.** The path to $50K MRR is arithmetic, not assertion — ACV,
customer count, and timeline all present. The primary channel is backed by
evidence it reaches this specific ICP. CAC and sales-cycle figures are sourced,
not estimated from feel. Pricing is anchored to what the ICP already spends,
not to our costs.

**Competitive rigour.** Competitor weaknesses come from user reviews or user
forums, not from reading competitor marketing. The status quo — spreadsheets,
manual process, doing nothing — is listed as a competitor. Three to five
competitors are named as the ones to track, with reasons.

**Recency and geography.** Stamp every key figure with its date and region. Flag
anything outside the data window rather than including it silently.

**Scope discipline.** Fill in §13. Mark anything in the findings that sits
outside the stated ICP.

**Falsification effort.** Pass 3 is mandatory and documented. At least one
section must contain something you did not want to find. **If every finding
supports the thesis, the report fails** — that is an unexamined idea, not a
validated one.

**Iteration discipline.** All three passes run. Every weak item is classified in
§12 with an action. No item is re-run more than once without new sources entering
the report. Confidence never rises without new evidence.

**Primary contact.** Record the number of human conversations, or state
explicitly why none happened. Pain and distribution are not Survived on
secondary evidence alone. Fill in §15.

**Decision sufficiency.** A reader new to the idea must be able to make the
stated decision from this document alone.

---

## Completion test — red-team check

Hand the report to someone who didn't write it. Ask them to argue the
**opposite** verdict using only the evidence inside it.

If they can build a credible case, the report doesn't support its own
conclusion — the evidence is thin, or the verdict was decided before the
research started. Fix it rather than returning it.
