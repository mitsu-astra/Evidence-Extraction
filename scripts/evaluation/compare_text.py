import re
import sys
from pathlib import Path

def clean_text(tex):
    # remove comments
    tex = re.sub(r'%.*$', '', tex, flags=re.MULTILINE)
    # remove color commands
    tex = re.sub(r'\\color\{[^}]+\}', '', tex)
    # remove formatting commands but keep content
    tex = re.sub(r'\\(?:textbf|textit|emph|textsc|texttt)\{([^}]*)\}', r'\1', tex)
    # remove math inline delimiters or normalize
    # normalize whitespace
    tex = re.sub(r'\s+', ' ', tex).strip()
    return tex

root = Path(".")
p_tex = (root / "paper.tex").read_text(encoding="utf-8")
c_tex = (root / "paper_clean.tex").read_text(encoding="utf-8")

# Let's inspect specific sections that were previously modified
sections = [
    ("Operational Costs", r"\\textbf\{Operational Costs", r"\\subsection"),
    ("Scope of Negative Result", r"\\textbf\{Scope of Negative Result\}", r"\\textbf\{Evidence-Based Forensic Retrieval Guidelines\}"),
    ("Corpus Scope", r"\\textbf\{Corpus Scope and Query Distribution\}", r"\\textbf\{Graph Design\}"),
    ("Future Work", r"\\section\{Future Work\}", r"\\section\{Conclusion\}"),
    ("Conclusion", r"\\section\{Conclusion\}", r"\\section\*\{Data Availability\}"),
]

for name, start_pat, end_pat in sections:
    m_p = re.search(f"({start_pat}.*?){end_pat}", p_tex, re.DOTALL)
    m_c = re.search(f"({start_pat}.*?){end_pat}", c_tex, re.DOTALL)
    if not m_p:
        print(f"FAILED to find {name} in paper.tex")
        continue
    if not m_c:
        print(f"FAILED to find {name} in paper_clean.tex")
        continue
    txt_p = clean_text(m_p.group(1))
    txt_c = clean_text(m_c.group(1))
    if txt_p == txt_c:
        print(f"✓ {name}: PERFECT MATCH")
    else:
        print(f"✗ {name}: DIVERGENCE DETECTED!")
        print(f"  paper.tex:       {txt_p[:120]} ... {txt_p[-100:]}")
        print(f"  paper_clean.tex: {txt_c[:120]} ... {txt_c[-100:]}")

