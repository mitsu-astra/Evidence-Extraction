#!/usr/bin/env python3
"""
blacken_section_headers.py
--------------------------
Moves \color{red} inside the section/subsection bodies so that section and
subsection headings are typeset in standard black font, dramatically improving
page aesthetics and reducing visual red saturation.
"""

from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent.parent.parent
TEX_FILE = ROOT / "paper.tex"

with open(TEX_FILE, "r", encoding="utf-8") as f:
    tex = f.read()

# Headers to move \color{red} after the heading:
headers = [
    r"{\color{red}\subsection{Paired Discordant Analysis}",
    r"{\color{red}\subsection{Retrieval Coverage and Quality}",
    r"{\color{red}\subsection{Error Decomposition}",
    r"{\color{red}\subsection{Latency Profiling}",
    r"{\color{red}\subsection{Backend-Controlled, Isolation, and Oracle-Routing Analysis}",
    r"{\color{red}\subsection{BM25 Performance Across Corpora}",
    r"{\color{red}\section{Limitations}",
    r"{\color{red}\section{Future Work}",
]

for h in headers:
    if h not in tex:
        print(f"FAILED to find: {h}")
        assert False
    # extract the clean header without {\color{red}
    clean_h = h.replace(r"{\color{red}", "")
    # replacement: clean_h + "\n\n{\\color{red}"
    rep = clean_h + "\n\n{\\color{red}"
    
    # Notice: h was opening with { \color{red} \section...
    # So replacing h with clean_h + "\n\n{\color{red}" keeps the closing brace balanced!
    # Because { was moved from before \section to after \section!
    tex = tex.replace(h + "\n\n", rep, 1)
    if h in tex: # in case spacing differed
        tex = tex.replace(h + "\n", clean_h + "\n{\\color{red}", 1)
    print(f"Updated: {clean_h}")

with open(TEX_FILE, "w", encoding="utf-8") as f:
    f.write(tex)

print("All section headers successfully converted to black!")
