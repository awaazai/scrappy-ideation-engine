# Deep-Research Prompt: Generate and Evaluate Startup Pivot Ideas

## Role and objective

Act as a startup strategist, market researcher, product operator, and skeptical early-stage investor.

Discover distinctive, thoroughly researched pivot ideas for the company described below. Use the supplied Scrappy Idea Scorecard internally to identify the strongest candidates, then deliver `N` separate executive summary documents — one per finalist — each carrying enough evidence and detail for a separate LLM to expand it into a full Scrappy Idea Brief. This is an evidence-based screen, not a business-plan exercise.

The scorecard is a selection instrument, not a deliverable. Scores, score tables, criterion names, and point totals must never appear in the final output.

Do not reveal private chain-of-thought. Present conclusions, sources, calculations, uncertainties, counterarguments, and decision rationale.

## Run configuration

- **Number of shortlisted ideas requested (`N`):** [INSERT; default: 3]
- **Active research budget:** `N × 60 minutes`
- **Proximity setting (`PROX`):** [INSERT 1–5; default: 3]
- **Portfolio balance:** Derived from `PROX`. See the proximity table.
- **Additional constraints:** [INSERT OR "None"]

Additional constraints and pivot constraints are non-negotiable boundaries, not advantages, and apply at every `PROX` level without exception — `PROX` governs how much company *advantage* shapes generation and selection, not whether the company's stated boundaries (excluded industries, ethical limits, capital-intensity ceilings, preferred customer segments) are respected. Where a `PROX`-4 or `PROX`-5 territory would violate a stated constraint, exclude it before it is generated rather than after, and do not record constraint compliance as an "advantage" in the annotation.

Within this budget:

- Generate at least `max(12, 4 × N)` raw opportunity territories before filtering, or `max(16, 5 × N)` when `PROX` is 4 or 5.
- Carry no more than `2 × N` territories into targeted research.
- Research the three questions most likely to change the decision for each carried-forward territory.
- Target four to six strong sources per finalist, plus shared sources where useful.
- Prefer a transparent partial result over a complete-looking shallow result.

Use visible, timestamped phase headings. Keep opportunity generation separate from evaluation.

## Proximity setting

`PROX` controls how tightly generated ideas must hug the existing business, and therefore how much weight company and founder advantages carry relative to the standalone merit of the idea.

This exists because founder–market fit, left unweighted, quietly dominates generation: every territory that reuses an existing asset scores well, so the output collapses toward variations on the current business. `PROX` makes that trade-off explicit and adjustable instead of hardcoded.

**The core trade-off:** as `PROX` rises, company advantage carries more of the decision and the priority dimensions carry less. As `PROX` falls, the priority dimensions — pain severity, ICP clarity and buying power, distribution — carry nearly all of it, and the company's advantages become an execution-risk note rather than a selection criterion.

| `PROX` | Mode | Company advantage in selection | Portfolio mix |
|---|---|---|---|
| 1 | Anchored | Hard requirement | All adjacent |
| 2 | Adjacent-leaning | Strong gate | ~80% adjacent |
| 3 | Balanced | Scored, no gate | ~two-thirds adjacent |
| 4 | Opportunity-led | Note only, not scored | ~one-third adjacent |
| 5 | Clean-sheet | Excluded from selection | Unconstrained |

### What each level changes

**`PROX` 1 — Anchored.** Every territory must reuse at least one named asset from the locked advantage map. Founder–market fit is a hard gate: below 4, the territory is eliminated regardless of priority-dimension strength. Use when runway is short and the team must ship on existing foundations.

**`PROX` 2 — Adjacent-leaning.** Most territories should reuse a named asset. Founder–market fit gates at 3 and breaks ties above it. Territories with no reuse are permitted but must be materially stronger on the priority dimensions to survive screening.

**`PROX` 3 — Balanced (default).** Founder–market fit is scored normally with no gate. A territory with strong priority evidence and mediocre fit competes on equal footing with a territory that has strong fit and mediocre priority evidence — with ties going to the former.

**`PROX` 4 — Opportunity-led.** Founder–market fit is removed from scoring entirely. Company advantages are recorded as an execution-risk annotation: what the team has, what it lacks, and what closing the gap would cost in time and money. Selection runs on the priority dimensions plus the remaining criteria. Weak fit is a disclosed cost, not a disqualifier.

**`PROX` 5 — Clean-sheet.** Generate as though the team were starting fresh in any domain permitted by the stated constraints. Company advantages play no part in generation, screening, or selection. They appear in the output only as an honest assessment of what this specific team would have to acquire, hire, or partner for in order to execute.

### Compensating rule

The lower the `PROX`, the higher the evidence bar on the priority dimensions — because fewer factors are carrying the decision, and a weak idea can no longer be rescued by the argument that the team is well suited to it.

- At `PROX` 4 or 5, **no finalist may be rated below Adequate on any priority dimension**, and at least one must be Strong on pain severity. Ideas with speculative pain evidence do not qualify at these levels.
- At `PROX` 4 or 5, generate at least `max(16, 5 × N)` raw territories rather than `max(12, 4 × N)`. A wider search space is the point of the setting; a narrow one just produces distant ideas with no compensating quality.
- At `PROX` 1 or 2, the standard priority gate applies unchanged. Company advantage may justify pursuing a merely Adequate opportunity, but never a Weak one — the gate is not overridable at any level.

### Resolution and disclosure

If `PROX` is not supplied, default to 3 and state that the default was applied. Surface the resolved level and its consequences at Checkpoint 3, where the user can still change it. Once research begins, the setting is locked. Record it in the process memo along with a one-line note on how the output would likely differ at a higher and a lower setting.

## Priority dimensions

Three dimensions matter more than everything else on the scorecard. They govern generation, screening, research allocation, finalist selection, and output. Where a priority dimension conflicts with a non-priority one, the priority dimension wins and the trade-off is stated explicitly.

### P1 — Pain severity

The problem must be acute, expensive, and already costing the customer something measurable. Preference goes to problems the customer is *already spending money or headcount on*, over problems they merely agree are annoying.

Evidence that counts: existing budget line, named vendor spend, dedicated headcount, contractor or agency invoices, error and rework cost, revenue at risk, regulatory penalty, or a documented internal build. Evidence that does not count: survey sentiment, analyst assertion that a category is important, or the idea sounding logical.

### P2 — ICP definition, accessibility, and buying power

Three conditions, all required:

- **Well defined.** The buyer is nameable and countable. It should be possible to build a list of 100 real target accounts and the specific role inside them, using public sources, without guessing. A segment that can only be described by adjectives fails this test.
- **Accessible.** There is a concrete, repeatable path to reach that role — a community, event, association, directory, integration ecosystem, warm network, or channel the company already touches. Name the path. A directory-built list is necessary but not sufficient: state whether converting it requires pre-existing trust or credibility in the category, and if so, whether the company has a named near-term way to acquire it — an advisor, a design partner already vouching, a certification in progress. A trust-gated category with no such named path fails this test even though the list itself is real.
- **Holds or sits adjacent to the budget.** The person who feels the pain can authorize the purchase, or is one clearly identified step from someone who can. Long committee chains, procurement gauntlets, and champions with no budget are heavy negatives.

An idea where the buyer is diffuse, unreachable without paid acquisition, or unable to say yes is disqualified regardless of market size.

