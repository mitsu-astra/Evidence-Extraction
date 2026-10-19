#!/usr/bin/env python3
"""
exhaustive_black_text_audit.py
------------------------------
Extracts every black (non-red) text fragment from paper.tex and checks whether
it matches the text in the original 6-page submission PDF verbatim (modulo whitespace,
line-breaks, hyphenation, and standard LaTeX/PDF formatting differences).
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

# Normalize PDF text for matching
# 1. Un-hyphenate words broken across lines: e.g. "held-\nout" -> "held-out" or "heldout"
pdf_norm = re.sub(r'(\w+)-\n(\w+)', r'\1-\2', pdf)
pdf_norm = re.sub(r'\s+', ' ', pdf_norm)
# Common ligatures or OCR artifacts
pdf_norm = pdf_norm.replace('ﬁ', 'fi').replace('ﬂ', 'fl').replace('–', '--').replace('—', '---')

# Extract black text from paper.tex
# Find start of document
doc_start = tex.find(r'\begin{document}')
tex_body = tex[doc_start + len(r'\begin{document}'):]

# Parse {\color{red} ... }
pos = 0
n = len(tex_body)
black_chunks = []
red_chunks = []

while pos < n:
    idx = tex_body.find(r'{\color{red}', pos)
    if idx == -1:
        black_chunks.append((pos, tex_body[pos:]))
        break
    else:
        black_chunks.append((pos, tex_body[pos:idx]))
        # Track nested braces
        brace_count = 1
        c = idx + len(r'{\color{red}')
        while c < n and brace_count > 0:
            if tex_body[c] == '{':
                brace_count += 1
            elif tex_body[c] == '}':
                brace_count -= 1
            c += 1
        red_chunks.append((idx, tex_body[idx:c]))
        pos = c

print(f"Total black chunks extracted: {len(black_chunks)}")

def clean_latex(s):
    # Remove comments
    s = re.sub(r'%.*', '', s)
    # Remove LaTeX formatting macros but retain text
    s = re.sub(r'\\(?:textbf|textit|emph|textsc|texttt|section|subsection|subsubsection|paragraph)\{([^}]*)\}', r'\1', s)
    # Remove environments like tabular, figure, etc.
    s = re.sub(r'\\begin\{(?:table|figure|tikzpicture|tabular|lstlisting)\*?\}.*?\\end\{(?:table|figure|tikzpicture|tabular|lstlisting)\*?\}', '', s, flags=re.DOTALL)
    # Remove bibliography
    s = re.sub(r'\\begin\{thebibliography\}.*?\\end\{thebibliography\}', '', s, flags=re.DOTALL)
    # Remove commands with arguments
    s = re.sub(r'\\(?:cite|ref|label|pageref|eqref|url)\{[^}]*\}', '', s)
    # Remove math mode expressions or delimiters
    s = re.sub(r'\$[^$]*\$', '', s)
    # Remove single latex commands like \smallskip, \noindent, etc.
    s = re.sub(r'\\[a-zA-Z]+', '', s)
    # Remove formatting characters
    s = re.sub(r'[\{\}\~&_\\#\^]', '', s)
    # Normalize whitespace
    s = re.sub(r'\s+', ' ', s).strip()
    return s

def normalize_for_comparison(s):
    s = s.lower()
    s = re.sub(r'[^a-z0-9]', '', s)
    return s

pdf_norm_comp = normalize_for_comparison(pdf_norm)

results = []
divergences = []

for i, (offset, chunk) in enumerate(black_chunks):
    clean = clean_latex(chunk)
    if not clean:
        continue
    # Break into sentences or clauses of ~10 words
    words = clean.split()
    if len(words) < 5:
        continue
    
    # Check sliding phrases
    window_size = 8
    chunk_matched = True
    unmatched_phrases = []
    
    for start in range(0, len(words), 6):
        phrase = " ".join(words[start:start+window_size])
        if len(phrase.split()) < 4:
            continue
        phrase_comp = normalize_for_comparison(phrase)
        if phrase_comp not in pdf_norm_comp:
            # Let's try smaller sub-phrase
            sub_phrase = " ".join(words[start:start+5])
            sub_comp = normalize_for_comparison(sub_phrase)
            if sub_comp not in pdf_norm_comp:
                unmatched_phrases.append(phrase)
                chunk_matched = False
                
    if chunk_matched:
        results.append((i, "MATCH", clean[:60]))
    else:
        divergences.append((i, unmatched_phrases, clean))

print(f"\n--- BLACK TEXT COMPARISON RESULTS ---")
print(f"Chunks checked: {len(results) + len(divergences)}")
print(f"Matched chunks: {len(results)}")
print(f"Divergences found: {len(divergences)}")

if divergences:
    print("\nDetailed Divergences:")
    for idx, un_phrases, full_clean in divergences:
        print(f"\n[Chunk #{idx}]")
        print(f"  Unmatched phrases: {un_phrases}")
        print(f"  Cleaned text: {full_clean[:200]}...")
