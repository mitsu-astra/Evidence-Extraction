#!/usr/bin/env python3
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
ocr_path = Path("/Users/anuragkrishnavennela/.gemini/antigravity-ide/brain/7feadc55-12de-4cc1-a5c8-7e5621c60e28/scratch/original_paper_ocr.txt")

with open(ocr_path) as f:
    orig = f.read()

with open(ROOT / "paper_clean.tex") as f:
    clean = f.read()

with open(ROOT / "paper.tex") as f:
    red = f.read()

# Normalize text helper
def norm(s):
    s = s.replace("{", " ").replace("}", " ").replace("\\", " ")
    return " ".join(s.split())

orig_norm = norm(orig)

# Split clean text by double newline
paras = clean.split("\n\n")

print(f"Total paragraphs in clean: {len(paras)}")

unmarked = []
for p in paras:
    p_str = p.strip()
    if not p_str or p_str.startswith("%") or p_str.startswith("\\documentclass") or p_str.startswith("\\usepackage"):
        continue
    if "\\begin{table}" in p_str or "\\begin{tikzpicture}" in p_str or "\\begin{thebibliography}" in p_str:
        continue
    
    p_norm = norm(p_str)
    if len(p_norm) < 40:
        continue
        
    # Check overlap with orig
    # Take 30-char words
    words = p_norm.split()
    matched_words = sum(1 for w in words if len(w) > 4 and w in orig_norm)
    match_ratio = matched_words / max(1, len(words))
    
    # Check if this paragraph is marked red in paper.tex
    # Search for first 30 chars in red
    search_snippet = p_str[:min(40, len(p_str))]
    # locate in red
    idx = red.find(search_snippet)
    is_in_red_block = False
    if idx != -1:
        # check preceding 200 chars for \color{red}
        preceding = red[max(0, idx - 100):idx + len(search_snippet)]
        if "\\color{red}" in preceding or "\\rev{" in preceding:
            is_in_red_block = True
    else:
        # maybe search_snippet has \color{red} inside it
        # try searching with words
        first_word = words[0]
        for line in red.splitlines():
            if first_word in line and (words[1] in line if len(words) > 1 else True):
                if "\\color{red}" in line:
                    is_in_red_block = True
                break

    if match_ratio < 0.65:
        # This is a substantially new or heavily modified paragraph!
        if not is_in_red_block:
            unmarked.append((match_ratio, p_norm[:100], p_str[:120]))

print(f"\nSubstantially new/modified paragraphs without red markup: {len(unmarked)}")
for ratio, p_norm, p_str in unmarked:
    print(f"\n[Match ratio: {ratio:.2f}]")
    print(f"  Snippet: {p_str}")