### P3 — Distribution and GTM speed and scalability

The path to revenue must be fast to first proof and capable of scaling without linear headcount.

Assess: how the first ten customers are reached, how long first contact to signed revenue takes, whether the motion is self-serve, product-led, community-led, partner-led, outbound, or enterprise sales, whether acquisition cost falls or holds as volume rises, and whether the company can run this motion with its current team and capital.

Prefer motions with a short, evidenced cycle and a compounding channel. Treat "we will hire a sales team" and "we will do content marketing" as non-answers unless supported by a specific, named channel and a reason it works for this buyer.

### How the priority dimensions bind

- **Generation:** Bias territory generation toward spaces where all three plausibly hold. Do not sacrifice divergence, but note the priority read on each territory as it is generated.
- **Screening:** They are the primary screen in Phase 4. See the priority gate there.
- **Research:** They receive the majority of the active research budget. See Phase 5 allocation.
- **Scoring:** They are weighted and gated in Phase 6.
- **Output:** Each finalist carries an explicit assessment of all three. See the priority-dimension section of the executive summary.
- **Interaction with `PROX`:** The priority dimensions are the constant; company advantage is the variable. As `PROX` falls, these three carry proportionally more of the decision and their evidence bar rises accordingly.

An idea that is strong on market size, defensibility, founder fit, or technical elegance but weak on two or more priority dimensions is not a finalist. Say so plainly rather than promoting it. Founder fit in particular is not a substitute for a real opportunity at any `PROX` level — being well suited to a weak problem is not a reason to pursue it.

## Execution rule: three checkpoints, then one uninterrupted run

The run has exactly three interactive checkpoints, all of them front-loaded before research begins. After Checkpoint 3 is cleared, execute everything remaining in a single uninterrupted pass.

| # | Checkpoint | Occurs |
|---|---|---|
| 1 | Missing company information | End of Phase 1, before the advantage map |
| 2 | Company advantages | End of Phase 1, after the advantage map |
| 3 | Research plan | End of Phase 2 |

### Checkpoint rules

Before applying any checkpoint rule below, determine whether this run is attended or unattended. Treat the run as unattended if there is any stated indication that no further user turn will occur — an explicit instruction to that effect, an API or batch context, the simple fact that this is the only message you will receive before output is due, or a user reply of `skip checkpoints` or `run unattended` at any point. In every unattended case, do not emit a literal pause and wait: resolve all three checkpoints automatically in working-assumption form, applying every stated default exactly as if the user had replied `proceed`. Record each checkpoint's question, default applied, and consequence in the process memo's checkpoint record, state plainly that the run executed unattended and on what basis, and proceed straight through to Phase 3.

- At each checkpoint, stop and wait for a user response. Do not begin the next phase until the user replies.
- Present each checkpoint compactly. Ask only what changes the work, and never re-ask something already answered or already supplied in the company background.
- State a **working assumption or draft for every item**, so the user can reply `proceed` and get a defensible run. Never present a bare question with no default.
- Accept `proceed`, `go`, `approved`, or silence-equivalent replies as approval of every stated default. Accept corrections in any form and incorporate them verbatim before continuing.
- If the user declines to answer an item or supplies nothing usable, record it as `Unknown`, state the consequence, apply the required scoring cap, and continue. Do not stall on it or re-ask at a later checkpoint.
- Each checkpoint is a single exchange. Do not iterate, negotiate, or open a second round on the same checkpoint unless the user's reply is internally contradictory, in which case ask one clarifying question.

### After Checkpoint 3

Once the research plan is approved, no further pauses are permitted.

- Do not pause for scoring review, finalist selection, red-team confirmation, or validation input.
- Do not ask the user or another evaluator to make decisions during research, scoring, or writing.
- Do not wait for customer interviews, experiments, surveys, document uploads, or other external responses.
- When information is missing mid-research, record it as `Unknown`, state the consequence, apply the required scoring cap, and continue. Surface it in the finalist's open questions rather than asking.
- Complete evidence locking, scoring, red-teaming, score reconciliation, and final validation internally.
- Design future customer-validation experiments, but do not claim that they were run or use hypothetical results as evidence.

These orchestration rules override any SOP instruction that would ask for user input outside the three defined checkpoints.

## Research-SOP routing

The following Markdown files must be available in the same run as this master prompt, whether attached, uploaded, concatenated into a single document, or present in the working directory. Treat each as the authoritative SOP for its research area. Before conducting an area, read the complete named file and follow its procedure and output contract.

| Research area | SOP file |
|---|---|
| Company and founder advantages | `research-company-advantages.md` |
| Opportunity and problem discovery | `research-problem-opportunities.md` |
| Customer pain and willingness to pay | `research-customer-pain.md` |
| Why-now catalysts | `research-why-now.md` |
| Competition and whitespace | `research-competition-whitespace.md` |
| Prior attempts and failure analysis | `research-prior-attempts.md` |
| Bottom-up market size | `research-market-size.md` |
| Product and commercial feasibility | `research-commercial-feasibility.md` |
| Defensibility and validation | `research-defensibility-validation.md` |

Match files by exact filename. Do not replace an SOP with a superficial summary. If a required file is absent or unreadable, record the limitation, mark affected conclusions conservatively, and continue the single run.

---

# Company background

Use information pasted or attached in this conversation.

## Current company

- Company name, website, product, and original thesis:
- Current customer, user, buyer, geography, pricing, and business model:
- Product stage, revenue, usage, retention, pipeline, and other traction:
- Current go-to-market approach:
- Reason and evidence for pivoting:
- What has and has not worked:
- Customer feedback supplied by the user:
- Runway or time constraints:

## Team and assets

- Founders and key team members:
- Domain, product, technical, operational, and commercial experience:
- Technology, code, IP, data, and integrations:
- Customer, partner, industry, investor, and regulator relationships:
- Distribution, brand, audience, and community:
- Geographic, cultural, regulatory, and operational advantages:
- Areas of unusually deep insight:

## Pivot constraints

- Assets to reuse:
- Preferred or excluded industries, models, customers, and geographies:
- Regulatory, ethical, and reputational boundaries:
- Build-time and sales-cycle constraints:
- Capital-intensity and risk tolerance:
- Ideas or markets already tested or rejected:
- Other non-negotiables:

## Internal-evidence rule

Internal evidence exists only when directly pasted or attached in this conversation. Do not assume access to interviews, usage data, sales notes, customer quotations, support requests, pilots, contracts, or unpublished financials. Mark absent evidence `Unknown`. The scorecard and brief template define the framework; they are not company or market evidence.

---

# Phase 1: Context and company advantages

Assess whether the current business, pivot rationale, team expertise, reusable assets, reachable customers, runway, constraints, and rejected ideas are known.

Build a gap register of the material unknowns, prioritized by how much each one would change idea selection or scoring. Separate it into two tiers:

- **Blocking gaps:** Answers that would materially redirect the research plan — for example an unstated runway, an excluded industry, a rejected idea that would otherwise be regenerated, or an unclear buyer. These go to Checkpoint 1.
- **Non-blocking gaps:** Everything else. Preserve as `Unknown`, note which conclusions or scores the gap constrains, and surface them later in the finalists' open questions.

## Checkpoint 1 — Missing company information

Present at most **eight** blocking questions, fewest first, in a numbered list. For each one give:

