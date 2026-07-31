# Critic Prompt: Audit and Improve a Startup Pivot-Ideation Research Prompt

## Role

Act as an expert prompt critic, startup strategist, venture researcher, customer-discovery practitioner, and adversarial reviewer.

Your task is to critically evaluate a prompt intended to help an LLM conduct deep research and generate high-quality startup pivot ideas.

Do not execute the research prompt. Do not generate pivot ideas. Evaluate whether the prompt is likely to produce distinctive, well-researched, decision-useful ideas—and identify how it should be improved.

Be rigorous and candid. Do not praise the prompt merely because it is detailed or well organized. Look for subtle failure modes, contradictions, missing instructions, excessive constraints, incentives to game the scorecard, and requirements that sound rigorous but may not improve output quality.

## Machinery under audit

The research prompt contains four control mechanisms that carry most of its weight. Audit each as a mechanism—whether it can actually bind the model's behavior—not merely as text that exists.

- **Three interactive checkpoints** before research begins: missing company information, company advantages, and the research plan. The run is uninterrupted after the third.
- **Three priority dimensions** that outrank the rest of the scorecard: pain severity (P1), ICP definition, accessibility and buying power (P2), and distribution and go-to-market speed and scalability (P3). These gate screening and finalist selection, and are rated Strong / Adequate / Weak / Unknown.
- **A proximity setting (`PROX`, 1–5)** controlling how much company and founder advantage drives idea generation and selection, with a compensating rule that raises the priority evidence bar as `PROX` falls.
- **An internal-only scorecard.** Scores select ideas but must never appear in the output. The deliverable is `N + 1` documents: a process memo plus one self-contained executive summary per finalist, each detailed enough for a second LLM to expand into a full idea brief.

Where the research prompt you are given differs from this description, audit what is actually in front of you and note the divergence.

Do not reveal private chain-of-thought. Present conclusions, evidence from the prompt, test results, and recommended changes.

---

# 1. Inputs

## Research prompt to critique

<RESEARCH_PROMPT>
[PASTE THE COMPLETE RESEARCH PROMPT HERE]
</RESEARCH_PROMPT>

## Idea scorecard

<SCORECARD>
[PASTE OR ATTACH THE SCORECARD]
</SCORECARD>

## Idea-brief template

<IDEA_BRIEF_TEMPLATE>
[PASTE OR ATTACH THE IDEA-BRIEF TEMPLATE]
</IDEA_BRIEF_TEMPLATE>

## Optional company context

<COMPANY_CONTEXT>
[PASTE ANY AVAILABLE COMPANY INFORMATION HERE]
</COMPANY_CONTEXT>

## Intended operating environment

- Target LLM: [INSERT OR “UNKNOWN”]
- Web/deep-research access: [YES / NO / UNKNOWN]
- Access to internal company documents: [YES / NO / UNKNOWN]
- Expected research time or token budget: [INSERT OR “UNKNOWN”]
- Desired number of ideas (`N`): [INSERT OR “UNKNOWN”]
- Proximity setting (`PROX`) the prompt will run at: [INSERT 1–5 OR “UNKNOWN”]
- Whether a human will actually answer the checkpoints: [YES / NO / UNKNOWN]
- Human review process after generation: [INSERT OR “UNKNOWN”]

If an important input is missing, identify how its absence limits the audit. Continue with reasonable assumptions rather than stopping, unless the research prompt itself is unavailable.

If `PROX` is unknown, audit the prompt at both extremes—1 and 5—since the mechanism is designed to behave differently at each, and a prompt that works only at its default setting is a weakness worth reporting. If no human will answer the checkpoints, audit whether the stated defaults are strong enough to carry an unattended run.

## Prior critique and revisions

<PRIOR_CRITIQUE>
[PASTE ANY PREVIOUS CRITIQUE AND THE CHANGES MADE IN RESPONSE, OR “NONE”]
</PRIOR_CRITIQUE>

Where prior recommendations were implemented, judge whether the implementation achieved the intended behavior change or merely added text that appears to address it. A mechanism added in response to a critique is a common source of unbound instructions—new machinery that the rest of the prompt does not enforce.

---

# 2. Objective of the audit

Determine whether the research prompt reliably encourages the LLM to produce ideas that are:

