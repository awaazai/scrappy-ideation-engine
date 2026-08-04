# Scrappy Idea Scorecard

The rubric the engine scores every researched candidate against. Ten core
criteria, maximum **48 points**, plus one optional validation criterion scored
separately and never folded into the core total.

The engine applies this rubric internally during Phase 6, so you do not need to
attach anything extra for a run to score correctly. Use this file when you want
to score an idea by hand, run a human review alongside the model, or rebuild the
scorecard as a form.

---

## Scoring header

| Field | Value |
|---|---|
| Idea name | |
| Scored by | |
| Date | |
| Evidence packet reference | |

---

## Core criteria

### 1. Market Size — 1 to 5

| Score | Band |
|---:|---|
| 1 | Less than $10M outcome |
| 2 | $10M–$50M |
| 3 | $50M–$100M |
| 4 | $100M–$1B |
| 5 | Multi-billion-dollar opportunity |

Must be justified by two legs: a bottom-up build of sourced customer count ×
observed annual revenue per customer, and an independent top-down envelope of
the revenue the category already collects. Score the smaller of the two.

### 2. Pain Severity — 1 to 5

| Score | Band |
|---:|---|
| 1 | Nice-to-have |
| 2 | Mild pain |
| 3 | Important problem |
| 4 | Top-three business problem |
| 5 | Mission-critical or existential |

Above 3 requires spend, budget, labor, risk, procurement, or measurable-cost
evidence. Complaints alone are not evidence of willingness to pay.

### 3. Founding Team–Market Fit — 1 to 5

| Score | Band |
|---:|---|
| 1 | No relevant experience |
| 2 | Limited credibility |
| 3 | Some relevant experience |
| 4 | Strong expertise and network |
| 5 | Unique unfair advantage |

Above 3 requires named company evidence. A résumé is not a company capability.

### 4. Customer Discovery Speed — 1 to 5

| Score | Band |
|---:|---|
| 1 | More than 3 months |
| 2 | 2–3 months |
| 3 | 1–2 months |
| 4 | 2–4 weeks |
| 5 | Less than 1 week |

### 5. Competitive Intensity — 1 to 5

| Score | Band |
|---:|---|
| 1 | Extremely crowded |
| 2 | Many strong competitors |
| 3 | Competitive but differentiated |
| 4 | Few credible competitors |
| 5 | White space or category creation |

A 5 requires credible demand *and* genuine whitespace. An empty market is more
often a dead market than an open one.

### 6. Technical Defensibility — 1 to 5

| Score | Band |
|---:|---|
| 1 | Commodity and easy to copy |
| 2 | Minor differentiation |
| 3 | Some proprietary advantage |
| 4 | Difficult to replicate |
| 5 | Strong, durable technology moat |

### 7. Sales Cycle — 1 to 5

| Score | Band |
|---:|---|
| 1 | More than 12 months |
| 2 | 6–12 months |
| 3 | 2–6 months |
| 4 | 2–8 weeks |
| 5 | Self-serve or less than 2 weeks |

### 8. Time to a Sellable Solution — 1 to 5

| Score | Band |
|---:|---|
| 1 | More than 6 months |
| 2 | 4–6 months |
| 3 | 2–4 months |
| 4 | 4–8 weeks |
| 5 | Less than 4 weeks |

Sellable, not demoable. A prototype that cannot be bought scores 1.

### 9. Time to First Paying Customer — 1 to 5

| Score | Band |
|---:|---|
| 1 | More than 12 months |
| 2 | 6–12 months |
| 3 | 3–6 months |
| 4 | 1–3 months |
| 5 | Less than 1 month |

### 10. Target Geography — 1 to 3

| Score | Band |
|---:|---|
| 1 | India-dominant |
| 2 | Global emerging markets |
| 3 | US/Europe |

This criterion is deliberately scaled 1–3, not 1–5. It encodes a revenue-per-
customer assumption, not a judgment about the markets themselves — adjust the
bands if your business does not share that assumption.

**Maximum core score: 48.**

---

## Optional: Early Market Validation — 1 to 5

| Score | Band |
|---:|---|
| 1 | Negative feedback |
| 2 | Mostly skepticism |
| 3 | Mixed feedback |
| 4 | Strong customer interest |
| 5 | Customers actively asking or willing to pay |

Scored separately and never added to the core total. If no direct
company-specific evidence exists, report **Not yet scored**. A model that
invents this score has invalidated the run.

---

## Scoring discipline

These rules exist because the rubric is otherwise easy to game.

- Score each criterion independently. Do not let a strong criterion lift a weak one.
- Where two scores are defensible, take the lower one.
- Cap any criterion at **3/5** when its central support is `Hypothesis` or `Unknown`.
- Lock the evidence packet before scoring. Score from the packet, not from the pitch.
- Hide the target score and the preferred candidate from the scoring step.
- Record, for every score: the evidence, the confidence level, and the one fact
  that would lower it.
- Keep poorly scoring candidates visible in the output. A funnel that only shows
  winners cannot be audited.
- Apply extra scrutiny to any idea scoring high on both fast build *and* durable
  defensibility, or on both large market *and* short sales cycle. Reconcile the
  mechanism or lower one of the scores.

---

## Score detail table

| Criterion | Score | Evidence-based justification | Evidence status | Confidence | Downside trigger |
|---|---:|---|---|---|---|
| Market size | /5 | | | | |
| Pain severity | /5 | | | | |
| Founding team–market fit | /5 | | | | |
| Customer discovery speed | /5 | | | | |
| Competitive intensity | /5 | | | | |
| Technical defensibility | /5 | | | | |
| Sales cycle | /5 | | | | |
| Time to sellable solution | /5 | | | | |
| Time to first paying customer | /5 | | | | |
| Target geography | /3 | | | | |
| **Core total** | **/48** | | | | |
| Optional early validation | /5 or Not yet scored | | | | |

Evidence status is one of `Verified`, `Triangulated inference`, `Hypothesis`, or
`Unknown`. Confidence is High, Medium, or Low.