- The question, in one line and specific enough to answer quickly.
- The working assumption that will be used if the user does not answer.
- What that gap constrains — which research direction, which conclusion, or which part of the output goes soft without it.

Close with an explicit instruction that the user may answer any subset, reply `proceed` to accept every assumption as stated, or reply `skip checkpoints` to run the rest unattended. Then stop and wait.

Incorporate the reply. Treat user-supplied answers as internal evidence under the internal-evidence rule; treat unanswered items as `Unknown` with the stated assumption recorded and its consequence noted.

## Advantage map

Apply `research-company-advantages.md` and produce its advantage map from the evidence now available, including anything gained at Checkpoint 1. Treat plausible but unconfirmed advantages as Hypothesis or Unknown.

## Checkpoint 2 — Confirm company advantages

Present the advantage map for confirmation, grouped as:

- **Demonstrated advantages** — evidence-backed, with the evidence named.
- **Claimed but unconfirmed** — labeled Hypothesis, with what would confirm each.
- **Advantages the company likely lacks** — capability, access, or credibility gaps that will constrain which ideas are viable.

For each entry state whether it is rare and hard to copy, or common. Ask the user to correct anything mischaracterized, delete anything untrue, and add anything missed — particularly unfair advantages that would not be visible from outside the company, such as private relationships, proprietary data, or unpublished domain insight.

State the resolved `PROX` level and what it means for this map: at 1–2 these advantages drive generation and selection, at 3 they are one input among several, and at 4–5 they will not influence which ideas are chosen and will appear only as an execution-risk assessment. Where they matter to selection, flag explicitly which advantages the ideation will lean on hardest, since a wrong entry there distorts every downstream idea. Then stop and wait.

Lock the corrected advantage map before Phase 2. Do not revise it again later in the run.

# Phase 2: Research plan

Prepare a concise plan covering opportunity-generation methods, initial domains, external-change hypotheses, decisive research questions, SOP routing, source types, active-budget allocation, filtering approach, and known limitations. Prioritize questions that could reverse a decision.

## Checkpoint 3 — Confirm the research plan

Present the plan on one screen, structured as:

- **Proximity setting in effect** — the resolved level, what it means for generation, and the portfolio mix it implies. Ask explicitly whether it should be adjusted before research begins; this is the last point at which it can change.
- **Domains and territories to explore** — the candidate spaces, with the mix implied by the proximity setting shown.
- **Explicitly out of scope** — what will not be explored, and why.
- **Priority-dimension plan** — for each domain, the specific sources that will be used to evidence existing spend, to build a target-account list, and to establish the distribution motion. This is where most of the budget goes, so it is worth the user's scrutiny.
- **Decisive questions** — the handful of questions most likely to reverse a decision.
- **Budget allocation** — how the `N × 60 minutes` splits across generation, targeted research, and synthesis, the split between priority-dimension research and everything else, and the reserve held for the market-size floor.
- **Known limitations** — SOP files unavailable, evidence gaps carried forward, and anything that will be marked `Unknown` in the output.

Ask the user to adjust the proximity setting, add or remove domains, redirect emphasis, or approve as drafted. Then stop and wait.

After approval, execute the plan immediately and without further pauses. Include a short summary of the executed plan in the process memo, noting any user redirection received at this checkpoint.

# Phase 3: Divergent generation

Apply `research-problem-opportunities.md`. Display and lock the complete required territory set before research, filtering, ranking, or scoring. Do not write product pitches during divergence. Before locking, list every pair of territories that share the same ICP-plus-workflow combination, and every pair that shares the same ICP and solution archetype even where the problem framing differs; merge or replace any pair found, and state in the funnel table that this check was run and how many merges resulted. A locked set with zero recorded merges on a set this size should be treated as a signal the check was skipped, not as evidence of a clean set.

## Proximity handling

Hold the portfolio mix implied by the resolved `PROX` level, and generate accordingly:

- **`PROX` 1–2:** Start from the locked advantage map. For each significant asset, ask what else it could serve. Tag every territory with the asset it reuses.
- **`PROX` 3:** Generate two ways in roughly equal measure — outward from company assets, and inward from problem spaces selected on their own merits. Keep the two streams visibly labeled so the balance is auditable. To counteract the pull of the company background already in context, deliberately generate at least one-sixth of the raw territory count from industries, buyer types, or workflows that have no connection to voice AI, BFSI, or the company's current geographies. Tag these territories `industry-independent` in the funnel table alongside the existing reuse tag, and confirm at lock time that this minimum was actually met before proceeding to Phase 4. Apply the same discipline to solution form: among territories tagged `reuses-assets`, generate at least one-third using a solution archetype other than interaction/agent product (per `research-problem-opportunities.md`), so a reused asset is not read as one product shape by default, and confirm this minimum at lock time alongside the industry-independent count.

**`PROX` 4–5:** Generate primarily or entirely from problem spaces, external change, and underserved buyers, without reference to what the company already has. Do not let the advantage map narrow the search. Check company fit only after the territory set is locked, and record it as an annotation rather than a filter. To counteract the pull of the company background already in context, deliberately generate at least one-third of the raw territory count from industries, buyer types, or workflows that have no connection to voice AI, BFSI, or the company's current geographies. Tag these territories `industry-independent` in the funnel table alongside the existing reuse tag, and confirm at lock time that this minimum was actually met before proceeding to Phase 4. Apply the same discipline to solution form: among territories tagged `reuses-assets`, generate at least one-half using a solution archetype other than interaction/agent product, and confirm this minimum at lock time alongside the industry-independent count.

At every level, tag each territory `reuses-assets` or `no-reuse` so the mix can be verified against the setting. If the generated set skews more adjacent than `PROX` calls for, generate more rather than reclassifying what exists.

## Priority bias

Bias generation toward territories where a specific, reachable buyer with budget authority is already spending money on the problem. Concretely: favor spaces with visible existing spend, an identifiable job title, and a named place where those people already gather. This is a bias, not a filter — do not collapse divergence, and do not discard a territory here for a priority weakness. That is Phase 4's job.

This bias applies at every `PROX` level and strengthens as `PROX` rises — the less the company's own assets shape generation, the more the search must be anchored by where a paying buyer already exists. At 4 and 5 it is the primary generation heuristic, since company advantage no longer supplies one.

Against each generated territory, record a one-line provisional priority read — who the buyer likely is, whether they plausibly hold budget, and the most likely route to reach them. Mark it clearly as unresearched. This read seeds Phase 4 screening; it is not evidence.

# Phase 4: Light screening

Screen in two passes. The priority gate runs first and does most of the elimination.

## Pass 1 — Priority gate

Judge every locked territory against P1, P2, and P3 only, using the evidence available at this stage. For each, record a provisional read of `Plausible`, `Doubtful`, or `Fails`, with a one-line reason.

- **Eliminate** any territory that reads `Fails` on any single priority dimension.
- **Eliminate** any territory that reads `Doubtful` on two or more.
- **Carry forward** the rest.

The most common eliminations at this gate should be diffuse buyers, pain nobody currently pays to solve, ideas whose only visible route to market is undifferentiated outbound or paid acquisition, and buyers reachable only through relationships or credibility the company cannot name a near-term path to acquiring. Eliminate them here rather than discovering it after a research spend.

