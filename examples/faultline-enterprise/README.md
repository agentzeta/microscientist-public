# Faultline Enterprise
Two suppliers. One port. Would approving a single amendment change the answer?

This public, synthetic procurement benchmark tests whether a model follows a change of business name, rejects newer drafts, traces signed amendments to dispatch notices and recognises a missing manifest. It includes ordinary correspondence that should never control a decision. It does not ingest private data or PDFs. Code and writing developed with AI assistance.

## How we use SubQ Savant
The live runner sends the complete shuffled text archive to subq-savant-1.4 in one streamed Chat Completions request per invocation. Savant must discover both paths of every order and quote the governing text. The model receives no retrieval index, answer key, target hub or precomputed graph. Local Python handles evidence checks and dollar arithmetic. A second optional run changes one word in one notice to test the behaviour of the model. No live scores asserted here.

## Quick start
Python 3.11+ with working HTTPS certificates. No pip dependencies. In a checkout work from examples/faultline-enterprise. The standalone download includes the two public research_v2 modules from commit aed45e7bb86cac7710e78641c4581227ca55b1af. Keep runs local.

On macOS move the extracted Enterprise folder to your home directory in Finder (Shift-Command-H). From Terminal:

    cd "$HOME/Enterprise" && python3 -m unittest -v
    python3 run.py --scale smoke --live --open
    python3 run.py --scale demo --live --open

Confirm pricing first. Paste a SubQ key at the hidden prompt only, or supply SUBQ_API_KEY through your private environment. Each live invocation requests up to 24,000 generated tokens including reasoning. Input usage is separate. No retries. Never paste your key in chat, shell commands, Git or screen recordings. If SSL fails, use the certificate installer provided with your Python distribution. Keep TLS verification enabled. For HTTP 429 wait and check quota. No score on malformed JSON or an incomplete stream. Save a complete baseline before trying a larger prompt.

### The one-word experiment
After a successful base demo, the following makes ONE EXTRA call. The same seed and scale are required.

    python3 run.py --scale demo --change --before latest --live --open

One later routing notice switches from DRAFT to SIGNED. Inspect whether both runs resolve the target correctly and count unrelated regressions. Rerun variance can explain changes too. Repeat unchanged inputs to estimate instability before making causal claims. This is behavioural evidence, never a window into hidden reasoning.

### No API / local analysis
    python3 run.py --open
    python3 run.py --change --before latest --open
    python3 run.py --scale smoke --answer smoke.json --open
    python3 run.py --scale demo --answer demo.json --open

For imports use only the JSON array from the matching prompt and seed. Imports cannot establish model identity or usage. To compare a second attempt on the identical archive, supply --peer path/to/first/result.json with the second run. A peer comparison reports overlapping errors and cases where only one was right. Identical answer bytes are rejected as ambiguous repeats. Do not presume statistical independence, even with different models. All comparisons rely on synthetic ground truth.

### Results
Each run writes a UTC folder under runs with system.txt, prompt.txt, truth.json, answer.txt, usage.json, result.json, review.json and index.html. Open the last file locally. Review review.json and index.html before sharing. Raw provider responses, private information and secrets do not belong in Git. Prompt bytes are not token counts. The 1m preset is a scale label only. Confirm actual tokens with the API.

| Seed 19 | Documents | User prompt bytes | BM25 one query | BM25 three rounds | Full template parser |
|---|---:|---:|---:|---:|---:|
| smoke | 67 | 7,811 | 4/4 | 4/4 | 4/4 |
| demo | 7,457 | 716,453 | 0/20 | 0/20 | 20/20 |
| 1m | 46,293 | 4,430,099 | 0/24 | 0/24 | 24/24 |

Offline controls. No LLM in any of these three columns. Each order query has its purchase and up to eight chunks of roughly 3,500 body characters. BM25 uses k1=1.2, b=.75. The iterative control retrieves 2, 3 and 3 chunks, expanding to aliases then manifest references. A missed link can lose an entire order. The same regex parser handles each retrieved subset and the complete archive. The full parser has an advantage because the synthetic templates are known. A purpose-built index can solve this task. These results cannot establish a general advantage over retrieval or SQL. No inferred market sizes or real-world accuracy claims.

The primary metric is exact complete orders divided by all generated orders. Both paths must match source IDs, full last lines and terminals, with explicit nulls for missing dispatches. Duplicates invalidate the order. Unknown rows are counted separately. Quote rate counts individually checked spans, including correct spans in otherwise wrong orders. A unique UTF-8 byte match is checked before constructing ValidityContract. Its digest covers the document body. predicateengine.apply checks integer subtotal consistency. Neither validates the real-world truth of a claim.

The simulated route removes the largest affected order from one selected outage only. Dollar values are gross orders, never losses or savings. Other constraints and capacity are excluded. Partial results may understate exposure. Missing and unverified orders remain unresolved. The single-notice intervention is separate from the route simulation.
