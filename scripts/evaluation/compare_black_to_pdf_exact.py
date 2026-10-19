#!/usr/bin/env python3
"""
compare_black_to_pdf_exact.py
-----------------------------
Compares every uncolored (black) paragraph in paper.tex to the original PDF.
Outputs:
- EXACT MATCH (found verbatim in PDF)
- NEAR MATCH (minor spacing or punctuation or LaTeX math/cite differences)
- DIVERGENCE (actual wording difference that is NOT in red)
"""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
TEX_FILE = ROOT / "paper.tex"
PDF_TXT = ROOT / "scratch_uploaded_pdf_text.txt"

with open(TEX_FILE, "r", encoding="utf-8") as f:
    tex = f.read()

with open(PDF_TXT, "r", encoding="utf-8") as f:
    pdf = f.read()

# Normalize PDF
# Un-hyphenate words broken at line ends
pdf_norm = re.sub(r'(\w+)-\n(\w+)', r'\1\2', pdf)
pdf_norm = pdf_norm.replace('\n', ' ')
pdf_norm = re.sub(r'\s+', ' ', pdf_norm)

# Extract black text from paper.tex body
doc_start = tex.find(r'\begin{document}')
tex_body = tex[doc_start + len(r'\begin{document}'):]

pos = 0
n = len(tex_body)
black_segments = []

while pos < n:
    idx = tex_body.find(r'{\color{red}', pos)
    if idx == -1:
        black_segments.append(tex_body[pos:])
        break
    else:
        black_segments.append(tex_body[pos:idx])
        brace_count = 1
        c = idx + len(r'{\color{red}')
        while c < n and brace_count > 0:
            if tex_body[c] == '{':
                brace_count += 1
            elif tex_body[c] == '}':
                brace_count -= 1
            c += 1
        pos = c

# Now join black segments or process each paragraph
full_black_tex = "".join(black_segments)

# Remove environments like figure, table, tikzpicture, thebibliography
# But let's check captions! Captions are in tables/figures.
clean_black = re.sub(r'%.*', '', full_black_tex)
# Remove thebibliography
clean_black = re.sub(r'\\begin\{thebibliography\}.*?\\end\{thebibliography\}', '', clean_black, flags=re.DOTALL)
# Split into paragraphs by \n\n
paras = [p.strip() for p in clean_black.split('\n\n') if p.strip()]

def to_words(s):
    # remove latex commands
    s = re.sub(r'\\(section|subsection|subsubsection|paragraph)\*?\{([^}]*)\}', r'\2', s)
    s = re.sub(r'\\(textbf|textit|emph|textsc|texttt)\{([^}]*)\}', r'\2', s)
    s = re.sub(r'\\[a-zA-Z]+', ' ', s)
    s = re.sub(r'[\{\}\$~&_#\^\\\[\]\(\)]', ' ', s)
    s = re.sub(r'[^a-zA-Z0-9\s]', ' ', s)
    return [w for w in s.split() if len(w) > 0]

pdf_words = to_words(pdf_norm)
pdf_word_str = " ".join(pdf_words).lower()

print(f"Total black paragraphs in paper.tex: {len(paras)}")
divergent_paras = []

for idx, p in enumerate(paras):
    p_words = to_words(p)
    if len(p_words) < 6:
        continue
    # Check 6-word shingles
    total_shingles = max(1, len(p_words) - 5)
    matched_shingles = 0
    for s in range(total_shingles):
        shingle = " ".join(p_words[s:s+6]).lower()
        if shingle in pdf_word_str:
            matched_shingles += 1
    
    ratio = matched_shingles / total_shingles
    if ratio < 0.70:
        divergent_paras.append((idx, ratio, p, p_words))

print(f"Divergent paragraphs found: {len(divergent_paras)}")
for idx, ratio, raw, words in divergent_paras:
    print(f"\n==========================================")
    print(f"PARAGRAPH {idx} (Match ratio: {ratio:.2f}):")
    print(f"RAW:\n{raw[:300]}")
