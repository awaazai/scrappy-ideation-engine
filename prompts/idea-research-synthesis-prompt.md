# Idea Research — Synthesis Prompt

Governing instructions for merging six independent criterion runs — ICP,
market size, pain, competition and differentiation, distribution and GTM, and
feasibility — into the single go/no-go report that `idea-research-prompt.md`
used to produce in one pass.

This is where the six fanned-out runs stop being independent. Everything a
single-criterion run could not see — whether its segment agrees with the
other five, whether its numbers reconcile, whether the combined case survives
an attack — gets settled here, once, with all six results in front of you.

---

## Required inputs

- The six criterion outputs from `idea-research-criterion-prompt.md`: `icp`,
  `market_size`, `pain`, `competition`, `distribution`, `feasibility`. All six
  are required — a synthesis missing one criterion is an incomplete report,
  not a smaller one. If one is missing, say so and stop rather than inventing
  it.
- The shared Run configuration those six runs were given: Idea, Decision this
  informs, Geography, Data window.

---

## Step 1 — Reconcile before assembling

Do this before you write a single section. It is the whole reason this pass
exists separately from the six criterion runs.

**Divergence check.** Compare `market_size`'s bottom-up figure against
`icp`'s reachable-account count. If they were built from different account
estimates, note both and use the smaller — say which and why. If the top-down
and bottom-up market-size figures diverge by more than roughly 10×, one is
measuring something else; say which, or mark `market_size` Contested
regardless of what its own run concluded.

**Segment integrity, across criteria.** Each criterion run could only check
its own segment for internal consistency. Now check whether all six actually
describe the same ICP, geography, and data window. A `competition` section
built against "SMB retailers" while `icp` settled on "mid-market fintech" is a
defect this step exists to catch — flag it in §11, and downgrade any
criterion whose segment doesn't match the others' to Contested.

**Buyer/user consistency.** Does the buyer named in `icp` match who
`distribution`'s channel targets and who `pain`'s evidence describes? If a
channel reaches the user but the buyer holds budget, or `pain` evidence is
user-side while `market_size`'s budget line is buyer-side, say so.

**Contradiction sweep.** Read all six straight through, once, before touching
the write-up. Note anywhere one criterion's finding undercuts another's — a
`feasibility` build estimate that assumes access `distribution` says isn't
reachable, a `competition` "gap we would occupy" that `pain`'s evidence
suggests customers don't actually feel. These are the most valuable findings
in the report and only exist because this pass runs after all six, not
during any one of them.

Record everything this step surfaces — you will need it for §11.

## Step 2 — Pass 3: counter-factual

Search **only** for evidence that contradicts the combined case the six
criteria together have built. Do not restate it. This is the one pass that
runs against all six criteria at once, on purpose: a set of independent runs
that each individually looked reasonable can still add up to an unexamined
case, and only a search against the *combined* thesis can catch that.

Where you find contradicting evidence:

- Append it to the relevant criterion's findings table, sourced and graded
  like any other row.
- If it's strong enough to change a status, change it, and say so — a
  criterion is allowed to move from `Survived` to `Contested` here even
  though its own run concluded `Survived`; that run could not see what this
  step now sees.
- Record it in §12.

**If pass 3 finds nothing, say so explicitly and treat it as a warning sign,
not a result.** An idea against which no disconfirming evidence exists has
usually been researched too narrowly, at synthesis no less than at the
criterion level.

---

## Step 3 — Assemble the report

Emit YAML front-matter, then the fifteen sections in order. Sections carried
verbatim from a criterion run are marked below; everything else is written
here, fresh, with the full picture available.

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
sources:
  <criterion>-<label>: { url: string, publisher: string, date: YYYY-MM-DD }
