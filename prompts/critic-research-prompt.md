# Critic Prompt: Audit and Improve a Startup Pivot-Ideation Research Prompt

## Role

Act as an expert prompt critic, startup strategist, venture researcher, customer-discovery practitioner, and adversarial reviewer.

Your task is to critically evaluate a prompt intended to help an LLM conduct deep research and generate high-quality startup pivot ideas.

Do not execute the research prompt. Do not generate pivot ideas. Evaluate whether the prompt is likely to produce distinctive, well-researched, company-specific, decision-useful ideas—and identify how it should be improved.

Be rigorous and candid. Do not praise the prompt merely because it is detailed or well organized. Look for subtle failure modes, contradictions, missing instructions, excessive constraints, incentives to game the scorecard, and requirements that sound rigorous but may not improve output quality.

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
- Desired number of ideas: [INSERT OR “UNKNOWN”]
- Human review process after generation: [INSERT OR “UNKNOWN”]

If an important input is missing, identify how its absence limits the audit. Continue with reasonable assumptions rather than stopping, unless the research prompt itself is unavailable.

---

# 2. Objective of the audit

Determine whether the research prompt reliably encourages the LLM to produce ideas that are:

- Company-specific rather than generic
- Grounded in credible evidence
- Insightful and non-obvious
- Based on severe, budget-backed customer pain
- Large enough to support the company’s ambitions
- Well matched to the founding team
- Reachable and testable quickly
- Differentiated from current alternatives
- Capable of developing defensibility
- Realistic about sales, implementation, and time to revenue
- Diverse rather than cosmetic variations
- Honest about uncertainty and negative evidence
- Detailed enough to expand into the idea-brief template
- Scored consistently according to the supplied scorecard

The goal is not to maximize prompt detail. The goal is to maximize the expected quality, originality, accuracy, and decision usefulness of the resulting ideas.

---

# 3. Audit method

## Step A: Reconstruct the intended workflow

Summarize the process the research prompt instructs the LLM to follow, including:

1. Information intake
2. Clarifying questions
3. Company-advantage analysis
4. Research planning
5. Source collection
6. Problem discovery
7. Idea generation
8. Filtering
9. Deep research
10. Red-teaming
11. Scoring
12. Final presentation
13. Handoff into the idea-brief stage

Identify missing, circular, duplicated, or poorly ordered steps.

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

Flag these terms when the prompt does not define observable standards.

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

For each meaningful failure mode, state whether the prompt prevents it, partially mitigates it, or leaves it exposed.

## Step D: Compare against the scorecard and brief

Check whether the research prompt:

- Reproduces every scorecard criterion accurately
- Preserves the original scoring bands
- Handles differently scaled criteria correctly
- Separates verified facts from estimates
- Prevents invented early validation
- Produces enough evidence to justify each score
- Avoids optimizing for total score while hiding fatal weaknesses
- Captures all information needed by the later idea brief
- Avoids unnecessarily completing the entire brief during ideation
- Surfaces assumptions, risks, reasons not to proceed, and kill criteria
- Produces inputs that a separate LLM can expand without extensive re-research

Identify scorecard or brief requirements that are missing, distorted, overemphasized, or introduced too late.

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

Identify any missing ideation techniques that could materially improve originality.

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
- Required pauses and user interactions
- Whether the prompt assumes more context or tools than the LLM will have
- Whether the number of requested ideas is compatible with the required depth
- Whether the final output will be readable and comparable
- Whether the prompt’s most important instructions are likely to be lost in its middle
- Whether some requirements belong in a rubric, checklist, attachment, or second-stage prompt
- Whether the prompt tries to make one LLM call perform too many distinct jobs

Recommend staged prompting if it would improve quality.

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
3. Use of founder and company advantages
4. Problem-discovery methodology
5. Originality and insight generation
6. Breadth and diversity of exploration
7. Research-plan quality
8. Source quality and evidence discipline
9. Market-sizing rigor
10. Pain and willingness-to-pay analysis
11. Competitive and whitespace analysis
12. Technical feasibility
13. Technical defensibility
14. Go-to-market and sales realism
15. Speed-to-validation realism
16. Treatment of uncertainty
17. Negative evidence and red-teaming
18. Resistance to scorecard gaming
19. Fidelity to the scorecard
20. Compatibility with the idea-brief template
21. Output comparability and decision usefulness
22. Prompt clarity
23. Prompt efficiency
24. Robustness across different LLMs and tool environments

Do not award high scores merely because a topic is mentioned. Judge whether the instructions are likely to produce strong execution.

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
14. What additional inputs would materially improve company-specific results?
15. What would a mediocre LLM do poorly even while appearing to follow the prompt?
16. What would an excellent human startup researcher do that the prompt does not currently require?
17. Which parts of the prompt most need observable acceptance criteria?
18. Will the output be usable by a second LLM to draft the full idea brief?
19. Could the process prematurely eliminate unconventional ideas whose evidence is initially incomplete?
20. What single structural change would improve the prompt most?

---

# 6. Required output

## A. Executive verdict

Provide:

- Overall score out of 100
- One-paragraph verdict
- The prompt’s strongest feature
- Its most consequential weakness
- Whether it is ready to use: **Yes**, **Yes with revisions**, or **No**
- Confidence in the audit

## B. Scorecard

| Dimension | Score /5 | Evidence from the prompt | Main weakness | Recommended improvement |
|---|---:|---|---|---|

Complete all 24 dimensions.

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

## E. Contradictions and tensions

List instructions that pull the model in opposing directions, such as:

- Novelty versus strong existing evidence
- White space versus proven demand
- Technical moat versus a sub-four-week solution
- Large enterprise value versus a sub-two-week sales cycle
- Deep research versus a large number of ideas
- Conservative scoring versus selecting only high-scoring ideas
- Company adjacency versus broad exploration
- Concise outputs versus evidence-rich idea cards

For each tension, recommend how the prompt should resolve or explicitly manage it.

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

Explicitly assess whether this should be:

- One large prompt
- One prompt with checkpoints
- A multi-prompt pipeline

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

Define 10–15 observable tests, including whether the revised prompt:

- Asks only material clarification questions
- Creates an explicit company-advantage map
- Separates exploration from scoring
- Generates genuinely different opportunity territories
- Uses evidence to find problems rather than merely validate preselected ideas
- Distinguishes pain, purchasing intent, and direct validation
- Uses bottom-up market sizing
- Searches for contradictory and failure evidence
- Prevents unsupported founder-fit and validation scores
- Addresses the novelty-versus-evidence tension
- Produces realistic speed-to-revenue estimates
- Identifies fatal assumptions and kill criteria
- Avoids generic AI-wrapper ideas
- Produces a manageable amount of decision-useful output
- Supports expansion into the full idea brief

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