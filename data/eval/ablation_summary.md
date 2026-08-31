# Publication-Grade Ablation Study Results (Benchmark v3, N=200)

**Total queries:** 200 (100 Jimmy Wilson + 100 NPS 2008 Jean)

- **Tier 1 (Summary/Aggregates):** 40 queries (20 JW, 20 NPS)
- **Tier 2 (Keyword/Paths/Hashes/Metadata):** 110 queries (55 JW, 55 NPS)
- **Tier 3 (Relational/Reasoning):** 50 queries (25 JW, 25 NPS)


## Dataset: 2020JimmyWilson.E01

### Tier 1: Summary / Aggregates

| Configuration | Mean Score | 95% CI | vs Config A (p-value) |
| :--- | :--- | :--- | :--- |
| Config A (Dense Only) | 0.700 | [0.481, 0.855] | — |
| Config B (Dense+BM25) | 0.800 | [0.584, 0.919] | 0.6250  |
| Config C (Dense+Graph) | 0.700 | [0.481, 0.855] | 1.0000  |
| Config D (Tri-Modal) | 0.800 | [0.584, 0.919] | 0.6250  |

**Factorial Contrasts:**
- **Sparse Main Effect (BM25):** +0.1000 (+10.00 pp)
- **Graph Main Effect:** +0.0000 (+0.00 pp)
- **Sparse × Graph Interaction:** +0.0000 (+0.00 pp)

### Tier 2: Exact Keywords & Identifiers

| Configuration | Mean Score | 95% CI | vs Config A (p-value) |
| :--- | :--- | :--- | :--- |
| Config A (Dense Only) | 0.418 | [0.297, 0.550] | — |
| Config B (Dense+BM25) | 0.436 | [0.314, 0.567] | 1.0000  |
| Config C (Dense+Graph) | 0.418 | [0.297, 0.550] | 1.0000  |
| Config D (Tri-Modal) | 0.436 | [0.314, 0.567] | 1.0000  |

**Factorial Contrasts:**
- **Sparse Main Effect (BM25):** +0.0182 (+1.82 pp)
- **Graph Main Effect:** +0.0000 (+0.00 pp)
- **Sparse × Graph Interaction:** +0.0000 (+0.00 pp)

### Tier 3: Relational & Multi-hop

| Configuration | Mean Score | 95% CI | vs Config A (p-value) |
| :--- | :--- | :--- | :--- |
| Config A (Dense Only) | 0.000 | [0.000, 0.133] | — |
| Config B (Dense+BM25) | 0.000 | [0.000, 0.133] | 1.0000  |
| Config C (Dense+Graph) | 0.000 | [0.000, 0.133] | 1.0000  |
| Config D (Tri-Modal) | 0.000 | [0.000, 0.133] | 1.0000  |

**Factorial Contrasts:**
- **Sparse Main Effect (BM25):** +0.0000 (+0.00 pp)
- **Graph Main Effect:** +0.0000 (+0.00 pp)
- **Sparse × Graph Interaction:** +0.0000 (+0.00 pp)


## Dataset: nps-2008-jean.E01

### Tier 1: Summary / Aggregates

| Configuration | Mean Score | 95% CI | vs Config A (p-value) |
| :--- | :--- | :--- | :--- |
| Config A (Dense Only) | 0.450 | [0.258, 0.658] | — |
| Config B (Dense+BM25) | 0.600 | [0.387, 0.781] | 0.2500  |
| Config C (Dense+Graph) | 0.450 | [0.258, 0.658] | 1.0000  |
| Config D (Tri-Modal) | 0.600 | [0.387, 0.781] | 0.2500  |

**Factorial Contrasts:**
- **Sparse Main Effect (BM25):** +0.1500 (+15.00 pp)
- **Graph Main Effect:** +0.0000 (+0.00 pp)
- **Sparse × Graph Interaction:** +0.0000 (+0.00 pp)

### Tier 2: Exact Keywords & Identifiers

| Configuration | Mean Score | 95% CI | vs Config A (p-value) |
| :--- | :--- | :--- | :--- |
| Config A (Dense Only) | 0.527 | [0.398, 0.653] | — |
| Config B (Dense+BM25) | 0.582 | [0.450, 0.703] | 0.2500  |
| Config C (Dense+Graph) | 0.527 | [0.398, 0.653] | 1.0000  |
| Config D (Tri-Modal) | 0.564 | [0.433, 0.686] | 0.5000  |

**Factorial Contrasts:**
- **Sparse Main Effect (BM25):** +0.0455 (+4.55 pp)
- **Graph Main Effect:** -0.0091 (-0.91 pp)
- **Sparse × Graph Interaction:** -0.0182 (-1.82 pp)

### Tier 3: Relational & Multi-hop