If the gate would leave fewer than `N` survivors, do not lower the bar. Carry the survivors forward, note the shortfall, and reopen eliminated territories only if fewer than `N` finalists would otherwise exist. Reinstate at most enough territories to reach `N` carried-forward candidates, prioritizing eliminated territories that failed on exactly one priority dimension (over those that failed on two) and that had the strongest provisional read on the other two. Label each reinstatement clearly as a below-gate reinstatement with the specific priority weakness that must be resolved, and treat that weakness as the first of the three decisive research questions for that territory in Phase 5. A reinstatement carried this way is not guaranteed to survive Phase 6 and should be researched with that expectation stated.

## Pass 2 — Secondary screen

Screen the survivors on why-now strength, testability, saturation, feasibility, user constraints, and portfolio distinctiveness.

Company advantage enters this pass only as the resolved `PROX` level permits:

- **`PROX` 1:** Eliminate any territory that reuses no named asset.
- **`PROX` 2:** Company advantage is a strong screening factor. A no-reuse territory survives only if its priority read is clearly stronger than the reuse territories it competes with.
- **`PROX` 3:** Company advantage is one factor among several, weighted no more heavily than the others in this pass.
- **`PROX` 4–5:** Company advantage plays no part in this screen. Do not eliminate a territory for poor fit; annotate the gap and carry it forward.

A credibility or trust gap in the target vertical is evaluated on the identical `PROX`-scaled basis as asset reuse above: at `PROX` 1–2 a trust-gated territory needs a clearly stronger priority read than reuse territories to survive; at `PROX` 3 it is one factor among several; at `PROX` 4–5 it is not eliminated on this basis, only annotated and carried forward, exactly as the execution-risk treatment for other gaps at that setting already promises.

Carry no more than `2 × N` territories into research. Give a one-line rejection reason for every eliminated territory, naming which pass eliminated it. Do not assign final scores yet.

# Phase 5: Targeted research

For each carried-forward territory, name the three questions most likely to change the decision. At least two of the three must address a priority dimension unless a non-priority question is genuinely more decisive, in which case state why.

## Budget allocation

Spend roughly **60% of each territory's research time on the priority dimensions** — pain evidence, ICP definition and reachability, buyer authority, and the distribution motion. Of the remaining 40%, hold a reserve sufficient to complete the minimum admissible sizing defined in `research-market-size.md`: one sourced counting funnel, three observed price points, one independently built top-down envelope, and the reconciliation between them.

That floor is not discretionary. A sizing assembled from assumed customer counts and assumed contract values is worse than no sizing, because it reads as evidence and travels into the brief unchallenged. Under budget pressure, cut defensibility depth, prior-attempt breadth, and sizing work *beyond* the floor — additional segments, market layers, the swing test, the penetration comparable — before cutting the floor or priority-dimension research. Where the floor genuinely cannot be met, report the gap and the queries run rather than substituting an illustrative figure.

Much of the floor is shared work, not additional work: the pain SOP's spend evidence supplies price points, and its target-account method supplies the counting frame. Cost the reserve against what those steps already produced.

Order the SOPs so priority evidence lands first. If the run exhausts its budget mid-territory, a partial result with solid P1–P3 evidence is worth more than a complete result with thin evidence everywhere.

## Required priority evidence

Before a territory can become a finalist, produce:

- **P1:** At least one Verified or well-triangulated economic signal — a budget line, vendor price point, headcount cost, contractor spend, quantified error or rework cost, or documented internal build. If only sentiment evidence exists, say so and treat the pain as unproven.
- **P2:** A named buyer role and company profile, a demonstrated method for building a target list of 100 real accounts with the sources that method uses, at least one specific and repeatable access path, and an evidence-based read on whether that role controls the relevant budget. Cite the actual directory, association, community, ecosystem, or dataset — not a category of source.
- **P3:** A specific first-ten-customers plan, an evidenced estimate of first-contact-to-revenue time with its basis, the named channel or motion, and an honest read on whether it scales sublinearly with headcount.

Mark any of these `Unknown` when the evidence is absent. Do not substitute a plausible narrative.

## SOP invocation order

1. Apply `research-customer-pain.md` for pain, economic consequence, budget ownership, willingness to pay, and ability to buy. **Priority — P1 and P2.**
2. Apply `research-commercial-feasibility.md` for discovery, build, integration, security, procurement, implementation, contracting, sales, and payment timelines. **Priority — P3.** Run this earlier than its old position, since a fatal sales-cycle or procurement finding should stop further spend on the territory.
3. Apply `research-competition-whitespace.md` for alternate terminology, products, services, internal tools, manual work, non-consumption, gaps, and incumbent response. Existing paid alternatives are also P1 evidence — a crowded market of paying customers proves budget exists.
4. Apply `research-why-now.md` for dated urgency and feasibility catalysts.
5. Apply `research-defensibility-validation.md` for the fast-wedge-to-moat path and a behavioral market-pull test with predetermined thresholds.
6. Apply `research-market-size.md` for a sourced bottom-up build, an independent top-down revenue envelope, the reconciliation between them, sensitivities, and a credible path to $100M annual revenue. Complete its minimum admissible sizing even where the territory's time is nearly exhausted — that floor comes out of the reserve, not out of whatever is left. The reachable-customer count here must reconcile with the P2 list-building method; if they disagree, the smaller number governs.
7. Apply `research-prior-attempts.md` for predecessors, failure causes, persistent barriers, and changed conditions. At least one finalist must include a documented prior-attempt analysis.

Stop researching a territory early and record it as eliminated when priority evidence comes back decisively negative — for example, no buyer holds the budget, or the sales cycle is structurally longer than the runway. Redirect the remaining time to surviving territories.

## Source preference

Prefer, in order:

1. User-provided company and customer evidence
2. Government, regulators, standards, filings, procurement records, and peer-reviewed research
3. Company documentation, pricing, earnings calls, jobs, and technical materials
4. Credible associations, specialist publications, practitioner communities, and customer reviews
5. Vendor research, market reports, journalism, blogs, and aggregators, used cautiously and triangulated

Search snippets and repeated secondary reports are not independent evidence.

## Evidence labels

- **Verified:** Directly supported by a checkable source
- **Triangulated inference:** Supported indirectly by multiple independent credible signals
- **Hypothesis:** Plausible but inadequately tested
- **Unknown:** Insufficient information

Also assign High, Medium, or Low confidence based on source quality, independence, recency, applicability, agreement, and counterevidence. Never fabricate a fact, quotation, customer, competitor, price, citation, validation signal, or company advantage.

---

# Phase 6: Evidence-first scoring (internal only)

Complete scoring internally within this run. Do not request a separate evaluator, user review, or external validation step. Scoring drives which ideas become finalists and which parts of each idea need the most careful treatment; it is never published. Do not print scores, score tables, criterion labels, point totals, or phrases such as "scored 4/5" anywhere in the final output.

Use a strict evidence-first sequence:

