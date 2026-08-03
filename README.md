# Ideation Engine

A deep-research prompt system that generates and evaluates startup pivot ideas.

You give it a structured description of your company. It generates a wide set of
opportunity territories, screens them, researches the survivors against nine
specialist SOPs, scores them on a fixed rubric, red-teams its own conclusions,
and returns a ranked shortlist with citations, kill criteria, and the cheapest
next experiment for each idea.

It is a **screen**, not a business-plan generator. The output is meant to help
you decide what to investigate, not to tell you what to build.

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
- **Scores are locked before ranking.** The model scores from a frozen evidence
  packet, with the target count and preferred candidate hidden from the scoring
  step, then ranks. Not the other way round.
- **Rejected candidates stay visible.** The funnel is auditable. You can see
  what was thrown away and why.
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
Phase 6  Evidence-first scoring           → locked packets, scored /48
Phase 7  Red-team review                  → strongest case against each finalist
      │
      ▼
Run summary · advantage summary · opportunity funnel · all-candidate score
table · N finalist idea cards · score detail · recommendation
```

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
  critic-research-prompt.md        audits and improves the prompt itself
sops/
  research-company-advantages.md       founder-market fit, reusable assets
  research-problem-opportunities.md    divergent territory generation
  research-customer-pain.md            pain, budget ownership, willingness to pay
  research-why-now.md                  dated urgency and feasibility catalysts
  research-competition-whitespace.md   alternatives, non-consumption, incumbent response
  research-prior-attempts.md           who tried this before, and why it failed
  research-market-size.md              bottom-up sizing and path to $100M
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

- `build/upload/` — 13 flat `.md` files, for tools that accept attachments
- `build/ideation-engine-bundle.md` — everything concatenated, for tools that
  only accept pasted text

If you would rather not run a script:

```bash
mkdir -p build/upload
cp prompts/pivot-idea-research-prompt.md sops/*.md \
   templates/scrappy-*.md company-info.md build/upload/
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

A run returns seven sections. Read them in this order:

1. **A — Run summary.** Start here. It lists limitations, unresearched
   categories, and deviations. If this section is thin or missing, the run was
   shallow and the rest is not worth reading carefully.
2. **C — Opportunity funnel.** Check that divergence actually happened: at least
   `max(12, 4N)` territories, with a one-line rejection reason for each cut.
3. **D — All-candidate score table.** Including the losers. Their presence is
   the evidence that scoring was not reverse-engineered from the shortlist.
4. **E — Finalist idea cards.** Ten decision fields each. Field 9 (biggest kill
   risk) and field 10 (recommended first test) are the ones that matter.
5. **F — Score detail.** Every score carries its evidence status and the fact
   that would lower it. Spot-check the 4s and 5s.
6. **B**, **G** — advantage summary and recommendation.

**Quality checks before you trust a run:**

- Does the checkpoint record match what you actually answered, and does it list
  the assumptions adopted where you said nothing? On an unattended run this is
  the only place those assumptions surface.
- Is the advantage map in the output the version you confirmed at Checkpoint 2?
  A map that has quietly grown new advantages means it was revised after locking.
- Are `Verified` claims actually cited, and do the citations resolve?
- Is every market size bottom-up (customers × spend), not a market-report figure?
- Does any Pain Severity above 3 cite real spend, budget, or labor cost?
- Does any Founder–Market Fit above 3 cite something from `company-info.md`?
- Is Early Validation marked `Not yet scored` where you supplied no evidence?
  If the model scored it anyway, discard the run.
- Does at least one finalist include a documented prior-attempt analysis?

That last one is the most commonly skipped requirement, and the most useful.
"Someone tried this in 2019 and here is why it died" is worth more than any
market size estimate.

Save outputs to `runs/`. That directory is gitignored.

---

## Improving the prompt itself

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

```bash
export ANTHROPIC_API_KEY=...     # or OPENAI_API_KEY / GEMINI_API_KEY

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
the loop keeps running on that dimension. The critic can also call a halt
itself, which the harness honours unless you pass `--ignore-critic-halt`.

**Output.** Everything lands in `runs/critic-loop/<timestamp>/`:

```
config.json  prompt-before.md  prompt-final.md  state.json  summary.md
iter-01/  audit.md  audit-metrics.json  recommendations.md
          apply.md  change-log.md  prompt-after.md
          verify.md verify-metrics.json
```

Read `summary.md` first — it carries the score history, per-iteration word
deltas, and the stop reason. The winning version is written back to
`prompts/pivot-idea-research-prompt.md` (`--write-back best|final|none`,
`--dry-run` to touch nothing), so `git diff` shows exactly what changed. An
interrupted or failed run still writes its state; continue it with
`--resume runs/critic-loop/<timestamp>`.

**Guardrails.** If the improver returns a summary or a truncated prompt instead
of the full text, the run aborts rather than writing it. Recommendations whose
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

---

## Adapting it

The rubric encodes opinions. Some will not be yours.

- **Target Geography is scored 1–3, US/Europe highest.** That encodes a
  revenue-per-customer assumption. If it does not match your business, change
  the bands in both the master prompt and
  [scrappy-idea-scorecard.md](templates/scrappy-idea-scorecard.md), and adjust
  the 48-point maximum.
- **The $100M revenue bar** appears in the market-size SOP and the brief. Lower
  it if you are not building for venture scale.
- **Two-thirds adjacent** suits a company with real assets to reuse. A
  pre-product team should raise the ambitious share.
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
- **The engine cannot validate anything.** It designs experiments; it never runs
  them. Every Early Validation score must come from you.
- **Output quality is bounded by `company-info.md`.** A vague input file
  produces a run full of `Unknown` and capped scores — correctly, but uselessly.
- **Model-dependent.** Long-context models with genuine web search do well.
  Models without browsing will produce confident, uncited, unusable output.
- **This is a screen.** Finalist cards are ten fields, deliberately. Expanding
  one into [scrappy-idea-brief.md](templates/scrappy-idea-brief.md) is a
  separate, later, human-driven pass.

---

## Credits

The Scrappy Idea Scorecard and Scrappy Idea Brief originate as a Google Form and
Google Doc respectively. This repository ships Markdown equivalents so they are
diffable, versionable, and readable by a model.
