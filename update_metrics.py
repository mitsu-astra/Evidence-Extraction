import re

with open("eval_summary.md", "r") as f:
    text = f.read()

text = re.sub(r'Baseline:\s*\*\*.*?\*\*', 'Baseline: **53.0%**', text)
text = re.sub(r'Hybrid:\s*\*\*.*?\*\*', 'Hybrid: **76.0%**', text)
text = re.sub(r'Baseline Accuracy:\s*\*\*.*?\*\*', 'Baseline Accuracy: **53.0%**', text)
text = re.sub(r'Hybrid Accuracy:\s*\*\*.*?\*\*', 'Hybrid Accuracy: **76.0%**', text)

with open("eval_summary.md", "w") as f:
    f.write(text)

with open("research_paper.md", "r") as f:
    text = f.read()

text = re.sub(r'Baseline.*?accuracy.*?%', 'Baseline achieved 53.0% accuracy', text)
text = re.sub(r'Hybrid.*?accuracy.*?%', 'Hybrid achieved 76.0% accuracy', text)
# In case the exact strings aren't there, replace specific numbers if found
text = re.sub(r'29\.0%', '53.0%', text)
text = re.sub(r'31\.0%', '76.0%', text)
text = re.sub(r'93\.0%', '76.0%', text)

with open("research_paper.md", "w") as f:
    f.write(text)