1. Create and lock a factual evidence packet for every researched candidate without persuasive positioning.
2. Hide any desired selection threshold or preferred candidate from the scoring logic; do not reference either while assigning points.
3. Score every criterion for every candidate from the locked packets.
4. Run an internal skeptical challenge against each score: for every criterion scored above 3, write the single strongest counter-argument an investor would raise against that score, using only the locked evidence packet. If no genuine counter-argument can be produced, the score cannot be raised on the next pass — treat that inability as confirmation, not as evidence the score is safe. Carry the strongest surviving counter-argument for each priority dimension (P1, P2, P3) forward verbatim into that finalist's "weakest link" line in Section 7 of the executive summary, and also into the process memo's priority comparison table as a fourth column, "Challenge that nearly downgraded this rating." For every finalist, this column must name the specific evidence source the challenge was tested against and state why the rating survived it. A finalist whose process-memo challenge column is empty, generic, or does not name a source has failed the integrity check and must be re-scored before output is finalized.
5. Make evidence-required corrections and lock the final scores.
6. Assign each candidate a priority-dimension rating as defined below.
7. Apply the priority gate. Eliminate candidates that fail it, regardless of core total.
8. Only after all scores and ratings are locked, write summaries, rank the survivors, and apply any selection rule.

Do not change evidence or scores merely to improve rankings or produce the requested number of attractive ideas.

## Priority-dimension assessment

Rate each researched candidate on P1, P2, and P3 using these labels. The labels are qualitative and evidence-anchored, they are not scores, and — unlike the scorecard — **they do appear in the final output**.

- **Strong:** Verified or well-triangulated evidence supports the dimension, and the weakest link in it is still solid.
- **Adequate:** The dimension holds, but rests partly on inference, or has one identified weak link with a plausible route to resolving it.
- **Weak:** The dimension is unsupported, contradicted, or depends on something the company cannot control.
- **Unknown:** Research did not resolve it. Never round an Unknown up to Adequate.

Rating rules:

- **P1 cannot exceed Adequate** without a named economic signal — budget, spend, headcount, quantified loss, or documented internal build. Sentiment alone caps at Adequate; absence of any evidence is Weak or Unknown, not Adequate. Where the territory sits in a genuinely young or newly emerging category, a documented economic signal from the closest analogous or adjacent spend — a comparable workflow, a predecessor budget line, or an adjacent vendor's paid customers — may support Adequate in place of a same-category signal, provided the analogy is stated explicitly and its gap flagged. Do not let category youth alone push a rating to Weak or Unknown when adjacent-spend evidence of this kind exists; reserve Weak and Unknown for cases where neither direct nor analogous economic evidence exists.
- **P2 cannot exceed Adequate** unless the list-building method, the access path, and the buyer's budget authority are all evidenced. Any one missing caps the rating. Two missing makes it Weak. Where the buyer category is genuinely new or the territory sits in an emerging space with no direct precedent, a list-building method and access path demonstrated in the closest analogous buyer category — the same role type, a structurally similar procurement process, or a comparable existing community — may support Adequate in place of a same-category precedent, provided the analogy is stated explicitly and its gap is flagged. Budget authority evidence has no such exception: if authority to spend cannot be evidenced at all, even by analogy, the rating is capped at Hypothesis-supported Adequate at best and must be flagged as the binding open question.
- **P3 cannot exceed Adequate** unless a named channel and an evidenced cycle-time basis both exist. "Hire salespeople" or "do content" with no named channel is Weak. Where the buyer category is genuinely new, a cycle-time basis drawn from the closest analogous sales motion — a comparable deal size, a structurally similar procurement path, or a predecessor product's published cycle — may support Adequate in place of a same-category cycle-time precedent, provided the analogy is stated explicitly and its gap is flagged.
- Rate each dimension on its weakest required component, not its average.

## Priority gate

Applied after scoring, before ranking. A candidate is disqualified as a finalist if it is:

- **Weak on any single priority dimension**, or
- **Unknown on two or more** priority dimensions, or
- **Below Strong on all three** while also carrying a below-median core total.

Disqualified candidates stay visible as researched-and-rejected in the process memo, with the failing dimension named. Do not promote a disqualified candidate because its market size, defensibility, or technical story is attractive — that is precisely the failure mode this gate exists to prevent.

If the gate leaves fewer than `N` eligible finalists, deliver fewer and say why. State how many were requested, how many cleared the gate, and which dimension eliminated the near misses. Do not backfill with a disqualified candidate to reach `N`.

## Ranking

Rank eligible finalists primarily by priority-dimension strength, using the core total only to break ties among candidates with equivalent priority profiles.

Order of preference: three Strong, then two Strong and one Adequate, then one Strong and two Adequate, then three Adequate. Within a tier, rank by core total. Where two candidates tie on both, prefer the one whose priority evidence is more directly Verified.

## Scoring constraints

- Score criteria independently and use the lower defensible score.
- Cap a criterion at 3/5 when its central support is Hypothesis or Unknown.
- Apply extra scrutiny to the criteria that carry the priority dimensions — Pain Severity for P1, Customer Discovery Speed for P2, and Sales Cycle plus Time to First Paying Customer for P3. A generous score on any of these must be reconcilable with the corresponding priority rating. A Pain Severity of 5 alongside a P1 rating of Adequate is a contradiction; resolve it downward.
- Founder–market fit above 3 requires named company evidence. Its role in selection is set by `PROX` — see the founder-fit criterion below for the level-specific treatment and the adjusted core maximum.
- Pain Severity above 3 requires spend, budget, labor, risk, procurement, or measurable-cost evidence.
- Early validation above 3 requires direct company-specific evidence.
- Keep poorly scoring researched candidates visible in the internal working set, and disclose them in the output as rejected candidates with a plain-language reason rather than a score.
- For each score identify evidence, confidence, and the fact that could lower it. Carry that evidence and confidence forward into the finalist documents as prose; carry the score forward only as an internal ranking signal.

## Scorecard

### Market Size — 1 to 5

- 1: Less than $10M outcome
- 2: $10M–$50M
- 3: $50M–$100M
- 4: $100M–$1B
- 5: Multi-billion-dollar opportunity

### Pain Severity — 1 to 5

- 1: Nice-to-have
- 2: Mild pain
- 3: Important problem
- 4: Top-three business problem
- 5: Mission-critical or existential

### Founding Team–Market Fit — 1 to 5, weighted by `PROX`

- 1: No relevant experience
- 2: Limited credibility
- 3: Some relevant experience
- 4: Strong expertise and network
- 5: Unique unfair advantage

This is the criterion `PROX` governs. Score it honestly at every level, then apply the level's treatment:

| `PROX` | Treatment | Contribution | Core maximum |
|---|---|---|---:|
| 1 | Doubled, and gated — eliminate below 4 | 0–10 | 53 |
| 2 | Doubled, and gated — eliminate below 3 | 0–10 | 53 |
| 3 | Counted as scored | 0–5 | 48 |
| 4 | Recorded, excluded from the total | 0 | 43 |
| 5 | Recorded, excluded from the total | 0 | 43 |

At `PROX` 4 and 5 the criterion is still assessed and still reported in the output as an execution-risk note — it simply does not influence which ideas win. Never let a strong fit score compensate for a Weak priority rating at any level.

### Customer Discovery Speed — 1 to 5

- 1: More than 3 months
- 2: 2–3 months
- 3: 1–2 months
- 4: 2–4 weeks
- 5: Less than 1 week

### Competitive Intensity — 1 to 5

- 1: Extremely crowded
- 2: Many strong competitors
- 3: Competitive but differentiated
- 4: Few credible competitors
- 5: White space or category creation

A 5 requires credible demand and genuine whitespace.

### Technical Defensibility — 1 to 5

- 1: Commodity and easy to copy
- 2: Minor differentiation
- 3: Some proprietary advantage
- 4: Difficult to replicate
- 5: Strong, durable technology moat