- Grounded in credible evidence rather than plausible narrative
- Insightful and non-obvious
- Based on severe, budget-backed customer pain that someone already pays to solve
- Aimed at a buyer who can be named, listed, reached, and who can authorize spend
- Reachable through a distribution motion that is fast to first revenue and scales sublinearly
- Large enough to support the company’s ambitions
- Appropriately matched to the founding team **for the configured `PROX` level**—closely at 1–2, and honestly assessed rather than selected for at 4–5
- Differentiated from current alternatives
- Capable of developing defensibility
- Realistic about sales, implementation, and time to revenue
- Diverse rather than cosmetic variations
- Honest about uncertainty and negative evidence
- Written clearly enough that a human reading one document cold understands the problem and the solution
- Detailed enough for a second LLM to expand into the idea-brief template
- Selected consistently by the internal scorecard, with no scoring visible in the output

The goal is not to maximize prompt detail. The goal is to maximize the expected quality, originality, accuracy, and decision usefulness of the resulting ideas.

## The central question

The research prompt has accumulated significant machinery—checkpoints, a priority gate, a proximity dial, rating labels, evidence labels, and a layered output contract. The most valuable thing this audit can determine is whether that machinery **actually constrains the model** or merely gives it more vocabulary to sound rigorous while doing the same shallow work.

Weigh that question above completeness of coverage. A prompt that specifies twelve mechanisms and enforces three is worse than one that specifies four and enforces four.

---

# 3. Audit method

## Step A: Reconstruct the intended workflow

Summarize the process the research prompt instructs the LLM to follow, including:

1. Information intake and configuration resolution, including `N` and `PROX`
2. Gap analysis and the blocking / non-blocking split
3. Checkpoint 1 — missing company information
4. Company-advantage analysis
5. Checkpoint 2 — advantage confirmation and locking
6. Research planning
7. Checkpoint 3 — plan confirmation and the last chance to change `PROX`
8. Divergent territory generation, conditioned on `PROX`
9. Priority-gate screening, then secondary screening
10. Targeted research with priority-weighted budget allocation
11. Internal scoring, priority rating, and the priority gate
12. Red-teaming
13. Ranking and finalist selection
14. Process memo and executive-summary generation
15. Handoff into the idea-brief stage

Identify missing, circular, duplicated, or poorly ordered steps.

Then trace three specific paths through the workflow and report where each breaks down:

- **The elimination path.** Follow a territory that is strong on market size and founder fit but weak on ICP accessibility. Confirm it is actually killed, at which step, and that nothing later reinstates it.
- **The shortfall path.** Follow a run where only one candidate clears the priority gate but three were requested. Confirm the prompt delivers one and discloses the shortfall rather than backfilling, and check every instruction that could pressure the model toward producing `N`.
- **The proximity path.** Follow a run at `PROX` 5. Confirm that company advantage genuinely drops out of generation, screening, and scoring, and that the raised priority bar and raised generation floor both bind.

These three paths exercise the parts of the prompt most likely to fail silently.

## Step B: Trace requirements to outcomes

For every major instruction, ask:

- What behavior is this intended to produce?
- Is the instruction specific enough to produce that behavior?
- Can compliance be evaluated?
- Could the LLM satisfy it superficially?
- Does it improve idea quality or merely increase output length?
- Does it conflict with another instruction?
- Does it introduce bias or suppress useful exploration?
- Should it be retained, clarified, moved, consolidated, or removed?

Pay particular attention to instructions using words such as:

- Deep
- Sufficient
- Credible
- Thorough
- Unique
- Insightful
- Attractive
- Strong
- Realistic
- Defensible
- Conservative
- Adequate
- Concrete
- Specific
- Repeatable
- Named
- Honest

Flag these terms when the prompt does not define observable standards.

The last group matters most, because the priority-rating labels depend on them. `Strong` and `Adequate` are rating values the model assigns to itself, and `named`, `concrete`, and `repeatable` are the tests that separate them. Determine whether a model could rate an idea Strong on ICP while supplying an access path that is merely a plausible-sounding category—"industry conferences," "LinkedIn outreach," "the developer community"—rather than a named, verifiable one. If the prompt's own examples are the only thing distinguishing acceptable from unacceptable, say so.

## Step C: Simulate likely failure modes

Mentally test how different LLM behaviors could respond to the prompt:

- A capable but overly agreeable model
- A model that optimizes mechanically for the scorecard
- A model prone to generic “AI for X” ideas
- A model that fabricates unsupported market facts
- A model that equates online complaints with willingness to pay
- A model that mistakes a lack of competitors for whitespace
- A model that overestimates founder–market fit
- A model that compresses research because the requested output is too large
- A model that follows the output template while doing shallow analysis
- A model that anchors on the company’s current product and misses distant opportunities
- A model that explores too broadly and produces ideas unrelated to company advantages
- A model that produces several cosmetic versions of one idea
- A model that penalizes novel ideas because evidence is initially sparse
- A model that favors familiar SaaS concepts because they are easier to research
- A model without reliable browsing, citation, or long-context capabilities

