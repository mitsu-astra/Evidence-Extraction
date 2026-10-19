#!/usr/bin/env python3
"""
apply_advisor_edits.py - Apply all 15 confirmed advisor edits to paper_clean.tex
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent

with open(ROOT / "paper_clean.tex") as f:
    clean = f.read()

replacements = [
    # Item 1: V-B first sentence
    (
        r"""Graph-enabled configurations showed no statistically significant Tier-3 advantage (Config~C vs.\ A: legacy $p{=}0.2891$, strict $p{=}0.1797$; Config~D vs.\ B: non-significant). Config~C achieved 50.0\% vs.\ 50.5\% for A; Config~D achieved 55.5\% vs.\ 57.0\% for B. On the held-out corpus, Config~C matched A at 12.0\%; Config~D achieved 38.0\% vs.\ 42.0\% for B.""",
        r"""Graph-enabled configurations showed no overall accuracy advantage over non-graph baselines (Config~C achieved 50.0\% vs.\ 50.5\% for A; Config~D achieved 55.5\% vs.\ 57.0\% for B; both differences non-significant). Because the benchmark router dispatched Tier-3 queries to the vector backend, Tier-3 comparisons between Config~C and A (and D and B) reflect identical execution paths rather than graph performance; graph traversal was evaluated only on the Tier-1 queries routed to it (where Config~C achieved 57.5\% vs.\ 60.0\% for A). On the held-out corpus, Config~C matched A at 12.0\%; Config~D achieved 38.0\% vs.\ 42.0\% for B."""
    ),
    # Item 2 & 12: IV-I gains distributed across tiers and Dense-40 wording
    (
        r"""While numerically higher under identical routing, this subset difference is non-significant, indicating headline gains concentrated in Tier-1 queries. Evaluating pre-compression candidate pools, a 40-candidate dense pool (\emph{Dense-40}) produced identical top-5 candidates to \emph{Dense-20} (Hit@5: 58.0\%, Recall@5: 49.6\%, MRR: 0.479), confirming that extending candidate depth without a complementary modality cannot introduce missing lexical evidence into top positions. In contrast, fusing 20 dense and 20 sparse candidates via RRF elevated Hit@5 to \textbf{65.0\%} (+7.0\,pp), Recall@5 to \textbf{54.7\%} (+5.1\,pp), and Tier-2 Hit@5 to \textbf{68.2\%} (vs.\ 63.6\% for Dense-40), demonstrating that lexical complementarity drives the retrieval gains.""",
        r"""While numerically higher under identical routing, this subset difference is non-significant; on the canonical benchmark, gains were distributed across tiers (Tier-1 +5, Tier-2 +4, Tier-3 +4 queries), whereas on the held-out corpus gains were concentrated in Tier-1. Evaluating pre-compression candidate pools, a 40-candidate dense pool (\emph{Dense-40}) produced identical top-5 candidates to \emph{Dense-20} (Hit@5: 58.0\%, Recall@5: 49.6\%, MRR: 0.479), consistent with extending candidate depth without a complementary modality failing to introduce missing lexical evidence into top positions (since top-5 ranking is identical by construction). In contrast, fusing 20 dense and 20 sparse candidates via RRF elevated Hit@5 to \textbf{65.0\%} (+7.0\,pp), Recall@5 to \textbf{54.7\%} (+5.1\,pp), and Tier-2 Hit@5 to \textbf{68.2\%} (vs.\ 63.6\% for Dense-40), consistent with lexical complementarity driving the retrieval gains."""
    ),
    # Item 3: Table X Config C Norm Exact Acc
    (
        r"""Norm.\ Exact Acc.\     & 50.5\% & 57.0\% & 50.5\% & 55.5\% \\""",
        r"""Norm.\ Exact Acc.\     & 50.5\% & 57.0\% & 50.0\% & 55.5\% \\"""
    ),
    # Item 4 & 10: III-H audit comparator & domain expert
    (
        r"""\textbf{Expanded Human Audit.} To assess evaluator reliability, an expanded stratified sample of 120 predictions (40/tier, seed 42, balanced across all three disk-image corpora and all four configurations, averaging 10 predictions per tier-configuration stratum) was independently audited by two forensic annotators with configuration identities blinded, resolving discrepancies by consensus. The comparison against the independent strict automated judge (gpt-4o-mini; Table~\ref{tab:audit}) yielded 96.7\% observed agreement (116/120) and Cohen's $\kappa = 0.933$ (bootstrap 95\% CI: [0.864, 0.983]), strengthening the baseline strict-judge agreement (95.0\%, $\kappa = 0.886$).""",
        r"""\textbf{Expanded Human Audit.} To assess evaluator reliability, an expanded stratified sample of 120 predictions (40/tier, seed 42, balanced across all three disk-image corpora and all four configurations, averaging 10 predictions per tier-configuration stratum) was independently audited by a forensic domain expert with configuration identities blinded. Comparing audited outcomes against the automated benchmark pipeline (evaluating Tiers 1--2 [80 items] against deterministic matching rules, and Tier 3 [40 items] against the strict gpt-4o-mini judge; Table~\ref{tab:audit}) yielded 96.7\% observed agreement (116/120) and Cohen's $\kappa = 0.933$ (bootstrap 95\% CI: [0.864, 0.983]), corroborating automated evaluation fidelity."""
    ),
    # Item 5: Table XI Routing -> Fallback
    (
        r"""\textbf{Config} & \textbf{Routing} & \textbf{Chunking} & \textbf{Retrieval} & \textbf{Gen.} & \textbf{Eval.} & \textbf{Total} \\""",
        r"""\textbf{Config} & \textbf{Fallback} & \textbf{Chunking} & \textbf{Retrieval} & \textbf{Gen.} & \textbf{Eval.} & \textbf{Total} \\"""
    ),
    (
        r"""into five mutually exclusive stages: routing misdirection, chunking representation loss, candidate retrieval miss, generation failure, and evaluation discrepancy.""",
        r"""into five mutually exclusive stages: fallback-path failures (on queries routed away from disabled backends), chunking representation loss, candidate retrieval miss, generation failure, and evaluation discrepancy."""
    ),
    (
        r"""routing boundaries (0\%--16.2\%)""",
        r"""fallback-path failures (0\%--16.2\%)"""
    ),
    # Item 6: III-D compression reference
    (
        r"""As evaluated in Table~\ref{tab:retrieval_extended}, post-compression context chunks achieve Hit@5 of 44.0\% (Dense) and 49.0\% (Dense+BM25), while raw pre-compression pools achieve 58.0\% (Dense-20) and 65.0\% (Dense+BM25 RRF).""",
        r"""Post-compression context chunks achieve Hit@5 of 44.0\% (Dense) and 49.0\% (Dense+BM25; Table~\ref{tab:retrieval_extended}), while in candidate-pool ablations raw pre-compression pools reach 58.0\% (Dense-20) and 65.0\% (Dense+BM25 RRF; Section~IV-I)."""
    ),
    # Item 7: Conclusion caveats
    (
        r"""\section{Conclusion}

This study evaluated dense, sparse, and graph retrieval configurations for forensic question answering across NTFS and Linux Ext3/FAT32 images. Dense retrieval provides a viable baseline (50.5\%). Adding BM25 significantly improves canonical accuracy to 57.0\% under strict ($p{=}0.0043$) and legacy ($p{=}0.0072$) judges, with deterministic Tier-1/2 ($N{=}150$) showing an unadjusted advantage ($b{=}11, c{=}2, p{=}0.0225$; Holm $p{=}0.0900$). In router-invariant Tier-2 queries ($N{=}110$), BM25 reached 50.9\% vs.\ 47.3\% ($b{=}5, c{=}1, p{=}0.2188$), alongside a substantial held-out gain (12.0\%$\to$42.0\%, Holm $p{=}0.0004$). BM25 expanded retrieval coverage: Hit@1 (30.0\%$\to$34.5\%), Hit@5 (44.0\%$\to$49.0\%), Recall@5 (36.8\%$\to$41.9\%), and MRR (0.357$\to$0.403). Retrieval misses dominated errors (237/374, 63.4\%) over generation failures (54, 14.4\%).

Conversely, unpruned two-hop graph retrieval provided no measurable accuracy benefit while incurring 1.5--2.6$\times$ median latency overhead; oracle routing confirmed zero additional correct answers over dense retrieval alone under observed routing. Config~B (dense+BM25) delivered the most favorable trade-off, offering robust accuracy gains with a modest +16.5\% median latency increase (0.92\,s vs.\ 0.79\,s).""",
        r"""This study evaluated dense, sparse, and graph retrieval configurations for forensic question answering across NTFS and Linux Ext3/FAT32 images. Dense retrieval provides a viable baseline (50.5\%). Adding BM25 significantly improves canonical accuracy to 57.0\% under strict ($p{=}0.0043$) and legacy ($p{=}0.0072$) judges, with deterministic Tier-1/2 ($N{=}150$) showing an unadjusted advantage ($b{=}11, c{=}2, p{=}0.0225$; Holm $p{=}0.0900$). In router-invariant Tier-2 queries ($N{=}110$), BM25 reached 50.9\% vs.\ 47.3\% ($b{=}5, c{=}1, p{=}0.2188$), alongside a substantial held-out gain (12.0\%$\to$42.0\%, Holm $p{=}0.0004$). BM25 expanded retrieval coverage: Hit@1 (30.0\%$\to$34.5\%), Hit@5 (44.0\%$\to$49.0\%), Recall@5 (36.8\%$\to$41.9\%), and MRR (0.357$\to$0.403). Retrieval misses dominated errors (237/374, 63.4\%) over generation failures (54, 14.4\%). However, out-of-distribution evaluation is bounded by a single held-out IoT device (150\,GB HeimVision NVR), which cannot establish universal forensic generalization.

Conversely, unpruned two-hop graph retrieval provided no measurable accuracy benefit while incurring 1.5--2.6$\times$ median latency overhead; because the router dispatched Tier-3 queries to vector retrieval, graph traversal was evaluated only on the Tier-1 queries routed to it, where oracle routing confirmed zero additional correct answers over dense retrieval alone. Config~B (dense+BM25) delivered the most favorable trade-off, offering robust accuracy gains with a modest +16.5\% median latency increase (0.92\,s vs.\ 0.79\,s)."""
    ),
    # Item 8: Delete post-hoc power > 99.9%
    (
        r"""In paired discordant outcomes, 15 pairs favored Config~B and 0 favored Config~A ($b{=}15, c{=}0$), yielding $p{=}6.10{\times}10^{-5}$ (Holm-adjusted $p{=}0.0004$; post-hoc power $>99.9\%$).""",
        r"""In paired discordant outcomes, 15 pairs favored Config~B and 0 favored Config~A ($b{=}15, c{=}0$), yielding $p{=}6.10{\times}10^{-5}$ (Holm-adjusted $p{=}0.0004$)."""
    ),
    # Item 9: IV-C.1 wording
    (
        r"""\textbf{1) Primary Analysis (Canonical Benchmark):} The primary evaluation on the 200-query benchmark yielded $b{=}17$ and $c{=}4$ discordant pairs favoring Config B, corresponding to $p{=}0.0072$.""",
        r"""\textbf{1) Primary Analysis (Canonical Benchmark):} The primary evaluation on the 200-query benchmark yielded 17 discordant pairs favoring Config~B and 4 favoring Config~A ($b{=}17, c{=}4$), corresponding to $p{=}0.0072$."""
    ),
    # Item 11: HYBRID paragraph
    (
        r"""\textbf{HYBRID Routing Analysis \& Targeted Evaluation.} Forensic triage queries naturally bifurcate: aggregate questions (``How many files/users?'') map to GRAPH, while artifact lookups (``What is the hash/path of file~X?'') map to VECTOR. Because standard benchmark queries rarely demand simultaneous relational traversal and lexical lookup, the router dispatched zero queries to HYBRID in the primary 250-query benchmark. To evaluate HYBRID capability independent of router dispatch, we conducted an exploratory evaluation on 24 synthesized cross-modal queries requiring joint relational and lexical evidence (e.g., correlating encrypted containers with user accounts). Executing the HYBRID retrieval path (fusing two-hop graph neighbor attributes with dense-sparse vector chunks via RRF) achieved \textbf{62.5\%} accuracy (15/24, 95\% Wilson CI [42.7, 78.8]), numerically higher than VECTOR-only (41.7\%, 10/24, [24.5, 61.2]) and GRAPH-only (37.5\%, 9/24, [21.2, 57.3]), though with overlapping confidence intervals. Scored via deterministic matching rules along forced execution paths, this $N{=}24$ exploratory test indicates that the HYBRID architecture provides complementary benefit when queries demand cross-modal joins, though it is not part of the pre-specified confirmatory statistical family (Section~III-J) and benchmark comparisons characterize backend availability under the observed routing policy.""",
        r"""\textbf{HYBRID Routing Analysis \& Targeted Evaluation.} Forensic triage queries naturally bifurcate: aggregate questions (``How many files/users?'') map to GRAPH, while artifact lookups (``What is the hash/path of file~X?'') map to VECTOR. Because standard benchmark queries rarely demand simultaneous relational traversal and lexical lookup, the router dispatched zero queries to HYBRID in the primary 250-query benchmark. To evaluate HYBRID capability independent of router dispatch, we evaluated 24 synthesized cross-modal queries manually constructed from Corpus~1 and Corpus~2 disk images, each requiring joint relational linkage and lexical lookup (e.g., correlating user accounts with encrypted container file hashes). Bypassing the router to force execution paths within Config~D's retrieval pipeline, the HYBRID path (fusing 2-hop graph neighbor metadata with dense+BM25 candidates via RRF) achieved \textbf{62.5\%} accuracy (15/24, 95\% Wilson CI [42.7, 78.8]), numerically higher than forced VECTOR-only (41.7\%, 10/24, [24.5, 61.2]) and forced GRAPH-only (37.5\%, 9/24, [21.2, 57.3]), with overlapping confidence intervals. Scored via deterministic rules along forced execution paths, this exploratory test suggests that the HYBRID architecture may provide complementary benefit when queries demand cross-modal joins, though it is not part of the pre-specified confirmatory family (Section~III-J)."""
    ),
    # Item 13: Fallback rule (2)
    (
        r"""(2)~\emph{Backend fallback:} If the router requests a modality disabled in the active configuration, the request falls back to dense vector retrieval. When BM25 is enabled, queries routed to VECTOR intent execute a hybrid dense-sparse retrieval path, fusing candidates using RRF.""",
        r"""(2)~\emph{Backend fallback:} If the router requests a modality disabled in the active configuration, the request falls back to the configuration's available vector backend: pure dense retrieval in Configs~A and C, and hybrid dense+BM25 retrieval with RRF in Configs~B and D."""
    ),
    # Item 14: References [3] and [6]
    (
        r"""\bibitem{peng2024graphragsurvey}
B.~Peng, Y.~Zhu, Y.~Liu, X.~Bo, H.~Shi, C.~Hong, Y.~Zhang, and S.~Tang, ``Graph retrieval-augmented generation: A survey,'' \emph{ACM Transactions on Information Systems}, 2024, arXiv:2408.08921.""",
        r"""\bibitem{peng2024graphragsurvey}
B.~Peng, Y.~Zhu, Y.~Liu, X.~Bo, H.~Shi, C.~Hong, Y.~Zhang, and S.~Tang, ``Graph retrieval-augmented generation: A survey,'' \emph{arXiv preprint arXiv:2408.08921}, 2024."""
    ),
    (
        r"""\bibitem{thakur2021beir}
N.~Thakur, N.~Reimers, A.~R\"{u}ckl\'{e}, A.~Srivastava, and I.~Gurevych, ``BEIR: A heterogeneous benchmark for zero-shot evaluation of information retrieval,'' in \emph{Proc. Advances in Neural Information Processing Systems (NeurIPS)}, vol.~34, 2021, pp.~29438--29456.""",
        r"""\bibitem{thakur2021beir}
N.~Thakur, N.~Reimers, A.~R\"{u}ckl\'{e}, A.~Srivastava, and I.~Gurevych, ``BEIR: A heterogeneous benchmark for zero-shot evaluation of information retrieval models,'' in \emph{Proc. 35th Conference on Neural Information Processing Systems (NeurIPS) Datasets and Benchmarks Track}, 2021."""
    ),
    # Item 15: Minor items
    (
        r"""the 12.0\%$\to$42.0\% held-out gain ($p{=}6.10{\times}10^{-5}$) shows robustness under frozen parameters, though held-out Tier-3 ($N{=}10$) exhibits wide Wilson CIs [0.057, 0.510].""",
        r"""the 12.0\%$\to$42.0\% held-out gain ($p{=}6.10{\times}10^{-5}$) suggests preliminary out-of-distribution resilience under frozen parameters, though held-out Tier-3 ($N{=}10$) exhibits wide Wilson CIs [0.057, 0.510]."""
    ),
    (
        r"""\textbf{Design Constraints.} Graph findings are bounded by unpruned 2-hop BFS (Section~VIII). The router (openai/gpt-oss-20b) and generator (openai/gpt-oss-120b) share a common model family, potentially introducing correlated inductive biases.""",
        r"""\textbf{Design Constraints.} Graph findings are bounded by unpruned 2-hop BFS (Section~VIII). The router (openai/gpt-oss-20b) and generator (openai/gpt-oss-120b) share a common model family, potentially introducing correlated inductive biases. Additionally, the router was not independently validated against gold intent labels, and HYBRID intent was never dispatched in the primary 250-query benchmark."""
    )
]

for idx, (target, repl) in enumerate(replacements):
    if target not in clean:
        print(f"FAILED to find replacement {idx+1}: {target[:50]}...")
        assert False
    clean = clean.replace(target, repl, 1)
    print(f"Applied replacement {idx+1}")

with open(ROOT / "paper_clean.tex", "w") as f:
    f.write(clean)

print("Successfully wrote updated paper_clean.tex!")
