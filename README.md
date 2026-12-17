# MicroScientist

MicroScientist is a compact, auditable research workflow for source-bound findings, mechanical predicate checks, explicit abstention, complete population accounting, and budgeted task allocation.

The public reference edition deliberately does **not** make scientific truth claims. `SOURCE_MATCH_ONLY` means that a quoted span corresponds to source text. `scientific_validity: not_evaluated` means exactly that.

## Quick start

```bash
python -m unittest discover -s tests
```

Core modules:

- `microscientist.py`: source-bound validation and small exact knapsack.
- `research_v2/discrimination.py`: claim/source binding with fail-closed scope handling.
- `research_v2/predicateengine.py`: typed, source-bound mechanical predicates.
- `research_v2/allocation.py`: dependency-aware, multi-resource allocation for small task sets.
- `research_v2/coverage.py`: complete accounting of correct, incorrect, abstained and failed cases.
- `research_v2/contracts.py`: typed correspondence/support boundary with provenance hashing.
- `schema/validity-contract.schema.json`: closed public contract for downstream consumers.

Interactive public demonstration: https://agentzeta.github.io/microscientist-public/

## Harness design

The [Epistemic Harness Protocol](docs/epistemic-harness-protocol.md) specifies pre-registered contracts, matched controls, blind failure-mode review, clean-room reconstruction, complete attempt ledgers, and saturation-based human handoff.

MIT licensed. Synthetic examples only.

## Interoperability example
A small, fictional [Harbor-format arithmetic task](examples/harbor/README.md) demonstrates a standard task layout, not a validated Harbor integration or benchmark result. No private tasks, unpublished protocols or data are included.
