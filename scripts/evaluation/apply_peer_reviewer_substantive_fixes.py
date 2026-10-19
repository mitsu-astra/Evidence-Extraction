#!/usr/bin/env python3
"""
apply_peer_reviewer_substantive_fixes.py
----------------------------------------
Applies the substantive peer-reviewer improvements:
1. Memorization probe: calibrate 0/200 empty context to "providing no observed evidence of correct parametric recall for the benchmark answers in this probe".
2. Memorization in Limitations: state that empty-context probe cannot exclude memorization outside evaluated probe.
3. Statistical significance: "yielding a statistically significant paired difference between the dense-only and dense+BM25 configurations ($p{=}0.0072$)".
4. Held-out framing: "assessing performance on the independent held-out IoT corpus... generalizability remains bounded by the single evaluated NVR device".
5. Oracle ceilings: "To characterize routing ceilings...".
6. Latency comparisons: mathematically calibrate 1.47--2.21x median latency overhead relative to corresponding non-graph configurations, and 2.56x for Config D vs Config A.
7. Latency p99: "the p99 values are influenced by a small number of high-latency observations".
8. Operational recommendation: "baseline candidate, validating its behavior on the target corpus".
9. Graph Traversal Rationale: align with actual graph schema (users, files, volume instances, filesystem/extension hubs; remove fictitious registry/browser/process edges).
10. Corpus provenance: "distinct public forensic-data sources".
11. Human audit phrasing: "To assess evaluator agreement on a broader stratified sample...".
12. Error bottleneck phrasing: "indicating that retrieval errors constituted the largest observed error category".
13. Conclusion graph & corpus heterogeneity: "yielded zero additional correct answers over dense retrieval alone under the evaluated setup", and "with higher observed accuracy than Config A across all three evaluated corpora (+2.0 pp, +11.0 pp, +30.0 pp), although the magnitude of the difference varied substantially by corpus".
"""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
TEX_FILE = ROOT / "paper.tex"
CLEAN_FILE = ROOT / "paper_clean.tex"

with open(TEX_FILE, "r", encoding="utf-8") as f:
    tex = f.read()

with open(CLEAN_FILE, "r", encoding="utf-8") as f:
    clean = f.read()

