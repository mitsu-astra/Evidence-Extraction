# texput.pdf

pages: 1
sha256: f02eeee09d15dd343fbe5f91493f62c6dc5c133f694beaf84a6a18f7414fbf28

--- page 1 ---
Offline ingestion
E01/RAW
disk image
Forensic
extraction
JSON/graph
store
Online QA
Query LLM
router
Retrieval backends
(graph / text indexes)
GRAPH
2-hop BFS
VECTOR
Dense+BM25/RRF
HYBRID
Graph + vector
Context
assembly
LLM
generator Answer
Index build
Fig. 1. Offline extraction supplies graph/text indexes. Online QA routes
queries to GRAPH, VECTOR (dense with optional BM25/RRF), or HYBRID
(graph+vector), then assembles and sentence-compresses context for genera￾tion. Dashed HYBRID was unused in the primary 250-query benchmark and
explored separately on 24 cross-modal queries.
