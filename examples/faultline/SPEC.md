# Faultline | Product requirements and engineering brief
Decision edition · 18 December 2026 · Best Document Intelligence

## Choice
Scores are engineering judgments out of 25 per published criterion, equally weighted here. The organiser gives long context tie-breaking priority. No winning probability is implied.

| Candidate | Long context | Execution | Use | Originality | Total |
|---|---:|---:|---:|---:|---:|
| Hidden dependencies across supplier portfolios | 24 | 22 | 24 | 23 | 93 |
| Acquisition obligations across a data room | 23 | 19 | 24 | 20 | 86 |
| Scientific correction audit | 21 | 23 | 20 | 19 | 83 |
| Agent payment dispute | 15 | 24 | 22 | 17 | 78 |

**Buyer** A procurement director preparing for a continuity review. The supplier register shows two vendors per product. How much order value would lose both routes if a single terminal closed? Which alternate qualification would reduce the largest remaining exposure? A correct answer can change a sourcing decision before a disruption. False alarms waste the sourcing team's time.

**Why this first** A contract review needs specialist interpretation to score in a few hours. Most disputes fit in a few pages. A portfolio dependency audit can be graded line by line, visually demonstrated, and sold to manufacturers, retailers, logistics teams and insurers. The initial buyer owns continuity planning at a multi-site manufacturer. The same general question later applies to software suppliers and cloud dependencies. Those require distinct evidence schemas.

**Market sizing discipline** Count qualified accounts by geography, size, number of external vendors and discretionary software budget. Multiply by validated annual contract value. At an illustrative 5,000 qualifying accounts × £20,000 per year the result is £100m annual revenue opportunity before penetration. At 50,000 it is £1bn. These are sensitivity cases, not researched customer counts, TAM estimates or revenue forecasts. Win a paid replay of one past incident first. Ask for a redacted purchasing schedule and site changes, compare with two analysts, and seek a renewal based on hours saved and missed concentrations. Kill the opportunity if existing master data already answers the question cheaply.

## User journey
1. Start with two named routes on every order. Ask which terminal to stress without specifying the culprit.
2. Savant sees the entire shuffled synthetic archive in one call. Link orders to supplier notices and onward dispatch records. Ignore drafts. Use the latest signed notice. Return unknown where evidence runs out.
3. Local code validates citations, compares each route with the generator's hidden reference and calculates gross order exposure. The model never sees the key. A single missing path makes the affected order unresolved.
4. Switch terminal. Inspect both evidence trails, rejected drafts and counterexamples. Model one new independent route. Distinguish the local reference scenario from model-supported totals.
5. Compare a deliberately weak lexical baseline and a strong structured join. Preserve failures, usage and actual timing. Show how much of the book remains unresolved.

## Contract and acceptance
Inputs are fictional USD order lines. Each requires one working route. A terminal failure affects all routes using it. Exposure is a gross order subtotal, never expected loss. Other terminals have unlimited capacity for this toy scenario. No probabilities, revenue recognition, lead time or insurance claims. The counterfactual assumes a qualified third route independent of the terminal selected.
Every order has two distinct suppliers. The largest concentration is an aggregate across the book. No single order tells the user the highest-impact terminal. A stale signed route, later unsigned drafts, missing dispatch evidence, a valid diverse pair and dual dependence must all occur in the main fixture. Equality requires the right supplier notice, dispatch record and terminal in the right slot. Bad or absent citations cannot turn into cleared orders. Reject duplicate identifiers. Keep errors and abstentions visible.
A release candidate must run without dependencies, pass local tests and render a static report without credentials or third-party requests. A contest entry additionally requires a real API run, visible measured results, public code, a demo posted on X and a submitted form. No automatic posting. Never imply a synthetic incident happened.

## Why long context
A single global query about the largest failure has no named terminal to retrieve. Supplier aliases and dispatch references scatter the evidence. Full context lets Savant resolve a portfolio in one request. It may still miss links. On regular records a structured join can be faster and exact. A fixed-window keyword baseline alone cannot establish superiority. The next experiment is a blinded comparison with iterative retrieval on varied, independently annotated documents, including spend, latency, false alarms and recall. Do not claim a long-context win before that comparison.

## Prompt pack
### Savant
Context | Buyer deciding where both suppliers fail. Synthetic records only. No external lookup. Stable evaluation rules.
Task | Use the generated prompt in the run directory. It includes the whole shuffled archive and exact output format. Run the script instead of pasting a truncated prompt. Do not include the reference report in the model input.

### Codex 1 • independent quality check
Context | Work inside examples/faultline. Python standard library, synthetic procurement data, public repository. The provider key belongs only to the user. No external API calls, publication, private files or credentials.
Prompt | Run the documented tests. Independently reconstruct one order from each of shared, diverse and unknown. Test duplicate responses, a swapped supplier, a later draft, a missing current dispatch and malformed stream. Confirm the denominator includes omitted orders. Report findings with file and line, add regression tests and fix only confirmed defects. Do not change the scoring rule to increase the score.

### Codex 2 • retrieval challenger
Context | Same fixture and public repository. Full-context API run is the candidate, and the structured join is a control. No chargeable requests.
Prompt | Implement an offline iterative retrieval adapter using order IDs, supplier IDs and dispatch aliases without reading ground truth. Freeze a token or byte budget. Compare evidence coverage, failure examples and elapsed time for five seeds. Add tests and a reproducible command. Do not claim an API comparison or fabricate a win.

### Codex 3 • contest demo
Context | Use only my completed, redacted Savant report and its measured totals. Do not open raw API transcripts or environment files. No posts or submissions.
Prompt | Check desktop and mobile layout. Produce a 45-second shot list showing the number of records, the concentration discovered, both evidence paths, one abstention, one counterfactual and the exact measured score. Write a post under 280 characters with the public folder link, @subquadratic #BuiltWithSavant #contest. If there is no live run, stop and identify the missing evidence.
