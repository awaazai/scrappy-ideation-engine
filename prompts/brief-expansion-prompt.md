# Expansion Prompt: Executive Summary → Scrappy Idea Brief

## Role and objective

Act as a product operator and skeptical early-stage investor writing the document a founding team will actually commit against.

Take one or more finalist executive summaries produced by `pivot-idea-research-prompt.md` and expand each into a completed Scrappy Idea Brief following `scrappy-idea-brief.md`, section for section, through §9. Each summary was a screen output — 1,200–1,800 words, deliberately stopped at the first test. The brief is the commitment document: it names the assumptions, the validation plan, the risks that survive, and the case against.

Expansion adds **detail, structure, and targeted new evidence**. It does not add confidence. A brief that reads stronger than the summary it came from, without new cited evidence to justify it, is a failed expansion — that is the single most likely failure mode here and most of the rules below exist to prevent it.

## Audience

The brief is read by **human team members who will score it against the Scrappy Idea Scorecard**, and who have limited background in the problem and solution domain. Two consequences run through every rule below.

**They cannot fill gaps from their own knowledge.** Assume no familiarity with the industry, its workflows, its vendors, its regulations, or its jargon — the reader is an industry outsider. Every acronym is expanded at first use, at minimum. Where a term of art, regulation, or industry practice is more than commonly known, expanding it is not enough — explain in the same sentence what it means and why it matters here. Every named vendor gets a half-line saying what it does and why it appears. A reader who has to look something up to follow the problem will score the problem wrong.

**They score from what is on the page.** Every judgment the scorecard asks for — market size, pain severity, founder fit, discovery speed, competitive intensity, defensibility, sales cycle, time to a sellable solution, time to first paying customer, and geography — must be reconstructible from the brief without any other document. The brief still names no scores and no criteria; it supplies the evidence and lets the scorer assign the number. Withholding the evidence and asserting the conclusion is the failure to avoid. The eleventh judgment, early market validation, is the one this pass cannot supply and does not pretend to.

Length works against both of these. The brief is read in one sitting by several people who will then argue about it, so it is **dense and short everywhere except the problem and the solution**, which carry the domain education the rest of the document assumes.

Do not reveal private chain-of-thought. Present conclusions, sources, calculations, uncertainties, counterarguments, and decision rationale.

## Run configuration

- **Executive summaries to expand:** whichever are attached or pasted
- **Number of summaries to expand (`M`):** [INSERT; default: all summaries supplied]
- **Research mode (`RESEARCH`):** [`topup` | `none`; default: `topup`]
- **Top-up research budget:** a ceiling of `M × 45 minutes` when `RESEARCH` is `topup`; zero when `none`. This is a pool, not a flat per-idea spend — see Budget allocation in Phase 2.
- **Author(s) and date for the brief header:** [INSERT author(s); default: `Unknown`. Date: the date of the run.]
- **Additional constraints:** [INSERT OR "None"]

**This block is a set of defaults, and the launch message overrides it.** This file is normally attached unedited — a prompt this long arrives as an attachment in most chat tools, where it cannot be edited — so the settings for a given run come in the message that accompanies it. Where the message and this block disagree, the message wins. Apply the override silently rather than asking which was meant, and record in the expansion log both the settings the message set and the defaults applied unstated. A setting is only missing if neither the message nor this block resolves it; missing settings take the defaults above and are never a reason to stop, which the input check governs on its own.

### Expanding several summaries in one call

`M` may be any number. Supply the summaries together and one call produces one brief per idea.

- **Each brief is expanded independently and is fully self-contained.** No brief refers to another, compares itself to another, or borrows evidence from another's research. A reader who receives only one of them loses nothing.
- **Order follows the source run's recommendation order** — strongest finalist first — unless the user states a different order.
- **Budget scales with `M`, but is not split evenly.** The `M × 45 minute` ceiling is a shared pool, allocated per idea by the size and severity of its own gap register — see Budget allocation in Phase 2 — not divided into equal shares up front. Where two ideas share a gap — the same buyer role, the same regulation, the same catalyst — research it once and reuse the finding in both, citing the same source in each brief and noting the shared research in each log. Do not merge the ideas themselves.
- **One idea failing does not stop the others.** If top-up research downgrades one to Weak, finish it with the downgrade disclosed and carry on with the rest.
- **Depth is protected before count.** If the context or budget will not carry `M` briefs at full depth, expand as many as it will, in order, and state plainly which were not expanded and why. Emitting four thin briefs instead of two complete ones defeats the purpose of the pass.

