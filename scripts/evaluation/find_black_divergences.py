#!/usr/bin/env python3
"""
find_black_divergences.py
-------------------------
Identifies every segment of black text in paper.tex that does not appear in the
original uploaded PDF (scratch_uploaded_pdf_text.txt).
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

# Extract all black chunks from paper.tex
doc_start = tex.find(r'\begin{document}')
tex_body = tex[doc_start + len(r'\begin{document}'):]

pos = 0
n = len(tex_body)
black_chunks = []

while pos < n:
    idx = tex_body.find(r'{\color{red}', pos)
    if idx == -1:
        black_chunks.append((pos, tex_body[pos:]))
        break
    else:
        black_chunks.append((pos, tex_body[pos:idx]))
        brace_count = 1
        c = idx + len(r'{\color{red}')
        while c < n and brace_count > 0:
            if tex_body[c] == '{':
                brace_count += 1
            elif tex_body[c] == '}':
                brace_count -= 1
            c += 1
        pos = c

# Normalize PDF text
# Remove linebreaks, hyphens at line ends, multiple spaces
clean_pdf = re.sub(r'(\w+)-\n(\w+)', r'\1\2', pdf)
clean_pdf = re.sub(r'\s+', ' ', clean_pdf)
clean_pdf_lower = clean_pdf.lower()

# Function to extract plain text sentences from LaTeX black chunk
def get_sentences(chunk):
    # Remove comments
    chunk = re.sub(r'%.*', '', chunk)
    # Remove tables, figures, math
    chunk = re.sub(r'\\begin\{(?:table|figure|tikzpicture|tabular|lstlisting)\*?\}.*?\\end\{(?:table|figure|tikzpicture|tabular|lstlisting)\*?\}', '', chunk, flags=re.DOTALL)
    chunk = re.sub(r'\\begin\{thebibliography\}.*?\\end\{thebibliography\}', '', chunk, flags=re.DOTALL)
    # Remove environments like equation
    chunk = re.sub(r'\\begin\{equation\*?\}.*?\\end\{equation\*?\}', '', chunk, flags=re.DOTALL)
    # Remove section commands
    chunk = re.sub(r'\\(?:section|subsection|subsubsection|paragraph)\*?\{([^}]*)\}', r'\1', chunk)
    # Replace ~ with space
    chunk = chunk.replace('~', ' ')
    # Split by paragraph or sentence
    # Remove other latex commands
    chunk = re.sub(r'\\[a-zA-Z]+(\[[^\]]*\])?(\{[^}]*\})?', ' ', chunk)
    chunk = re.sub(r'[\{\}\$\\_^&#]', ' ', chunk)
    
    # Split into lines/sentences
    lines = [l.strip() for l in chunk.split('\n') if l.strip()]
    return lines

divergences = []
for i, (offset, chunk) in enumerate(black_chunks):
    lines = get_sentences(chunk)
    for line in lines:
        # Check phrases of 6 words
        words = [w for w in re.sub(r'[^a-zA-Z0-9]', ' ', line).split() if len(w) > 1]
        if len(words) < 5:
            continue
        # Check sliding 5-word shingles
        matched = False
        for start in range(max(1, len(words) - 4)):
            shingle = ' '.join(words[start:start+5]).lower()
            if shingle in clean_pdf_lower:
                matched = True
                break
        if not matched:
            divergences.append((i, ' '.join(words), line))

print(f"Total divergences found: {len(divergences)}")
for chunk_id, words_str, raw_line in divergences:
    print(f"\n[Chunk {chunk_id}]")
    print(f"  Words: {words_str[:120]}")
    print(f"  Raw:   {raw_line[:120]}")