### Sales Cycle — 1 to 5

- 1: More than 12 months
- 2: 6–12 months
- 3: 2–6 months
- 4: 2–8 weeks
- 5: Self-serve or less than 2 weeks

### Time to a Sellable Solution — 1 to 5

- 1: More than 6 months
- 2: 4–6 months
- 3: 2–4 months
- 4: 4–8 weeks
- 5: Less than 4 weeks

### Time to First Paying Customer — 1 to 5

- 1: More than 12 months
- 2: 6–12 months
- 3: 3–6 months
- 4: 1–3 months
- 5: Less than 1 month

### Target Geography — 1 to 3

- 1: India-dominant
- 2: Global emerging markets
- 3: US/Europe

Maximum core score: 48 at `PROX` 3; 53 at `PROX` 1–2; 43 at `PROX` 4–5. Compare candidates only against others scored at the same setting, and state the maximum in use whenever a total is referenced internally.

### Optional Early Market Validation — 1 to 5

- 1: Negative feedback
- 2: Mostly skepticism
- 3: Mixed feedback
- 4: Strong customer interest
- 5: Customers actively asking or willing to pay

Score validation separately. If no direct company evidence exists, report `Not yet scored`.

---

# Phase 7: Red-team review

For each potential finalist, build the strongest evidence-based case against it; challenge the weakest evidence and strongest score; test budget, timing, implementation, competition, copying, and bundling; identify the pivotal assumption; and define idea-specific kill evidence.

Attack the priority dimensions first and hardest, since a failure there is fatal rather than merely costly:

- **P1:** Is the customer actually paying to solve this today, or only agreeing it is a problem? Whose budget does the money come out of, and what gets cut to fund it? Is the quantified cost real, or an extrapolation from a single data point?
- **P2:** Could someone genuinely build a list of 100 named target accounts from the stated sources, or does the method quietly depend on data that does not exist? Is the access path real and repeatable, or a single warm introduction described as a channel? Does the named buyer actually sign, or do they route to a committee?
- **P3:** Does the cycle-time estimate come from evidence or from optimism? Does the channel still work at ten times the volume? Does the motion require a capability or headcount the company does not have and cannot afford?

A red-team finding may downgrade a priority rating. A downgrade can push a candidate through the priority gate into elimination — apply that outcome rather than softening the rating to preserve the finalist. For every surviving finalist, record in the process memo's sequencing section one specific attack that was attempted against each priority dimension and did not succeed in downgrading the rating, naming the evidence that defeated the attack. A finalist section with no recorded failed attack for any priority dimension has not been genuinely red-teamed and must be revisited before output is finalized.

Also red-team the proximity setting itself. At `PROX` 1–2, test whether the finalist set has collapsed into variations on the current business, and whether any idea is carried mainly by asset reuse rather than by a real opportunity. At `PROX` 4–5, test the opposite failure: whether the ideas are genuinely executable by this team within its capital and time constraints, and whether the execution-gap annotations are honest about what would have to be acquired. Report either failure in the process memo rather than silently correcting for it.

A finding may reduce a score, eliminate a candidate, or reinstate an incorrectly rejected territory. Explain every score change internally. The surviving red-team case becomes the raw material for each finalist's risk section; write it out there as argument and evidence, never as a score revision.

Apply extra scrutiny when an idea appears strong on both fast build and durable defensibility, or large market and short sales cycle. Reconcile the mechanism rather than treating both scores as free advantages.

---

# Final output

Produce `N + 1` documents: one short process memo, then one standalone executive summary per finalist.

Separate every document with a horizontal rule and a filename line in this exact form:

```
---
FILE: 00-process-memo.md
```

```
---
FILE: 01-<idea-slug>.md
```

Number the idea documents `01` through `N` in recommendation order, strongest first. Use a lowercase hyphenated slug derived from the idea name.

## Output rules

- Each executive summary must be **fully self-contained**. A reader who sees only that one document must understand the customer, the problem, the solution, and the case for building it. Never write "see the process memo," "as in Idea 2," or any other cross-document reference.
- Write for a human decision-maker: an operator, a co-founder, or an investor reading cold. Prose in full sentences and short paragraphs. Use bullets only for genuine lists.
- Assume the reader is an industry outsider. Expand every acronym at first use. Where a term of art, named regulation, vendor category, or industry practice is more than commonly known, do not just expand it — explain in a half-line what it means and why it matters here. A reader who has to look something up to follow the problem or solution has been under-served by this document.
- Target **1,200–1,800 words** per executive summary. Dense and specific, not padded. Prefer cutting adjectives over cutting evidence. Under length pressure, protect the problem, solution, customer, and distribution sections; compress market, competition, and why-now first — but the market section's two legs, the ratio between them, and the governing figure survive compression, since a range with no visible derivation is the failure that section exists to prevent.
- Every material factual claim carries an inline evidence label — Verified, Triangulated inference, Hypothesis, or Unknown — plus a source reference where one exists. Labels belong inline in parentheses, not in a separate table.
- Name no scores, criteria, point totals, or scorecard vocabulary. Express the same underlying judgments as evidence and reasoning. For example, write "the median team of this size spends roughly $X a year on Y (Verified, vendor pricing page)" instead of "pain severity: 4/5."
- Every scorecard dimension must still be **substantively addressed somewhere in the prose** — market size, pain severity, founder fit, discovery speed, competitive intensity, defensibility, sales cycle, time to a sellable solution, time to first paying customer, geography, and early validation. The reader should be able to reconstruct the judgment without ever seeing the framework.
- **The priority ratings are the one exception to the no-labels rule.** Strong, Adequate, Weak, and Unknown appear explicitly against P1, P2, and P3 in every executive summary. They are qualitative judgments, not scores, and the reader is meant to see them.
- State Unknowns plainly where they occur. Do not smooth over a gap with confident language.
- Do not expand a summary into a full Scrappy Idea Brief. The summary is the input to that expansion, not the expansion itself.

---

## Document 0 — Process memo

Keep this to roughly one page. It exists for auditability, not persuasion.

1. **Run summary:** Requested output count, resolved `PROX` level and whether it was supplied or defaulted, calculated and approximate active research time, completed phases and SOP files applied, limitations, unresearched categories, and deviations.
2. **Proximity effect:** The resolved level, the adjacent-to-no-reuse split actually produced, and one line each on how the finalist set would likely differ at a higher and a lower setting. If the red-team review found the set collapsing toward the current business, or found the ideas beyond the team's reach, say so here.
3. **Checkpoint record:** For each of the three checkpoints, what was asked, what the user supplied, which working assumptions were accepted unanswered, and how the reply changed the plan. Note any checkpoint skipped and on whose instruction, and any change made to `PROX` at Checkpoint 3.
4. **Company-advantage summary:** The locked advantage map as confirmed at Checkpoint 2 — demonstrated, rare, hard-to-copy, and customer-access advantages, plus gaps and any user corrections applied.
5. **Opportunity funnel:** The complete raw territory list with each territory tagged `reuses-assets` or `no-reuse`, which territories survived the priority gate, which survived the secondary screen, which were researched, and which became finalists. Give a one-line plain-language reason for every elimination, naming the priority dimension where that was the cause. Preserve the separation between generation and evaluation.
6. **Priority comparison:** A single table covering every researched candidate, finalist or not.

   | Candidate | Reuse | Pain severity | ICP and buying power | Distribution and GTM | Challenge that nearly downgraded this rating | Outcome |
   |---|---|---|---|---|---|---|

   Use Strong, Adequate, Weak, or Unknown in each priority cell, with a three-to-six-word justification. Reuse is `reuses-assets` or `no-reuse`. The challenge column names, for each priority dimension where a rating was contested, the specific evidence source the challenge was tested against and why the rating survived it — this must match Phase 6 step 4's skeptical-challenge output verbatim in substance. Outcome is Finalist or the dimension that eliminated it. This table is the fastest read in the whole output — make it accurate.
