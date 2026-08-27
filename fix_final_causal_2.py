with open("research_paper.md", "r") as f:
    text = f.read()

text = text.replace("RQ1: Does sparse BM25 fusion provide a statistically significant accuracy",
                    "RQ1: Does the BM25-enabled configuration demonstrate a statistically significant accuracy")

text = text.replace("BM25 Gain", "Config B Diff")

with open("research_paper.md", "w") as f:
    f.write(text)
print("Updated causal remnants 2.")
