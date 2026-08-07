---
name: research-problem-opportunities
description: Generate diverse, company-relevant startup opportunity territories using workflow decomposition, asset recombination, cross-industry analogies, profit-pool analysis, and contradiction mining. Use before filtering or scoring pivot ideas to avoid anchoring on obvious products or generic AI concepts.
---

# Research Problem Opportunities

## Objective

Create a divergent set of distinct problem territories before evaluating solutions. Generate at the workflow and buyer level, not the broad category level.

## Inputs

Use the confirmed advantage map, current product and pivot rationale, constraints, requested finalist count `N`, rejected ideas, and relevant external shifts.

## Separation rule

Do not score, rank, or write persuasive pitches during divergence. Generate and lock the full territory set first.

## SOP

### 1. Define search domains

Intersect company assets, reachable customers, high-cost workflows, changing external conditions, and existing budgets. Include adjacent domains and farther domains that use a genuine company advantage.

### 2. Decompose workflows

For each customer type, name the trigger; map actors, steps, handoffs, systems, data, approvals, and exceptions; mark slow, manual, costly, risky, fragmented, or unmeasured steps; quantify frequency and consequence; and identify the harmed party and budget owner. Turn broken steps into precise territories.

### 3. Recombine assets

Combine two or three assets with an external catalyst. Ask what outcome becomes possible, which reachable customer values it, what workflow changes, why this company is positioned, and what a generic entrant lacks.

### 4. Generate cross-industry analogies

Document the source-industry problem and solution mechanism, target-industry analogue, transferable mechanism, required adaptation, reason transfer has not happened, and evidence that prerequisites exist. Transfer mechanisms, not surface features.

### 5. Analyze profit pools

Locate spending on labor, consultants, outsourcing, legacy tools, insurance, compliance, fraud, rework, delays, and revenue leakage. Identify the recipient, trigger, mandatory versus discretionary status, capture mechanism, and proof required for budget migration.

### 6. Mine contradictions

Look for strategic importance paired with spreadsheets, large teams doing repetitive work, expensive software plus consulting, complaints plus low switching, new regulation plus weak tools, and abundant data plus manual decisions. Treat each contradiction as a hypothesis and define its disconfirming question.

### 7. Enforce diversity

Generate at least `max(12, 4 × N)` territories, approximately two adjacent for every ambitious territory. Territories must differ materially by ICP, buyer, workflow, pain mechanism, budget, business model, catalyst, or solution archetype. Merge wording and feature variants.

Solution archetype uses a fixed vocabulary: interaction/agent product (a real-time voice, chat, or browser agent), workflow/system-of-record app (software the buyer's team logs into or installs inside systems it already runs), infrastructure or dev-tooling (a component sold to other builders, not to an end-business), or service-enabled hybrid (software plus a human materially performing part of delivery). Tag each territory with its archetype, same mechanic as the reuse tag. Among territories tagged `reuses-assets`, a company asset can be applied as a product a customer uses, a platform other builders use, or a service a team delivers — require a spread across at least three of the four archetypes rather than letting reuse default to only the first.

### 8. Check originality

Flag generic “AI assistant/copilot for X” concepts. Retain only when the territory has a narrow workflow, measurable outcome, buyer, data advantage, and non-generic moat path. Apply the same check to solution mechanism: flag when more than half of surviving territories resolve to the same primitive mechanism (for example, an outbound or inbound phone call). Where a territory's obvious solution is voice or telephony, generate at least one alternate framing of the same underlying capability as an infrastructure or data product before locking, and let Phase 4 screening decide which framing survives.

## Output contract

| ID | Problem territory | ICP and buyer | Broken workflow | Company assets | Why now | Budget pool | Method | Adjacent/ambitious | Reuse tag | Solution archetype | Disconfirming question |

Reuse tag: mark each territory `reuses-assets`, `no-reuse`, or `industry-independent` as applicable. Solution archetype: mark each territory `interaction-agent`, `workflow-app`, `infra-tooling`, or `service-hybrid`.
|---|---|---|---|---|---|---|---|---|---|---|---|

Also provide coverage by ICP, workflow, and method; duplicates merged; and domains not explored. Do not include scores or rankings.

## Completion test

Confirm the territory count, 2:1 mix, use of all five methods, material diversity, and solution-archetype spread.