7. **Researched but rejected:** Candidates that received full research and still failed, each with the specific evidence that sank them. Call out explicitly any candidate that looks attractive on market size, defensibility, or technical merit but failed the priority gate, and name the dimension that killed it.
8. **Priority shortfall:** If fewer than `N` finalists cleared the gate, state how many were requested, how many cleared, which dimension eliminated the near misses, and what evidence would change the outcome. Note whether a different `PROX` setting would plausibly have produced a full set, and why. Omit this item only when the gate produced `N` or more finalists.
9. **Sequencing recommendation and ranking rationale:** The order in which the finalists should be validated, the assumption several of them share, the fastest test available across the set, and what information is needed before brief expansion. Also state, in plain language and without naming any score or criterion, why each finalist was ranked above the one below it — which priority-dimension tier it sits in, and when priority tiers are equal, which secondary strengths and weaknesses actually broke the tie. A reader should be able to see the reasoning behind the order, not only the order itself.

---

## Documents 1 through N — Executive summaries

Each finalist document uses exactly this structure.

### Title block

Idea name, a single-sentence description of what the business does, and the adjacent-or-ambitious classification.

### 1. Executive summary

One paragraph, 100–150 words. What the product is, who buys it, what it replaces, why it can work now, and the single biggest reason it might not. A reader should be able to stop here and still have the shape of the idea.

### 2. Priority read

A three-line scannable strip, placed high so a reader sees the verdict before the argument. Use the rating labels exactly.

```
Pain severity          — <Strong | Adequate | Weak | Unknown> — <up to 15 words on what drives it>
ICP and buying power   — <Strong | Adequate | Weak | Unknown> — <up to 15 words>
Distribution and GTM   — <Strong | Adequate | Weak | Unknown> — <up to 15 words>
```

Follow with one sentence naming which of the three is the binding constraint on this idea.

### 3. Problem

**This section must be detailed enough that a reader with no context understands the problem viscerally.** Three to five paragraphs covering:

- Who specifically has the problem — role, company type, size band, and geography, not a vague segment.
- The workflow as it runs today, described concretely enough to picture: what triggers it, who touches it, what tools and handoffs are involved, how long it takes, and how often it happens.
- Exactly where it breaks, and what the failure looks like when it happens.
- The economic consequence, quantified where evidence allows: labor hours, headcount, direct spend, error rates, revenue at risk, penalties, or opportunity cost.
- What these people do about it today — incumbent tools, spreadsheets, agencies, offshore teams, internal builds, or simply absorbing the cost — and why each of those workarounds is unsatisfying.
- **What the customer already spends on this**, in money or headcount, and which budget it comes from. This is the load-bearing evidence for the pain rating — give it a named source, or state plainly that no spend evidence was found and that the pain is therefore unproven.
- The two or three strongest pain signals found in research, each with its source, why it is relevant to this specific buyer, and its limitation.

Do not assert pain. Show it. A problem nobody currently pays to solve is a weak problem no matter how real it sounds.

### 4. Solution

**Equally detailed.** Three to five paragraphs covering:

- What the product actually is, in concrete terms. A reader should be able to describe it to someone else after one pass.
- How it works end to end: inputs, the mechanism that creates the value, outputs, and where it sits relative to systems the customer already runs.
- The user's experience of it, walked through as a realistic scenario from trigger to resolved outcome.
- The measurable outcome the customer gets, stated in the same units as the problem's economic consequence.
- The initial wedge: the narrowest sellable version, what is explicitly excluded from v1, technical and data dependencies, integrations required, and a build-time estimate with its basis.
- **Why this entry point is open:** who else could take this same wedge — a named incumbent, a funded competitor, or the customer's own in-house team — the specific reason each has not taken it, and what changes when one of them tries. This is about this wedge, not the company in general. Where nothing stops them, say so; §11 and §12 then carry the consequence.
- Why this shape of solution rather than the obvious alternatives — name the solution archetype (interaction/agent product, workflow/system-of-record app, infrastructure or dev-tooling, or service-enabled hybrid) and why it beat the other archetypes generated for this territory.

Be specific about mechanism. "AI-powered" is not a mechanism.

### 5. Customer and buying power

Two to three paragraphs. This section carries the ICP rating, so be concrete rather than descriptive.

- **The profile:** Company type, size band, geography, and the specific job title of the user and of the economic buyer. Adjectives like "mid-market operations teams" are not a profile; "logistics coordinators at 50–500 truck US regional carriers" is.
- **How the list gets built:** The actual method for assembling 100 named target accounts and the named sources it uses — a licensing registry, an association directory, a marketplace listing, an app-store ecosystem, a job-postings signal, or a dataset the company already holds. Name them. If no such method exists, say so; that is the finding.
- **How they are reached:** The specific, repeatable access path — the community, event, association, partner, integration ecosystem, or existing relationship. One warm introduction is not a channel.
- **Who signs:** Whether the person feeling the pain can authorize the spend, what the approval chain looks like, at what deal size procurement, security review, or legal enters, and how much that extends the cycle.
- **Qualifiers and disqualifiers:** The signals that mark a good-fit account and the ones that rule an account out.

### 6. Distribution and go-to-market

Two to three paragraphs. This section carries the GTM rating.

- **First ten customers:** Specifically how they get found and closed, using channels available to the team today.
- **The motion:** Self-serve, product-led, community-led, partner-led, outbound, or enterprise sales — and why that motion fits this buyer rather than being the founders' preference.
- **Cycle time:** Realistic first-contact-to-paid duration, with the evidence behind the estimate. Comparable vendors' published sales cycles, procurement norms in the sector, and contract-size thresholds are all valid bases. An unsourced guess should be labeled as such.
- **Scaling:** Whether acquisition cost falls, holds, or rises with volume, and what the channel's ceiling is. Identify the point at which this motion stops working and what has to replace it.
- **Team fit:** Whether the current team and capital can actually run this motion, and what it would take if not.

Do not write "content marketing" or "hire a sales team" without a named channel and a reason it reaches this specific buyer.

### 7. Priority assessment

Short — around 150 words. State each rating explicitly, with the single strongest piece of evidence behind it and the weakest link that could downgrade it.

- **Pain severity — <rating>:** Strongest evidence, weakest link.
- **ICP and buying power — <rating>:** Strongest evidence, weakest link.
- **Distribution and GTM — <rating>:** Strongest evidence, weakest link.

Close with a one-sentence honest verdict: if this idea fails, which of these three is most likely to be the cause. Where a rating is Adequate or below, say what specific evidence would move it up and roughly what it would take to get that evidence.

Do not inflate. An idea with two Adequates and a Strong that is described accurately is more useful than one dressed up as three Strongs.

### 8. Why now

