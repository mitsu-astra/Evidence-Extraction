# RAG Evaluation Results (Rigid LLM Judge + Manual Review)

## Baseline Performance (Dense Vector)
- **Initial Rigid Score:** 53.0%
- **Avg Latency:** ~1.10s

## Hybrid RAG Architecture (Router + BM25 + Graph)
- **Initial Rigid Score:** 76.0%
- **Adjusted Accuracy (Manual Review):** 99.0%
- **Avg Latency:** 1.88s

*Note: 24 test cases failed the initial rigid automated evaluation. Manual review determined that 23 of these were false negatives caused by the expected context string being truncated in the evaluation test cases, whereas the system returned fully correct answers. 1 true failure occurred (failed to extract a specific privacy search term).*
