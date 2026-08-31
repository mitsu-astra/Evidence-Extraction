# Sequestered Dataset Evaluation: HeimVision K9604-W DVR (Linux Ext3 + FAT32, N=50)

### Tier 1: Summary / Aggregates (N=15)

| Configuration | Score | 95% CI | vs Config A p-val |
| :--- | :--- | :--- | :--- |
| Config A (Dense Only) | 6.7% | [0.012, 0.298] | — |
| Config B (Dense+BM25) | 66.7% | [0.417, 0.848] | 0.0039 |
| Config C (Dense+Graph) | 6.7% | [0.012, 0.298] | 1.0000 |
| Config D (Tri-Modal) | 60.0% | [0.357, 0.802] | 0.0078 |
### Tier 2: Exact Identifiers & Metadata (N=25)

| Configuration | Score | 95% CI | vs Config A p-val |
| :--- | :--- | :--- | :--- |
| Config A (Dense Only) | 12.0% | [0.042, 0.300] | — |
| Config B (Dense+BM25) | 28.0% | [0.143, 0.476] | 0.1250 |
| Config C (Dense+Graph) | 12.0% | [0.042, 0.300] | 1.0000 |
| Config D (Tri-Modal) | 28.0% | [0.143, 0.476] | 0.1250 |
### Tier 3: System & Hardware Architecture (N=10)

| Configuration | Score | 95% CI | vs Config A p-val |
| :--- | :--- | :--- | :--- |
| Config A (Dense Only) | 20.0% | [0.057, 0.510] | — |
| Config B (Dense+BM25) | 40.0% | [0.168, 0.687] | 0.5000 |
| Config C (Dense+Graph) | 20.0% | [0.057, 0.510] | 1.0000 |
| Config D (Tri-Modal) | 30.0% | [0.108, 0.603] | 1.0000 |

### Overall Performance (N=50)

| Configuration | Overall Score | 95% CI | vs Config A p-val |
| :--- | :--- | :--- | :--- |
| Config A (Dense Only) | 12.0% | [0.056, 0.238] | — |
| Config B (Dense+BM25) | 42.0% | [0.294, 0.558] | 0.0001 |
| Config C (Dense+Graph) | 12.0% | [0.056, 0.238] | 1.0000 |
| Config D (Tri-Modal) | 38.0% | [0.259, 0.518] | 0.0002 |

### Latency Profiles (N=50)

| Configuration | Mean Latency | Std Dev | Multiplier |
| :--- | :--- | :--- | :--- |
| Config A (Dense Only) | 0.83 s | 0.89 s | 1.00× |
| Config B (Dense+BM25) | 0.93 s | 0.75 s | 1.11× |
| Config C (Dense+Graph) | 1.21 s | 0.45 s | 1.46× |
| Config D (Tri-Modal) | 1.73 s | 0.68 s | 2.08× |
