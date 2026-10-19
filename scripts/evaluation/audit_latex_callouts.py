#!/usr/bin/env python3
"""
audit_latex_callouts.py — Mechanical Verification of LaTeX Cross-References and Labels
Paper ID: 2202 (ICICSCS 2026)

Verifies:
1. Every \\label has at least one explicit in-text callout (\\ref or \\eqref).
2. Every table, figure, and equation is explicitly introduced in the prose.
3. Every \\ref resolves to an existing \\label.
4. No duplicate labels exist.
"""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent

def audit_file(filepath: Path):
    print(f"\nAuditing {filepath.name}...")
    with open(filepath, "r", encoding="utf-8") as f:
        text = f.read()

    # Find all labels
    labels = re.findall(r"\\label\{([^}]+)\}", text)
    label_counts = {}
    for l in labels:
        label_counts[l] = label_counts.get(l, 0) + 1

    # Check duplicates
    duplicates = [l for l, c in label_counts.items() if c > 1]
    if duplicates:
        print(f"  ❌ DUPLICATE LABELS FOUND: {duplicates}")
    else:
        print(f"  ✓ All {len(labels)} labels are unique.")

    # Find all refs
    refs = re.findall(r"\\(?:eq)?ref\{([^}]+)\}", text)
    ref_set = set(refs)
    label_set = set(labels)

    # Check unresolved refs
    unresolved = ref_set - label_set
    if unresolved:
        print(f"  ❌ UNRESOLVED REFS FOUND: {unresolved}")
    else:
        print(f"  ✓ All {len(refs)} references resolve to declared labels.")

    # Check unreferenced labels (orphans)
    orphans = label_set - ref_set
    if orphans:
        print(f"  ⚠️  UNREFERENCED LABELS (Missing in-text callouts): {orphans}")
    else:
        print(f"  ✓ Every single label has at least one explicit in-text callout!")

    # Categorize labels
    tabs = [l for l in labels if l.startswith("tab:")]
    figs = [l for l in labels if l.startswith("fig:")]
    eqs = [l for l in labels if l.startswith("eq:")]
    secs = [l for l in labels if l.startswith("sec:")]

    print(f"  - Tables ({len(tabs)}): {tabs}")
    for t in tabs:
        cnt = refs.count(t)
        print(f"    • {t}: {cnt} callout(s)")

    print(f"  - Figures ({len(figs)}): {figs}")
    for fig in figs:
        cnt = refs.count(fig)
        print(f"    • {fig}: {cnt} callout(s)")

    print(f"  - Equations ({len(eqs)}): {eqs}")
    for eq in eqs:
        cnt = refs.count(eq)
        print(f"    • {eq}: {cnt} callout(s)")

def main():
    print("=" * 70)
    print("  MECHANICAL LATEX CROSS-REFERENCE & CALLOUT AUDIT")
    print("=" * 70)
    for fname in ["paper.tex", "paper_clean.tex"]:
        audit_file(ROOT / fname)
    print("\n" + "=" * 70)
    print("  AUDIT FINISHED")
    print("=" * 70)

if __name__ == "__main__":
    main()
