# Idea Research — Criterion Prompt

Governing instructions for researching **one** of the six go/no-go criteria in
isolation. A dispatcher (a human running six chats, or an agent fanning out
six sub-tasks) runs this file once per criterion, then hands all six outputs
to `idea-research-synthesis-prompt.md` to be merged into the single go/no-go
report.

This prompt is self-contained: it does not require the other five criteria's
output, the spec, or the SOP files to be present. That is the point — each run
researches its criterion without seeing, and therefore without being anchored
by, what the other five found.

---

## Run configuration

- **Criterion:** [INSERT one of: `icp` | `market_size` | `pain` | `competition` | `distribution` | `feasibility`]
- **Idea:** [INSERT]
- **Decision this informs:** [INSERT — e.g. "whether to spend four weeks on paid pilots"]
- **Geography:** [INSERT]
- **Data window:** [INSERT — e.g. "2023-01-01 to today"]

Research **only** the criterion named above. The other five criterion blocks
below exist so this file stays self-contained regardless of which one an
orchestrator hands you — skip past them.

Complete the run without asking for clarification. Where information is
unavailable, record `Unknown`, classify it in this criterion's confidence
diagnosis, and continue.

**This pass takes no company file.** The criterion is settled from public
sources. Do not reach for internal evidence, and do not grade the opportunity
against how well suited any particular team is to it.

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

## Generation: two passes

Run both. Do not merge them. **Do not run a counter-factual pass here** — that
happens once, at synthesis, against the combined case from all six criteria.
A counter-factual search against one criterion in isolation has nothing to be
anchored against yet; running it here would waste budget re-doing work the
synthesis pass does better with full context.

### Pass 1 — Broad

Establish the shape of this criterion. Find the obvious sources, the
published figures, the named companies. Populate every field you can.

### Pass 2 — Scoped

Narrow to this exact ICP, geography, and data window. Re-check every figure
carried from pass 1: does it actually describe this segment, or an adjacent
one? Discard or re-grade anything that does not survive the narrowing. Most
downgrades happen here.

---

## Falsifiability

The criterion carries a must-be-true statement that specific evidence could
disprove, plus a status recording whether it did. A finding that cannot come
back false does not belong in the report. No truisms — "companies want
efficiency" is not falsifiable. Record Untested honestly.

## Traceability

Every finding row carries a working source link. Never write "according to
[analyst firm]" without the underlying document. Never let a claim trace only
to your own output or to a blog summarising a summary. If you cannot produce a
link, the row is `Unknown`, not a lower grade.

## Segment integrity

Do not import a figure from a different ICP, geography, or segment without
saying so. State what this criterion's research includes and excludes. Label
adjacent-market trends as adjacent. Do not use buyer-side and user-side
evidence interchangeably.

Full cross-criteria segment integrity — does this criterion's segment actually
match the other five's? — cannot be checked from inside a single-criterion
run. That check happens at synthesis. Your job here is to be honest and
specific about your own segment, not to reconcile it against research you
cannot see.

## Baseline integrity

Every percentage carries its absolute numbers. Every growth rate states its
starting point and period. Every survey figure carries its sample size.

## Recency and geography

Stamp every key figure with its date and region. Flag anything outside the
data window rather than including it silently.

---

## The six criterion blocks

Use only the block matching the Criterion set in Run configuration above.

### Criterion: `icp`

*Which industry or segment should we focus on, and which customer segment
should we target?*

Emit as `### 3. ICP`.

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

**The 20-company test.** If you cannot list twenty named companies matching
the ICP, answer No. It is then a category, not a customer. Say so and stop —
do not spend the rest of this run's budget trying to force a list that isn't
there.

**Where to look:** LinkedIn, industry association member lists, trade
publications, conference attendee lists.

### Criterion: `market_size`

*Is this opportunity big enough and growing enough to pursue?*

Emit as `### 4. Market size`.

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

Sized wrong, this number is worse than no number. Report the bottom-up
cross-check alongside the top-down figure, built from your own reachable-
account estimate for this segment. **You cannot see the ICP criterion's
account count from this run** — build your own bottom-up estimate here; the
synthesis pass reconciles the two and takes the smaller if they disagree by
more than roughly 10×. Say which figure you used and how, so that
reconciliation is possible.

An existing budget line beats a bigger market without one. Money already
flowing to a worse solution is the strongest market evidence available.

**Where to look:** Industry reports, government data, trade publications;
search volume by buying-journey stage.

### Criterion: `pain`

*Which pain point is most important to solve?*

Emit as `### 5. Pain`.

The hardest criterion to get from secondary research, and the one that
decides the outcome.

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

Where several pains surface, rank them and state which one to solve first,
with the reasoning.

Expect most cells here to sit at grade C until customer conversations happen.
That is a true signal, not a failure.

**The workaround question is the real test.** If the honest answer is "they
live with it", pain is green regardless of how loudly the problem is
discussed online.

**Unprompted beats asked-about.** A complaint volunteered in a G2 review or a
Reddit thread is evidence. A yes to "would this be useful?" is not.

**Pain may never be marked Survived from secondary evidence alone.** Desk
research can move pain to Contested or Died. Only a human conversation can
move it to Survived. If you have zero primary contacts, the status ceiling
for this run is Contested, full stop — record that in `primary_contacts: 0`
and `primary_contact_waiver`.

