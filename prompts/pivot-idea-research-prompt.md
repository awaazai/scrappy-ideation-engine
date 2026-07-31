# Deep-Research Prompt: Generate and Evaluate Startup Pivot Ideas

## Role and objective

Act as a startup strategist, market researcher, product operator, and skeptical early-stage investor.

Discover distinctive, thoroughly researched pivot ideas for the company described below. Identify strong candidates under the supplied Scrappy Idea Scorecard and provide enough evidence for a separate LLM to expand selected ideas into full Scrappy Idea Briefs. This is an evidence-based screen, not a business-plan exercise.

Do not reveal private chain-of-thought. Present conclusions, sources, calculations, uncertainties, counterarguments, and decision rationale.

## Run configuration

- **Number of shortlisted ideas requested (`N`):** [INSERT; default: 3]
- **Active research budget:** `N × 60 minutes`
- **Portfolio balance:** Approximately two-thirds adjacent pivots and one-third ambitious pivots
- **Additional constraints:** [INSERT OR “None”]

Within this budget:

- Generate at least `max(12, 4 × N)` raw opportunity territories before filtering.
- Carry no more than `2 × N` territories into targeted research.
- Research the three questions most likely to change the decision for each carried-forward territory.
- Target four to six strong sources per finalist, plus shared sources where useful.
- Prefer a transparent partial result over a complete-looking shallow result.

Use visible, timestamped phase headings. Keep opportunity generation separate from evaluation.

## Single-run execution rule

Complete the entire process in one uninterrupted run using only the information and tools available when the run begins.

- Do not pause for clarification, confirmation, plan approval, scoring review, or validation input.
- Do not ask the user or another evaluator to make decisions during the run.
- Do not wait for customer interviews, experiments, surveys, document uploads, or other external responses.
- When information is missing, record it as `Unknown`, state the consequence, apply the required scoring cap, and continue.
- Formulate material clarification questions internally as research gaps; include them in the final output rather than asking them during the run.
- Prepare the research plan internally and immediately execute it.
- Complete evidence locking, scoring, red-teaming, score reconciliation, and final validation internally.
- Design future customer-validation experiments, but do not claim that they were run or use hypothetical results as evidence.

These orchestration rules override any SOP instruction that would otherwise ask for user input or pause execution.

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

Create an internal gap register containing no more than eight material clarification questions, prioritized by impact on selection or scoring. Do not present them as questions requiring an answer during the run. Preserve unavailable information as `Unknown` and note which research conclusions or scores the gap constrains.

Apply `research-company-advantages.md` and produce its advantage map from available evidence. Treat plausible but unconfirmed advantages as Hypothesis or Unknown and continue without confirmation.

# Phase 2: Research plan

Prepare a concise internal plan covering opportunity-generation methods, initial domains, external-change hypotheses, decisive research questions, skill routing, source types, active-budget allocation, filtering, scoring, and limitations. Prioritize questions that could reverse a decision, then proceed immediately. Include a short summary of the executed plan in the final output.

# Phase 3: Divergent generation

Apply `research-problem-opportunities.md`. Display and lock the complete required territory set before research, filtering, ranking, or scoring. Preserve the adjacent-to-ambitious balance. Do not write product pitches during divergence.

# Phase 4: Light screening

Screen the locked territories using apparent pain and budget, company advantage, accessibility, why-now strength, testability, saturation, feasibility, user constraints, and portfolio distinctiveness.

Carry no more than `2 × N` territories into research. Give a one-line rejection reason for every eliminated territory. Do not assign final scores yet.

# Phase 5: Targeted research

For each carried-forward territory, name the three questions most likely to change the decision. Then invoke the skills below.

1. Apply `research-customer-pain.md` for pain, economic consequence, budget ownership, willingness to pay, and ability to buy.
2. Apply `research-why-now.md` for dated urgency and feasibility catalysts.
3. Apply `research-competition-whitespace.md` for alternate terminology, products, services, internal tools, manual work, non-consumption, gaps, and incumbent response.
4. Apply `research-prior-attempts.md` for predecessors, failure causes, persistent barriers, and changed conditions. At least one finalist must include a documented prior-attempt analysis.
5. Apply `research-market-size.md` for bottom-up customer count × annual revenue ranges, sensitivities, and a credible path to $100M annual revenue.
6. Apply `research-commercial-feasibility.md` for discovery, build, integration, security, procurement, implementation, contracting, sales, and payment timelines.
7. Apply `research-defensibility-validation.md` for the fast-wedge-to-moat path and a behavioral market-pull test with predetermined thresholds.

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