replacements = [
    # 1. Section III-C: Traversal depth rationale aligned with actual graph schema
    (
        r"""\textbf{Traversal Depth Rationale.} The two-hop BFS reflects typical forensic artifact relationship structures. Most forensic associations span 1--2 edges: file-to-user ownership, file-to-process execution, registry key-to-software installation, and browser history-to-URL. Longer traversals risk introducing noise in dense forensic graphs, where high-degree nodes (system directories, common user accounts, shared libraries) create spurious paths.""",
        r"""\textbf{Traversal Depth Rationale.} The two-hop BFS was selected as a fixed, bounded traversal depth for the structural relationships represented in the constructed forensic graphs. The bounded depth limits expansion through high-degree metadata nodes (such as filesystem and extension-count hubs) while permitting short relational chains between users, files, and volume instances. Longer traversals risk introducing noise in dense forensic graphs, where high-degree nodes create spurious paths and cause context dilution.""",
        r"""\textbf{Traversal Depth Rationale.} The two-hop BFS reflects typical forensic artifact relationship structures. Most forensic associations span 1--2 edges: file-to-user ownership, file-to-process execution, registry key-to-software installation, and browser history-to-URL. Longer traversals risk introducing noise in dense forensic graphs, where high-degree nodes (system directories, common user accounts, shared libraries) create spurious paths.""",
        r"""\textbf{Traversal Depth Rationale.} The two-hop BFS was selected as a fixed, bounded traversal depth for the structural relationships represented in the constructed forensic graphs. The bounded depth limits expansion through high-degree metadata nodes (such as filesystem and extension-count hubs) while permitting short relational chains between users, files, and volume instances. Longer traversals risk introducing noise in dense forensic graphs, where high-degree nodes create spurious paths and cause context dilution."""
    ),

    # 2. Section III-E: Public forensic-data sources provenance
    (
        r"""{\color{red}The three corpora span three distinct institutions (NIST CFReDS, Digital Corpora, Marshall Univ.\ DFRL). Corpora~1 and 2 provide independent cross-corpus validation within Windows NTFS (+2.0\,pp and +11.0\,pp BM25 gains), while Corpus~3 serves as a zero-shot out-of-distribution stress test across four orthogonal axes: operating system (embedded Linux vs.\ Windows), filesystems (Ext3/FAT32 vs.\ NTFS), artifact topology (daemon logs vs.\ desktop hives), and institutional provenance.""",
        r"""{\color{red}The three corpora originate from distinct public forensic-data sources (NIST CFReDS, Digital Corpora, Marshall Univ.\ DFRL). Corpora~1 and 2 provide independent cross-corpus validation within Windows NTFS (+2.0\,pp and +11.0\,pp BM25 gains), while Corpus~3 serves as a zero-shot out-of-distribution stress test across four orthogonal axes: operating system (embedded Linux vs.\ Windows), filesystems (Ext3/FAT32 vs.\ NTFS), artifact topology (daemon logs vs.\ desktop hives), and data-source provenance.""",
        r"""The three corpora span three distinct institutions (NIST CFReDS, Digital Corpora, Marshall Univ.\ DFRL). Corpora~1 and 2 provide independent cross-corpus validation within Windows NTFS (+2.0\,pp and +11.0\,pp BM25 gains), while Corpus~3 serves as a zero-shot out-of-distribution stress test across four orthogonal axes: operating system (embedded Linux vs.\ Windows), filesystems (Ext3/FAT32 vs.\ NTFS), artifact topology (daemon logs vs.\ desktop hives), and institutional provenance.""",
        r"""The three corpora originate from distinct public forensic-data sources (NIST CFReDS, Digital Corpora, Marshall Univ.\ DFRL). Corpora~1 and 2 provide independent cross-corpus validation within Windows NTFS (+2.0\,pp and +11.0\,pp BM25 gains), while Corpus~3 serves as a zero-shot out-of-distribution stress test across four orthogonal axes: operating system (embedded Linux vs.\ Windows), filesystems (Ext3/FAT32 vs.\ NTFS), artifact topology (daemon logs vs.\ desktop hives), and data-source provenance."""
    ),

    # 3. Section III-F: Human audit phrasing
    (
        r"""To assess population-level evaluator reliability, an expanded stratified sample of 120 predictions""",
        r"""To assess evaluator agreement on a broader stratified sample, an expanded stratified sample of 120 predictions""",
        r"""To assess population-level evaluator reliability, an expanded stratified sample of 120 predictions""",
        r"""To assess evaluator agreement on a broader stratified sample, an expanded stratified sample of 120 predictions"""
    ),

    # 4. Section IV-A: Statistical significance phrasing
    (
        r"""{\color{red}In the primary confirmatory evaluation on the 200-query benchmark, 17 discordant pairs favored Config~B and 4 favored Config~A ($b{=}17, c{=}4$), establishing a statistically significant advantage for hybrid retrieval ($p{=}0.0072$).""",
        r"""{\color{red}In the primary confirmatory evaluation on the 200-query benchmark, 17 discordant pairs favored Config~B and 4 favored Config~A ($b{=}17, c{=}4$), yielding a statistically significant paired difference between the dense-only and dense+BM25 configurations ($p{=}0.0072$).""",
        r"""In the primary confirmatory evaluation on the 200-query benchmark, 17 discordant pairs favored Config~B and 4 favored Config~A ($b{=}17, c{=}4$), establishing a statistically significant advantage for hybrid retrieval ($p{=}0.0072$).""",
        r"""In the primary confirmatory evaluation on the 200-query benchmark, 17 discordant pairs favored Config~B and 4 favored Config~A ($b{=}17, c{=}4$), yielding a statistically significant paired difference between the dense-only and dense+BM25 configurations ($p{=}0.0072$)."""
    ),

    # 5. Section IV-A: Held-out OOD framing
    (
        r"""Finally, assessing out-of-distribution generalizability on the independent held-out IoT corpus ($N{=}50$), Config~B achieved 42.0\% accuracy versus 12.0\% for Config~A (15 B-only successes, 0 A-only), yielding a decisive Holm-adjusted $p{=}0.0004$.}""",
        r"""Finally, assessing performance on the independent held-out IoT corpus ($N{=}50$), Config~B achieved 42.0\% accuracy versus 12.0\% for Config~A (15 B-only successes, 0 A-only), yielding an exact McNemar $p{=}6.10{\times}10^{-5}$ (Holm-adjusted $p{=}0.0004$). This result provides evidence of the observed BM25-associated gain on the held-out corpus, while its generalizability remains bounded by the single evaluated NVR device.}""",
        r"""Finally, assessing out-of-distribution generalizability on the independent held-out IoT corpus ($N{=}50$), Config~B achieved 42.0\% accuracy versus 12.0\% for Config~A (15 B-only successes, 0 A-only), yielding a decisive Holm-adjusted $p{=}0.0004$.""",
        r"""Finally, assessing performance on the independent held-out IoT corpus ($N{=}50$), Config~B achieved 42.0\% accuracy versus 12.0\% for Config~A (15 B-only successes, 0 A-only), yielding an exact McNemar $p{=}6.10{\times}10^{-5}$ (Holm-adjusted $p{=}0.0004$). This result provides evidence of the observed BM25-associated gain on the held-out corpus, while its generalizability remains bounded by the single evaluated NVR device."""
    ),

    # 6. Section IV-H: Latency comparison precision and p99 calibration
    (
        r"""{\color{red}Config~B achieved higher observed accuracy than Config~A (+6.5\,pp canonical, +30.0\,pp held-out) with a comparatively modest increase in median latency: 0.92\,s versus 0.79\,s (+16.5\% on canonical, +15.9\% on held-out). Graph-enabled configurations exhibit 1.5--2.6$\times$ median latency overhead (up to 2.56$\times$ for Config~D on held-out). Notably, on the canonical benchmark, Config~D's p99 latency (4.29\,s) is 1.7$\times$ Config~A's p99 (2.50\,s), reflecting heavy-tail graph traversal delays. On held-out data ($N{=}50$), p99 reflects a single cold-start outlier; across p50--p95 percentiles, latency strictly tracks structural pipeline complexity.}""",
        r"""{\color{red}Config~B achieved higher observed accuracy than Config~A (+6.5\,pp canonical, +30.0\,pp held-out) with a comparatively modest increase in median latency: 0.92\,s versus 0.79\,s (+16.5\% on canonical, +15.9\% on held-out). Relative to the corresponding non-graph configurations, graph-enabled Config~C and Config~D exhibited approximately 1.47--2.21$\times$ higher median latency across the canonical and held-out benchmarks. Config~D's held-out median latency was 1.61\,s versus 0.63\,s for Config~A (2.56$\times$), reflecting the combined effect of BM25 and graph-enabled execution. Notably, on the canonical benchmark, Config~D's p99 latency (4.29\,s) is 1.7$\times$ Config~A's p99 (2.50\,s), reflecting heavy-tail graph traversal delays. On held-out data ($N{=}50$), the p99 values are influenced by a small number of high-latency observations; across p50--p95 percentiles, latency strictly tracks structural pipeline complexity.}""",
        r"""Config~B achieved higher observed accuracy than Config~A (+6.5\,pp canonical, +30.0\,pp held-out) with a comparatively modest increase in median latency: 0.92\,s versus 0.79\,s (+16.5\% on canonical, +15.9\% on held-out). Graph-enabled configurations exhibit 1.5--2.6$\times$ median latency overhead (up to 2.56$\times$ for Config~D on held-out). Notably, on the canonical benchmark, Config~D's p99 latency (4.29\,s) is 1.7$\times$ Config~A's p99 (2.50\,s), reflecting heavy-tail graph traversal delays. On held-out data ($N{=}50$), p99 reflects a single cold-start outlier; across p50--p95 percentiles, latency strictly tracks structural pipeline complexity.""",
        r"""Config~B achieved higher observed accuracy than Config~A (+6.5\,pp canonical, +30.0\,pp held-out) with a comparatively modest increase in median latency: 0.92\,s versus 0.79\,s (+16.5\% on canonical, +15.9\% on held-out). Relative to the corresponding non-graph configurations, graph-enabled Config~C and Config~D exhibited approximately 1.47--2.21$\times$ higher median latency across the canonical and held-out benchmarks. Config~D's held-out median latency was 1.61\,s versus 0.63\,s for Config~A (2.56$\times$), reflecting the combined effect of BM25 and graph-enabled execution. Notably, on the canonical benchmark, Config~D's p99 latency (4.29\,s) is 1.7$\times$ Config~A's p99 (2.50\,s), reflecting heavy-tail graph traversal delays. On held-out data ($N{=}50$), the p99 values are influenced by a small number of high-latency observations; across p50--p95 percentiles, latency strictly tracks structural pipeline complexity."""
    ),

    # 7. Section IV-I: Routing ceilings
    (
        r"""To address query router suboptimality and establish upper-bound ceilings, we evaluated two oracle regimes across the 200-query benchmark:""",
        r"""To characterize routing ceilings, we evaluated two oracle regimes across the 200-query benchmark:""",
        r"""To address query router suboptimality and establish upper-bound ceilings, we evaluated two oracle regimes across the 200-query benchmark:""",
        r"""To characterize routing ceilings, we evaluated two oracle regimes across the 200-query benchmark:"""
    ),

    # 8. Section IV-I: Memorization calibration and largest error category
    (
        r"""Finally, as a black-box memorization probe, an empty-context control achieved 0.0\% accuracy (0/200; 95\% Wilson CI: [0.0\%, 1.9\%]; Tier-1: 0\%, Tier-2: 0\%, Tier-3: 0\%), showing zero parametric recall of arbitrary forensic artifacts. In contrast, feeding oracle ground-truth chunks directly achieved 81.5\% (163/200; Tier-1: 100\%, Tier-2: 80.9\%, Tier-3: 68.0\%), confirming retrieval as the primary performance bottleneck.}""",
        r"""Finally, as a black-box memorization probe, an empty-context control achieved 0.0\% accuracy (0/200; 95\% Wilson CI: [0.0\%, 1.9\%]; Tier-1: 0\%, Tier-2: 0\%, Tier-3: 0\%), providing no observed evidence of correct parametric recall for the benchmark answers in this probe. In contrast, feeding oracle ground-truth chunks directly achieved 81.5\% (163/200; Tier-1: 100\%, Tier-2: 80.9\%, Tier-3: 68.0\%), indicating that retrieval errors constituted the largest observed error category.}""",
        r"""Finally, as a black-box memorization probe, an empty-context control achieved 0.0\% accuracy (0/200; 95\% Wilson CI: [0.0\%, 1.9\%]; Tier-1: 0\%, Tier-2: 0\%, Tier-3: 0\%), showing zero parametric recall of arbitrary forensic artifacts. In contrast, feeding oracle ground-truth chunks directly achieved 81.5\% (163/200; Tier-1: 100\%, Tier-2: 80.9\%, Tier-3: 68.0\%), confirming retrieval as the primary performance bottleneck.""",
        r"""Finally, as a black-box memorization probe, an empty-context control achieved 0.0\% accuracy (0/200; 95\% Wilson CI: [0.0\%, 1.9\%]; Tier-1: 0\%, Tier-2: 0\%, Tier-3: 0\%), providing no observed evidence of correct parametric recall for the benchmark answers in this probe. In contrast, feeding oracle ground-truth chunks directly achieved 81.5\% (163/200; Tier-1: 100\%, Tier-2: 80.9\%, Tier-3: 68.0\%), indicating that retrieval errors constituted the largest observed error category."""
    ),

    # 9. Section V-D: Baseline candidate in operational recommendations
    (
        r"""(1)~Use BM25-enabled dense-sparse retrieval with RRF as a strong baseline, validating on the target corpus.""",
        r"""(1)~Use BM25-enabled dense-sparse retrieval with RRF as a baseline candidate, validating its behavior on the target corpus.""",
        r"""(1)~Use BM25-enabled dense-sparse retrieval with RRF as a strong baseline, validating on the target corpus.""",
        r"""(1)~Use BM25-enabled dense-sparse retrieval with RRF as a baseline candidate, validating its behavior on the target corpus."""
    ),

    # 10. Section VI: Limitations on memorization
    (
        r"""Finally, because the router and generator utilize closed-weight models via external APIs, internal weight-level inspections remain inaccessible, though black-box probes and model-independent retrieval metrics directly bound memorization risk.}""",
        r"""Finally, because the router and generator utilize closed-weight models via external APIs, internal weight-level inspections remain inaccessible. The empty-context probe and model-independent retrieval metrics provide additional evidence about observed retrieval dependence, but they cannot exclude memorization or parametric recall outside the evaluated probe.}""",
        r"""Finally, because the router and generator utilize closed-weight models via external APIs, internal weight-level inspections remain inaccessible, though black-box probes and model-independent retrieval metrics directly bound memorization risk.""",
        r"""Finally, because the router and generator utilize closed-weight models via external APIs, internal weight-level inspections remain inaccessible. The empty-context probe and model-independent retrieval metrics provide additional evidence about observed retrieval dependence, but they cannot exclude memorization or parametric recall outside the evaluated probe."""
    ),

    # 11. Section VI: Limitations on hybrid across institutions
    (
        r"""First, while evaluation across three independent corpora demonstrates consistent directionality for hybrid retrieval across institutions, out-of-distribution evaluation is bounded by a single physical IoT device""",
        r"""First, while evaluation across three independent corpora demonstrates consistent directionality for dense+BM25 retrieval across distinct data sources, out-of-distribution evaluation is bounded by a single physical IoT device""",
        r"""First, while evaluation across three independent corpora demonstrates consistent directionality for hybrid retrieval across institutions, out-of-distribution evaluation is bounded by a single physical IoT device""",
        r"""First, while evaluation across three independent corpora demonstrates consistent directionality for dense+BM25 retrieval across distinct data sources, out-of-distribution evaluation is bounded by a single physical IoT device"""
    ),

    # 12. Section VII: Conclusion - graph zero additional correct answers and corpus gain heterogeneity
    (
        r"""{\color{red}Conversely, the evaluated unpruned two-hop NetworkX BFS graph architecture with fixed top-5 integration provided no measurable accuracy benefit under observed benchmark routing, while incurring 1.5--2.6$\times$ median latency overhead; router-dispatched Tier-1 evaluation and oracle routing confirmed zero additional correct answers over dense retrieval alone. Config~B (dense+BM25) achieved higher observed accuracy than Config~A with a comparatively modest +16.5\% median latency increase (0.92\,s vs.\ 0.79\,s), offering consistent configuration-level gains across corpora.}""",
        r"""{\color{red}Conversely, the evaluated unpruned two-hop NetworkX BFS graph architecture with fixed top-5 integration provided no measurable accuracy benefit under observed benchmark routing, while incurring 1.47--2.21$\times$ median latency overhead relative to non-graph baselines (up to 2.56$\times$ for Config~D over Config~A on held-out data); router-dispatched Tier-1 evaluation and the oracle-routing analysis yielded zero additional correct answers over dense retrieval alone under the evaluated setup. Config~B (dense+BM25) achieved higher observed accuracy than Config~A with a comparatively modest +16.5\% median latency increase (0.92\,s vs.\ 0.79\,s), with higher observed accuracy across all three evaluated corpora (+2.0\,pp, +11.0\,pp, +30.0\,pp), although the magnitude of the difference varied substantially by corpus.}""",
        r"""Conversely, the evaluated unpruned two-hop NetworkX BFS graph architecture with fixed top-5 integration provided no measurable accuracy benefit under observed benchmark routing, while incurring 1.5--2.6$\times$ median latency overhead; router-dispatched Tier-1 evaluation and oracle routing confirmed zero additional correct answers over dense retrieval alone. Config~B (dense+BM25) achieved higher observed accuracy than Config~A with a comparatively modest +16.5\% median latency increase (0.92\,s vs.\ 0.79\,s), offering consistent configuration-level gains across corpora.""",
        r"""Conversely, the evaluated unpruned two-hop NetworkX BFS graph architecture with fixed top-5 integration provided no measurable accuracy benefit under observed benchmark routing, while incurring 1.47--2.21$\times$ median latency overhead relative to non-graph baselines (up to 2.56$\times$ for Config~D over Config~A on held-out data); router-dispatched Tier-1 evaluation and the oracle-routing analysis yielded zero additional correct answers over dense retrieval alone under the evaluated setup. Config~B (dense+BM25) achieved higher observed accuracy than Config~A with a comparatively modest +16.5\% median latency increase (0.92\,s vs.\ 0.79\,s), with higher observed accuracy across all three evaluated corpora (+2.0\,pp, +11.0\,pp, +30.0\,pp), although the magnitude of the difference varied substantially by corpus."""
    )
]

for idx, (t_tex, r_tex, t_clean, r_clean) in enumerate(replacements):
    if t_tex not in tex:
        print(f"FAILED replacement {idx+1} in paper.tex:\n{t_tex[:60]}...")
        assert False
    tex = tex.replace(t_tex, r_tex, 1)

    if t_clean not in clean:
        print(f"FAILED replacement {idx+1} in paper_clean.tex:\n{t_clean[:60]}...")
        assert False
    clean = clean.replace(t_clean, r_clean, 1)
    print(f"Applied replacement {idx+1}")

with open(TEX_FILE, "w", encoding="utf-8") as f:
    f.write(tex)

with open(CLEAN_FILE, "w", encoding="utf-8") as f:
    clean = f.write(clean)

print("\nAll substantive peer-reviewer improvements successfully applied!")