| Configuration | Mean Score | 95% CI | vs Config A (p-value) |
| :--- | :--- | :--- | :--- |
| Config A (Dense Only) | 0.000 | [0.000, 0.133] | — |
| Config B (Dense+BM25) | 0.000 | [0.000, 0.133] | 1.0000  |
| Config C (Dense+Graph) | 0.000 | [0.000, 0.133] | 1.0000  |
| Config D (Tri-Modal) | 0.000 | [0.000, 0.133] | 1.0000  |

**Factorial Contrasts:**
- **Sparse Main Effect (BM25):** +0.0000 (+0.00 pp)
- **Graph Main Effect:** +0.0000 (+0.00 pp)
- **Sparse × Graph Interaction:** +0.0000 (+0.00 pp)


## Overall (ALL Datasets)

### Tier 1: Summary / Aggregates

| Configuration | Mean Score | 95% CI | vs Config A (p-value) |
| :--- | :--- | :--- | :--- |
| Config A (Dense Only) | 0.575 | [0.422, 0.715] | — |
| Config B (Dense+BM25) | 0.700 | [0.546, 0.819] | 0.1250  |
| Config C (Dense+Graph) | 0.575 | [0.422, 0.715] | 1.0000  |
| Config D (Tri-Modal) | 0.700 | [0.546, 0.819] | 0.1250  |

**Factorial Contrasts:**
- **Sparse Main Effect (BM25):** +0.1250 (+12.50 pp)
- **Graph Main Effect:** +0.0000 (+0.00 pp)
- **Sparse × Graph Interaction:** +0.0000 (+0.00 pp)

### Tier 2: Exact Keywords & Identifiers

| Configuration | Mean Score | 95% CI | vs Config A (p-value) |
| :--- | :--- | :--- | :--- |
| Config A (Dense Only) | 0.473 | [0.382, 0.565] | — |
| Config B (Dense+BM25) | 0.509 | [0.417, 0.601] | 0.2188  |
| Config C (Dense+Graph) | 0.473 | [0.382, 0.565] | 1.0000  |
| Config D (Tri-Modal) | 0.500 | [0.408, 0.592] | 0.3750  |

**Factorial Contrasts:**
- **Sparse Main Effect (BM25):** +0.0318 (+3.18 pp)
- **Graph Main Effect:** -0.0045 (-0.45 pp)
- **Sparse × Graph Interaction:** -0.0091 (-0.91 pp)

### Tier 3: Relational & Multi-hop

| Configuration | Mean Score | 95% CI | vs Config A (p-value) |
| :--- | :--- | :--- | :--- |
| Config A (Dense Only) | 0.000 | [0.000, 0.071] | — |
| Config B (Dense+BM25) | 0.000 | [0.000, 0.071] | 1.0000  |
| Config C (Dense+Graph) | 0.000 | [0.000, 0.071] | 1.0000  |
| Config D (Tri-Modal) | 0.000 | [0.000, 0.071] | 1.0000  |

**Factorial Contrasts:**
- **Sparse Main Effect (BM25):** +0.0000 (+0.00 pp)
- **Graph Main Effect:** +0.0000 (+0.00 pp)
- **Sparse × Graph Interaction:** +0.0000 (+0.00 pp)


## Tier-2 Primary Paired Contingency Table (Config A vs Config D, N=110)

| | Config D Correct | Config D Incorrect | Total |
| :--- | ---: | ---: | ---: |
| **Config A Correct** | 51 | 1 | 52 |
| **Config A Incorrect** | 4 | 54 | 58 |
| **Total** | 55 | 55 | 110 |


## Layer 1 Candidate Retrieval Performance (Hit@5 across N=200)

### 2020JimmyWilson.E01

| Configuration | Hit@5 |
| :--- | :--- |
| Config A (Dense Only) | 46.00% |
| Config B (Dense+BM25) | 47.00% |
| Config C (Dense+Graph) | 46.00% |
| Config D (Tri-Modal) | 47.00% |
### nps-2008-jean.E01

| Configuration | Hit@5 |
| :--- | :--- |
| Config A (Dense Only) | 42.00% |
| Config B (Dense+BM25) | 51.00% |
| Config C (Dense+Graph) | 42.00% |
| Config D (Tri-Modal) | 51.00% |
### ALL Datasets

| Configuration | Hit@5 |
| :--- | :--- |
| Config A (Dense Only) | 44.00% |
| Config B (Dense+BM25) | 49.00% |
| Config C (Dense+Graph) | 44.00% |
| Config D (Tri-Modal) | 49.00% |

## Latency Profiling

| Configuration | Mean Latency (s) | Std Dev (s) |
| :--- | :--- | :--- |
| Config A (Dense Only) | 0.89s | 0.42s |
| Config B (Dense+BM25) | 0.98s | 0.41s |
| Config C (Dense+Graph) | 1.29s | 0.55s |
| Config D (Tri-Modal) | 2.02s | 0.87s |
