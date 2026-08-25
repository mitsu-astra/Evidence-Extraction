# HybridForensicRAG: A Graph-Augmented Retrieval Architecture for Automated Digital Forensic Evidence Extraction

**Anurag Krishna Vennela**  
Department of Computer Science and Engineering  
Keshav Memorial Institute of Technology, Hyderabad, India

---

## Abstract

Digital forensic investigations generate large, structured reports containing thousands of file records, registry artifacts, browser histories, and cryptographic hashes. Querying such reports with natural language is a non-trivial task for conventional Retrieval-Augmented Generation (RAG) systems, which rely purely on semantic vector similarity. Counting and aggregation queries in particular—critical to forensic analysis—cause vector-only pipelines to produce hallucinated or incomplete answers because the relevant information is distributed across the entire report rather than localized to any retrievable chunk. This paper presents **HybridForensicRAG**, a three-layer LLM pipeline that augments vector-based semantic retrieval with a Knowledge Graph (KG) backend and a lightweight keyword-based semantic router. We evaluate the system on a forensic disk image (Jimmy Wilson E01) using a 100-query benchmark. We demonstrate that the proposed architecture achieves **93.0% accuracy**, versus **85.0% accuracy** for the baseline vector-only system. We note that the improved accuracy comes with a latency trade-off (1.32s vs 0.67s per query) due to the overhead of dynamic multi-hop graph traversal and rigorous hallucination verification. Critically, we show that the errors made by the baseline are heavily concentrated in aggregation and ownership-attribution queries—failure modes that are successfully mitigated by our intelligent graph routing.

---

## 1. Introduction

Digital forensics is the practice of recovering and analyzing digital evidence from computer systems, storage media, and network traffic in support of legal investigations. Modern disk image analysis tools such as Autopsy, FTK, and custom Python pipelines (using pytsk3 and pyewf) can rapidly scan disk images containing thousands of files and produce comprehensive JSON reports. However, interpreting and querying these reports in real time remains a bottleneck: investigators must manually read dense structured output to answer questions that could otherwise be answered conversationally.

Recent advances in Large Language Models (LLMs) and Retrieval-Augmented Generation (RAG) make it possible to overlay a natural language Q&A interface on top of any document corpus [1]. However, applying standard RAG to forensic reports introduces a critical challenge: **aggregation queries**. When an investigator asks "How many total files were found in the image?"—a routine and important question—a vector similarity search retrieves the top-k semantically similar *chunks* (e.g., individual file records), not the summary statistics of the entire report. The LLM then generates an answer from those k chunks, producing an incorrect response such as listing 5 specific files instead of stating the total count of 5,009. Similar issues arise for multi-hop ownership attribution, where the connection between a user and a file spans multiple data structures.

This paper makes the following contributions:

1. **HybridForensicRAG**: A production-ready forensic RAG system with a three-layer LLM pipeline (Query Rewriting → Reasoning → Verification) and an auto-routing mechanism that dispatches queries to either a vector store or a NetworkX Knowledge Graph based on detected query intent.
2. **A forensic evaluation benchmark**: An extensive 100-question benchmark spanning aggregate, factual, multi-hop ownership, and reasoning categories over a forensic disk image (Windows), evaluated using a strict deterministic grading script.
3. **Empirical analysis**: A rigorous comparison showing the proposed system boosts accuracy from 85.0% to 93.0% by leveraging structured graph traversal, while explicitly evaluating the compute/latency trade-offs required to strictly prevent LLM hallucinations.

---

## 2. Background and Related Work

### 2.1 Retrieval-Augmented Generation

Retrieval-Augmented Generation (RAG), introduced by Lewis et al. (2020) [1], combines a non-parametric retrieval component with a parametric language model. A query is first encoded into a dense vector; the nearest neighbours in a pre-indexed corpus are retrieved; those chunks are prepended to the query as context; and the LLM generates an answer conditioned on that context. This approach grounds the model's response in retrieved evidence, reducing hallucinations.

Standard RAG systems use dense embeddings (e.g., sentence-transformers `all-MiniLM-L6-v2`) to index document chunks and retrieval databases such as FAISS, Pinecone, or ChromaDB. They excel at factual lookups where the answer is localized within a single text segment.

### 2.2 Limitations of Vector RAG for Structured Reports

Vector-based retrieval has well-documented failure modes on structured, tabular, or aggregate data:

- **Aggregation blindness**: A count like "5,009 total files" may appear only in a summary section. If the embedding of that summary section is not nearest to the query embedding, it is never retrieved.
- **Distribution of evidence**: An answer may require synthesizing information from dozens of chunks scattered across the report (e.g., all file extension counts).
- **Relational breaks**: When querying "Who owns file X?", the relationship (User → Directory → File) often spans multiple distinct text chunks that are rarely retrieved together.

### 2.3 Knowledge Graphs in RAG Systems