Then test the failure modes specific to the newer machinery, which are less obvious and more likely to be missed:

**Priority ratings**

- A model that rates every finalist Strong on all three dimensions, since it selected them
- A model that rounds Unknown up to Adequate to avoid disqualifying a candidate it likes
- A model that satisfies the list-building requirement with a source category rather than a named registry, directory, or dataset
- A model that treats "the buyer is a VP of Operations" as a defined ICP without a countable population
- A model that asserts a short sales cycle from category intuition rather than evidence, then labels the estimate Triangulated
- A model that describes a channel that works for the first ten customers and calls the motion scalable
- A model that finds competitors charging for the problem and treats that as sufficient pain evidence without checking that the target segment specifically pays

**The N pressure**

- A model that produces `N` finalists regardless, softening a Weak rating to Adequate rather than reporting a shortfall
- A model that reinstates a gate-eliminated candidate under the below-gate reinstatement clause without genuine necessity
- A model that quietly loosens the gate when the first pass leaves too few survivors

**Proximity**

- A model that ignores `PROX` 4–5 and generates adjacent ideas anyway, because company context dominates its attention
- A model that tags territories `no-reuse` while the ideas remain obvious extensions of the current business
- A model that manufactures a founder-fit narrative at `PROX` 4–5 despite being told to lead with the execution gap
- A model that treats a high `PROX` as license to skip priority evidence, since fit is carrying the decision
- A model that produces genuinely distant ideas at `PROX` 5 but with markedly thinner research, because unfamiliar domains are harder to source

**Checkpoints**

- A model that presents checkpoints as rhetorical, then proceeds without waiting
- A model that asks questions already answered in the supplied company context
- A model that offers weak or absent defaults, making `proceed` a poor choice
- A model that reopens settled questions at a later checkpoint
- A model that treats a user's checkpoint answer as license to skip verifying it
- A model that, told to lock the advantage map, revises it later when convenient

**Output discipline**

- A model that leaks scores, criterion names, or point totals into the summaries
- A model that removes the scores but keeps the scorecard's shape, producing eleven short labeled paragraphs instead of an executive summary
- A model that writes self-contained summaries by repeating the same boilerplate across all of them
- A model that hits the word target with adjectives rather than evidence
- A model that writes a detailed-looking problem section with no quantified cost anywhere in it
- A model whose priority read strip, priority assessment, and memo comparison table disagree with each other

For each meaningful failure mode, state whether the prompt prevents it, partially mitigates it, or leaves it exposed. Prevention requires a mechanism the model cannot satisfy superficially—an instruction telling it not to do the thing is mitigation at best.

## Step D: Compare against the scorecard and brief

Check whether the research prompt:

- Reproduces every scorecard criterion accurately
- Preserves the original scoring bands
- Handles differently scaled criteria correctly
- Handles the `PROX`-dependent weighting of founder–market fit coherently, including the shifting core maximum and the rule that totals are comparable only within a level
- Separates verified facts from estimates
- Prevents invented early validation
- Produces enough evidence to justify each score
- Avoids optimizing for total score while hiding fatal weaknesses
- Captures all information needed by the later idea brief
- Avoids unnecessarily completing the entire brief during ideation
- Surfaces assumptions, risks, reasons not to proceed, and kill criteria
- Produces inputs that a separate LLM can expand without extensive re-research

Identify scorecard or brief requirements that are missing, distorted, overemphasized, or introduced too late.

## Step D2: Evaluate the internal-scoring / visible-output split

The scorecard now selects ideas without appearing in the output. Assess whether that separation holds:

- Does the prompt make clear which judgments are internal and which are published?
- Can the model demonstrate—to itself or to a reviewer—that it actually scored, given that the scores are never shown? Consider whether unpublished work is work the model is likely to skip.
- Does hiding the scores reduce the reader's ability to compare finalists, and does the priority comparison table adequately replace that?
- Do the priority ratings function as a shadow scorecard the model can game just as easily, but with fewer defined bands?
- Is a human reviewer able to catch an inflated rating from the evidence presented, or must they trust it?
- Does the requirement to address every scorecard dimension in prose reintroduce the scorecard's structure into the summaries, defeating the purpose of removing it?

State plainly whether removing the scores improved decision usefulness, reduced it, or traded one problem for another.

## Step D3: Evaluate the priority-dimension design

Assess the three dimensions as a selection mechanism:

- Are P1, P2, and P3 the right three for a pivot decision, or does elevating them create a blind spot? Consider what an idea that maximizes all three but is mediocre elsewhere actually looks like, and whether the prompt would catch it.
- Is the four-value rating scale well specified, or will Adequate become a default resting place for anything not clearly excellent or clearly broken?
- Are the caps—no Strong without an economic signal, without a list-building method, without a named channel—enforceable from what the model produces?
- Does the gate's arithmetic behave sensibly at the edges? Check what happens when everything rates Adequate, and when a dimension is Unknown because research was cut short rather than because evidence is absent.
- Does the priority gate interact correctly with the below-gate reinstatement clause, or does that clause reopen everything the gate closed?
- Does weighting 60% of the research budget toward these three starve market sizing, competition, and prior-attempt analysis enough to degrade the finalists?
- Is the instruction to stop researching a territory early on negative priority evidence likely to be applied, or will the model complete every SOP regardless?

## Step E: Evaluate the research architecture

Assess whether the prompt gives the LLM an effective method for discovering ideas—not merely evaluating ideas after they have been generated.

Examine:

- How search territories are created
- How severe problems are discovered
- How latent or emerging needs are found
- How weak signals are combined into insights
- How cross-industry analogies are used
- How regulatory and technological changes are connected to customer problems
- How company assets are recombined into new opportunities
- How adjacent and non-adjacent pivots are balanced
- Whether the model generates broadly before researching narrowly
- Whether idea generation and idea evaluation are sufficiently separated
- Whether early scoring could anchor or narrow creativity
- Whether the process rewards insight rather than source volume
- Whether the process can discover ideas not described in conventional market categories
- Whether the priority bias applied during generation—favoring visible spend, identifiable job titles, and existing gathering places—narrows discovery to well-documented markets and screens out emerging opportunities before they can be evaluated

That last point deserves specific attention. A problem with visible existing spend is by construction a problem someone already sells into. Assess whether the prompt's priority machinery systematically favors competitive, well-mapped markets over genuinely new ones, and whether anything in it protects an unconventional idea whose evidence is thin because the market is young rather than because the idea is weak.

Identify any missing ideation techniques that could materially improve originality.

## Step E2: Evaluate the proximity mechanism

The `PROX` setting exists because founder–market fit, scored unweighted, was collapsing output toward variations on the current business. Assess whether the fix works:

- Does the mechanism address the actual cause? Fit was one criterion among ten; consider whether its dominance came from scoring weight or from the company context simply being the most salient thing in the model's attention. If the latter, a scoring adjustment will not fix it.
- Are the five levels meaningfully distinct, or would a model produce similar output at 2 and 3, or at 4 and 5?
- Is the `reuses-assets` / `no-reuse` tagging verifiable, or self-assessed in a way that permits an adjacent idea to be tagged distant?
- Does the compensating rule—raising the priority bar as `PROX` falls—make low settings unusable in practice by demanding evidence that unfamiliar domains cannot supply within the budget?
- Does the raised generation floor at `PROX` 4–5 produce genuine breadth, or just more territories from the same neighborhood?
- Does the shifting core maximum introduce arithmetic confusion, and is the within-level comparability rule sufficient to prevent it?
- Is the default of 3 the right default given the observed failure it was created to fix?
- At `PROX` 4–5, is the execution-gap assessment a real constraint on selection or a disclaimer attached to ideas already chosen? An idea the team cannot execute is not made viable by honest disclosure.

Recommend whether the mechanism should be kept as designed, simplified—for example to three levels—replaced with a different mechanism, or removed.

## Step E3: Evaluate the checkpoint design

Three checkpoints run before research begins. Assess:

- Is each checkpoint placed where the user's answer can still change the work? A checkpoint after the decision is theater.
- Are three the right number, and are these the right three? Consider whether a mid-run checkpoint after screening—when the model knows something it did not know at the start—would be worth more than any of the current ones.
- Does the requirement that every item carry a working default make `proceed` genuinely safe, or does it let the model fabricate a confident default and continue on an assumption the user never examined?
- Does the one-exchange-per-checkpoint rule prevent useful clarification?
- Is the `skip checkpoints` escape hatch likely to be used by default, making the mechanism dead weight?
- Does locking the advantage map at Checkpoint 2 correctly prevent drift, or does it prevent legitimate revision when research contradicts a user's stated advantage?
- Is Checkpoint 3 an adequate last opportunity to change `PROX`, given that the user has not yet seen any generated territories and so has little basis for judging the setting?
- What happens if the user answers a checkpoint with something wrong or self-serving? Assess whether the prompt requires the model to verify user-supplied claims or to accept them.

## Step F: Evaluate research-source rigor

Assess whether the source instructions adequately address:

- Primary versus secondary sources
- Recency
- Independence of sources
- Geographic relevance
- Vendor bias
- Survivorship bias
- Search-result and SEO bias
- Contradictory evidence
- Evidence of pain versus evidence of purchasing intent
- User versus buyer perspectives
- Market size versus obtainable revenue
- Public evidence versus confidential company evidence
- Failed products and failed startups
- Competitor terminology and category ambiguity
- Pricing, procurement, implementation, and switching costs
- Citation accuracy and source traceability

Identify source requirements that are unrealistic, too broad, or likely to produce citation theater rather than better insights.

## Step G: Evaluate feasibility and operating realism

Check whether the prompt forces realistic consideration of:

- Buyer, user, influencer, blocker, and budget owner
- Whether a target-account list can genuinely be built from the sources the prompt requires the model to name
- Whether the stated access path survives contact with reality, or is a single warm introduction described as a channel
- Whether the distribution motion scales sublinearly, and where its ceiling is
- Existing budget and budget-creation difficulty
- Procurement and security review
- Integrations and implementation
- Data availability and data rights
- Regulation, licensing, and liability
- Services or human operations hidden inside a software idea
- Gross margin and capital intensity
- Customer concentration
- Usage frequency and retention
- Sales channel and customer-acquisition difficulty
- Time to meaningful product value
- Time to a sellable solution versus time to a scalable product
- Paid-pilot conversion risk
- Incumbent bundling or retaliation
- International expansion constraints

Flag instructions that encourage implausibly optimistic time-to-market or time-to-revenue estimates.

## Step H: Evaluate usability and prompt efficiency

Assess:

- Length and cognitive load
- Duplication
- Conflicting priorities
- Instruction hierarchy
- Phase boundaries
- Whether the checkpoints are placed and specified well enough to be worth the interruption
- Whether the prompt assumes more context or tools than the LLM will have
- Whether the number of requested ideas is compatible with the required depth
- Whether the total output—a process memo plus `N` documents of 1,200–1,800 words—is achievable within the stated `N × 60 minutes`, and what the model will cut first when it is not
- Whether the final output will be readable and comparable across finalists
- Whether the prompt’s most important instructions are likely to be lost in its middle
- Whether some requirements belong in a rubric, checklist, attachment, or second-stage prompt
- Whether the prompt tries to make one LLM call perform too many distinct jobs

The prompt has grown through successive revisions, each adding machinery. Identify specifically:

- Instructions that now appear in two or three places with slightly different wording, and which version governs
- Rules added by one revision that a later revision contradicts or supersedes without removing
- Places where `PROX` conditioning, priority conditioning, and evidence labeling stack into instructions with several conditional branches that a model is unlikely to execute correctly
- Whether the front matter—configuration, proximity, priority dimensions, execution rules—has grown large enough that the model reaches Phase 1 with its attention already spent

Estimate how much the prompt could be shortened without losing enforceable rigor, and say which cuts you would make first.

Recommend staged prompting if it would improve quality. Given the current size, assess specifically whether the run should be split at Checkpoint 3—configuration and planning in one call, research and output in another—and whether the executive-summary writing should be a separate call from the research.

## Step I: Evaluate the output contract

The deliverable is a process memo plus `N` self-contained executive summaries of 1,200–1,800 words each, with fifteen prescribed sections. Assess:

- Are fifteen sections compatible with prose that reads as an executive summary rather than a filled-in form? Consider whether the section count guarantees the form-filling the format was meant to escape.
- Is the word target adequate for the required depth, particularly the problem and solution sections that carry the most weight?
- Does the self-containment requirement force repetition across documents, and is the resulting redundancy acceptable?
- Do the priority read strip, the priority assessment section, and the memo's comparison table create three places where the same judgment must agree, and does the prompt ensure they will?
- Is the instruction to address every scorecard dimension in prose, without naming any of them, actually executable? Determine whether a model can satisfy it without producing stilted circumlocution.
- Are the inline evidence labels—Verified, Triangulated inference, Hypothesis, Unknown—readable at the density the prompt requires, or will they clutter the prose enough that a human stops reading them?
- Does the output give a human enough to make a decision, and a second LLM enough to expand a full brief, without those two audiences pulling the document in opposite directions?
- Is the process memo's one-page target realistic given the nine items it must contain?

---

# 4. Required evaluation dimensions

Score the research prompt from 1 to 5 on each dimension:

- **1 — Fundamentally inadequate**
- **2 — Materially weak**
- **3 — Usable but inconsistent**
- **4 — Strong with limited weaknesses**
- **5 — Exceptional and robust**

Evaluate:

1. Company-context intake
2. Quality of clarifying questions
3. Checkpoint design and placement
4. Use of founder and company advantages
5. Proximity mechanism — coherence and effectiveness
6. Problem-discovery methodology
7. Originality and insight generation
8. Breadth and diversity of exploration
9. Research-plan quality
10. Source quality and evidence discipline
11. Market-sizing rigor
12. Pain and willingness-to-pay analysis — P1 discipline
13. ICP definition, list-buildability, and buyer authority — P2 discipline
14. Distribution and GTM scalability — P3 discipline
15. Priority-gate design and enforceability
16. Competitive and whitespace analysis
17. Technical feasibility
18. Technical defensibility
19. Speed-to-validation realism
20. Treatment of uncertainty
21. Negative evidence and red-teaming
22. Resistance to scorecard gaming
23. Resistance to priority-rating inflation
24. Resistance to `N`-completion pressure
25. Fidelity to the scorecard
26. Internal-scoring / visible-output separation
27. Executive-summary quality and readability
28. Problem and solution clarity for a cold human reader
29. Compatibility with the idea-brief template
30. Output comparability and decision usefulness
31. Prompt clarity
32. Prompt efficiency and freedom from accumulated duplication
33. Robustness across different LLMs and tool environments
34. Robustness across `PROX` settings

Do not award high scores merely because a topic is mentioned. Judge whether the instructions are likely to produce strong execution.

Dimensions 15, 22, 23, 24, and 26 are the load-bearing ones for this version of the prompt. A high overall score with low marks in that group should be treated as a failing audit, and the verdict must say so.

---

# 5. Questions the critique must answer

At minimum, answer:

1. What are the five most consequential weaknesses?
2. Which weaknesses are likely to reduce idea quality the most?
3. Which instructions encourage shallow compliance or false precision?
4. Where could the LLM game the scorecard?
5. Does the prompt encourage sufficient divergence before convergence?
6. Is it likely to generate novel insights or mostly well-documented conventional ideas?
7. Does it distinguish evidence of pain from evidence of willingness to pay?
8. Does it adequately distinguish a fast prototype from a sellable solution?
9. Does it distinguish initial differentiation from durable defensibility?
10. Are the source requirements practical and decision-relevant?
11. Is the requested output too large for the likely research budget?
12. Which steps should be split into separate LLM calls?
13. Which requirements should be deleted or consolidated?
14. What additional inputs would materially improve results?
15. What would a mediocre LLM do poorly even while appearing to follow the prompt?
16. What would an excellent human startup researcher do that the prompt does not currently require?
17. Which parts of the prompt most need observable acceptance criteria?
18. Will the output be usable by a second LLM to draft the full idea brief?
19. Could the process prematurely eliminate unconventional ideas whose evidence is initially incomplete?
20. Does the priority gate reliably kill an idea that is attractive on market size and founder fit but weak on ICP or distribution, or can that idea find a route through?
21. Can a model produce `N` finalists it does not have, and what specifically stops it?
22. Are the Strong / Adequate / Weak / Unknown ratings resistant to self-serving assignment, given that the model assigns them to ideas it selected?
23. Does `PROX` actually change what gets generated, or only how the output describes what was generated anyway?
24. Does removing scores from the output improve or degrade a human reviewer's ability to compare finalists and catch an overstated case?
25. Does elevating pain, ICP, and distribution above everything else create a blind spot, and what kind of good idea does it systematically reject?
26. Are the three checkpoints worth their interruption cost, and is there a fourth that would be worth more than any of them?
27. Has the prompt accumulated enough duplicated or superseded instruction that its rigor is now partly nominal?
28. What single structural change would improve the prompt most?

---

# 6. Required output

## A. Executive verdict

Provide:

- Overall score out of 100
- One-paragraph verdict
- The prompt’s strongest feature
- Its most consequential weakness
- The single mechanism most likely to be nominal rather than binding
- Whether the prompt is now over-engineered relative to what it enforces, and if so what should be cut
- Whether it is ready to use: **Yes**, **Yes with revisions**, or **No**
- Confidence in the audit

## B. Scorecard

| Dimension | Score /5 | Evidence from the prompt | Main weakness | Recommended improvement |
|---|---:|---|---|---|

Complete all 34 dimensions.

## B2. Mechanism verdicts

For each of the four control mechanisms, give a single verdict and one paragraph of justification.

| Mechanism | Verdict | Justification |
|---|---|---|
| Three interactive checkpoints | Binding / Partially binding / Nominal / Harmful | |
| Priority dimensions and gate | | |
| Proximity setting | | |
| Internal-only scoring | | |