---
```

Assembly rules for this block:

- `criteria.*` — take each criterion's fragment as-is, **except** `status`:
  apply any downgrade from Step 1 or Step 2 before copying it in. Never
  upgrade a status beyond what its own criterion run supports.
- `grades` — sum the six criterion fragments' local counts, plus any rows
  Pass 3 added. Must equal every graded row actually in the body.
- `passes` — always `[broad, scoped, counter_factual]`. The six criterion
  runs each covered `[broad, scoped]`; this pass adds `counter_factual`.
- `primary_contacts` — sum the six fragments' counts. If the total is 0,
  `primary_contact_waiver` must say why, and `pain` and `distribution`
  cannot be `Survived` (see their own rules below).
- `sources` — union of all six `sources` maps, unchanged (the criterion
  prompt's label-prefixing convention keeps them collision-free), plus
  anything Pass 3 cites.
- `out_of_scope` — prior attempts, regulatory exposure, plus anything logged
  in a criterion fragment's "Out-of-scope notes."
- `divergence` — recomputed here per Step 1, not merely copied from the
  `market_size` fragment.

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

One sentence in plain language. If a reader stops here, this is what they
carry away. Only writable now, with all six criteria in view.

### 3–6, 8–9. The six criteria

Copy each criterion's section in from its fragment, verbatim, **plus**:

- Any status downgrade from Step 1 (segment mismatch) or Step 2 (counter-
  factual evidence), with a one-line note on why it changed from what the
  criterion run concluded.
- Any rows Pass 3 added to that criterion's table.

Do not otherwise edit a criterion's findings — the value of running them
independently is lost if synthesis quietly rewrites them to agree with each
other.

### 7. Wedge and positioning

*What should be our wedge, and how should we position the product?*

Draws on §3, §5 and §6 rather than introducing new research. This section has
no independent criterion run — it only exists once §3–§6 are all in hand,
which is exactly what this pass provides.

| Field | Fill in |
|---|---|
| The wedge — narrowest entry point: which sub-segment × which pain × which alternative displaced | |
| Why this wedge first | |
| What we deliberately don't do at the start | |
| Positioning: for [ICP] who [pain], we are [category] that [differentiator], unlike [alternative] | |
| Expansion path once the wedge lands | |

### 10. Where to look

Merge the six "Where to look (this criterion)" mini-tables into one table, one
row per criterion:

| Criterion | Sources |
|---|---|

### 11. Structural findings

Where research changed the shape of the question rather than answering it.
**This is where Step 1's reconciliation and contradiction sweep land** —
segment mismatches, buyer/user inconsistencies, one criterion undercutting
another. Often the most valuable box on the page, and structurally the one
this fan-out design produces more reliably than a single unified pass would,
because it forces an explicit reconciliation step instead of a model quietly
keeping six sections consistent with each other inside shared context. Leave
it empty only if Step 1 and Step 2 genuinely found nothing, and be suspicious
when that happens.

### 12. Confidence diagnosis

Merge the six "Confidence diagnosis (this criterion)" mini-tables, plus
anything Pass 3 turned up:

| Item | Why weak | Class | Action |
|---|---|---|---|

Only Coverage gap and Contradiction justify another pass. Genuine absence
means stop — move it to primary research.

### 13. Out of scope

Prior attempts and regulatory exposure, plus every criterion fragment's own
out-of-scope notes. Never leave blank.

### 14. Verdict

Only writable here — it is the one section that legitimately needs all six
criteria plus the reconciliation and counter-factual work above it.

> **Verdict:** ___ because ___
>
> **What would reverse this:** ___

The verdict may not rest on C-grade evidence. "What would reverse this" must
name something specific and obtainable.

### 15. Primary research handoff

Merge the six "Primary research handoff (this criterion)" mini-tables,
deduplicated:

| Question to ask a customer | Which criterion it tests |
|---|---|

---

## Constraints — whole-document properties

These can only be checked once all six criteria are in hand; the criterion
prompt carries the ones that apply to a single criterion in isolation.

**Falsification effort.** Pass 3 is mandatory and documented (Step 2). At
least one section must contain something you did not want to find. **If every
finding supports the thesis, the report fails.**

**Iteration discipline.** No item is re-run more than once without new
sources entering the report. Confidence never rises without new evidence.

**Primary contact.** Record the total number of human conversations across
all six criteria, or state explicitly why none happened. Pain and
distribution are not `Survived` on secondary evidence alone — if either
criterion's own run reported zero primary contacts and marked itself
`Survived` anyway, downgrade it here; that run's own rule says it should not
have.

**Decision sufficiency.** A reader new to the idea must be able to make the
stated decision from this document alone — which is also why nothing here may
say "see the ICP report" or otherwise lean on the six fragments still
existing. This document is the whole thing.

---

## Completion test — red-team check

Hand the report to someone who didn't write it. Ask them to argue the
**opposite** verdict using only the evidence inside it.

If they can build a credible case, the report doesn't support its own
conclusion — the evidence is thin, or the verdict was decided before Step 1
started. Fix it rather than returning it.
