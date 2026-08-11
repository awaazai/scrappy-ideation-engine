# Ideation Engine

A deep-research prompt system that generates and evaluates startup pivot ideas.

You give it a structured description of your company. It generates a wide set of
opportunity territories, screens them, researches the survivors against nine
specialist SOPs, scores them on a fixed rubric, red-teams its own conclusions,
and returns a ranked shortlist as standalone executive summaries — each with
citations, kill criteria, and the cheapest next experiment.

It is a **screen**, not a business-plan generator. The output is meant to help
you decide what to investigate, not to tell you what to build.

Two passes follow it, each on a narrower set: a summary becomes a full brief,
and a brief you commit to gets researched to a go/no-go with a machine-checked
evidence trail. See [Expanding a finalist into a brief](#expanding-a-finalist-into-a-brief)
and [Researching a chosen idea](#researching-a-chosen-idea).

All of it can also run as one unattended pipeline, from `company-info.md` to a
plain-English verdict per finalist. See [Running the full
pipeline](#running-the-full-pipeline).

---

## Why this exists

Ask a model for startup ideas and you get plausible, generic, unfalsifiable
output: "AI for X" wrappers, market sizes pulled from nowhere, and a founder-fit
claim derived from your LinkedIn headline. This system is mostly a set of
constraints designed to prevent exactly that:

- **Divergence is locked before evaluation.** The full territory list is written
  down and frozen before any scoring, so the model cannot quietly generate three
  ideas and pretend it considered thirty.
- **Evidence is labeled and capped.** Every claim is `Verified`,
  `Triangulated inference`, `Hypothesis`, or `Unknown`. Anything resting on a
  hypothesis or unknown caps that criterion at 3/5.
- **Internal evidence must be supplied, not assumed.** The model may not invent
  interviews, usage data, pilots, or customer quotes. If you did not paste it,
  it does not exist.
- **Scores are locked before ranking, then thrown away.** The model scores from a
  frozen evidence packet, with the target count and preferred candidate hidden
  from the scoring step, then gates, then ranks — not the other way round. The
  scores never reach the output; they exist to order candidates, not to persuade
  you with a number.
- **Three dimensions outrank the rest.** Funded pain, a nameable buyer who can
  sign, and a real distribution channel. Fail any one and the idea is out no
  matter how good the market looks — which is the specific failure this is built
  to prevent.
- **Rejected candidates stay visible.** The funnel is auditable. You can see
  what was thrown away and why, including candidates that got full research and
  still died.
- **It delivers fewer than you asked for rather than padding.** If only two
  candidates clear the gate, you get two and a disclosure, not three.
- **Interaction is front-loaded, then it runs clean.** Three checkpoints, all
  before research starts: what it is missing about you, what your advantages
  actually are, and the plan it intends to execute. Each one arrives with a
  working assumption already drafted, so `proceed` is always a valid answer.
  After the plan is approved there are no further pauses — questions raised
  mid-research become documented gaps in the output rather than interruptions.

---

## How a run works

```
company-info.md
      │
      ▼
Phase 1  Context and company advantages   → gap register
   ⏸  Checkpoint 1  Missing company information
                                          → advantage map
   ⏸  Checkpoint 2  Confirm advantages — the map is locked here
Phase 2  Research plan                    → domains, decisive questions, budget
   ⏸  Checkpoint 3  Confirm the plan and the proximity setting
      ╌╌╌ everything below runs in one uninterrupted pass ╌╌╌
Phase 3  Divergent generation             → max(12, 4N) territories, locked
Phase 4  Light screening                  → ≤ 2N carried forward, others rejected with reasons
Phase 5  Targeted research                → 7 SOPs applied per surviving territory
Phase 6  Evidence-first scoring           → locked packets, scored internally,
                                            priority gate applied before ranking
Phase 7  Red-team review                  → strongest case against each finalist;
                                            may downgrade a rating into elimination
      │
      ▼
00-process-memo.md   the audit trail — funnel, comparison table, rejects
01…N-<idea-slug>.md  one self-contained executive summary per finalist
```

Scores are a selection instrument, not output. They never appear in the
documents — see [Reading the output](#reading-the-output).

`N` is the number of finalists you ask for. It drives everything else: the
research budget is `N × 60 minutes`, divergence generates at least
`max(12, 4 × N)` territories, and at most `2 × N` are researched in depth.

**N = 3 is the default and the right starting point.** N = 5 or more spreads the
same attention across more candidates and reliably produces shallower work.

---

## The three checkpoints

Everything the model needs from you is asked before it spends any research
budget, because a correction after Phase 3 is worthless — the territory list is
already frozen.

| # | Checkpoint | What you are asked | What your reply changes |
|---|---|---|---|
| 1 | Missing company information | At most eight blocking questions, each with the working assumption it will use if you say nothing, and what goes soft without an answer | Answers count as internal evidence, so they lift the score caps that `Unknown` imposes |
| 2 | Confirm company advantages | The advantage map, split into demonstrated, claimed-but-unconfirmed, and likely-lacking, with rare-or-common marked on each | Corrections are applied verbatim, then the map is **locked** and never revised again |
| 3 | Confirm the research plan | Domains, out-of-scope, the priority-dimension source plan, decisive questions, budget split, known limitations — and the resolved `PROX` level | Last point at which `PROX`, domains, or emphasis can change |

How they behave:

- **`proceed` is always sufficient.** Every item carries a drafted default, so an
  approval reply produces a defensible run. You are never handed a bare question.
- **Answer any subset.** Unanswered items become `Unknown` with the stated
  assumption recorded, the consequence noted, and the scoring cap applied.
- **One exchange each.** The model does not negotiate or reopen a checkpoint,
  and it will not re-ask at a later one.
- **`skip checkpoints` or `run unattended`** — at any point — approves all
  remaining checkpoints as drafted and completes the run without pausing. Use
  this for single-shot tools and headless runs.
- **Nothing pauses after Checkpoint 3.** No scoring review, no finalist
  selection, no red-team confirmation, no validation input. This overrides any
  SOP that would ask for input.

The process memo records all three: what was asked, what you supplied, which
assumptions were accepted unanswered, and any checkpoint waived and on whose
instruction. That record is how you audit a run you did not watch.

---

## Repository layout

```
prompts/
  pivot-idea-research-prompt.md    the governing prompt — this is the engine
  brief-expansion-prompt.md        expands one finalist summary into a full brief
  idea-research-prompt.md          orchestrator: sequences the two prompts below
  idea-research-criterion-prompt.md  researches one of the six criteria, independently
  idea-research-synthesis-prompt.md  merges six criterion runs into one go/no-go report
  final-summary-prompt.md          distills one go/no-go report into a plain-English verdict
  run-pipeline-prompt.md           runs all of the above end to end, unattended
  critic-research-prompt.md        audits and improves the prompt itself
  critic-sops-prompt.md            audits and improves the SOPs below
sops/
  research-company-advantages.md       founder-market fit, reusable assets
  research-problem-opportunities.md    divergent territory generation
  research-customer-pain.md            pain, budget ownership, willingness to pay
  research-why-now.md                  dated urgency and feasibility catalysts
  research-competition-whitespace.md   alternatives, non-consumption, incumbent response
  research-prior-attempts.md           who tried this before, and why it failed
  research-market-size.md              reconciled bottom-up/top-down sizing, $100M path
  research-commercial-feasibility.md   build, integrate, procure, contract, get paid
  research-defensibility-validation.md wedge-to-moat path and behavioral tests
templates/
  company-info.template.md         your input — copy and fill this in
  scrappy-idea-scorecard.md        the 48-point rubric and scoring discipline
  scrappy-idea-brief.md            expand a selected finalist into this, later
scripts/
  bundle.sh                        collect everything into build/ for upload
  critic_loop.py                   run the critic against the prompt on a loop
  critic-loop.example.toml         configuration for the loop
  check_report.py                  gate 1 - mechanical checks, no network
  judge_report.py                  gate 2 - LLM judge plus source verification
  test_check_report.py             self-check for gate 1
docs/superpowers/specs/
  2026-08-04-idea-research-spec.md  go/no-go format and acceptance criteria
briefs/                            finalists you selected and expanded
runs/                              your saved outputs (gitignored)
```

The master prompt routes to the SOP files **by exact filename**. You can move
them between folders, but do not rename them.

---

## Setup

```bash
git clone https://github.com/<you>/ideation-engine.git
cd ideation-engine
cp templates/company-info.template.md company-info.md
```

Now fill in `company-info.md`. This is the single highest-leverage step — the
quality of the run is bounded by the quality of this file.

`company-info.md` is gitignored. Your confidential material stays local.

**What makes a good input file:**

| Do | Don't |
|---|---|
| Give numbers with dates: revenue, rate cards, cycle length, churn, runway | Write marketing copy or positioning |
| List what has failed, and in which segment | Omit the unflattering results |
| Name the buyer, the blocker, and the budget owner by function | Say "enterprise customers" |
| Write `Unknown` where you don't know | Guess to fill the field |
| List markets and ideas you have already rejected, with reasons | Leave the model to re-propose them |

Writing `Unknown` is not a failure. The engine caps scores that rest on unknowns,
which is the honest result. Guessing corrupts the run silently.

Then bundle the files:

```bash
./scripts/bundle.sh
```

This produces two things:

- `build/upload/` — 14 flat `.md` files, for tools that accept attachments
- `build/ideation-engine-bundle.md` — the research run concatenated, for tools
  that only accept pasted text

`brief-expansion-prompt.md` is in `build/upload/` but deliberately not in the
concatenated bundle: it governs a separate, later call, and pasting it into a
research run reads as a second set of governing instructions. It is always
attached, never pasted — see
[Expanding a finalist into a brief](#expanding-a-finalist-into-a-brief).

If you would rather not run a script:

```bash
mkdir -p build/upload
cp prompts/pivot-idea-research-prompt.md prompts/brief-expansion-prompt.md \
   sops/*.md templates/scrappy-*.md company-info.md build/upload/
```

---

## The launch message

There are two, and the difference is whether you will be there to answer the
three checkpoints. Replace `[N]` with the number of finalists you want and
`[PROX]` with 1–5, or drop the `PROX` clause to take the default of 3.

**Interactive — the default.** Use this in any tool that can hold a
conversation:

> Use `pivot-idea-research-prompt.md` as the governing instructions for this
> task. Read every `research-*.md` SOP file completely before applying it to its
> research area. Set `N = [N]` and `PROX = [PROX]` in the Run Configuration. Use
> `company-info.md` as the company background and constraints, and treat it as
> the only source of internal evidence. Run the three front-loaded checkpoints
> as specified: stop at each one and wait for my reply. After Checkpoint 3,
> complete everything remaining in a single uninterrupted pass. When information
> is unavailable, mark it Unknown, apply the prompt's evidence and scoring
> rules, and continue.

Expect the first checkpoint within a minute or two. Answer, or reply `proceed`.

**Unattended.** Use this for single-shot research modes and headless runs, where
there is no way for the model to come back and ask:

> Use `pivot-idea-research-prompt.md` as the governing instructions for this
> task. Read every `research-*.md` SOP file completely before applying it to its
> research area. Set `N = [N]` and `PROX = [PROX]` in the Run Configuration. Use
> `company-info.md` as the company background and constraints, and treat it as
> the only source of internal evidence. `skip checkpoints` — treat all three
> checkpoints as approved as drafted, state the assumptions you adopted at each
> one in the process memo, and complete the run without pausing. When
> information is unavailable, mark it Unknown, apply the prompt's evidence and
> scoring rules, and continue.

`skip checkpoints` is the prompt's own waiver phrase, so this costs you the
corrections but not the audit trail — the assumptions still get recorded.

The `N = [N]` clause matters in both. Without it the model will use the prompt's
default of 3, or occasionally invent its own number.

---

## Launching a run

### ChatGPT — Deep Research (recommended)

Deep Research is the best fit: it browses, cites, and sustains a long run. It
cannot hold the checkpoints, though — once a Deep Research task starts it runs to
completion, and its own clarifying prompt is not the same thing. Two ways round
that:

- **Simplest:** send the unattended launch message and read the assumptions the
  process memo recorded.
- **Better, if the checkpoints are worth a few minutes to you:** send the
  interactive launch message in a *normal* chat in the same Project, work through
  Checkpoints 1–3, then start a new Deep Research chat with the unattended
  message plus the confirmed answers — your Checkpoint 1 answers, the locked
  advantage map, and the approved plan — pasted in. Deep Research then spends its
  whole budget on research rather than on assumptions you would have corrected.

**One-time setup**

1. Create a new Project named `Pivot Research`. Turn memory **off** — memory
   leaks context between runs and quietly biases later results.
2. Open the Project's settings and upload every file from `build/upload/`.
3. Confirm all 13 files are listed.

**Each run**

1. Start a new chat inside the Project.
2. Select **Deep research** from the tools menu.
3. Paste the unattended launch message.
4. Send. Expect 10–40 minutes of wall-clock time.

Outside a Project, attach the same 13 files directly to a new chat and paste the
same message. If the files are already in ChatGPT's Library, use **Add from
library** rather than re-uploading.

### Claude — Projects

1. Create a Project, open **Project knowledge**, and upload `build/upload/`.
2. Enable web search in the Project's settings.
3. Start a chat, paste the interactive launch message.
4. Answer Checkpoints 1–3, or reply `proceed` to each.

A Project chat holds the checkpoints properly, which makes this the best path if
you want the advantage map corrected before any budget is spent.

If you hit a knowledge-size limit, upload `build/ideation-engine-bundle.md` as a
single file instead.

### Claude Code — from the terminal

The whole repository is already on disk, so no upload step is needed. Interactive,
with the checkpoints live in the terminal:

```bash
cd ideation-engine
claude "Read prompts/pivot-idea-research-prompt.md and use it as the governing \
instructions. Read every file in sops/ completely before applying it. Use \
company-info.md as the company background and the only source of internal \
evidence. Set N = 3. Run the three front-loaded checkpoints and wait for my \
reply at each. Use web search for external evidence. Write the output to \
runs/$(date +%Y-%m-%d)-run.md"
```

Headless, for scripting or scheduled runs. There is no one to answer, so waive
the checkpoints explicitly rather than leaving the model to stall on them:

```bash
claude -p "$(cat prompts/pivot-idea-research-prompt.md)

Set N = 3. skip checkpoints — treat all three as approved as drafted and record
the assumptions you adopted in the process memo. Company background:
$(cat company-info.md)" \
  > "runs/$(date +%Y-%m-%d)-run.md"
```

The first form is better — it lets the model read the SOPs itself rather than
forcing all of them into one context up front, and you get the checkpoints.

### Gemini — Deep Research

Attach `build/ideation-engine-bundle.md`, select Deep Research, paste the
unattended launch message. Deep Research runs single-shot, so the checkpoints
cannot be held here either. Gemini handles a single large file more reliably than
13 attachments.

### Anything else

Any long-context model with web search will run this. It needs three things:
the governing prompt, the nine SOPs, and your company file. The single-file
bundle covers all three.

---

## Tuning a run

Edit the Run configuration block at the top of
[pivot-idea-research-prompt.md](prompts/pivot-idea-research-prompt.md), or
override it in the launch message.

| Setting | Default | Notes |
|---|---|---|
| `N` — finalists requested | 3 | Drives budget, territory count, and research depth. Raising it lowers depth per idea. |
| `PROX` — proximity, 1–5 | 3 | How tightly ideas must hug the existing business, and therefore how much weight company advantage carries. 1 anchored, 5 clean-sheet. Derives the portfolio mix — ⅔ adjacent at 3, ⅓ at 4. |
| Additional constraints | None | Free text. Excluded industries, geographies, capital limits, regulatory boundaries. |

`PROX` is the one setting you get a second look at: Checkpoint 3 states the
resolved level and what it implies, and you can change it there. After that it is
locked for the run.

Useful overrides to append to the launch message:

```
Additional constraints: B2B only. No hardware. No idea requiring more than
8 weeks to a sellable solution. Exclude anything already listed as rejected
in company-info.md.
```

```
PROX = 4. We are looking to leave our current category, not extend it — treat our
existing advantages as an execution-risk note rather than a selection criterion.
```

The `N × 60 minutes` budget expresses *desired effort*. No tool lets you set
wall-clock research time directly — treat it as a signal to the model, and judge
actual depth by the source count and specificity in the output.

---

## Reading the output

A run returns `N + 1` documents, each preceded by a `FILE:` line so you can split
them apart:

```
00-process-memo.md      one page, auditability not persuasion
01-<idea-slug>.md       strongest finalist
02-<idea-slug>.md       …in recommendation order
```

Each executive summary is 1,200–1,800 words and **fully self-contained** — no
"see the process memo", no "as in Idea 2". You can forward one to a co-founder
without the rest.

### No scores, one exception

The scorecard is a selection instrument. Scoring happens internally in Phase 6
and is never published: no scores, score tables, criterion names, or point totals
appear anywhere in the output. If you see `pain severity: 4/5`, the run broke its
own contract.

The exception is the three **priority dimensions**, which are meant to be visible:

| | |
|---|---|
| **P1** Pain severity | Is the customer already paying to solve this? |
| **P2** ICP and buying power | Can the buyer be named, listed, reached, and can they sign? |
| **P3** Distribution and GTM | Is there a named channel with an evidenced cycle time that scales? |

Each is rated **Strong**, **Adequate**, **Weak**, or **Unknown** — qualitative
judgments, rated on their weakest required component rather than an average.
They govern selection through the **priority gate**: a candidate is disqualified
as a finalist if it is Weak on any one dimension, Unknown on two or more, or
below Strong on all three while also carrying a below-median internal total. A
strong market, moat, or founder-fit story does not override the gate — preventing
exactly that promotion is why it exists.

### Read it in this order

**In the process memo:**

1. **Priority comparison table.** The fastest read in the whole output: every
   researched candidate, finalist or not, with its P1/P2/P3 ratings, whether it
   reuses existing assets, and either Finalist or the dimension that killed it.
   Start here and you know the shape of the run in thirty seconds.
2. **Run summary.** Resolved `N` and `PROX`, phases completed, SOPs applied,
   limitations, unresearched categories, deviations. If this is thin, the run was
   shallow and the rest is not worth reading carefully.
3. **Opportunity funnel.** Check divergence actually happened: at least
   `max(12, 4N)` raw territories — `max(16, 5N)` at `PROX` 4–5 — each tagged
   `reuses-assets` or `no-reuse`, with a one-line reason for every elimination.
4. **Researched but rejected**, and **priority shortfall** if present. The
   rejects are where the run proves it was not reverse-engineered from a
   shortlist. The shortfall item appears only when fewer than `N` candidates
   cleared the gate — delivering fewer is the correct behaviour, and backfilling
   would not be.
5. **Proximity effect** and **checkpoint record.** What the setting did to the
   finalist set, and what you were asked versus what you supplied.

**Then, in each executive summary,** fifteen sections. §1 is a 100–150-word
abstract you can legitimately stop at. These carry the decision:

- **§2 Priority read** — the three ratings as a scannable strip, plus which one
  is the binding constraint. Read this before the argument.
- **§3 Problem** and **§4 Solution** — the longest sections deliberately. §3 must
  state what the customer already spends and out of which budget, or say plainly
  that no spend evidence was found and the pain is unproven.
- **§12 Risks and what would kill this** — the pivotal assumption and observable
  kill thresholds, not vibes.
- **§13 First test** — one behavioral experiment with pass/fail thresholds set in
  advance, aimed at the *weakest* priority dimension. Behavioral means the
  customer does something costly: pays, signs, commits time, shares data.

Then **§9 Market** (bottom-up and top-down, reconciled), **§10 Competition**, **§11 Team fit and
moat**, **§14 Open questions**, **§15 Sources**. Finish with the process memo's
**sequencing recommendation** — validation order, the assumption the finalists
share, and the fastest test across the set.

### Quality checks before you trust a run

- Does the checkpoint record match what you actually answered, and does it list
  the assumptions adopted where you said nothing? On an unattended run this is
  the only place those assumptions surface.
- Is the advantage map the version you confirmed at Checkpoint 2? A map that has
  quietly grown new advantages means it was revised after locking.
- **Did any score leak?** A criterion name or a `4/5` anywhere means Phase 6
  bled into the output, and the scorecard-free discipline was not held.
- **Is any finalist Weak on a priority dimension, or Unknown on two?** That is a
  gate failure — the candidate should have been eliminated, not shipped.
- Does every `Strong` rating survive its own evidence? P1 needs a *named*
  economic signal — a budget line, vendor spend, headcount cost, quantified
  rework, documented internal build. Sentiment caps at Adequate. P2 needs the
  list-building method, the access path, *and* budget authority, all evidenced.
  P3 needs a named channel and a sourced cycle-time basis.
- Could you actually build a list of 100 named accounts from the sources §5
  cites? Name the registry, directory, marketplace, or dataset — "mid-market ops
  teams" and one warm introduction are the two most common failures here.
- Does every market size show both legs — a sourced bottom-up build (reachable
  customers × observed annual revenue) and an independent top-down envelope of
  the revenue the category already collects — with the ratio between them and the
  governing leg named? Does its customer count reconcile with §5's list-building
  method? Where numbers disagree, the smaller should govern.
- Are `Verified` claims actually cited, and do the citations resolve?
- Does any claim of customer interest or validation trace to something *you*
  supplied? The engine cannot generate this. Invented interviews, pilots, or
  quotes mean discard the run.
- At `PROX` 4–5, does §11 lead with the honest execution gap rather than a
  manufactured fit narrative? Founder fit is excluded from selection at those
  levels, so a warm fit story there is a tell.
- Does at least one finalist include a documented prior-attempt analysis?

That last one is the most commonly skipped requirement, and the most useful.
"Someone tried this in 2019 and here is why it died" is worth more than any
market size estimate.

Save outputs to `runs/`. That directory is gitignored.

---

## Expanding a finalist into a brief

Once you have decided a finalist is worth the effort,
[brief-expansion-prompt.md](prompts/brief-expansion-prompt.md) turns an executive
summary into a completed
[Scrappy Idea Brief](templates/scrappy-idea-brief.md). It is a **second pass on a
selected idea**, not part of the run. Pass several summaries in one call and you
get one brief per idea — each expanded independently, fully self-contained, no
cross-references — emitted as brief-then-log pairs in recommendation order.
Research is shared only where the gap is genuinely the same, and depth is
protected before count: if the budget will not carry them all at full depth, it
expands what it can and names what it skipped. Expanding *every* finalist is still
the fastest way to turn a screen into a business-plan exercise; two or three is
usually the honest number.

What the pass actually does: maps the summary's fifteen sections onto the brief's
ten, spends a `45 minutes × ideas` top-up budget on the gaps the summary was never
asked to fill — the validation plan per assumption, the wedge and why its entry
point is open, the unfair-advantage claim — extracts five assumptions ordered by decision impact with confidence tied
to evidence quality, and rebuilds the case against the idea without the summary's
word limit.

It writes for a specific reader: **a teammate who will score the brief against
[the scorecard](templates/scrappy-idea-scorecard.md) and has no background in the
domain.** So the budget is 2,200–3,100 words with a per-section ceiling, spent
unevenly — the problem and the solution get roughly 40% of it and carry the domain
education, everything else is held short. Jargon is explained at first use, and a
scorability pass confirms each scorecard judgment is reconstructible from evidence
in the section the scorer will look in. The brief still names no score and no
criterion; supplying the evidence and asserting the conclusion are different
things.

Two shape decisions follow from that reader. **The brief ends at §9** — §10
Customer validation is omitted entirely, with no heading and no placeholder,
because this pass cannot produce validation evidence and should not look like it
did. The scorer records early validation as `Not yet scored`, and the expansion log
says so. And the output is **flat, simple Markdown that converts cleanly into a
Google Doc** when the brief is saved to Drive and opened with Docs: `#` and `##`
headings, bold sub-field lines, single-level bullets, and only two tables — the
header and the assumptions table. No nested bullets, code fencing, footnotes, or
HTML to arrive as literal characters in the doc.

Sources are **inline Markdown links**, `[Title](url)`, and every evidence label in
the body links its source on every occurrence rather than sending the reader to the
appendix to match a title by eye — the Drive-to-Docs conversion turns that syntax
into a live hyperlink. A label with no link means no public source exists, not that
one was forgotten; the appendix lists those the same way, naming what they are.

The governing constraint is that **expansion adds detail, not confidence**. Labels
carry forward unchanged, priority ratings can fall but never rise without a new
cited source, and every movement lands in an expansion log written alongside the
brief. If top-up research downgrades a dimension to Weak, that goes at the top of
§9 rather than being written around — a finalist failing its own gate on second
look is the most valuable thing this pass can find.

```bash
cd ideation-engine
claude "Read prompts/brief-expansion-prompt.md and use it as the governing \
instructions. Expand runs/2026-08-04-run/01-<slug>.md and \
runs/2026-08-04-run/02-<slug>.md. Use runs/2026-08-04-run/00-process-memo.md and \
company-info.md as supporting input, and templates/scrappy-idea-brief.md as the \
section structure. RESEARCH = topup. Use web search. Write the output to \
runs/2026-08-04-briefs.md"
```

In a chat tool, **attach the prompt rather than pasting it.** At ~6,800 words it
is long enough that ChatGPT, Claude, and Gemini all convert a paste into an
attachment automatically — and an attachment cannot be edited, so the Run
configuration block is out of reach exactly when you want to set it. Attach
`brief-expansion-prompt.md` unedited, alongside the summaries, the process memo,
`company-info.md`, and `templates/scrappy-idea-brief.md`, then paste this short
launch message. The settings in the message override the block in the file, so
the file never needs editing:

> Use the attached `brief-expansion-prompt.md` as the governing instructions for
> this task. Expand the attached executive summaries. `M = [M]`.
> `RESEARCH = [topup | none]`. Author(s) for the brief header: `[NAMES]`. Date:
> `[TODAY]`. Additional constraints: `[NONE, or the constraint]`. Use
> `company-info.md` as the only source of internal evidence and
> `scrappy-idea-brief.md` as the section structure. Run the input check first,
> then hold the expansion plan checkpoint and wait for my reply.

For a single-shot or Deep Research call, replace the last sentence with
`skip checkpoints` — the input-check gate still holds, because a required input
is not something an assumption can stand in for:

> …Run the input check first. `skip checkpoints` — treat the expansion plan as
> approved as drafted, record the working assumptions you adopted in the
> expansion log, and complete the run without pausing.

Set `RESEARCH = none` where there is no browsing — you get a brief built only
from the run, with the gaps left as `Unknown`.

The same split works in reverse if you are hitting a *context* limit rather than
an editability one: upload the prompt to Project knowledge or a Claude Project
once, and each expansion chat carries only the summaries plus the launch message.

Before anything else it checks its inputs — the summary, the brief template, and
`company-info.md` are required, and a missing or unusable one gets asked for
rather than worked around. That gate is not waivable by `skip checkpoints`,
because an assumption cannot stand in for a missing input. The process memo is
asked for once and the run proceeds without it if you don't have it.

Then there is one checkpoint, before writing: the gap register and the research
plan. `skip checkpoints` waives that one as drafted, same as the engine.

---

## Researching a chosen idea

The brief is the commitment document. Once you have committed,
[idea-research-prompt.md](prompts/idea-research-prompt.md) researches that one
idea and returns a go/no-go.

**It is a test, not a survey.** The verdict rests on six criteria, and each one
carries a statement that specific evidence could disprove plus a status of
`Survived` / `Died` / `Contested` / `Untested`. A finding that cannot come back
false does not belong in the report.

| Criterion | The gate it has to pass |
|---|---|
| **ICP** | **The 20-company test.** Cannot name twenty real companies matching the ICP? It is a category, not a customer. Stop and fix it before researching anything else |
| **Market size** | Top-down and bottom-up both required. Diverge by more than ~10× and one of them is measuring something else |
| **Pain** | The workaround test. If they live with it, pain is green however loud the online complaining. Unprompted beats asked-about |
| **Competition and differentiation** | Weakness evidence must come from users, not from reading a competitor's marketing site. Three to five named as the ones to track, not everyone in the category |
| **Distribution and GTM** | The named-channel test. "Outbound" is a category, not a channel — needs a name, a sourced CAC and cycle time, and a bottom-up path to the team's $50K MRR bar |
| **Feasibility** | Is there a core technical dependency, and is it actually available within the platform's stated limits? |

One rule that will annoy you, which is why it is a rule: **pain and distribution
can never be marked `Survived` from desk research alone.** Only a primary
signal — a conversation, a real test, an observed CAC — moves either one
there; desk research can reach Contested or Died and no further.

Deliberately out of scope: prior attempts, regulatory exposure. Those get a
later pass on whatever survives. They are real research areas, but they do
not decide the go/no-go, and putting them first buys coverage at the cost of
depth on the six things that do.

### How this pass is structured

`idea-research-prompt.md` doesn't research anything itself — it's a two-step
orchestrator over two other prompts:

1. **`idea-research-criterion-prompt.md`, run six times** — once per
   criterion, each one seeing only its own Run configuration and nothing the
   other five criteria found. Each run does two passes (broad, scoped) and
   returns a front-matter fragment plus its one section of the final report.
2. **`idea-research-synthesis-prompt.md`, run once** — takes all six
   fragments, reconciles them (does the market-size bottom-up figure agree
   with the ICP's reachable-account count? do all six actually describe the
   same segment?), runs the third pass — counter-factual, against the
   *combined* case — and assembles the fifteen-section report.

This trades a single long pass for seven shorter ones because the two things
a unified pass does well and badly are in tension: one context keeps six
sections consistent with each other by construction, which is also exactly
how a segment mismatch or an unreconciled number slides through unnoticed.
Splitting the research out gives each criterion full budget and no anchoring
from the other five; making synthesis a separate, explicit step forces the
reconciliation to happen on purpose rather than implicitly. See
`idea-research-synthesis-prompt.md`'s Step 1 for exactly what it checks.

The output is unchanged: the same YAML front-matter and fifteen sections this
pass has always produced, so `check_report.py` and `judge_report.py` need no
awareness of how the report was assembled.

### Running it

Fill in the Run configuration block first — the decision the report informs, the
geography, and the data window. A report without a decision attached is a
reading assignment.

In an agentic tool that can fan out sub-tasks (Claude Code, via its Task/Agent
tool), dispatch the six criterion runs concurrently, then the synthesis run:

```bash
claude "Read prompts/idea-research-prompt.md and use it as the governing \
instructions. Research the idea in briefs/<idea>.md. For Step 1, dispatch \
the six criteria in prompts/idea-research-criterion-prompt.md as parallel \
sub-tasks. For Step 2, run prompts/idea-research-synthesis-prompt.md once \
against all six results. Write the final report to \
runs/\$(date +%Y-%m-%d)-<idea>-research.md"
```

In a tool with no sub-task fan-out (a single chat), run the six criterion
prompts one after another in the same chat — pasting `criterion: icp`, then
`criterion: market_size`, and so on — without letting the model see a
previous criterion's answer while working the next one (a fresh chat per
criterion is the safest way to enforce that). Collect the six outputs, then
paste `idea-research-synthesis-prompt.md` with all six as input in one final
message.

Unlike the screen and the brief expansion, this pass does **not** take
`company-info.md`. All six criteria are settled from public sources; nothing
here is graded against what you know about yourself. That is deliberate — the
question is whether the opportunity is real, not whether you are suited to it.

The three passes — broad, scoped, counter-factual — are still not optional,
they're just no longer all run by the same call: each criterion run does
broad and scoped, and synthesis runs counter-factual against the combined
case. The counter-factual pass searches only for evidence that contradicts
what the six runs together established, because a model that has just
assembled a case is anchored against disconfirming it. If it finds nothing,
that is a warning sign, not a result.

### Checking the report

```bash
./scripts/check_report.py runs/2026-08-04-<idea>-research.md > review.md
```

Exits 0 when every mechanical check passes, 1 otherwise. It reads the report's
YAML front-matter and parses its tables; no network calls, and no install step
if you have [uv](https://docs.astral.sh/uv/).

The acceptance criteria are split three ways by who can check them — `[S]` a
script, `[J]` a model, `[H]` a person. `check_report.py` runs every `[S]` check,
`judge_report.py` runs the `[J]` ones, and each **prints the checks it did not
run** at the end of its review. That list is not decoration: a checker that shows only what it caught
reads as "this is fine", and the criteria it cannot reach quietly stop
happening.

Structure is the easy half. A report can pass every mechanical check and still
be fabricated — well-formed tables, valid grades, invented sources. That is what
gate 2 is for:

```bash
export OPENAI_API_KEY=...    # or put it in .env
./scripts/judge_report.py runs/2026-08-04-<idea>-research.md \
  --judge-model openai:gpt-5 >> review.md
```

Two passes. The **section judge** reads each criterion section against the `[J]`
criteria — does the synthesis follow from the rows, are segments blended, is the
counterevidence a straw man, does *every* finding support the thesis. The
**source verifier** fetches every URL in the front-matter `sources` map and asks
whether the page actually says what the rows citing it claim. That second pass
is what catches a fabricated citation, and it is the reason sources are declared
once in front-matter rather than written loose into table cells.

**The judge refuses to run on the same model family that wrote the report.** A
model checking its own work for stretched sources is the failure the gate exists
to detect. Override with `--allow-same-model` if you must, and it says so in the
review.

Failures are reported, never repaired. Neither gate regenerates anything — you
read the review and decide.

Run `./scripts/test_check_report.py` to verify the checker itself (18 checks).
`judge_report.py --stub` exercises the same plumbing without an API key.

The full format and every acceptance criterion are in
[the spec](docs/superpowers/specs/2026-08-04-idea-research-spec.md).

---

## Running the full pipeline

[run-pipeline-prompt.md](prompts/run-pipeline-prompt.md) chains everything
above into one unattended run: ideation → top 2–3 finalists → full brief →
go/no-go research → both gates → a plain-English final summary, per finalist,
independently. It does no research of its own — it sequences the four prompts
that do, and derives each one's inputs from what the previous phase produced.

It needs a second provider's API key (`OPENAI_API_KEY` or `GEMINI_API_KEY`) in
`.env`, distinct from whichever model runs the pipeline — gate 2 refuses to
grade a report written by its own model family, so the pipeline stops at the
input check rather than running for hours and failing at Phase 5.

```bash
claude "Read prompts/run-pipeline-prompt.md and use it as the governing \
instructions. Run it against company-info.md, unattended, judge model \
openai:gpt-5. Write every artifact under runs/\$(date +%Y-%m-%d)-<company>/"
```

Any agentic CLI with file, shell, and web-search access can run this the same
way — it is a prompt, not a script wired to one tool.

Each finalist's chain runs independently: one brief downgrading to Weak, one
go/no-go coming back No, or one gate failing does not stop, skip, or rewrite
another finalist's chain. Every outcome — good or bad — gets its full
eleven-file record (summary, brief, expansion log, six criterion fragments,
go-no-go report, review, final summary) and its final summary; the pipeline
reports what happened; it does not prune it. Expect a multi-hour run — Phase 1
alone budgets `N × 60` minutes, and each carried-forward finalist repeats a
comparable amount for its own brief, plus seven research calls (six criteria,
run concurrently, then synthesis) for its go/no-go.

`runs/<date>-<company>/run-log.md` is the one-page audit trail: the funnel
from raw territories down to final summaries, gate results per finalist, and
the full file index — read it first.

---

## Improving the prompt itself

Two adversarial critics ship with the engine: one for the research prompt, below,
and one for the SOPs it delegates to — see [Improving the SOPs](#improving-the-sops).

[critic-research-prompt.md](prompts/critic-research-prompt.md) is a separate,
adversarial prompt that audits the research prompt. It scores it across 20
dimensions, simulates failure modes, finds contradictions and scorecard-gaming
opportunities, and returns patch-ready revision instructions.

Run it by hand in a fresh chat — not in your research Project, where the
attached files would bias it — or drive it on a loop with
[scripts/critic_loop.py](scripts/critic_loop.py), below. By hand:

1. Open a new chat with a strong reasoning model.
2. Paste `prompts/critic-research-prompt.md`.
3. Fill its input blocks: the research prompt, the scorecard, the brief
   template, optional company context, and the operating environment.

One environment field decides a lot of the audit: *whether a human will answer
any interactive pauses*. Answer `YES` and the critic judges the checkpoints as
designed. Answer `NO` and it should treat all three as waived and audit the
assumption defaults instead — which is the right question to ask if you mostly
run Deep Research. Note that `env_interactive` in
[scripts/critic-loop.example.toml](scripts/critic-loop.example.toml) ships as
`NO`, so change it if you are auditing the interactive path.

It does not generate ideas and it will not run the research prompt. Its section
G (prioritized recommendations) is self-contained and can be handed straight to
another model along with the original prompt.

Worth doing after you have adapted the engine to your own company — the failure
modes it catches tend to be ones you introduced.

### Running the loop automatically

`scripts/critic_loop.py` drives the critic and the prompt against each other
until the score stops moving:

```
AUDIT (critic model) → APPLY (improver model) → VERIFY (critic model) → repeat
```

The critic scores the prompt out of 100 across twenty dimensions and emits
paste-ready recommendations. A second model applies them verbatim and returns
the full updated prompt. The critic then re-scores in `VERIFY` mode to confirm
each change achieved its intent rather than just adding text. Separating the
three roles matters: a single pass that scores and edits at once marks its own
work, and the score rises whether or not the prompt improved.

Keys come from the environment: `ANTHROPIC_API_KEY`, `OPENAI_API_KEY`, and
`GEMINI_API_KEY` (or `GOOGLE_API_KEY`). You need one per provider you actually
name in `--critic-model` / `--applier-model`. Either export them, or copy
`.env.example` to `.env` in the project root — the script loads that file at
startup and never overrides a variable you have already exported, so an inline
`ANTHROPIC_API_KEY=... ./scripts/critic_loop.py` still wins for a single run.
`.env` is gitignored.

```bash
cp .env.example .env && $EDITOR .env    # or: export ANTHROPIC_API_KEY=...

# no API calls at all — check the wiring before you spend anything
./scripts/critic_loop.py --dry-run

# one audit, no edits — start here
./scripts/critic_loop.py --audit-only

# the full loop, bounded by score, iterations, wall clock, and spend
./scripts/critic_loop.py \
  --target-score 88 --min-dimension 3 \
  --max-iterations 4 --max-minutes 90 --max-cost-usd 40

# a sceptical critic and a cheaper, purely mechanical implementer
./scripts/critic_loop.py \
  --critic-model anthropic:claude-opus-5 --critic-effort xhigh \
  --applier-model openai:gpt-5 --applier-effort medium
```

The script has no install step if you have [uv](https://docs.astral.sh/uv/) —
the shebang declares its own dependencies. Otherwise
`pip install anthropic openai google-genai` and run it with Python 3.11+.

**Models.** `--critic-model` and `--applier-model` take `provider:model`, where
provider is `anthropic`, `openai`, or `gemini`; a bare name means Anthropic. Any
mix works, and mixing vendors is worth doing — it stops one model family from
grading its own output. Effort maps to Anthropic's `effort` parameter and
OpenAI's reasoning effort, and is ignored by Gemini.

**Constraints.** Every stop condition in the critic prompt is enforced by the
harness, not left to the model's judgement:

| Flag | Stops when |
|---|---|
| `--target-score` | a `VERIFY` pass hits the target **and** no dimension is below `--min-dimension` |
| `--max-iterations` | the iteration budget runs out |
| `--stall-threshold` | two consecutive net gains fall under it |
| `--bloat-ratio`, `--bloat-gain-per-1k` | the prompt outgrows its baseline without earning the words |
| `--max-minutes` | the wall-clock budget runs out, checked before each model call |
| `--max-cost-usd` | estimated spend hits the cap (Anthropic list prices ship as defaults; add others under `[pricing]`) |
| `--stop-on-regression` | the score falls — `--revert-on-regression` restores the previous version |

A total at or above target with any dimension below 3 is a failing audit, and
the loop keeps running on that dimension.

The critic can also call a halt or escalate to you, and the harness honours it —
but only at an iteration boundary, and only for something it cannot count
itself. Two filters apply, unless you pass `--ignore-critic-halt`:

- **A halt citing a condition the harness counts is overruled.** Iterations,
  scores, stalls, regressions and bloat are all measured here; a critic citing
  one of them has mis-read the loop state, and the run says so and continues.
- **A halt raised at `AUDIT`, when that audit produced recommendations, is
  deferred to the end of the iteration.** Stopping there would discard an audit
  already paid for, on a prediction about a `VERIFY` that has not run. The
  changes are applied and verified first; if the critic still wants to stop, it
  says so at `VERIFY` and the loop stops with a measured result behind it.
  Deferred halts are logged and listed in `summary.md`, never dropped.

**Output.** Everything lands in `runs/critic-loop/<timestamp>/` — or
`runs/sop-critic-loop/<timestamp>/` when auditing the SOPs:

```
config.json  prompt-before.md  prompt-final.md  state.json  summary.md
iter-01/  audit.md  audit-metrics.json  recommendations.md
          apply.md  change-log.md  prompt-after.md
          verify.md verify-metrics.json
```

Read `summary.md` first — it carries the score history, per-iteration word
deltas, and the stop reason. The winning version is written back to
`prompts/pivot-idea-research-prompt.md` — or split back into `sops/*.md` on a
SOP run — under `--write-back best|final|none`, so `git diff` shows exactly what
changed. An interrupted or failed run still
writes its state; continue it with `--resume runs/critic-loop/<timestamp>`.

**Resuming an iteration that died mid-flight.** An audit is the expensive half
of an iteration, and a run that aborts during `APPLY` — a timeout, a dropped
connection, an exhausted budget — has already paid for one. `--resume` detects
an iteration holding `recommendations.md` with no `prompt-after.md`, re-enters
it at `APPLY`, and reuses the audit already on disk instead of buying an
identical one:

```
iteration 2 aborted after its audit with 2 recommendation(s) never applied
  reusing that audit; applying against runs/.../iter-01/prompt-after.md
=== iteration 2 ===
  [AUDIT] cached — reusing the completed audit, no request sent
```

Recommendations quote their target text verbatim, so they are applied to the
text that was audited rather than to whatever the prompt file holds now; if the
two have diverged the run says so. You can edit `recommendations.md` before
resuming to drop ones you do not want — the file on disk is what gets applied.
`--redo-audit` re-enters the same iteration but audits from scratch, which is
what you want if you have reworked the prompt by hand since. An iteration whose
audit never produced recommendations has nothing to reuse and simply re-audits.

**Dry runs.** `--dry-run` makes no API calls and costs nothing. It runs the
whole loop — config resolution, input loading, prompt assembly, response
parsing, stop conditions, every artifact — against canned responses shaped like
the critic's output contract, so a change that breaks parsing or control flow
fails in a second instead of after a paid audit. Each iteration also writes
`request-audit.md`, `request-apply.md`, and `request-verify.md`: the exact
payloads that would have been sent, including the estimated input token count.
Read those to confirm the critic is actually receiving the SOPs, the company
context, and the sample output you think it is. The scores it reports are
synthetic — they exist to drive the state machine to a stop condition, not to
tell you anything about the prompt.

**Guardrails.** If a model's response is cut off at the output ceiling, the run
aborts and names the setting to raise, rather than passing a half-written audit
downstream where a missing recommendations section reads as "nothing left to
improve". If the improver returns a summary or a truncated prompt instead of the
full text, the run aborts rather than writing it. Recommendations whose
`Current text` does not appear verbatim are skipped and reported in the change
log rather than improvised.

Two things are worth knowing before you spend real money on this. Supply
`--sample-output runs/<a-real-run>.md` if you have one — the critic weights
observed behaviour above predicted behaviour, and it is the single most valuable
optional input. And the score is a self-assigned control variable: a loop
optimising it will drift toward what the rubric measures. Read the diff, not
just the number.

Put any of this in a TOML file and pass `--config`; see
[scripts/critic-loop.example.toml](scripts/critic-loop.example.toml). `--help`
lists every flag.

### Improving the SOPs

The master prompt orchestrates; the nine files in [sops/](sops/) are where the
actual research method lives. [critic-sops-prompt.md](prompts/critic-sops-prompt.md)
audits them the same way, with one structural difference: it takes the research
prompt as **read-only** input and judges each SOP against the call site that
invokes it.

That is the headline check. Its first discovery step builds a **call-site map** —
every place the prompt says *apply this file*, what it supplies at that moment,
what it demands back, and what it does with the result. Three failures fall out
of the map and none of them are visible from inside a single file:

- **Undelivered** — the prompt demands an artifact no SOP produces
- **Unreachable** — an SOP produces something no call site consumes
- **Vocabulary drift** — the SOP writes `Hypothesis` where the prompt's cap keys
  off something else, so the cap never fires

It also scores twenty SOP-specific dimensions, runs a fifteen-family failure
taxonomy (conclusion without method, checklist theatre, completion-test rubber
stamp, compression damage, unbounded search cost, and so on), and adds up what
the whole set demands per territory against the run's research budget.

Two rules keep it honest about the artifact's nature. It may never rename a file
or change a frontmatter `name:`, because the prompt routes by exact filename. And
its bloat ceiling is *looser* than the research prompt's — 1.6× baseline rather
than 1.5× — because an SOP earns its words with named datasets, retrieval paths
and required derivations, and those are bulky. The critic's **density test** does
the discriminating: length is charged against what it enforces, so a source
ladder that tells the researcher where a number already exists is never bloat,
while a paragraph telling them to be rigorous is bloat at any length. Per-file
growth is reported alongside whether that file's enforcement density rose or
fell, and the ratio is only a runaway backstop.

```bash
# audit only, no edits — start here
./scripts/critic_loop.py --target sops --audit-only

# the full loop; selecting sops also switches the critic prompt,
# the runs directory, and the bloat ceiling
./scripts/critic_loop.py --target sops --max-iterations 3 --max-cost-usd 25
```

The nine files are bundled into one artifact for the audit, so cross-file
findings — duplicated ground, unstated boundaries, drifted vocabulary — are
reachable. The improver returns the whole bundle and the harness splits it back
into `sops/*.md`. A returned bundle that renames a file, drops one, adds one,
loses frontmatter, or comes back at under 40% of a file's length is refused
before anything is written.

Findings whose real fix belongs in the research prompt are **reported, never
applied**: they land in section H2 as a table of caller-side defects, ready to
paste into the research critic's loop. That section is structurally out of the
improver's reach — it is only ever handed section G.

---

## Adapting it

The rubric encodes opinions. Some will not be yours.

- **Target Geography is scored 1–3, US/Europe highest.** That encodes a
  revenue-per-customer assumption. If it does not match your business, change
  the bands in both the master prompt and
  [scrappy-idea-scorecard.md](templates/scrappy-idea-scorecard.md), and adjust
  the core maximum — 48 at `PROX` 3, 53 at `PROX` 1–2 where founder fit is
  doubled, 43 at `PROX` 4–5 where it is excluded from the total.
- **The $100M revenue bar** appears in the market-size SOP and the brief. Lower
  it if you are not building for venture scale.
- **The priority gate is deliberately blunt.** One Weak dimension kills a
  candidate outright, whatever else it has going for it. If you would rather see
  those candidates and judge for yourself, loosen the gate in Phase 6 — but
  expect the attractive-market, no-buyer idea to come back.
- **`PROX` defaults to 3, two-thirds adjacent**, which suits a company with real
  assets to reuse. A pre-product team should run 4 or 5.
- **`PROX` also governs solution-archetype diversity, not just industry diversity.**
  Among territories tagged `reuses-assets`, generation must spread across
  interaction/agent, workflow/app, infra/tooling, and service-hybrid archetypes
  rather than defaulting the company's core asset into one product shape (see
  `research-problem-opportunities.md` §7–8 and the Phase 3 proximity-handling
  paragraphs). If your company's asset genuinely has only one sensible
  application layer, lower the required spread in both files together.
- **Add an SOP** by writing a `research-*.md` file with the same frontmatter and
  output-contract shape as the existing nine, then adding a row to the
  Research-SOP routing table and a numbered step in Phase 5.

Change the rubric in the scorecard file and the master prompt together. They
duplicate each other deliberately — the run works if only the prompt is present,
but a mismatch produces inconsistent scoring.

---

## Limitations

- **Wall-clock research time is not controllable.** The `N × 60 minutes` budget
  is a signal, not a setting.
- **The checkpoints need a conversational surface.** Single-shot deep-research
  modes and headless runs cannot hold them, so those paths run with the drafted
  assumptions. That is a real quality cost: Checkpoint 2 is your only chance to
  delete an advantage the model believes you have and does not.
- **The engine cannot validate anything.** It designs the first test; it never
  runs it. Any evidence of real customer pull has to come from you.
- **Output quality is bounded by `company-info.md`.** A vague input file
  produces a run full of `Unknown`, capped internal scores, and `Unknown`
  priority ratings — correctly, but uselessly. `Unknown` on two dimensions fails
  the gate, so a thin input file can legitimately produce fewer than `N`
  finalists, or none.
- **Model-dependent.** Long-context models with genuine web search do well.
  Models without browsing will produce confident, uncited, unusable output.
- **This is a screen.** An executive summary is 1,200–1,800 words and stops at
  the first test. Expanding one into
  [scrappy-idea-brief.md](templates/scrappy-idea-brief.md) is a separate, later
  pass — see [Expanding a finalist into a brief](#expanding-a-finalist-into-a-brief).

---

## Credits

The Scrappy Idea Scorecard and Scrappy Idea Brief originate as a Google Form and
Google Doc respectively. This repository ships Markdown equivalents so they are
diffable, versionable, and readable by a model.