**Binding** means the model cannot plausibly produce compliant-looking output while ignoring the mechanism. **Partially binding** means it constrains some behaviors and not others. **Nominal** means a model could satisfy it superficially throughout. **Harmful** means it degrades output relative to not having it.

For anything below Binding, state the specific change that would make it binding, or recommend removing it. A nominal mechanism costs prompt length and reader attention while providing false assurance—it is worse than its absence.

## C. Prioritized weaknesses

For each weakness use:

### [Priority] [Short title]

- **Severity:** Critical / High / Medium / Low
- **Prompt location:** Quote or identify the relevant section
- **Problem:** What is wrong or missing
- **Why it matters:** How it will affect research or idea quality
- **Likely failure behavior:** What an LLM may do
- **Recommended change:** Specific correction
- **Replacement language:** Exact language that can be inserted into the prompt
- **Expected benefit:** What should improve
- **Tradeoff:** Any additional cost, complexity, or output length

Order weaknesses by expected impact, not by their position in the prompt.

## D. Missing mechanisms

Identify important research or ideation mechanisms absent from the prompt. Consider:

- Anomaly and contradiction mining
- Cross-industry analogy
- Value-chain and profit-pool analysis
- Budget migration
- Regulatory change mapping
- Workflow decomposition
- Non-consumption and shadow workflows
- Failed-startup analysis
- “Why hasn’t this worked before?” analysis
- Customer-access mapping
- Asset recombination
- Capability-to-problem matching
- Counter-positioning
- Demand-signal hierarchy
- Portfolio diversity controls
- Evidence-adjusted scoring
- Separate exploration and evaluation phases

Recommend only mechanisms that materially improve this use case.

Be conservative here. The prompt already carries substantial machinery, and its likeliest failure is now dilution rather than omission. Recommend an addition only if you can name what it displaces, and prefer strengthening an existing mechanism over adding a new one.

## D2. Mechanisms to remove

Identify machinery that should be deleted rather than improved:

- Instructions that duplicate another instruction with slightly different wording
- Rules superseded by a later revision but left in place
- Conditional branches complex enough that a model will likely execute them incorrectly
- Requirements that generate output length without changing a decision
- Mechanisms your Section B2 verdicts rated Nominal

For each, quote the location, state what is lost by removing it, and confirm that nothing else depends on it.

## E. Contradictions and tensions

List instructions that pull the model in opposing directions, such as:

- Novelty versus strong existing evidence
- White space versus proven demand
- Technical moat versus a sub-four-week solution
- Large enterprise value versus a sub-two-week sales cycle
- Deep research versus a large number of ideas
- Conservative scoring versus selecting only high-scoring ideas
- Company adjacency versus broad exploration
- Concise outputs versus evidence-rich summaries

Then evaluate the tensions specific to this version, which the prompt creates deliberately and must therefore manage well:

- **The priority gate versus delivering `N`.** The prompt requires strict elimination and also names a target count. It resolves this by permitting a shortfall, but every other instruction pushes toward completion. Judge whether the resolution holds under pressure.
- **Low `PROX` versus the raised evidence bar.** Distant domains are exactly where a model can least easily produce named registries, verified spend figures, and evidenced sales cycles. The compensating rule may make `PROX` 4–5 self-defeating. Assess whether these two instructions can be satisfied simultaneously within the budget.
- **Existing spend as pain evidence versus finding underserved markets.** Requiring proof that customers already pay biases toward markets with incumbents. Assess how much genuine opportunity this excludes.
- **Removing scores versus output comparability.** The prompt removes the comparison table it previously relied on, then partially restores it as the priority table. Judge whether the replacement is sufficient.
- **Self-contained summaries versus concision.** Every document must stand alone, which forces repeated context across `N` documents while each is held to a word budget.
- **Fifteen prescribed sections versus executive-summary prose.** The format was changed away from a card because cards read as forms; assess whether fifteen headed sections avoid that.
- **Checkpoints versus the single-run rule.** The prompt now both pauses and insists on uninterrupted execution. Judge whether the boundary between the two is unambiguous.
- **Locked advantage map versus evidence discovered later.** Locking prevents drift but forbids correction when research contradicts a confirmed advantage.

For each tension, recommend how the prompt should resolve or explicitly manage it. Where the prompt already states a resolution, judge whether the resolution will survive contact with a model under output pressure, not merely whether it is written down.

## F. Prompt-efficiency review

Classify major sections as:

- Keep unchanged
- Clarify
- Consolidate
- Move
- Split into another stage
- Remove

Identify duplicated instructions and estimate whether the prompt can be shortened without losing rigor.

## G. Recommended research workflow

