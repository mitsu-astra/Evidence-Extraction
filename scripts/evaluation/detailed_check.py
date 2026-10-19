#!/usr/bin/env python3
"""
detailed_check.py
Inspect the flagged phrases from paper.tex black text to see what is in paper.tex
vs what is in the uploaded PDF.
"""

import re

with open("paper.tex") as f:
    tex = f.read()

with open("scratch_uploaded_pdf_text.txt") as f:
    pdf = f.read()

# Let's inspect each flagged section specifically:
checks = [
    # Chunk 5
    ("Chunk 5", "combining ranked outputs", 150),
    # Chunk 7
    ("Chunk 7", "automated judge frameworks", 150),
    # Chunk 8
    ("Chunk 8", "Rather than studying domain-specific model adaptation", 200),
    # Chunk 9
    ("Chunk 9", "chosen for operational feasibility", 200),
    # Chunk 10
    ("Chunk 10", "equation", 100),
    # Chunk 12
    ("Chunk 12", "available vector backend", 200),
    # Chunk 14
    ("Chunk 14", "Jimmy Wilson", 200),
    # Chunk 15
    ("Chunk 15", "legacy proposition-entailment verifier", 200),
    # Chunk 17
    ("Chunk 17", "Annotated-target retrieval coverage", 200),
    # Chunk 18
    ("Chunk 18", "separates retrieval coverage", 200),
    # Chunk 21
    ("Chunk 21", "Table breaks down accuracy by corpus", 200),
    # Chunk 36
    ("Chunk 36", "Graph-enabled configurations showed no overall", 200),
    # Chunk 37
    ("Chunk 37", "preserves the evidence", 200),
    # Chunk 39
    ("Chunk 39", "This study evaluated dense, sparse", 200),
]

for label, needle, length in checks:
    print(f"=== {label}: '{needle}' ===")
    idx_t = tex.find(needle)
    if idx_t != -1:
        tex_snip = tex[idx_t-20:idx_t+length].replace('\n', ' ')
        print(f"TEX: {tex_snip[:150]}")
    else:
        print(f"TEX: NOT FOUND '{needle}'")
        
    idx_p = pdf.find(needle)
    if idx_p != -1:
        pdf_snip = pdf[idx_p-20:idx_p+length].replace('\n', ' ')
        print(f"PDF: {pdf_snip[:150]}")
    else:
        # Search case-insensitively or with partial match
        m = re.search(re.escape(needle[:15]), pdf, re.IGNORECASE)
        if m:
            p_idx = m.start()
            pdf_snip = pdf[p_idx-20:p_idx+length].replace('\n', ' ')
            print(f"PDF (approx): {pdf_snip[:150]}")
        else:
            print(f"PDF: NOT FOUND '{needle}'")
    print()
