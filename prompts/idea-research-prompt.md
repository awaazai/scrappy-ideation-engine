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
- **Company file:** [INSERT filename; the only source of internal evidence]

Complete the run without asking for clarification. Where information is
unavailable, record `Unknown`, classify it in the confidence diagnosis, and
continue.

---

## What this report is

A test, not a survey. The go/no-go rests on four criteria — **ICP, market size,
pain, team fit** — and each one carries a statement that specific evidence could
disprove, plus a status recording whether it did.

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
researcher: string
generator_model: string
judge_model: string
criteria:
  icp:         { must_be_true: string, status: Survived|Died|Contested|Untested, named_companies: int }
  market_size: { must_be_true: string, status: …, top_down: number, bottom_up: number, divergence: number }
  pain:        { must_be_true: string, status: …, unprompted_sources: int }
  team_fit:    { must_be_true: string, status: …, meeting_ready_contacts: int,
                 months_to_first_payment: number, months_runway: number }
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

### 6. Team fit

| Field | Finding | Source · grade |
|---|---|---|
| Named asset this idea reuses | | |
| How rare — how many teams have it | | |
| Domain credibility with *this* buyer | | |
| Channel to this ICP — existing, or to be built | | |
| Can you name 3 people in this ICP who would take a meeting this week? | Yes / No | |
| Capability gap — what must be hired, partnered, or acquired | | |
| Time and cash to close that gap | | |
| Time to first payment vs. runway remaining | | |

**Must be true:** ______ · **Status:** Survived / Died / Contested / Untested

Not "could this team participate" — every competent team can participate. The
question is whether this team reaches a paying customer before the money runs
out.

**The 3-meeting test.** Named routes that are "plausible", "potential", or "not
yet secured" are a hypothesis about a channel, not a channel. Answer No unless
three people can be named. An unbuilt channel's construction cost belongs in the
timeline.

**The runway rule.** State time to first payment against runway remaining and
name the fail condition. An idea whose first payment lands after the runway ends
is **Died**, not a risk bullet.

A résumé is not a company capability. Adjacent regulated or technical experience
is not domain credibility. Grade this section against what the company has
demonstrably done, taken only from the company file — never from a public
profile, and never inferred.

### 7. Where to look

A coverage check, not a checklist to exhaust.

| Criterion | Sources |
|---|---|
| ICP | LinkedIn, industry association member lists, trade publications, conference attendee lists |
| Market size | Industry reports, government data, trade publications; search volume by buying-journey stage |
| Pain | Reddit, Blind, G2/Capterra one-star and "wish it had" reviews, LinkedIn posts, video walkthroughs |
| Team fit | The company file only |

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

**Team-fit integrity.** Answer both named tests Yes or No — do not narrate them.
Trace every claimed advantage to the company file. Record unsecured channels as
gaps with a cost, not as assets.

**Falsification effort.** Pass 3 is mandatory and documented. At least one
section must contain something you did not want to find. **If every finding
supports the thesis, the report fails** — that is an unexamined idea, not a
validated one.

**Iteration discipline.** All three passes run. Every weak item is classified in
§9 with an action. No item is re-run more than once without new sources entering
the report. Confidence never rises without new evidence.

**Primary contact.** Record the number of human conversations, or state
explicitly why none happened. Pain is not Survived on secondary evidence alone.
Fill in §12.

**Decision sufficiency.** A reader new to the idea must be able to make the
stated decision from this document alone.

---

## Completion test

Before returning: could someone who did not write this report argue the opposite
verdict using only the evidence inside it? If yes, the report does not support
its own conclusion — the evidence is thin, or the verdict was decided before the
research started. Fix it rather than returning it.