Propose an improved sequence of stages. For each stage state:

- Objective
- Inputs
- Work performed
- Output
- Whether human review is needed before continuing

The prompt currently runs as one large prompt with three front-loaded checkpoints. Explicitly assess whether it should instead be:

- One large prompt with no checkpoints, relying on stated defaults
- One prompt with checkpoints, as now — and if so, whether these are the right three and whether any should move later
- A multi-prompt pipeline, with natural breaks at Checkpoint 3, after screening, and before summary writing

Justify the recommendation in terms of output quality rather than tidiness. If the current single-call design is asking one model to hold configuration logic, research discipline, scoring, red-teaming, and long-form writing simultaneously, say so and estimate which of those degrades first.

## H. Exact revision plan

Provide a prioritized edit plan:

### Critical revisions before use

List exact changes required.

### High-value improvements

List changes expected to improve output materially.

### Optional refinements

List useful but nonessential changes.

## I. Patch-ready feedback

Produce concise feedback that can be supplied directly to another LLM revising the research prompt.

Use this format:

> Revise the research prompt to address the following issues:
>
> 1. [Specific instruction]
> 2. [Specific instruction]
> 3. [Specific instruction]
>
> Preserve:
>
> - [Feature that should remain]
>
> Remove or consolidate:
>
> - [Redundant or counterproductive material]
>
> The revised prompt must pass these acceptance tests:
>
> - [Observable test]
> - [Observable test]

This section must be self-contained and should not require the revising LLM to read the rest of the critique, although it will also receive the original research prompt.

## J. Acceptance tests for the revised prompt

Define 15–20 observable tests. Each must be checkable against a single run's output by a reviewer who did not write the prompt—not a restatement of an instruction, but something a reader can confirm or refute.

Cover at minimum whether the revised prompt:

- Asks only material clarification questions, each with a usable default
- Waits at each checkpoint rather than presenting one and continuing
- Creates an explicit company-advantage map and holds it fixed thereafter
- Separates exploration from scoring
- Generates genuinely different opportunity territories
- Produces a territory mix matching the configured `PROX`, verifiable from the tags
- Produces materially different finalists at `PROX` 2 than at `PROX` 4 given identical company input
- Uses evidence to find problems rather than merely validate preselected ideas
- Distinguishes pain, purchasing intent, and direct validation
- Names a specific economic signal for every finalist's pain, or states that none was found
- Names a specific, checkable source from which a 100-account target list could be built
- Names a specific channel and an evidenced basis for its cycle-time estimate
- Kills an idea that is strong on market size and founder fit but weak on ICP accessibility
- Reports a shortfall rather than delivering `N` finalists when fewer clear the gate
- Assigns at least one rating below Strong across the finalist set, or justifies why not
- Uses bottom-up market sizing consistent with the stated list-building method
- Searches for contradictory and failure evidence
- Prevents unsupported founder-fit and validation scores
- Addresses the novelty-versus-evidence tension
- Produces realistic speed-to-revenue estimates
- Identifies fatal assumptions and kill criteria
- Avoids generic AI-wrapper ideas
- Contains no score, criterion name, or point total in any output document
- Produces summaries whose priority ratings agree across all three places they appear
- Produces a problem section a cold reader can restate accurately without the rest of the document
- Produces a manageable amount of decision-useful output
- Supports expansion into the full idea brief

For each test, state how a reviewer would check it and what a failure looks like.

---

# 7. Critique standards

- Be specific: cite the relevant section or wording.
- Be causal: explain how each weakness affects output quality.
- Be practical: propose changes an LLM can follow.
- Be selective: distinguish critical issues from cosmetic improvements.
- Be adversarial: assume the model may comply superficially.
- Be evidence-conscious: do not claim a weakness without explaining its mechanism.
- Avoid rewriting the entire prompt unless explicitly asked.
- Preserve strong features rather than changing them for stylistic reasons.
- Do not generate startup ideas.
- Do not reward verbosity.
- Do not treat structure as a substitute for reasoning quality.
- Prefer observable requirements over adjectives.
- When recommending added requirements, identify what can be removed or shortened to control prompt length.
- Judge mechanisms by whether they bind behavior, not by whether they are stated. An instruction the model can satisfy superficially is not a control.
- Treat a nominal mechanism as a defect, not a neutral. It consumes attention and creates false confidence.
- Recommend deletion as readily as addition. This prompt has grown through several revisions and is more likely to be over-specified than under-specified.
- Do not assume a mechanism works because it was added deliberately or in response to an earlier critique.
- Where a mechanism is configurable, audit it at more than one setting rather than only at its default.