---
name: research-market-size
description: Size a startup opportunity from a sourced bottom-up build and an independent top-down revenue envelope, reconciled against each other. Use when estimating serviceable markets, testing a path to $100M revenue, or scoring market size without relying on illustrative scenarios or promotional TAM reports.
---

# Research Market Size

## Objective

Produce an estimate a skeptic can re-derive from named sources. Build two independent legs — a bottom-up build from counted customers and observed prices, and a top-down envelope from revenue the category actually collects — then reconcile them and let the smaller govern.

## Core distinction

An illustrative scenario is not a market estimate. A figure is admissible only with a retrieval path: dataset, table, vintage, filter, or document. An assumed firm count and an assumed contract value are `Unknown`, not inputs.

Neither leg is credible alone. Bottom-up drifts high because filters are generous and prices are guessed; top-down drifts high because report definitions are broad and often vendor-funded. The reconciliation between them is the deliverable.

## SOP

### 1. Define the paid unit and counting frame

Specify product, ICP filters, buyer, geography, use case, initial wedge, expansion market, revenue model, and the unit that gets billed — seat, site, transaction, asset, case, vehicle, or claim. Write the frame as one countable sentence: *`<geography>` `<entity type>` with `<filter>` and `<filter>`, billed per `<unit>`.* If it cannot be written that way it cannot be counted; record `Unknown` and stop here.

### 2. Find the census before estimating anything

Every countable entity type is already counted by someone — its regulator, licensor, payer, statistical agency, or trade body. Locate that source first.

| Entity type | Where the count already exists |
|---|---|
| Any business by industry and size band | US Census SUSB and County Business Patterns; BLS QCEW; Eurostat SBS; ONS UK Business Counts on Nomis; MCA, Udyam, and GST registration counts in India |
| Licensed professionals and firms | State and national licensing registers; CMS NPPES for US healthcare providers |
| Regulated financial entities | FDIC BankFind, NCUA, SEC Form ADV via IAPD, FINRA, NMLS, HMDA, FCA Register, RBI/SEBI/IRDAI publications |
| Physical operators, fleets, sites | FMCSA carrier census, FAA registry, USDA Census of Agriculture, EIA, state facility registers |
| Public-sector buyers | USASpending and FPDS, SAM.gov, TED, Contracts Finder, state and municipal procurement portals |
| Institutions | NCES IPEDS and Common Core of Data, and their non-US equivalents |
| Software installed base | Marketplace listings with install or review counts, partner directories, technology-detection datasets |
| Chains and franchises | Franchise Disclosure Document Item 20 outlet counts |

Where the table does not cover the entity, name its regulator, licensor, payer, accreditor, or association and look for that body's register, membership list, or published statistics before falling back on anything weaker. Record the retrieval path for whatever source is used.

### 3. Build the counting funnel

Start from the published universe and apply each ICP filter as its own line, showing the count after it and the source of the filter rate.

| Step | Filter applied | Count remaining | Source of the filter rate | Evidence status |
|---|---|---:|---|---|

No filter without a source or an explicitly stated inferred rate. Explain any single step that removes more than an order of magnitude. Deduplicate entities counted in two frames — establishments against firms, branches against institutions, subsidiaries against groups. Reconcile the final count against the target-account method built for buyer-accessibility research; where they disagree, the smaller governs and the output says which method produced it.

### 4. Build the price book

Collect at least five observed price points before proposing any revenue per customer. Best sources first:

1. Government contract awards and catalog prices — USASpending and FPDS, GSA schedules, TED, Contracts Finder, state portals — which name the buyer, the scope, and the amount actually paid.
2. Published pricing pages, current and archived, with what each tier includes.
3. Revenue per customer derived from filings: disclosed revenue or segment revenue divided by a disclosed customer count in a 10-K, S-1, or filed UK accounts.
4. Marketplace and app-store listing prices; review-site and procurement-benchmark price fields.
5. Labor-substitution rates where the product displaces work rather than software — BLS OES wages, staffing and BPO rate cards, agency retainers.

| Price point | Vendor or contract | Buyer size and scope | Amount and billing unit | Year and currency | Evidence status |
|---|---|---|---:|---|---|

