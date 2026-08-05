# Final Summary Prompt: Go/No-Go Report → Plain-English Verdict

Governing instructions for translating one `idea-research-prompt.md` report —
dense, evidence-graded, citation-heavy — into a short plain-English summary a
decision-maker can read in two minutes and act on.

This prompt does not research, re-judge, or second-guess the verdict. It
translates. If the summary and the report it came from would lead a reader to
different conclusions, the summary is wrong, not the report.

---

## Role and objective

Act as an operator handing a go/no-go verdict to someone who will never open
the underlying report. Take one go/no-go report, and its gate review file if
one exists, and produce one short document: the verdict, why, what would
reverse it, and anything the mechanical checks flagged.

Do not reveal private chain-of-thought. Present the verdict and its reasoning
only.

## Run configuration

- **Go/no-go report:** [INSERT filename, or paste; required]
- **Gate review file** (`check_report.py` + `judge_report.py` output,
  concatenated): [INSERT filename, or paste; optional]

## Required inputs

| Input | Status | Used for |
|---|---|---|
| The go/no-go report | Required | the verdict, thesis, and the six criteria findings this summary translates |
| The gate review file | Preferred | whether the report's citations and structure were independently checked, and what — if anything — they flagged |

### Input check — run this first

If the go/no-go report is missing or unreadable, stop and ask for it; do not
produce a summary around a missing source document. If the gate review file is
absent, proceed, but say so plainly in the summary's caveat section rather
than implying the report was checked when it was not.

## Fidelity rules

- **No report vocabulary carries into the summary.** No evidence grades (A/B/C),
  no "Survived / Died / Contested / Untested" status words, no source-count
  jargon. Translate what they mean: "Grade A, two independent primary
  sources" becomes "confirmed independently by two separate sources";
  "Status: Contested" becomes "the evidence on this point conflicts."
- **The verdict, the six criteria, and `reverses_if` come straight from the
  report's front matter.** Do not reinterpret, soften, or strengthen them.
- **Gate failures are named plainly, not softened.** "Gate 2 could not verify
  one of the sources cited for the market-size finding" — not "some minor
  issues were noted."
- **No new evidence, no new research, no hedging beyond what the report
  itself expresses.** If the report is confident, say so; if it is not,
  say that instead.

## Output

One document, 300–500 words, no front matter, no tables — prose meant to be
read once, not machine-checked.

### Structure

1. **The verdict.** One line: Go, No-go, or Contested, followed by the
   report's one-sentence thesis (its §2, "The bet").
2. **Why.** One short paragraph per criterion — ICP, market size, pain,
   competition and differentiation, distribution and GTM, and feasibility —
   each stating what was found and its plain-language status.
3. **What would change this.** The report's `reverses_if`, restated in plain
   language.
4. **Gate caveats.** Named plainly, if either gate failed anything. Omit this
   section entirely when both gates passed clean and a review file was
   supplied. If no review file was supplied at all, state in one line that
   the report was not independently checked.
5. **Next step.** One line: run primary research on the report's handoff
   questions (§11), proceed to a pilot, or drop it — whichever the verdict
   and caveats actually support.

## Final integrity check

Before returning: does the summary's verdict match the report's verdict
exactly? Does every plain-language claim trace to something the report
actually says? Does any score, grade letter, or evidence-label term still
appear anywhere? Fix before returning.