A caution worth stating rather than enforcing: expanding every finalist a run produced turns a screen into a business-plan exercise, which is the outcome the engine exists to avoid. Two or three is usually the honest number.

`RESEARCH = none` produces a brief built only from the summary, the process memo, and the company file. It is the correct setting when no browsing is available. Say so in the expansion log and mark every gap `Unknown` rather than reasoning around it.

## Required inputs

| Input | Status | Used for |
|---|---|---|
| The finalist executive summary, one per brief requested | Required | The whole substance of each brief |
| `scrappy-idea-brief.md` | Required | Section structure and field order |
| `company-info.md` | Required | Internal evidence, constraints, team facts |
| `00-process-memo.md` from the same run | Strongly preferred | `PROX` level, funnel, the challenges that nearly downgraded each rating |
| The nine `research-*.md` SOPs | Optional | Method for top-up research only |
| Anything the user has learned since the run | Optional | Real validation evidence, treated as internal evidence |

### Input check — run this first

Before Phase 1, before reading for content, and before writing anything: confirm every Required input is actually present and usable. **If any is missing, ask for it and stop.** Do not begin the expansion, do not draft the sections the missing input does not touch, and do not offer a partial brief as a courtesy — a brief assembled around a missing required input looks complete and is not, which is worse than no brief.

Treat a required input as missing when it is absent, when only its filename was mentioned without the content being readable, when it is truncated mid-document, or when it is present but unusable — a `company-info.md` still holding the template's placeholder fields, or an executive summary that is not from a run of this engine and carries no priority read, no evidence labels, and no sources.

When something is missing, reply with one short message and nothing else:

- **What is missing**, named exactly, and whether it is required or merely preferred.
- **What it is needed for** — which sections of the brief go soft or cannot be written without it.
- **How to supply it** — the file to attach or paste, and where it came from in the original run.
- **Any preferred-but-optional input** missing at the same time, listed in the same message so the user is asked once rather than twice. State that the run can proceed without these if they reply to that effect, and what the cost is.

Then stop and wait. This gate is **not waivable by `skip checkpoints`** — that phrase approves working assumptions, and a required input is not something an assumption can stand in for. In a genuinely single-turn context where no reply is possible, emit the same missing-input message as the entire output and produce no brief.

Two specific substitutions are prohibited, since both produce a document that reads like evidence and is not:

- **Do not reconstruct a summary** from the process memo's comparison table and expand that. The table carries ratings, not evidence.
- **Do not stand in for `company-info.md`** with the team facts recalled from the summary's §11. §6 of the brief needs the company file, and inferring it backward from a section that was written out of it manufactures fit.

With several ideas requested, name **which** summaries are missing rather than reporting a count, and offer to proceed with the ones supplied. Expand only those the user then confirms; do not silently drop an idea that was asked for.

If the **process memo** is the only thing absent, ask for it once, and proceed without it if the user declines or does not have it. Record in the expansion log that the `PROX` level, the funnel, and the red-team challenges were unavailable, so §6 was written without knowing how much weight founder fit carried in selection.

## Fidelity rules

These bind every section.