Normalize to annual revenue per customer in one currency and vintage, stating the conversion and any inflation adjustment. Keep list price and paid price separate where both exist, and keep price, seats, usage, and take rate separate. Use the observed low, median, and high as the range. With fewer than three observed points, mark revenue per customer `Hypothesis` and apply the cap in step 12.

### 5. Build the bottom-up leg by segment

Split the counted universe into at least two segments where price plausibly differs — size band, regulatory tier, or geography — and compute `count × annual revenue per customer` for each from the step 3 and step 4 figures. One blended count multiplied by one blended price is not admissible.

### 6. Build the top-down envelope independently

Do not derive this leg from step 5.

- **Supply side, preferred.** Sum the realized revenue of every identifiable vendor serving this job: segment revenue in filings, filed accounts, disclosed ARR, and contract award totals. This is money that has actually changed hands for this job, which makes it the most defensible ceiling available.
- **Buyer side.** Published industry revenue or payroll for the same NAICS or NACE code — Economic Census, Service Annual Survey, Eurostat turnover, ONS Annual Business Survey — multiplied by an evidenced share-of-revenue benchmark for the budget line in question.
- **Analyst and vendor reports.** Admissible only when the report states its own definition, base year, geography, and method; record all four. Never average two reports, never treat a forecast CAGR as evidence, and never let a report be the only top-down input.

### 7. Reconcile the two legs

State the bottom-up total, the top-down envelope, and the ratio between them. Explain the gap by naming the specific definitional difference — geography, entity type, scope of spend, list versus paid price, or replacement versus incremental spend. The smaller figure governs, and the output names the leg that produced it. A bottom-up total above the supply-side envelope is a defect to locate in the funnel or the price book, not a finding to report.

### 8. Build scenarios from cited bounds

Low, base, and high each name the input that moved and the source of its bound — the funnel count under strict versus loose filters, the observed low, median, and high price. Multipliers chosen for effect — halving, doubling, "conservatively assume" — are not scenarios and are not permitted.

### 9. Separate market layers

Give the initial reachable segment, serviceable market, broader addressable market, and expansion markets, each computed from the same funnel and price book rather than asserted, with the specific unlock each one requires: approval, integration, language, channel, or new segment.

### 10. Test the $100M path against observed penetration

State the combination of segment counts, revenue per customer, mix, and geography that reaches $100M, and the share of the counted universe it requires. Test that share against the penetration a named comparable actually achieved — its disclosed customer count over the same universe, at a stated year. If the required share exceeds every comparable's achieved share, say so and treat the path as unproven. Check acquisition, delivery, retention, and support load at that customer count.

### 11. Run the swing test

Recompute the base case with each input at its cited low and high bound. Rank the inputs by the size of the swing, and report the two largest with what would resolve them. Cover counting error, price uncertainty, overlap, adoption constraint, and geographic comparability.

### 12. Score conservatively

Score the reconciled governing figure, never the optimistic leg. Cap at 3 when the customer count rests on no named source, when fewer than three observed price points exist, or when the two legs were not reconciled. Cap at 4 when either leg is `Hypothesis` throughout. A large report figure never raises the score.

### 13. Bound the effort

The minimum admissible sizing is one sourced counting funnel, three observed price points, one supply-side envelope, and the reconciliation. Complete that before anything else.

If the census cannot be found from step 2 plus the entity's own regulator or association, or if fewer than three price points exist after checking contract records, pricing pages, and one filings-derived figure, stop: record the queries actually run, mark the input `Unknown`, apply the cap, and report the gap rather than completing steps 5 to 11. Do not fill a gap with an illustrative figure.

## Output contract

Provide the paid unit and counting frame, the counting funnel, the price book, the segment build, the top-down envelope with its method named, the reconciliation and which leg governs, market layers, the $100M path with its required share and the comparable it was tested against, the swing test, sources with retrieval paths, score, and downside trigger.

| Case | Qualified customers (funnel step) | Annual revenue/customer (price-book basis) | Bottom-up annual revenue | Top-down envelope | Governing figure and leg | Evidence status (Verified / Triangulated inference / Hypothesis / Unknown) |
|---|---:|---:|---:|---:|---|---|

## Completion test

Confirm a reader can re-derive every figure without redoing the research: each count traces to a dataset with a retrieval path, each price to an observed transaction or published price, both legs are stated with their ratio and the governing leg named, and each scenario bound cites the source that produced it. Any figure that fails this trace is reported as `Unknown` rather than estimated.