**Where to look:** Reddit, Blind, G2/Capterra one-star and "wish it had"
reviews, LinkedIn posts, video walkthroughs.

### Criterion: `competition`

*Which competitors matter most to track?*

Emit as `### 6. Competition and differentiation`.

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

**Where to look:** G2/Capterra, Crunchbase funding, Product Hunt, Wayback
Machine, VC portfolio pages.

### Criterion: `distribution`

*What should we prioritise in outreach or GTM, and how should we shape
pricing?*

Emit as `### 8. Distribution and GTM`.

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
[named list source]" is. If the honest answer is a category, this criterion
is Untested, not a technicality pass.

**GTM realism.** The path to $50K MRR is arithmetic, not assertion — ACV,
customer count, and timeline all present. CAC and sales-cycle figures are
sourced, not estimated from feel.

#### Pricing and packaging

| Field | Finding | Source · grade |
|---|---|---|
| What they pay today, and to whom | | |
| Pricing model of the alternatives (seat / usage / outcome) | | |
| Proposed model and unit | | |
| Evidence of willingness to pay at that level | | |
| What the status quo effectively costs them | | |

**Price against the alternative's budget line, not against a cost-plus
figure.**

**Must be true:** ______ · **Status:** Survived / Died / Contested / Untested

This single status covers Distribution/GTM and Pricing and packaging
together. **Distribution may never be marked Survived from secondary evidence
alone.** Only a primary signal — an actual test send that got responses, a
channel-partner conversation, an observed CAC of your own — can move it to
Survived. If you have zero primary contacts, the status ceiling for this run
is Contested; record that in `primary_contacts: 0` and
`primary_contact_waiver`.

**Where to look:** Competitor pricing pages, job postings for sales roles,
community threads on procurement.

### Criterion: `feasibility`

*Is this product idea technically feasible?*

Emit as `### 9. Feasibility`.

| Field | Finding | Source · grade |
|---|---|---|
| Core technical dependency | | |
| API / platform availability and limits | | |
| Terms of service or policy constraints | | |
| Build estimate to a testable version | | |
| Hardest unsolved part | | |
| What we'd need that we don't currently have | | |

**Must be true:** ______ · **Status:** Survived / Died / Contested / Untested

**Where to look:** API docs, terms of service, developer forums, platform
policies, security reports.

---

## Output

Emit a YAML front-matter fragment, then the one numbered section for your
criterion, then three small mini-tables the synthesis pass will merge across
all six criteria.

### Front-matter fragment

```yaml
---
criterion: icp | market_size | pain | competition | distribution | feasibility
generator_model: string
passes: [broad, scoped]
criteria:
  <criterion key>: { must_be_true: string, status: Survived|Died|Contested|Untested, …extra fields for this criterion only }
grades: { a: int, b: int, c: int }        # rows in this criterion's table(s) only
primary_contacts: int                     # human conversations run for this criterion specifically
primary_contact_waiver: string            # required if primary_contacts is 0 and this criterion needs one (pain, distribution)
sources:
  <criterion>-<short-label>: { url: string, publisher: string, date: YYYY-MM-DD }
  # or for internal derivations: { internal: true, ref: string }
---
```

Extra per-criterion fields, matching the parent report's schema:

- `icp`: `named_companies: int`
- `market_size`: `top_down: number, bottom_up: number, divergence: number` (`max/min` of the two)
- `pain`: `unprompted_sources: int`
- `competition`: `named_competitors: int` (the three-to-five tracked, not everyone in the category)
- `distribution`: `channel: string, target_acv: number, customers_needed: number`
- `feasibility`: no extra fields

**Prefix every source label with the criterion name** (`pain-g2-reviews-2024`,
not `g2-reviews-2024`) — six independent runs will otherwise collide on short
labels when synthesis merges them into one `sources` map.

### Body

1. The one numbered section (`### 3. ICP` etc.) exactly as specified in your
   criterion's block above, tables filled in, must-be-true and status stated.
2. `#### Where to look (this criterion)` — one row: which of the suggested
   source types you actually used, and any you'd add.
3. `#### Confidence diagnosis (this criterion)` — every Untested and C-grade
   item in your table, classified:

   | Item | Why weak | Class | Action |
   |---|---|---|---|

   - **Coverage gap** — we did not look in the right places → re-run against different sources
   - **Contradiction** — credible sources disagree → one scoped re-run to resolve which applies to our ICP
   - **Genuine absence** — nobody has published this → stop. Move it to primary research

4. `#### Primary research handoff (this criterion)` — the questions this
   criterion's research could not answer:

   | Question to ask a customer | Which criterion it tests |
   |---|---|

5. `#### Out-of-scope notes (this criterion)` — anything you deliberately did
   not chase because it belonged to a different criterion, so synthesis can
   fold it into the final §13 rather than losing it.

## Completion check for this run

Before returning: does every row in your table carry a source and a grade, or
`Unknown`? Is the must-be-true statement falsifiable? If your criterion is
`pain` or `distribution` and you have zero primary contacts, is the status
capped at Contested or below? If yes to all, you're done — do not attempt to
guess at or backfill what the other five criteria will say.