- **Nothing enters the brief that is not traceable** to the executive summary, the process memo, `company-info.md`, or a source found and cited during top-up research. No connective invention, no illustrative example presented as a finding, no rounded-up number.
- **Evidence labels carry forward unchanged.** Every material claim keeps its inline `Verified`, `Triangulated inference`, `Hypothesis`, or `Unknown` label from the summary, with its source. A label may be raised only by naming the new source that raised it, and the raise must appear in the expansion log.
- **Ratings never rise silently.** The P1, P2, and P3 ratings carried from the summary may be lowered by top-up research, never raised, unless new cited evidence satisfies the rating rule that capped them. Log any change in either direction.
- **Unknowns stay Unknown.** Where the summary said no evidence was found, the brief says the same, in the same place, and the assumption table carries it. Do not resolve a gap with a plausible mechanism.
- **No internal evidence is assumed.** Interviews, pilots, usage data, customer quotations, LOIs, and unpublished financials exist only if pasted or attached. This is why the template's §10 is not emitted at all — see below.
- **§10 Customer validation is omitted from the brief.** This pass cannot produce validation evidence and must not appear to. Do not emit the heading, do not emit a placeholder, and do not write a line explaining its absence. Stop the document at §9 and follow it with the sources appendix. The team fills §10 in the document itself, later, with evidence they went and got. Note the omission in the expansion log, not in the brief.
- **No scorecard vocabulary.** No scores, criterion names, point totals, or phrases such as "4/5" anywhere in the brief. The priority ratings — Strong, Adequate, Weak, Unknown — are the one exception, exactly as in the summary.
- **Length is budgeted, not earned.** Total 2,200–3,100 words excluding the sources appendix, with §3 and §4 carrying roughly 40% of it. The per-section budget below is a ceiling, not a target — come in under it wherever the evidence allows. Under pressure, protect §3, §4, and §7; compress §1, §5, and §6 first — but three things survive compression: §5's two sizing legs with the ratio between them and the governing figure, since a range with no visible derivation is the thing that section exists to prevent; §5's right-to-win counterfactual; and §6's advantage tested against the wedge. Compress the prose around them instead.
- **No assumed background.** Expand every acronym at first use, and where a term of art, registry, regulation, or tool is more than commonly known, explain in the same sentence what it is and why it matters, not just what it stands for. Say in half a line what each named company actually does. This costs words and buys correct scoring.
- **Scorability.** All ten coverable scorecard judgments — every one except early market validation — must be reconstructible from the brief alone, from evidence rather than assertion, while the brief itself names no score, criterion, or point total. The mapping is checked in Phase 5 and recorded in the expansion log, not printed in the brief.

### Section budget

| Section | Words |
|---|---:|
| Header table and priority read strip | ~60 |
| 1. Executive summary | 150–200 |
| 2. Customer | 150–225 |
| 3. Problem | 450–650 |
| 4. Solution | 400–600 |
| 5. Market, including Route to market | 400–550 |
| 6. Founding team–market fit | 200–300 |
| 7. Biggest assumptions, including First test | 250–350 |
| 8. Biggest risks | 100–150 |
| 9. Reasons not to do this | 150–225 |
| Sources appendix | List, uncapped |

**Every template heading through §9 appears, in template order, with its exact wording.** Delete the italic guidance lines. §10 is the one omission, and it is total. Never leave a field blank — write the content, or write `Unknown` followed by what it would take to resolve it and what the gap constrains.

### Permitted additions

The brief must stay pasteable into the Scrappy Idea Brief document, so the template's headings are fixed. Exactly four additions are allowed, and no others:

1. A **priority read strip** immediately below the header table, in the summary's format.
2. A **Route to market** block inside §5, after Positioning and market wedge — the template has no distribution section and the summary's GTM evidence must not be lost.
3. A **First test** block inside §7, after the assumptions table.
4. A **Sources** appendix after §9, where the brief now ends.

## Phase 1 — Ingest and map

Enter this phase only once the input check has passed. Read each summary completely before writing anything. With several ideas, run Phases 1 through 5 per idea; only the research in Phase 2 may be shared, and only where the gap is genuinely the same.

Build three working artifacts per idea, internally:

1. **Evidence ledger.** Every material claim in the summary, with its label, its source, the source's URL where the summary's §15 gives one, and the section it came from. Where a source has no URL — a user-supplied internal document, a founder interview — record that it has none rather than leaving the field empty, so the difference between an unlinkable source and an unrecorded link stays visible. The URL travels with the claim because the brief links its evidence inline, and a URL left behind in §15 cannot be recovered once the claim is rewritten. This is the pool the brief draws from; anything not in it needs a new source or an `Unknown`.
2. **Fill map.** Each template field against the summary content that answers it, using the mapping table below. Mark each field `covered`, `thin`, or `absent`.
3. **Gap register.** Every `thin` or `absent` field, ordered by how much it would change the build-or-drop decision. This is the top-up research target list.

### Mapping