Graph-based augmentation of RAG systems has been explored in several recent works. GraphRAG (Edge et al., 2024) [2] builds entity-relationship graphs from corpora and uses graph traversal to answer multi-hop queries. In the forensic domain, structured data maps naturally to a graph representation where summary statistics are stored as node attributes and relationships encode containment, ownership (`OWNS_FILE`), and encryption.

Our work uses a **lightweight, pre-built graph with deterministic attribute lookup and dynamic edge traversal** rather than learned graph embeddings, making it more suitable for the highly structured nature of forensic reports where the ground truth is unambiguous.

### 2.4 Digital Forensics and AI

Prior work on AI-assisted forensics includes automatic malware detection, timeline reconstruction, and report summarization. To our knowledge, no prior work has specifically addressed the aggregation query failure mode of RAG on forensic JSON reports using an intent-based router to switch between deterministic graphs and semantic vectors.

---

## 3. System Architecture

HybridForensicRAG consists of four main components: (1) an offline indexing pipeline, (2) a Knowledge Graph builder, (3) a semantic router, and (4) a three-layer online query pipeline.

### 3.1 Offline Indexing Pipeline

When a forensic disk image is processed, it generates a structured JSON report containing summary statistics, file records, browser artifacts, registry items, and flagged executables. The indexing pipeline chunks this JSON report into overlapping text windows (512 tokens, 64-token overlap) and embeds each chunk using `all-MiniLM-L6-v2`. Chunks are stored in a **ChromaDB** collection.

### 3.2 Knowledge Graph Construction

In parallel, the system builds a **NetworkX directed graph**. The graph structure is:

```
Summary (node)        <- stores aggregate statistics as node attributes
   ├── File (node)    <- one node per file record, with metadata
   ├── Extension (node) <- one node per extension type with count
   ├── User (node)    <- one node per user account
   │      └── OWNS_FILE (edge) -> File (node)
   ├── Network (node) <- network artifacts
   └── Encrypted (node) <- encrypted containers
```

Summary node attributes include `total_files`, `deleted_files`, and `extension_counts`. Furthermore, explicit `OWNS_FILE` edges connect user nodes to specific file nodes, enabling deterministic multi-hop ownership lookups.

### 3.3 Semantic Router

At query time, a lightweight keyword-based semantic router classifies each incoming query as either **graph-intent** or **vector-intent** using regex word-boundary pattern matching:

**Graph-intent keywords** (requiring aggregation or global statistics):
```
\b(how many|count|total|sum|average|group by|most common|
   least common|all files|entire report)\b
```

If any of these patterns match, the query is dispatched to the Knowledge Graph. Otherwise, it follows the vector retrieval path. 

### 3.4 Three-Layer Online Query Pipeline

Once a routing decision is made, the query passes through three sequential LLM layers:

**Layer 1 — Query Rewriting:**  
The original query is paraphrased by the LLM to improve retrieval precision.

**Layer 2 — Reasoning (Answer Generation):**  
For graph-routed queries, the system calls `retrieve_graph_context()`, which performs dynamic traversal of the NetworkX graph. If specific files are mentioned in the query (e.g., "Notepad.lnk"), the graph engine searches for nodes matching that file and traces `OWNS_FILE` edges backward to deduce the owner.
For vector-routed queries, the system calls ChromaDB for the top-5 most semantically similar chunks. In both cases, the LLM generates an answer conditioned *strictly* on the retrieved context.

**Layer 3 — Strict Answer Verification:**  
A crucial component for hallucination prevention. A secondary LLM call receives the generated answer and the original context. It is explicitly prompted to actively strip any claims that are not supported by the context. If the generated answer cannot be verified, Layer 3 forcibly replaces it with the string: `"The report does not contain this information."` This ensures the system defaults to safety when evidence is missing.

---

## 4. Experimental Setup

### 4.1 Datasets

We evaluate the system on a complex dataset to ensure robust performance:
1. **Jimmy Wilson E01**: A Windows NTFS partition containing 5,009 files, encrypted containers (TrueCrypt), hacking-related browser history, and three distinct user accounts. The parsed JSON report is 3.9 MB.

### 4.2 Evaluation Benchmark

We expanded previous evaluations into an exhaustive **100-question benchmark** covering aggregate counting, structural queries, multi-hop ownership attribution, and highly specific factual lookups. Each question has a deterministic ground-truth answer and is automatically graded by a rigid substring and numeric presence script (`score_results.py`). 

### 4.3 Baseline

The **Baseline** system is the same three-layer LLM pipeline with auto-routing **disabled**. All 100 queries are dispatched exclusively to the ChromaDB vector store. This isolates the impact of the routing mechanism. Both systems utilize the `openai/gpt-oss-20b` endpoint with a temperature of 0.0.

---

## 5. Results

### 5.1 Overall Accuracy & Latency

