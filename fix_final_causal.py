import re

with open("research_paper.md", "r") as f:
    text = f.read()

# Fix 1: Config B definition
old_b = r"- Config B \(Dense \+ BM25\): Hybrid dense-sparse retrieval with RRF\. Note that because the router can assign queries to GRAPH intent, and GRAPH fallback defaults directly to dense retrieval, Config B disables BM25 for queries routed to GRAPH\. Therefore, Config B is not a uniform Dense\+BM25 intervention across all queries, but rather an end-to-end configuration operating under the routing pipeline\."
new_b = "- Config B (Dense + BM25): Hybrid dense-sparse retrieval with RRF. Note that because the router can assign queries to GRAPH intent, and GRAPH fallback defaults directly to dense retrieval, Config B disables BM25 for queries routed to GRAPH. Consequently, while Config B provides BM25 fusion for Tier-1 and Tier-2 queries (which are routed to VECTOR or KEYWORD intents), it falls back to Dense-only retrieval for GRAPH-routed queries (such as most Tier-3 queries). Therefore, Config B is an end-to-end configuration operating under the routing pipeline rather than a uniform Dense+BM25 intervention."
text = re.sub(old_b, new_b, text)

# Fix 2: Abstract causal statement
text = text.replace("Dense + BM25 improves overall accuracy", "the BM25-enabled end-to-end configuration demonstrated substantially better overall accuracy")

# Fix 3: Conclusion causal statement
# Original spans across lines
text = re.sub(r"1\. Dense \+ BM25 hybrid retrieval achieves statistically significant\s*accuracy gains over Dense-only retrieval", 
              "1. The BM25-enabled end-to-end configuration (Config B) was substantially better than Dense-only retrieval, achieving statistically significant accuracy gains in the pre-specified canonical comparison and the sequestered HeimVision comparison", text, flags=re.DOTALL)

with open("research_paper.md", "w") as f:
    f.write(text)
print("Updated causal wording.")
