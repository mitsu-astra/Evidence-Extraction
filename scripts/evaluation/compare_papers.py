#!/usr/bin/env python3
import re
import difflib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
with open(ROOT / "paper.tex") as f:
    p_text = f.read()
with open(ROOT / "paper_clean.tex") as f:
    c_text = f.read()

pattern = re.compile(r"(\\(?:sub)*section\*?\{[^}]+\})")
sp = pattern.split(p_text)
sc = pattern.split(c_text)

print(f"Sections count: P={len(sp)}, C={len(sc)}")
for idx in range(1, min(len(sp), len(sc)), 2):
    hp = sp[idx]
    hc = sc[idx]
    bp = sp[idx+1].replace(r"\color{red}", "")
    bc = sc[idx+1]
    
    # Strip LaTeX formatting braces
    np = " ".join(re.sub(r"[{}]", "", bp).split())
    nc = " ".join(re.sub(r"[{}]", "", bc).split())
    if np != nc:
        print(f"\n*** DIVERGENCE in {hp} vs {hc} ***")
        wp = np.split()
        wc = nc.split()
        s = difflib.SequenceMatcher(None, wp, wc)
        for tag, i1, i2, j1, j2 in s.get_opcodes():
            if tag != "equal":
                p_chunk = " ".join(wp[i1:i2])
                c_chunk = " ".join(wc[j1:j2])
                print(f"  [{tag}]")
                if p_chunk:
                    print(f"    P: {p_chunk}")
                if c_chunk:
                    print(f"    C: {c_chunk}")