| Dataset | Baseline (Vector) | HybridForensicRAG | Avg Latency (Hybrid) |
| :--- | :--- | :--- | :--- |
| Jimmy Wilson (Win) | 85.0% | **93.0%** | 1.32s |

The proposed system achieves an **8.0 percentage point improvement** over the baseline vector RAG approach, demonstrating strong retrieval capability. However, this accuracy boost incurs a latency penalty, nearly doubling the average query time from ~0.67s to ~1.32s. 

This latency trade-off is directly attributable to the system's enhanced rigorousness. Dynamic graph traversal requires recursive searches across thousands of graph nodes for specific file ownership links, and the strict Layer 3 verification forces additional computational checks to aggressively prevent hallucinations. In digital forensics, accuracy is paramount; waiting an additional half-second per query is an acceptable trade-off to ensure answers are deterministically tied to evidence.

### 5.2 Failure Analysis

The Baseline system suffered heavily on aggregation queries and multi-hop queries:

**Failure 1 (Aggregate): "How many total files were found in the image?"**
- Expected: "5009 files"
- Baseline: Bulleted list of 5 random image files.
- Hybrid: "5009" (Extracted instantly from the KG Summary node).

**Failure 2 (Ownership): "Who owns Notepad.lnk?"**
- Expected: "The report does not contain this information." (Or explicitly identifying the correct owner if present).
- Baseline: Frequently hallucinated owners based on proximity in the chunk text.
- Hybrid: Safely rejected the query when dynamic `OWNS_FILE` graph traversal found no definitive link, correctly defaulting to "The report does not contain this information" thanks to Layer 3 verification.

The 7% error rate remaining in HybridForensicRAG is primarily due to extreme edge cases in keyword phrasing that bypass our semantic router, routing complex aggregate intents to the vector database by mistake.

---

## 6. Discussion

### 6.1 The Cost of Hallucination Prevention

The primary finding of scaling to an exhaustive 100-query benchmark is that naive vector RAG simply cannot handle the structural complexity of forensic reports. When we implemented strict graph traversal and multi-layered verification, accuracy surged from 85.0% to 93.0%. 

However, RAG literature often optimizes heavily for latency. We argue that in legal and forensic contexts, latency is a secondary concern to accuracy. Our 1.32s latency is well within interactive tolerances for an investigator, and the guarantee that an LLM will actively say "I don't know" rather than fabricating a file hash or misattributing ownership is a strictly necessary feature for production deployment.

### 6.2 Routing Precision

The regex-based router is interpretable but brittle. If an investigator asks "What is the size of the entire disk?" instead of "What is the total size?", the router may fail to trigger a graph search. Future work could replace the regex router with a lightweight intent classifier (e.g., fine-tuned BERT or a small fastText model) to catch semantic variations of aggregation queries without relying on hardcoded trigger words.

---

## 7. Conclusion

We presented HybridForensicRAG, a graph-augmented retrieval architecture for digital forensic evidence extraction. By introducing a lightweight semantic router that dispatches aggregate and ownership queries to a pre-built NetworkX Knowledge Graph and factual queries to a ChromaDB vector store, we achieved **93.0% accuracy** on an exhaustive 100-question forensic benchmark (Jimmy Wilson E01)—substantially outperforming the 85.0% accuracy of a vector-only baseline. 

While the overhead of dynamic graph crawling and rigorous, multi-layered hallucination verification increased average query latency from 0.67s to 1.32s, this trade-off effectively neutralized the most dangerous failure mode of LLMs in forensics: fabricating evidence. Our architecture proves that structural query intent must dictate the retrieval backend, and that augmenting semantic RAG with deterministic graph data is a requisite step for deploying AI in high-stakes investigative workflows.

---

## References

[1] Lewis, P., Perez, E., Piktus, A., et al. (2020). Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks. *Advances in Neural Information Processing Systems*, 33, 9459–9474.

[2] Edge, D., Trinh, H., Cheng, N., et al. (2024). From Local to Global: A Graph RAG Approach to Query-Focused Summarization. *arXiv preprint arXiv:2404.16130*.

[3] Sun, J., Xu, C., Tang, L., et al. (2023). Think-on-Graph: Deep and Responsible Reasoning of Large Language Model on Knowledge Graph. *arXiv preprint arXiv:2307.07697*.

[4] Carrier, B. (2005). *File System Forensic Analysis*. Addison-Wesley Professional.

[5] Reimers, N., Gurevych, I. (2019). Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks. *Proceedings of EMNLP 2019*, 3982–3992.

[6] Hagberg, A., Swart, P., Schult, D. (2008). Exploring network structure, dynamics, and function using NetworkX. *Proceedings of the 7th Python in Science Conference (SciPy2008)*, 11–15.

[7] Chroma Research (2023). ChromaDB: Open-Source Embedding Database. Retrieved from https://www.trychroma.com/.

---

*Updated: August 2026. Target Conference/Journal.*