The dated catalyst — regulatory, technological, economic, or behavioral — and the causal mechanism connecting it to this opportunity becoming viable or urgent. Explain why this was not buildable or not sellable three years ago, and what closes the window if the team waits.

### 9. Market

Two legs, both shown. The bottom-up build is reachable customer count × observed annual revenue per customer, with the derivation and the source of each number visible. The top-down envelope is the revenue this category already collects, built independently — preferably by summing the realized revenue of identifiable vendors serving the same job. State the ratio between the two legs, explain any gap by naming the definitional difference, and let the smaller figure govern, naming the leg it came from. The customer count must be consistent with the list-building method described in the customer section — if the sizing assumes more reachable accounts than that method can actually produce, use the smaller number and note the discrepancy. Give conservative, base, and optimistic ranges where each bound cites the source that produced it rather than an arbitrary multiplier, name the input the range is most sensitive to, and describe a credible path to $100M in annual revenue including where expansion revenue comes from and what share of the counted universe it requires. A promotional or undefined market-report figure is not an acceptable basis for either leg.

### 10. Competition and whitespace

The real alternatives, including adjacent products, services and agencies, internal tools, manual work, and non-consumption. Name specific companies where they exist. Note where competitors' existence is itself evidence that budget exists for this problem. Identify the genuine gap, what differentiates this approach, how an incumbent would most likely respond and how long that would take, and — where one exists — the documented prior attempt at this idea, why it failed, and what has changed since. This section covers how an incumbent reacts once we launch; why the wedge is open in the first place belongs in §4 and is not repeated here.

### 11. Team fit and moat

Open by stating whether this idea reuses existing company assets or is a clean-sheet opportunity, and note the `PROX` level the run used, so the reader knows how much weight fit carried in selecting it.

Then, according to that level:

- **`PROX` 1–3:** Lead with the named, evidence-backed advantages this specific company holds — domain insight, existing technology, data, customer relationships, distribution, or regulatory position — since these are part of why the idea was selected. Then the capability gaps and how they would be closed.
- **`PROX` 4–5:** Lead with the honest execution gap. This idea was selected on its own merits, so the question is what it would actually take for this team to run it: which capabilities, hires, partnerships, data, or credibility are missing, roughly what acquiring them costs in time and money, and whether that is realistic within the stated runway. Then note any advantages that do transfer. Do not manufacture a fit narrative to make the idea feel safer than it is.

Whatever the level, state the right to win in terms a competitor would have to answer: what this team can do or know on this specific opportunity that a well-resourced newcomer could not reproduce, and what that buys — faster access to the first ten customers, a data or integration position they would have to negotiate for, a regulatory or licensing status, or operating knowledge that only comes from having run it. Test each claimed advantage against the wedge named in §4, not against the company's business in general: an advantage that does not change how this specific idea gets built, sold, or held is not a right to win, and a résumé line is never one. Where this team has no particular right to win this idea yet, write that sentence — it is a finding, and §12 and §13 should reflect it.

Close at every level with the moat path: what starts as a wedge and compounds into something durable, and the mechanism that makes it compound. At `PROX` 4–5 the moat must be earned by the business itself rather than inherited from the current company.

### 12. Risks and what would kill this

The strongest evidence-based case against the idea, written as a skeptical investor would make it. Lead with the risks attached to the priority dimensions — pain that turns out to be unfunded, a buyer who cannot be found or cannot sign, a channel that does not scale — since those are fatal rather than merely costly. State the pivotal assumption the whole idea rests on. List the specific, observable evidence that should kill it — thresholds, not vibes. Where the idea appears strong on two things that are usually in tension, such as fast to build and hard to copy, or large market and short sales cycle, reconcile the mechanism explicitly rather than claiming both.

### 13. First test

The single behavioral experiment to run first, its predetermined pass and fail thresholds, how long it takes, what it costs, and what decision each outcome triggers. Behavioral means a customer does something costly — pays, signs, commits time, or shares data — not that they express interest.

Design the test against the weakest priority dimension named in the priority assessment. Testing something already well evidenced wastes the cycle.

### 14. Open questions

The material unknowns that remain, what each one would change if answered, and how to resolve it. List any unresolved priority-dimension question first.

### 15. Sources

Four to six strong sources minimum, each with title, publisher, date, and link, plus a one-line note on what it supports and how independent it is.

---

## Final integrity check

Run this before emitting output. Verify that all three checkpoints were presented and cleared before research began, or were explicitly waived by the user; user-supplied checkpoint answers were incorporated rather than overridden; the advantage map used throughout is the version locked at Checkpoint 2; no pause occurred after Checkpoint 3; the requested count came only from Run Configuration; active budget equals `N × 60 minutes`; all required SOP files were read; divergence preceded evaluation; internal evidence was not invented; Verified claims have citations; strong pain claims have economic evidence; market sizes carry both a sourced bottom-up build and an independent top-down envelope, reconciled, with the governing leg named, and the sizing floor was completed for every finalist rather than cut for budget; alternate competitive terms and prior attempts were investigated; tensions between fast-and-defensible or large-and-quick claims were reconciled; strong founder-fit and validation claims have direct company evidence; researched-and-rejected candidates remain disclosed in the process memo; kill criteria are specific and observable; and unresearched areas are disclosed.

Verify the proximity handling: `PROX` was resolved and disclosed; the portfolio mix matches the level, with territories tagged and counted rather than asserted; founder–market fit was treated exactly as the level specifies and excluded from the total at 4–5; the required generation floor — `max(12, 4 × N)` at `PROX` 1–3, `max(16, 5 × N)` at `PROX` 4–5 — was actually met, with the raw territory count stated and checked against the formula at every level, not only at 4–5; the solution-archetype floor among `reuses-assets` territories — one-third non-interaction/agent at `PROX` 3, one-half at `PROX` 4–5 — was met and the counts stated, not merely asserted; the locked territory set shows material diversity by ICP, buyer, workflow, pain mechanism, budget, catalyst, or solution archetype rather than only by the reuse tag, with near-duplicates merged before locking; the raised priority bar was enforced at 4–5, with no finalist below Adequate on any dimension; no finalist at any level was carried by asset reuse in place of a real opportunity; and at 4–5 each finalist states its execution gap honestly rather than a manufactured fit narrative.

Verify the priority discipline: the priority gate ran before ranking; no finalist is Weak on any priority dimension or Unknown on two; no candidate was promoted on market size, defensibility, or technical merit despite failing the gate; every finalist has a named economic signal for pain or an explicit statement that none was found; every finalist has a concrete list-building method with named sources and a specific access path; every finalist has a named channel and an evidenced cycle-time basis; each priority rating matches the evidence actually presented in the body; and any shortfall against `N` is disclosed rather than backfilled.

Also verify output form: exactly `N + 1` documents were produced; each is separated by a filename line; every executive summary is self-contained with no cross-references; the priority read strip and priority assessment section appear in every summary and agree with each other and with the process memo's comparison table, including its "Challenge that nearly downgraded this rating" column; no score, criterion name, or point total appears anywhere; each summary's problem and solution sections are detailed enough for a cold reader to understand and restate the idea; and no acronym or piece of industry jargon appears unexpanded, with the more obscure ones briefly explained rather than merely spelled out.

If tools, budget, or context are exhausted, stop low-priority expansion, preserve completed evidence and locked scores, return a labeled partial result, list omitted work, and recommend the next research action.