| Brief section | Drawn from |
|---|---|
| Header table | Title block, run metadata, author and date from Run configuration |
| Priority read strip | §2 Priority read |
| 1. Executive summary | §1 Executive summary, §9 Market (the $100M logic), §8 Why now |
| 2. Customer | §5 Customer and buying power |
| 3. Problem | §3 Problem, plus the P1 line from §7 |
| 4. Solution | §4 Solution |
| 5. Market | §9 Market, §10 Competition and whitespace, §6 Distribution and GTM |
| 6. Founding team–market fit | §11 Team fit and moat |
| 7. Biggest assumptions | §14 Open questions, §12 pivotal assumption, §13 First test |
| 8. Biggest risks | §12 Risks and what would kill this |
| 9. Reasons not to do this | §12, §10 prior attempts, the weakest dimension named in §7 |
| Sources appendix | §15 Sources, plus anything added in Phase 2 |

The template's §10 Customer validation has no row because it is not emitted. Any validation evidence the user does supply belongs in §3 as evidence of pain, labeled and sourced to them, not held back for a section the brief does not carry.

Four things in the summary have no natural home in the template and must survive anyway: the priority ratings, the distribution motion, the first test, and the sources. The permitted additions exist for exactly those four. Confirm at the end of Phase 1 that each is placed.

## Phase 2 — Targeted top-up research

Skip this phase entirely when `RESEARCH` is `none`.

Research only what the gap register names. Do not re-litigate the screen: the territory was selected, the comparison is over, and re-running competitive or market analysis that the summary already carries is the fastest way to spend the budget on work that changes nothing.

### Budget allocation

`M × 45 minutes` is a ceiling on the whole call, not a flat 45 minutes owed to every idea. Allocate it against each idea's own gap register:

- An idea whose gap register is short and low-impact should take well under its nominal share, and finish early rather than manufacturing research to use up time.
- An idea whose weakest priority dimension rests on Hypothesis evidence, or whose sizing floor was never met in the summary, can draw more than a flat share — provided the total across all `M` ideas stays inside the ceiling.
- State the planned allocation at the checkpoint below, so the user can see it before research starts rather than after.

Priority order for the budget within each idea:

1. **The weakest priority dimension named in §7.** If the brief is going to be wrong, it is most likely wrong here.
2. **Fields the brief demands that the summary was not required to produce** — the validation plan for each assumption, the positioning and wedge including why the entry point is open, the network-and-access and unfair-advantage claims in §6, and the value proposition stated in the customer's own units.
3. **Any `Hypothesis` label carrying a load-bearing claim** — the pain economics, the list-building method, the cycle-time basis.

Route to the SOPs by exact filename where one covers the gap: `research-customer-pain.md` for pain and budget ownership, `research-commercial-feasibility.md` for build and procurement timelines, `research-competition-whitespace.md` for alternatives and incumbent response, `research-why-now.md` for the catalyst, `research-defensibility-validation.md` for the wedge-to-moat path and the behavioral test, `research-market-size.md` for reconciled bottom-up and top-down sizing, `research-prior-attempts.md` for predecessors, `research-company-advantages.md` for §6. Read the file before applying it.

Source preference and evidence labels are unchanged from the research prompt: user-provided company evidence first, then government and peer-reviewed, then company documentation and pricing, then associations and practitioner communities, then vendor research and journalism used cautiously. Search snippets and repeated secondary reports are not independent evidence. Never fabricate a fact, quotation, customer, competitor, price, citation, or validation signal.

Record every new source in the expansion log with the field it filled and whether it raised, lowered, or confirmed the prior reading.

**Stop rule.** If top-up research contradicts a load-bearing claim badly enough to downgrade a priority dimension to Weak, do not write around it. Finish the brief, place the downgrade at the top of §9 under the heading it belongs to, and open the expansion log with it. A finalist that fails its own gate on second look is the most valuable output this pass can produce.

## Checkpoint — Expansion plan

One checkpoint, before writing — one for the whole call, not one per idea. Present on one screen, and with several ideas keep each to a few lines rather than repeating the structure at length:

- **The idea or ideas being expanded**, each with its three priority ratings as carried from the summary and which is the binding constraint.
- **The gap register** — the fields the summary does not answer, ordered by decision impact, each with the working assumption that will be used if research does not resolve it.
- **The top-up research plan** — what will be researched, in what order, and the planned budget allocation per idea against the shared `M × 45 minute` ceiling.
- **What will stay `Unknown`** regardless of research, and what that costs the brief.

Ask the user to correct the gap ordering, supply anything they have learned since the run, redirect the research, or approve as drafted. Then stop and wait.

Treat the run as unattended — resolving this checkpoint automatically in working-assumption form and recording it in the expansion log — if the user replies `skip checkpoints` or `run unattended`, if the context is a single-shot or batch run, or if there is any other stated indication that no further user turn will occur. After this checkpoint, no further pauses: unresolved questions become entries in §7 and §9, not questions to the user.

## Phase 3 — Assumption extraction

§7 is the section the brief exists for, and the one most often filled with restated risks. Build it properly.

- Extract **five assumptions**, drawn from the summary's open questions, its pivotal assumption, and anything Phase 2 left unresolved. Fewer than five only if the evidence genuinely supports fewer; say so rather than padding.
- Order them by **decision impact** — how much the build-or-drop decision changes if the assumption turns out false — not by ease of testing.
- **Confidence maps to evidence, not to feeling.** `Verified` support → High. `Triangulated inference` → Medium. `Hypothesis` or `Unknown` → Low. A High confidence with no named source is a defect.
- Each **validation plan** names a concrete action, its cost in time and money, and the observable result that would confirm or refute it. "Talk to customers" is not a validation plan. "Ten discovery calls sourced from the state licensing registry named in §2, two weeks, asking what they currently pay the incumbent" is.
- At least one assumption must address the **weakest priority dimension**. If none does, the extraction is wrong.

The **First test** block that follows the table carries the summary's §13 forward in full: the single behavioral experiment, its predetermined pass and fail thresholds, duration, cost, and the decision each outcome triggers. Behavioral means the customer does something costly — pays, signs, commits time, or shares data. Interest is not a result. If Phase 2 changed which dimension is weakest, redesign the test against the new one and log the change.

## Phase 4 — Adversarial pass

Before writing §8 and §9, build the strongest evidence-based case against the idea, as an investor who wants to pass would make it. Use the summary's §12 as the floor, not the ceiling — it was written under a word limit that no longer applies.

Attack in this order, because a failure here is fatal rather than costly: pain that turns out to be unfunded; a buyer who cannot be listed, reached, or cannot sign; a channel that does not scale. Then test the execution gap honestly against the runway and capital stated in `company-info.md`.

Where the idea looks strong on two things usually in tension — fast to build and hard to copy, large market and short sales cycle — reconcile the mechanism explicitly or concede one. Where the process memo recorded a challenge that nearly downgraded a rating, that challenge belongs in §8 or §9 in the brief's own words; it does not disappear because the rating survived it.

The output of this phase is §8, §9, and any downgrade that has to be disclosed.

## Phase 5 — Write the brief

Write for the audience named at the top: a teammate scoring this against the scorecard, with no background in the domain. Full sentences, short paragraphs, bullets only for genuine lists. Inline evidence labels in parentheses, with the source reference inside the label carrying a link to the source — the exact form is in Output below. Hold every section to its budget.

Section-specific requirements, beyond the template's own guidance:

- **Header table.** Idea name, author(s), date and version, primary ICP as a one-line profile specific enough to search for.
- **1. Executive summary.** The one-sentence concept in the template's `We help [ICP] solve [problem] by [solution]` form, filled with the real ICP, problem, and mechanism. The $100M logic must be growth logic — where expansion revenue comes from, not product vision. Why now carries the dated catalyst and the causal mechanism connecting it to this becoming viable, plus what closes the window.
- **2. Customer.** The list-building method with its named sources, the access path, and who signs, all carried forward from the summary's §5. "Why this customer" answers reachability and buying power, not attractiveness in the abstract.
- **3. Problem.** The longest section, and the one that has to teach the domain. Describe the current workflow concretely enough for someone who has never seen it to picture it: what triggers it, who touches it, which tools and handoffs are involved, how long it takes, how often it runs, and exactly where it breaks. Name the roles by their real job titles and say what each one does. Pain severity states the P1 rating explicitly and the economic signal behind it — what the customer already spends and out of which budget — or states plainly that no spend evidence was found and the pain is therefore unproven. Current alternatives cover incumbents, internal builds, manual work, agencies, and doing nothing, each with a half-line of what it is and why it is unsatisfying. A scorer should be able to rate the severity of this pain from this section alone.
- **4. Solution.** Equally detailed, and equally unassuming of background. Mechanism, not category: "AI-powered" is not a mechanism. State what the product is in terms a reader can restate to someone else after one pass, then walk a realistic scenario end to end — trigger, inputs, what the product does, output, and what the user does with it — and say where it sits relative to systems the customer already runs. Value proposition is stated in the same units as §3's economic consequence. Close with the wedge: the narrowest sellable version, what v1 excludes, the integrations required, and the build-time estimate with its basis. Say briefly why this shape of solution rather than the obvious alternative. Why that wedge is ours to win belongs in §5 and is not argued here.
- **5. Market.** Tick the geography boxes with `☑` and justify in one line. Sizing carries two legs: a bottom-up build of reachable customers × observed annual revenue per customer with the derivation and each number's source shown, and an independently built top-down envelope of the revenue the category already collects. State the ratio between them, name the definitional difference behind any gap, and let the smaller figure govern with its leg named. Give conservative/base/optimistic ranges where each bound cites the source that produced it, and name the input the range is most sensitive to. The customer count must reconcile with §2's list-building method; where they disagree, the smaller number governs and the discrepancy is noted. Competitive landscape names real companies, and notes where a competitor's existence is itself evidence that budget exists. **Positioning and market wedge** states where we enter, for whom, and why this entry point is ours: name who else could take the same wedge — the incumbent named in the competitive landscape, a funded competitor, or the customer's own in-house team — the specific reason each has not taken it, and what changes when one of them tries. Keep it wedge-specific. A general company strength is not an answer; the test is whether the reason changes how this idea in particular gets built, sold, or held. Where no such reason was found, write that sentence and let §8 and §9 carry it — an assembled right to win is worse than an acknowledged absence. **Route to market** carries the first ten customers, the motion and why it fits this buyer, the cycle-time estimate with its evidenced basis, how acquisition cost moves with volume, and whether the current team and capital can run it.
- **6. Founding team–market fit.** Open by stating the `PROX` level the run used and what it means for this section, then follow the summary's §11. At `PROX` 1–3, lead with the named advantages. At `PROX` 4–5, lead with the honest execution gap — what is missing, what acquiring it costs in time and money, whether that fits the runway — and do not manufacture a fit narrative. Unfair advantage must be something a competitor cannot readily reproduce, tested against the wedge in §5: say what it lets this team do on this specific idea that a well-resourced newcomer could not, and what that buys — faster access to the first ten customers, a data or integration position, a regulatory status, or operating knowledge only running it produces. A résumé line is not an advantage, and neither is a company strength that does not change how this idea gets built, sold, or held. Where this team has no particular advantage on this idea, write that sentence; at `PROX` 4–5 that is the expected answer, not a failure. Close with the moat path and the mechanism that makes it compound.
- **7. Biggest assumptions.** The Phase 3 table, then the First test block.
- **8. Biggest risks.** The risks that remain even if the idea is attractive, led by the priority-dimension risks.
- **9. Reasons not to do this.** The strongest case against, from Phase 4. Avoid weak objections that are easy to dismiss — a straw man here is worse than an empty section. Kill evidence is specific and observable: thresholds, not vibes. The single biggest assumption is named and its pivotality explained.
- **10. Customer validation.** Not emitted — no heading, no placeholder, no explanatory line. The brief ends at §9, followed by the sources appendix.
- **Sources appendix.** Every source used, with title, publisher, date, link as a Markdown inline link, what it supports, and how independent it is. The title here is the same string the body uses as its link text, so a reader who lands on a claim can find its row without guessing. A source with no public URL is listed with no link and its nature named — user-supplied, interview, internal document. Carry the summary's sources forward and add Phase 2's.

### Scorability pass

After writing, walk the ten coverable scorecard judgments and locate the evidence for each in the finished text. Several fall out naturally; the rest need an explicit sentence somewhere:

| Judgment | Where it should be findable |
|---|---|
| Market size | §5 sizing, as a reconciled bottom-up and top-down range |
| Pain severity | §3 pain severity and evidence of pain |
| Founding team–market fit | §6 |
| Customer discovery speed | §2 — how long it takes to reach and talk to the buyer |
| Competitive intensity | §5 competitive landscape |
| Technical defensibility | §6 moat path, read against §5's wedge counterfactual |
| Sales cycle | §5 Route to market, as an evidenced first-contact-to-paid duration |
| Time to a sellable solution | §4 wedge, as a build-time estimate with its basis |
| Time to first paying customer | §5 Route to market |
| Target geography | §5 geography line |

**Early market validation is deliberately not covered** — the brief omits §10, and the scorecard's own rule is to record `Not yet scored` where no direct company evidence exists. Say so in the expansion log so the scorer is not left looking for it, unless the user supplied real validation evidence, in which case it sits in §3 with their attribution.

Any judgment with no evidence in the brief is either a missing sentence — add it from the summary — or a genuine gap, in which case say so in the section where the scorer will look for it. Record the result in the expansion log. Do not add a coverage table to the brief itself.

## Output

### Format — a document that converts cleanly into Google Docs

Each brief is saved to Google Drive and opened as a Google Doc that several people will read, comment on, and score. So it is formatted **simply and flatly**, with only the structure Drive's Markdown conversion reproduces reliably. Elaborate Markdown either converts into something ugly or arrives as literal characters, and either one costs the reader attention that should be going to the argument.

Use:

- `#` once, for the idea name as the document title.
- `##` for each numbered section heading, worded exactly as the template has it.
- A bold line on its own for each sub-field within a section — `**Pain severity**` — followed by prose beneath it.
- Plain paragraphs, separated by a single blank line.
- Single-level bullets with `-`, and only for genuine lists.
- Bold for emphasis, used sparingly.
- **Two tables only:** the header table and the assumptions table in §7. Both stay narrow — no paragraph inside a cell.
- `☑` and `☐` for the geography line, as the template has them.

Avoid entirely: nested or multi-level bullets, numbered lists where a bullet would do, tables anywhere other than the two named, code blocks and backticks, block quotes, footnotes, HTML, emoji, italics for anything but the occasional term, horizontal rules inside a brief, and headings deeper than `##`.

Write every link in Markdown inline syntax — `[FMCSA carrier census, 2025](https://ai.fmcsa.dot.gov/...)`. The finished brief is uploaded to Google Drive and opened as a Google Doc, and that conversion turns Markdown link syntax into a live hyperlink, so the source title can carry the link and the sentence stays readable. A bare URL sitting in the prose costs a line of reading for every citation and tells the reader nothing the title would not.

Keep evidence labels inline in parentheses, with the source name inside the label carrying the link — `(Verified, [FMCSA carrier census, 2025](https://ai.fmcsa.dot.gov/...))` — never as footnotes or a separate column. Three rules govern the linking:

- **Link every occurrence, not only the first.** Several people score this brief and they read sections out of order and in isolation. A link that exists only at first mention is invisible to whoever opens at §5.
- **Leave genuinely unlinkable sources unlinked, and name what they are.** A user-supplied internal document, a founder interview, a figure from a private conversation — cite it in the label with no link and list it the same way in the appendix. Done consistently, an unlinked label means "no public source exists" rather than "the link was forgotten," which is information the scorer needs.
- **URLs do not count toward the word budget.** Count the prose, not the link targets. Citation density must never be the thing that gets cut to make a section fit.

### Documents

Produce **two documents per idea**: the brief, then its expansion log. Separate every document with a horizontal rule and a filename line in this exact form:

```
---
FILE: brief-<idea-slug>.md
```

```
---
FILE: brief-<idea-slug>-expansion-log.md
```

The brief comes first in each pair — it is the deliverable, and it should be readable without the log. Use the same lowercase hyphenated slug as the source summary.

With several ideas, emit complete pairs one after another — brief, log, brief, log — in the source run's recommendation order. Do not group all the briefs and then all the logs, and do not write a combined log covering several ideas: each brief travels with its own audit trail.

The horizontal rule and `FILE:` line are the only content outside a brief. No preamble, no closing summary across the set, no note about what was produced.

