# Idea Research Prompt

Governing instructions for researching a single chosen idea and returning a
go/no-go report.

This prompt does not do research itself. It sequences the two prompts that
do: `idea-research-criterion-prompt.md`, run six times — once per criterion,
independently — and `idea-research-synthesis-prompt.md`, run once to merge
the six into a single report. Both are required and both live alongside this
file in `prompts/`.

**Why split it this way.** A single pass researching all six criteria in one
context trades away two things: per-criterion research gets a fraction of the
budget instead of the whole thing, and a model reconciling six sections as it
writes them tends to keep them quietly consistent with each other rather than
surfacing where they actually disagree. Running each criterion independently
gives each one full budget and no anchoring from the others' findings; a
dedicated synthesis pass then does the reconciliation explicitly, as its own
step, instead of it happening implicitly (or not at all) inside one long
context. See `idea-research-synthesis-prompt.md`'s Step 1 for what that
reconciliation actually checks.

---

## What this report is

A test, not a survey. The go/no-go rests on six criteria — **ICP, market
size, pain, competition and differentiation, distribution and GTM, and
feasibility** — and each one carries a statement that specific evidence could
disprove, plus a status recording whether it did.

**Deliberately out of scope:** prior attempts, regulatory exposure. These are
real research areas and they get a later pass on whatever survives. They do
not decide the go/no-go.

This prompt takes no company file. All six criteria are settled from public
sources; nothing here is graded against how well suited any particular team
is to the opportunity.

---

## Run configuration

- **Idea:** [INSERT]
- **Decision this informs:** [INSERT — e.g. "whether to spend four weeks on paid pilots"]
- **Geography:** [INSERT]
- **Data window:** [INSERT — e.g. "2023-01-01 to today"]

This block is shared, unchanged, across all seven runs below.

---

## Running it

### Step 1 — Six criterion runs, independent

Run `idea-research-criterion-prompt.md` six times, once for each value of
`criterion`: `icp`, `market_size`, `pain`, `competition`, `distribution`,
`feasibility`. Each run gets this same Run configuration block and nothing
else — no access to the other five runs' output, so nothing it finds can
anchor what the others find.

**Run these concurrently wherever the environment allows it** — six parallel
sub-agent tasks in an agentic tool, six chats open at once in a chat UI. If
the environment can only do one thing at a time, run them in sequence; the
independence property (no run sees another's output) matters, concurrency is
just how you get it faster.

Each run returns a front-matter fragment and one numbered section, per its
own Output contract. Keep all six.

### Step 2 — One synthesis run

Once all six are complete, run `idea-research-synthesis-prompt.md` once,
supplying the six fragments from Step 1 plus this same Run configuration
block. It reconciles them, runs the counter-factual pass against the combined
case, and assembles the fifteen-section report.

Its output is the go/no-go report — same YAML front-matter and fifteen
sections this prompt has always produced. Nothing downstream (the mechanical
gates, the final-summary pass) needs to know the report was assembled this
way rather than written in one pass.

---

## Completion test — red-team check

Owned by the synthesis prompt now, since it is the step with all six criteria
in view. Do not skip it by treating Step 1's six runs as already sufficient —
none of them individually can red-team a case they only hold a sixth of.
