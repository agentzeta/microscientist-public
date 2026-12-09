# Epistemic Harness Protocol

This protocol treats a research-agent harness as an experimental institution, not a prompt wrapper. It converts five design lessons into auditable control objects.

## 1. Contract before search

Every run begins with an immutable `EpistemicContract`:

- claim type and permitted evidence;
- success, failure, null-result, and abstention criteria;
- matched controls and the property each control is expected to discriminate;
- reviewer roles and declared failure modes;
- maximum rounds, budget, and saturation rule;
- human-handoff triggers;
- required disclosure of all attempted seeds, including negative results.

Changing the contract after seeing results creates a new run identifier. Encouragement may increase search breadth, but never counts as evidence.

## 2. Parallel seeds with matched controls

Diverse proposer agents receive deliberately distant seeds. Each receives the same control objects and must first identify its most weakly justified step. A proposal survives only if it outperforms its matched control under a pre-declared discriminator.

A control that fails to reject bad proposals is recorded as **UNDER_CERTIFIED**. It is not evidence for the surviving proposal.

## 3. Route around the claimant

The proposing agent cannot validate its own claim. Reviewers are:

- blind to claimant identity and hidden reasoning traces;
- blind to one another until independent verdicts are committed;
- each assigned one concrete failure mode, such as leakage, circularity, numerical instability, provenance mismatch, or baseline unfairness.

Generic “review this” prompts are prohibited. Review outputs are structured findings, not scalar confidence scores.

## 4. Fresh reconstruction

After specialist review, a fresh agent receives only the claim, admissible premises, and public evidence bundle. It must reconstruct the decisive step without the claimant’s chain of thought or conversational history. Failure produces `REPRODUCTION_FAILED`, not an invitation to reveal more claimant reasoning.

This separates a persuasive trajectory from a reproducible result.

## 5. Sideways discovery without post-hoc evaluation

Search may discover a result through an unexpected route. The harness preserves that genealogy for research value while keeping evaluation fixed to the pre-registered contract. New targets discovered mid-run become separate child runs; they do not retroactively redefine success.

## 6. Saturation and handoff

The loop stops when any pre-declared condition holds:

- no new independent defect class across the last `k` review rounds;
- marginal information gain falls below threshold;
- only external expertise or unavailable evidence can resolve uncertainty;
- budget or safety limit is reached.

Stopping returns a typed status: `VERIFIED_WITHIN_SCOPE`, `REFUTED`, `NULL_RESULT`, `SATURATED_UNRESOLVED`, or `HUMAN_HANDOFF`. Repeated agreement alone is not convergence when agents share models, context, tools, or prompts.

## Required audit record

Each run should expose:

| Object | Minimum contents |
|---|---|
| Contract | version, hash, scope, success/null criteria |
| Attempt ledger | every seed, cost, outcome, termination reason |
| Control ledger | matched control, discriminator, certification status |
| Review receipts | reviewer role, blindness boundary, defect class, verdict |
| Reconstruction receipt | clean-room inputs, executable checks, outcome |
| Saturation receipt | marginal novelty series, stop rule, unresolved questions |
| Handoff packet | claim, evidence, disagreements, exact human decision needed |

## Principal implication

More agents are useful only when they create new error-detection pathways. Parallel agents sharing the same latent bias create correlated votes, not independent evidence. Harness quality should therefore be measured by discriminatory power, provenance, clean-room reproducibility, negative-result retention, and calibrated stopping—not by agent count, token count, or consensus.