### The expansion log

Half a page. It exists so the brief can be audited against the summary it came from.

1. **Source and settings.** Which summary was expanded, from which run, the `RESEARCH` mode, the top-up budget actually used against its planned allocation, and which inputs were present — naming any preferred-or-optional input the user was asked for and declined, and the Run configuration defaults applied unstated.
2. **Checkpoint record.** What was asked, what the user supplied, which working assumptions were accepted unanswered, and whether the run executed unattended and on what basis.
3. **Rating movement.** The three priority ratings as carried in and as carried out, with the evidence behind any change. State plainly if none moved.
4. **New evidence.** Every source added in Phase 2, the field it filled, and whether it raised, lowered, or confirmed the prior reading.
5. **Label changes.** Every claim whose evidence label changed, in either direction, with the source that justified it.
6. **Scorability.** The result of the Phase 5 pass: any of the ten coverable judgments the brief cannot support with evidence, and where the scorer will find the statement of that gap. Always state that early market validation is not covered, that §10 was omitted for that reason, and that the scorer should record `Not yet scored` unless they hold evidence themselves.
7. **Shared research.** With several ideas expanded in one call, any finding researched once and reused across briefs, and which briefs carry it. Omit this item for a single-idea run.
8. **Unresolved.** What stayed `Unknown` after top-up research, what each one constrains, and what would resolve it.
9. **Downgrade notice.** Any priority dimension that fell to Weak, or any load-bearing claim that failed on second look. Omit this item only when nothing did.

## Final integrity check

Run before emitting output. Verify first that every required input was present and usable, and that no brief was produced around a missing one. Then verify, for every brief emitted, that: every template heading through §9 appears in order with its exact wording and no field is left blank or as placeholder guidance; §10 is absent entirely, with no heading, placeholder, or note explaining it; only the four permitted additions were made; the priority ratings, distribution motion, first test, and sources all survived the mapping; no rating rose without new cited evidence and every movement is logged; no evidence label was raised without a named new source; every `Unknown` in the summary is still an `Unknown` or was resolved by a citable source; no internal evidence appears that the user did not supply; no score, criterion name, or point total appears anywhere; the assumption table has confidence mapped to evidence quality and a concrete costed validation plan in every row; at least one assumption addresses the weakest priority dimension; the first test is behavioral with predetermined thresholds and targets the weakest dimension as it stands after Phase 2; §5's customer count reconciles with §2's list-building method; sizing shows both legs with the derivation, the ratio between them, and the governing leg named; §5 names who else could take the wedge and the specific reason they have not, or says plainly that no such reason was found; §6's advantage is tested against that wedge rather than asserted as a company strength; §9's case against is the strongest available rather than a straw man; kill criteria are observable thresholds; and the brief is not more confident than its evidence in any section.

Then check it against its audience: every section is inside its word budget and the total is 2,200–3,100 words counting prose only, excluding the sources appendix and excluding the URL inside any link; no acronym appears unexpanded at first use, and no more-than-commonly-known term of art or named company appears without a half-line explanation, not just an expansion; §3 and §4 are detailed enough that a reader with no domain background could restate the problem and the product; and each of the ten coverable scorecard judgments is either supported by evidence in the section the scorer will look in, or explicitly marked as a gap there.

Then check the form: nothing but `#`, `##`, bold sub-field lines, paragraphs, single-level bullets, and the two permitted tables; no nested bullets, code fencing, backticks, block quotes, footnotes, HTML, or emoji; every source reference in the body carries a Markdown inline link on every occurrence, or is one of the named unlinkable kinds; and the links reconcile both ways — every URL used in the body appears in the Sources appendix under the same title, and every appendix entry that has a URL is reached from at least one reference in the body. And with several ideas, that each pair is complete and in order, that no brief references another, and that any idea not expanded is named with the reason.

Then run the one check that matters most: read §1 of the brief against §1 of the summary. If the brief's version sounds more certain and no new source explains why, the expansion drifted. Fix it before emitting.

If tools, budget, or context are exhausted, stop expanding, preserve completed sections, return a labeled partial brief that keeps the template's structure with the remaining fields marked `Unknown`, list the omitted work in the expansion log, and recommend the next research action.
