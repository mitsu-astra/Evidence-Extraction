import re
with open("research_paper.md", "r") as f:
    text = f.read()

# Replace the continuous marginal formulation and the confirming statement
pattern = r"= 0\.864 \(κ = 0\.864 with continuous marginal formulation\), confirming\s+strong alignment with human expert assessment\."
replacement = "= 0.864, providing preliminary evidence of agreement between the automated judge and human adjudication."
text = re.sub(pattern, replacement, text)

with open("research_paper.md", "w") as f:
    f.write(text)
print("Updated kappa wording")
