# Add Distribution as a fourth go/no-go criterion

Status: approved. Scope: `idea-research-prompt.md` and everything that reads or
checks its output. The earlier screening pass (`pivot-idea-research-prompt.md`,
`templates/scrappy-idea-scorecard.md`, its P3 "Distribution and GTM" rating) is
unchanged — it stays a lighter first-pass score on many candidates; this adds
the same rigor to the one committed idea that ICP/market-size/pain already get.

## Why

The go/no-go currently tests whether the customer and the pain are real, and
whether the market is big enough, but never whether the idea can reach $50K
MRR in a bounded time through a channel that's actually named and evidenced.
An idea can clear ICP, market size, and pain and still be commercially dead if
the only path to the buyer is generic outbound with no comparable CAC data.

Two places in the existing repo already anticipated a fourth criterion without
anyone having added it: `README.md` says "coverage at the cost of depth on the
**four** things that do" while listing three, and the checker's test fixture
says "questions handed off in section **12**" while only 11 sections exist.
Both become correct once this lands.

## What's added

**New §6 Distribution**, inserted between Pain (§5) and Where to look (old §6,
now §7). Sections 6–11 renumber to 7–12.

Must-be-true: *"A specific, named channel exists through which this ICP can be
reached at a cost and cycle time that make the stated revenue goal reachable
within its stated timeline."*

Findings table fields: channel (named, not a category), evidence it has worked
for a comparable product/ICP, CAC or cost-per-lead (sourced), sales/signup
cycle time, accounts reachable through it, bottom-up math (accounts × realistic
ACV × close rate × cycle time → months to the revenue goal), who owns the
channel today.

Same rule as Pain: **Distribution may never be marked Survived from secondary
evidence alone.** Case studies and analogs can move it to Contested or Died.
Only a primary signal — an actual test send that got responses, a
channel-partner conversation, an observed CAC of the idea's own — moves it to
Survived. Rationale: channel economics for *this* ICP are not reliably
inferable from someone else's published numbers, same reasoning the doc
already applies to pain.

**Naming the channel is the real test**, mirroring the 20-company test and the
workaround test: "outbound" or "content marketing" is a category, not a
channel; "cold email to VP Ops at companies matching the ICP, via [named list
source]" is. A category answer means Untested, not a technicality pass.

## Run configuration

One new per-run input, same `[INSERT]` pattern as Idea/Geography/Data window:

```
- Revenue goal and timeline: [INSERT — e.g. "$50K MRR within 6 months"]
```

Not a fixed default — a $2K-ACV SMB tool and a $50K-ACV enterprise tool
shouldn't be judged against the same clock.

## Front-matter

```yaml
revenue_goal: string   # new top-level field, e.g. "$50K MRR within 6 months"
criteria:
  icp:          { ... unchanged ... }
  market_size:  { ... unchanged ... }
  pain:         { ... unchanged ... }
  distribution: { must_be_true: string, status: Survived|Died|Contested|Untested,
                  channel: string, months_to_revenue_goal: number }
```

## Files touched

- `prompts/idea-research-prompt.md` — Run configuration field, "four criteria"
  language, new §6, front-matter schema, renumbered sections 7–12, Where to
  look table gets a Distribution row, constraints section extended (the
  falsifiability count, and the Pain-only "never Survived on secondary
  evidence" sentence broadened to cover Distribution too).
- `scripts/check_report.py` — `CRITERION_SECTIONS` gains `6: "distribution"`;
  `SECTION_TITLES` renumbers 6→7 through 11→12 and gains `6: "Distribution"`;
  new `check_distribution_needs_primary` (code `DC-01`), same shape as
  `check_pain_needs_conversation`. No other check needs touching — they all
  already iterate `self.criteria` / `SECTION_TITLES` generically (the file's
  own comment: "Look sections up by name, never by a hardcoded number").
- `scripts/test_check_report.py` — `GOOD` fixture gains the `distribution`
  front-matter block and `## 6. Distribution` body section; existing sections
  6–11 renumber to 7–12; one new mutation case for `DC-01`.
- `README.md` — "three criteria" → "four", Distribution row added to the
  criteria table, the Pain-only Survived-rule callout broadened.
- `prompts/final-summary-prompt.md` — "the three criteria findings" → "four",
  Distribution added to the per-criterion translation paragraph in §Output.

Not touched: `pivot-idea-research-prompt.md`, `templates/scrappy-idea-scorecard.md`,
`templates/scrappy-idea-brief.md`, `docs/superpowers/specs/2026-08-04-idea-research-spec.md`
(does not currently exist in the repo — the README link to it is already
dead, pre-existing, out of scope here).

## Open questions

None — all resolved during brainstorming. `DC-01` code chosen because `PC-01`
through `PC-03` are already taken in `check_report.py`; `DC` (distribution
check) keeps codes grouped by concern the way `IC-`, `MS-`, `PC-` already are.