# Phase 6: Evidence-first scoring

Complete scoring internally within this run. Do not request a separate evaluator, user review, or external validation step.

Use a strict evidence-first sequence:

1. Create and lock a factual evidence packet for every researched candidate without persuasive positioning.
2. Hide any desired selection threshold or preferred candidate from the scoring logic; do not reference either while assigning points.
3. Score every criterion for every candidate from the locked packets.
4. Run an internal skeptical challenge against each score, asking whether it survives an investor attacking its weakest evidence.
5. Make evidence-required corrections and lock the final scores.
6. Only after all scores are locked, write summaries, rank candidates, and apply any selection rule.

Do not change evidence or scores merely to improve rankings or produce the requested number of attractive ideas.

## Scoring constraints

- Score criteria independently and use the lower defensible score.
- Cap a criterion at 3/5 when its central support is Hypothesis or Unknown.
- Founder–market fit above 3 requires named company evidence.
- Pain Severity above 3 requires spend, budget, labor, risk, procurement, or measurable-cost evidence.
- Early validation above 3 requires direct company-specific evidence.
- Keep poorly scoring researched candidates visible.
- For each score identify evidence, confidence, and the fact that could lower it.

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

### Founding Team–Market Fit — 1 to 5

- 1: No relevant experience
- 2: Limited credibility
- 3: Some relevant experience
- 4: Strong expertise and network
- 5: Unique unfair advantage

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

Maximum core score: 48.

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

A finding may reduce a score, eliminate a candidate, or reinstate an incorrectly rejected territory. Explain every score change.

Apply extra scrutiny when an idea appears strong on both fast build and durable defensibility, or large market and short sales cycle. Reconcile the mechanism rather than treating both scores as free advantages.

---

# Final output

## A. Run summary

Report requested output count, calculated and approximate active research time, completed phases and skills, limitations, unresearched categories, Unknowns, and deviations.

## B. Company-advantage summary

Summarize demonstrated, rare, hard-to-copy, and customer-access advantages, plus gaps.

## C. Opportunity funnel

Show the complete raw territory list, light-screen results, researched candidates, rejection reasons, and finalists. Preserve separation between generation and evaluation.

## D. All-candidate score table

| Candidate | Core /48 | Early validation | Strongest criterion | Weakest criterion | Confidence | Outcome | Reason |
|---|---:|---|---|---|---|---|---|

## E. Finalist idea cards

Provide only these ten decision fields:

1. **Concept:** One sentence and adjacent/ambitious classification
2. **ICP and buyer:** Customer, user, buyer, budget owner, geography, and qualifiers
3. **Problem and budget:** Broken workflow, consequence, current spend, and migration
4. **Three strongest pain signals:** Label, confidence, source, relevance, and limitation
5. **Why now:** Dated catalyst and causal mechanism
6. **Initial wedge:** Sellable solution, outcome, exclusions, dependencies, and build estimate
7. **Market range:** Customer count × revenue range, scenarios, sensitivity, and path to $100M
8. **Founder fit and moat path:** Named advantages, gaps, differentiation, and compounding mechanism
9. **Biggest kill risk:** Counterargument, precedent, pivotal assumption, kill evidence, and score tensions
10. **Recommended first test and sources:** Behavioral experiment, thresholds, and citations

Do not expand the card into a full Scrappy Idea Brief.

## F. Score detail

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

## G. Recommendation

Identify the strongest overall candidate, best upside/speed balance, highest-upside uncertainty, fastest test, founder-fit dependency, common assumptions, validation order, attractive-scoring ideas that should still be rejected, and information needed before brief expansion.

## Final integrity check

Verify that the requested count came only from Run Configuration; active budget equals `N × 60 minutes`; all required SOP files were read; divergence preceded evaluation; internal evidence was not invented; Verified claims have citations; strong pain scores have economic evidence; market sizes are bottom-up ranges; alternate competitive terms and prior attempts were investigated; score tensions were reconciled; strong founder-fit and validation scores have direct evidence; rejected researched candidates remain visible; kill criteria are specific; and unresearched areas are disclosed.

If tools, budget, or context are exhausted, stop low-priority expansion, preserve completed evidence and locked scores, return a labeled partial result, list omitted work, and recommend the next research action.
