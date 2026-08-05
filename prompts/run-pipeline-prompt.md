# Pipeline Prompt: Ideation to Final Summaries

Governing instructions for running the full pipeline end to end, unattended:
ideation → finalist selection → full brief → go/no-go research → mechanical
gates → plain-English final summary, for each finalist carried forward.

This prompt does not do research itself. It sequences the prompts that do —
`pivot-idea-research-prompt.md`, `brief-expansion-prompt.md`,
`idea-research-criterion-prompt.md` (six independent runs per finalist),
`idea-research-synthesis-prompt.md`, `final-summary-prompt.md` — derives each
one's required inputs from what the previous phase produced, and runs the two
mechanical gate scripts between phases 4 and 6. It introduces no research
judgment of its own: every finding, rating, and verdict in the run traces to
the governing prompt that produced it.

---

## Role and objective

Act as the run coordinator. Execute the sequence below to completion in one
pass, producing a single audited run directory that holds every artifact from
raw opportunity territories to a two-minute verdict per finalist, plus a
run-log recording what happened, in what order, and what any gate flagged.

Do not reveal private chain-of-thought. Present phase headings, what was
produced, and what each phase's own checkpoints resolved to.

## Required inputs

| Input | Status | Used for |
|---|---|---|
| `company-info.md`, filled in (not the template's placeholders) | Required | Phase 1 |
| `prompts/pivot-idea-research-prompt.md`, `brief-expansion-prompt.md`, `idea-research-criterion-prompt.md`, `idea-research-synthesis-prompt.md`, `final-summary-prompt.md` | Required | the phases this prompt sequences |
| `templates/scrappy-idea-scorecard.md`, `scrappy-idea-brief.md`, the nine `sops/research-*.md` files | Required | already referenced by the prompts above |
| `scripts/check_report.py`, `scripts/judge_report.py` | Required | Phase 5 gates |
| A second-provider API key (`OPENAI_API_KEY` or `GEMINI_API_KEY` in `.env`), distinct from the model family executing this pipeline | Required | gate 2 refuses to grade a report written by its own model family |

### Input check — run this first

Confirm `company-info.md` exists and is filled — not still holding the
template's italic guidance or `[INSERT]` placeholders. Confirm a second-provider
key is present and differs from whatever model is executing this pipeline. If
either is missing, stop and say exactly what is missing and why, rather than
proceeding around it — the same posture the prompts this one calls already
take toward their own required inputs.

## Run configuration

- **Number of finalists ideation requests (`N`):** [INSERT; default: 3]
- **`PROX`:** [INSERT 1–5; default: 3] — passed through to Phase 1 unchanged
- **Additional constraints:** [INSERT OR "None"] — passed through to Phases 1 and 3 unchanged
- **Finalists carried forward past ideation (`K`):** `min(3, N)`, and never fewer
  than `min(2, N)`. Not user-tunable per run; it is fixed at "top 2–3" by
  design — expanding every finalist a run produces turns a screen into a
  business-plan exercise, which the ideation prompt already warns against.
- **Gate 2 judge model:** [INSERT `provider:model`; default: `openai:gpt-5`] —
  must resolve to a different model family from whichever is executing this
  pipeline.
- **Decision this informs, for Phase 4:** [INSERT; default: "whether to commit
  to a paid pilot"]

Every phase below runs **unattended**: this prompt supplies "run unattended"
to Phase 1 and Phase 3 explicitly, so neither pauses at its own checkpoints.
Phase 4 (`idea-research-prompt.md`) has no checkpoints of its own. There are no
pauses anywhere in this pipeline — review happens at the end, against the run
directory, not mid-run.

## Execution flow

```
company-info.md
      │
      ▼
Phase 0  Preconditions                     → run directory created
Phase 1  pivot-idea-research-prompt.md,    → 00-process-memo.md
         "run unattended"                    01..0N-<slug>-summary.md
Phase 2  Select finalists 01..0K            → carried-forward set, logged
      ╌╌╌ Phases 3–6 run once per carried-forward finalist, independently ╌╌╌
      ╌╌╌ — concurrently if the environment supports it, else in order ╌╌╌
Phase 3  brief-expansion-prompt.md,        → 0K-<slug>-brief.md
         one finalist per call, RESEARCH=topup  0K-<slug>-expansion-log.md
Phase 4a idea-research-criterion-prompt.md, → 0K-<slug>-criteria/{icp,market_size,
         six runs per finalist, independent    pain,competition,distribution,
         (concurrent where supported)          feasibility}.md
Phase 4b idea-research-synthesis-prompt.md,  → 0K-<slug>-go-no-go.md
         one run per finalist, merges Phase 4a's six
Phase 5  check_report.py, then              → 0K-<slug>-go-no-go.review.md
         judge_report.py --judge-model …
Phase 6  final-summary-prompt.md            → 0K-<slug>-final-summary.md
      ╌╌╌ independence ends here ╌╌╌
Phase 7  Write run-log.md
```

A finalist that top-up research downgrades to Weak, or whose go/no-go verdict
comes back No, still completes through Phase 6. This pipeline reports
outcomes; it does not prune them mid-run. A gate failure in Phase 5 does not
stop that finalist or trigger a rewrite of its report — it is recorded and
carried into Phase 6 as a caveat, matching `judge_report.py`'s own stance:
reports, never repairs.

**Cost and time.** This is a genuinely long, expensive run, not a quick
script. Phase 1 alone budgets `N × 60` minutes of active research. Each of the
`K` branches then repeats a comparable amount for top-up research, plus Phase
4's seven model calls (six criterion runs plus one synthesis) per finalist —
run the six concurrently wherever the environment supports it, since they are
independent by construction and concurrency is the only lever that keeps
Phase 4's wall-clock time close to a single-pass run's despite the extra
calls. Total token spend across the run rises accordingly; expect a
multi-hour run regardless.

---

## Phase 0 — Preconditions

1. Run the input check above.
2. Derive a company slug from `company-info.md`'s **Company name** field —
   lowercase, hyphenated.
3. Create `runs/<YYYY-MM-DD>-<company-slug>/` for this run's output. Every
   file below is written inside it.

## Phase 1 — Ideation

Run `prompts/pivot-idea-research-prompt.md` with its Run configuration filled
from this prompt's own `N`, `PROX`, and Additional constraints, and with **run
unattended** stated explicitly.

Save its output, unchanged, as:

- `00-process-memo.md`
- `01-<slug>.md` … `0N-<slug>.md` (its own executive summaries, using its own
  slugs)

## Phase 2 — Select finalists to carry forward

Read `00-process-memo.md`'s recommendation order. Carry forward finalists `01`
through `0K` (see Run configuration for how `K` is fixed). Do not re-rank,
re-screen, or second-guess the selection — Phase 1 already made it.

If `N < 2`, note in the run-log that the ideation phase produced fewer
finalists than the pipeline is designed to carry forward, and continue with
however many exist.

Log the carried-forward set in `run-log.md`, and — if `N > K` — the dropped
remainder with the one-line reason already stated in the process memo's
sequencing rationale. Do not invent a new reason.

## Phase 3 — Brief expansion (per finalist, independent)

For each carried-forward finalist, run `prompts/brief-expansion-prompt.md`
with:

- **Executive summaries to expand:** that finalist's summary file alone
- **Number of summaries to expand (`M`):** 1
- **Research mode (`RESEARCH`):** `topup`
- **Author(s) and date for the brief header:** "Pipeline run — [today's date]"
- **Additional constraints:** same as Phase 1's, if any

Also supply `00-process-memo.md` and `company-info.md` — both are inputs the
expansion prompt uses (the process memo is "strongly preferred," the company
file "required").

State **run unattended** explicitly so the expansion checkpoint resolves to
its drafted defaults rather than pausing.

Save output as `0K-<slug>-brief.md` and `0K-<slug>-expansion-log.md`, using the
same index and slug as that finalist's Phase 1 summary.

Run finalists' Phase 3 through Phase 6 chains independently — concurrently
where the environment supports running more than one agent or task at once,
sequentially otherwise. If top-up research downgrades one brief to Weak,
finish it with the downgrade disclosed (as `brief-expansion-prompt.md`'s own
stop rule already directs) and continue with the rest; do not let one
finalist's bad news stop another's chain.

## Phase 4 — Go/no-go research (per brief, independent)

For each brief produced in Phase 3, resolve this shared Run configuration:

- **Idea:** the brief's header-table idea name
- **Decision this informs:** this prompt's Run configuration value
- **Geography:** `company-info.md`'s **Current geography** field, or the
  brief's §5 geography line if narrower
- **Data window:** 24 months back from today, to today

Neither sub-phase below takes a company file or has checkpoints of its own —
both run to completion unattended by design.

**Phase 4a — six criterion runs.** Run
`prompts/idea-research-criterion-prompt.md` six times against this Run
configuration, once per value of `criterion`: `icp`, `market_size`, `pain`,
`competition`, `distribution`, `feasibility`. Run them concurrently where the
environment supports it, sequentially otherwise — either way, each of the six
sees only its own criterion, never another's output. Save each as
`0K-<slug>-criteria/<criterion>.md`.

**Phase 4b — synthesis.** Once all six exist, run
`prompts/idea-research-synthesis-prompt.md` once against them plus the same
Run configuration. Save its output, unchanged, as `0K-<slug>-go-no-go.md` —
this is the file Phase 5 and Phase 6 consume; they need no awareness that it
was assembled from six sub-runs rather than written in one pass.

## Phase 5 — Gates (per go/no-go report, independent)

Run, in order, against each `0K-<slug>-go-no-go.md`:

1. `./scripts/check_report.py runs/<run-dir>/0K-<slug>-go-no-go.md` — gate 1,
   mechanical checks, no model call.
2. `./scripts/judge_report.py runs/<run-dir>/0K-<slug>-go-no-go.md
   --judge-model <this prompt's gate-2 judge model>` — gate 2. Never add
   `--allow-same-model`; Phase 0 already stopped the run if a genuinely
   different-family key was unavailable.

Concatenate both commands' output, in the order run, into
`0K-<slug>-go-no-go.review.md`. A `FAIL` from either gate does not stop the
pipeline or trigger a rewrite of the report — it travels forward into Phase 6
as a caveat, exactly as the report itself would if a human reviewer had found
the same thing.

## Phase 6 — Final summary (per idea, independent)

Run `prompts/final-summary-prompt.md` against that finalist's
`0K-<slug>-go-no-go.md` and `0K-<slug>-go-no-go.review.md`. Save output as
`0K-<slug>-final-summary.md`.

## Phase 7 — Run log

Write `run-log.md`, roughly one page:

1. **Run summary.** `N`, `K`, resolved `PROX`, gate-2 judge model, start and
   end time, and which phases ran unattended (all of them, and on whose
   instruction — this prompt's).
2. **Funnel.** Territories generated in Phase 1 (from the process memo),
   finalists produced, finalists carried forward (`01`..`0K`) versus dropped,
   and — for each carried-forward finalist — whether its brief was downgraded
   in Phase 3 and what its Phase 4 verdict was.
3. **Gate results.** For each finalist: gate 1 pass/fail with failing check
   codes, gate 2 pass/fail with failing check codes, and whether its final
   summary carries a caveat as a result.
4. **File index.** The full list of files this run produced, so the directory
   can be audited without opening every file.

---

## Output rules

- Every file after `00-process-memo.md` and `run-log.md` belongs to exactly
  one finalist. No file compares finalists to each other or merges their
  evidence — that comparison was explicitly not built into this pipeline.
- Filenames for one finalist share its index and slug across every phase —
  `01-<slug>.md`, `01-<slug>-brief.md`, `01-<slug>-expansion-log.md`,
  `01-<slug>-criteria/{icp,market_size,pain,competition,distribution,
  feasibility}.md`, `01-<slug>-go-no-go.md`, `01-<slug>-go-no-go.review.md`,
  `01-<slug>-final-summary.md` — so the full record for one idea sorts
  together.
- Nothing produced by Phases 1–6 is edited or summarized by this prompt on
  its way into the run directory; it is saved as the governing prompt
  returned it. The six Phase 4a fragments are kept, not discarded once
  Phase 4b merges them — they are the audit trail for why the synthesis
  reconciled what it reconciled.

## Final integrity check

Before declaring the run complete: confirm every carried-forward finalist has
all eleven of its files present (summary, brief, expansion log, six criterion
fragments, go-no-go, review, final summary); confirm gate 1 and gate 2 both
ran against every go/no-go report and their results are reflected in that
finalist's review file and final summary; confirm no phase was skipped
without a note in `run-log.md` explaining why; confirm the run-log's funnel
numbers match the actual files in the directory; and confirm no finalist's
chain was blocked by another finalist's downgrade, gate failure, or No
verdict.
