#!/usr/bin/env python3
"""
build_formal_black_response_letter.py
Generates a clean, formal academic rebuttal letter in LaTeX (100% black/monochrome)
without administrative/bureaucratic clutter, and compiles to docs/response_letter.pdf.
"""

from pathlib import Path
import subprocess
import re

ROOT = Path("/Users/anuragkrishnavennela/Projects/Evidence-Extraction/Evidence-Extraction")
DOCS = ROOT / "docs"

PREAMBLE = r"""\documentclass[10pt,a4paper]{article}
\usepackage[utf8]{inputenc}
\usepackage[margin=0.85in,top=0.85in,bottom=0.85in]{geometry}
\usepackage{amsmath,amssymb}
\usepackage{booktabs}
\usepackage{longtable}
\usepackage{array}
\usepackage{enumitem}
\usepackage{fancyhdr}
\usepackage{lastpage}
\usepackage{url}
\usepackage{microtype}
\usepackage{tcolorbox}
\usepackage[hidelinks]{hyperref}

% Clean Running Header and Footer (Entirely Black)
\pagestyle{fancy}
\fancyhf{}
\renewcommand{\headrulewidth}{0.4pt}
\renewcommand{\footrulewidth}{0.4pt}
\fancyhead[L]{\small\textsf{\textbf{Response to Reviewers} \textbar\ Paper ID: 2202}}
\fancyhead[R]{\small\textsf{IEEE ICICSCS 2026}}
\fancyfoot[L]{\footnotesize\textsf{\textit{Confidential --- For Review Evaluation Only}}}
\fancyfoot[R]{\footnotesize\textsf{Page \textbf{\thepage} of \pageref{LastPage}}}

\setlist{itemsep=1.5pt, topsep=2pt, parsep=0pt, leftmargin=18pt}

% Clean Monochrome Concern Box
\newtcolorbox{concernbox}[1]{
  colback=white,
  colframe=black,
  coltitle=black,
  fonttitle=\bfseries\small,
  boxrule=0.5pt,
  arc=0pt,
  left=8pt, right=8pt, top=5pt, bottom=5pt,
  before skip=6pt, after skip=4pt
}

\begin{document}

% -------------------------------------------------------------
% Clean, Formal Academic Title Block
% -------------------------------------------------------------
\begin{center}
{\Large \textbf{Author Response to Reviewers}}\\[5pt]
\textbf{Paper ID: 2202} \quad\textbar\quad \textbf{IEEE ICICSCS 2026} \quad\textbar\quad \textbf{Decision: Major Revision}\\[5pt]
\emph{Evaluating Graph-Enabled and Hybrid Retrieval for Question Answering}\\
\emph{Over Complex Digital Forensic Disk Images}
\end{center}

\vspace{4pt}
\hrule height 0.5pt
\vspace{12pt}

\noindent\textbf{Dear Program Committee Chairs, Track Chairs, and Reviewers,}\\[4pt]
We are pleased to submit the revised version of our manuscript, \textbf{Paper ID 2202}, for reconsideration for publication in IEEE ICICSCS 2026.

We express our sincere gratitude to the Track Chairs and the three anonymous Reviewers (\#6, \#7, and \#8) for their rigorous, constructive, and valuable critiques. In direct response to your feedback, we have executed extensive new empirical evaluations, formalized pipeline algorithms, expanded retrieval and latency profiling, refined our statistical inference framework, and clarified the scope of our conclusions.

In strict accordance with \textbf{ICICSCS Instruction 7}, all revised and newly added text has been clearly highlighted in red throughout the revision manuscript (\texttt{paper.tex} / \texttt{paper.pdf}). In addition, a clean, camera-ready version without highlighting is provided in \texttt{paper\_clean.tex} (\texttt{paper\_clean.pdf}). Both versions adhere strictly to the IEEE conference format and remain comfortably within the mandatory \textbf{8.0-page limit} (including all 11 tables, Figure 1, Equations 1--4, and 19 premier archival citations).

Below, we provide:
\begin{enumerate}[leftmargin=15pt]
  \item \textbf{A Master Revision Matrix} summarizing all key empirical additions and their exact locations in the revised manuscript.
  \item \textbf{Detailed, Point-by-Point Responses} addressing each individual concern raised by Reviewers \#6, \#7, and \#8.
\end{enumerate}

\vspace{8pt}
\hrule height 0.4pt
\vspace{12pt}
"""

def clean_text(text: str) -> str:
    math_blocks = []
    def math_sub(m):
        math_blocks.append(m.group(0))
        return f"QQQMATH{len(math_blocks)-1}ZZZ"
    text = re.sub(r'\$[^$]+\$', math_sub, text)

    code_blocks = []
    def code_sub(m):
        code_blocks.append(m.group(1))
        return f"QQQCODE{len(code_blocks)-1}ZZZ"
    text = re.sub(r'`([^`]+)`', code_sub, text)

    text = re.sub(r'(?<!\\)#', r'\#', text)
    text = re.sub(r'(?<!\\)%', r'\%', text)
    text = re.sub(r'(?<!\\)&', r'\&', text)
    text = text.replace('_', r'\_')
    text = text.replace("§", r"\S~")
    text = text.replace("–", "--").replace("—", "---")

    text = re.sub(r'\*\*([^*]+)\*\*', r'\\textbf{\1}', text)
    text = re.sub(r'(?<!\*)\*([^*]+)\*(?!\*)', r'\\emph{\1}', text)

    for idx, cb in enumerate(code_blocks):
        clean_cb = cb.replace('_', r'\_').replace('&', r'\&').replace('%', r'\%').replace('#', r'\#')
        text = text.replace(f"QQQCODE{idx}ZZZ", f"\\texttt{{{clean_cb}}}")

    for idx, mb in enumerate(math_blocks):
        text = text.replace(f"QQQMATH{idx}ZZZ", mb)
        
    return text

def md_to_tex(md_text: str) -> str:
    lines = md_text.splitlines()
    out = []
    in_table = False
    table_rows = []
    
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        if line.startswith("## Master Revision Matrix"):
            break
        i += 1
        
    while i < len(lines):
        line = lines[i]
        sline = line.strip()
        
        if sline.startswith("## Master Revision Matrix"):
            out.append(r"\section*{Part I: Master Revision Matrix}\vspace{-2pt}")
            i += 1
            continue
            
        if sline.startswith("# Point-by-Point Responses"):
            out.append(r"\vspace{10pt}\section*{Part II: Point-by-Point Responses to Reviewers}\vspace{-2pt}")
            i += 1
            continue
            
        if sline.startswith("## Reviewer #"):
            r_num = sline.replace("##", "").strip()
            r_num_clean = clean_text(r_num)
            out.append(f"\\vspace{{8pt}}\\subsection*{{{r_num_clean}}}\\vspace{{-2pt}}")
            i += 1
            continue
            
        if sline.startswith("### Concern "):
            c_title = sline.replace("###", "").strip()
            i += 1
            while i < len(lines) and not lines[i].strip():
                i += 1
            quote_line = lines[i].strip() if i < len(lines) else ""
            if quote_line.startswith(">"):
                quote_text = quote_line.lstrip("> *\"").rstrip("\"* ")
                quote_text_clean = clean_text(quote_text)
                c_title_clean = clean_text(c_title)
                out.append(f"\\begin{{concernbox}}{{{c_title_clean}}}")
                out.append(r"\textit{``" + quote_text_clean + r"''}")
                out.append(r"\end{concernbox}\vspace{-1pt}")
            i += 1
            continue

        if "|" in line:
            if re.match(r'^\s*\|?\s*:?-+:?\s*\|', line):
                i += 1
                continue
            if not in_table:
                in_table = True
                table_rows = []
            cols = [c.strip() for c in line.strip().strip("|").split("|")]
            table_rows.append(cols)
            i += 1
            continue
        elif in_table and ("|" not in line or not line.strip()):
            in_table = False
            out.append(r"\noindent\begin{longtable}{p{0.18\textwidth} p{0.57\textwidth} p{0.19\textwidth}}")
            out.append(r"\toprule")
            header = [clean_text(h) for h in table_rows[0]]
            out.append(f"\\textbf{{{header[0]}}} & \\textbf{{{header[1]}}} & \\textbf{{{header[2]}}} \\\\")
            out.append(r"\midrule")
            out.append(r"\endhead")
            for row in table_rows[1:]:
                c0 = clean_text(row[0])
                c1 = clean_text(row[1])
                c2 = clean_text(row[2])
                out.append(f"{c0} & {c1} & {c2} \\\\[3pt]")
            out.append(r"\bottomrule")
            out.append(r"\end{longtable}\vspace{4pt}")
            table_rows = []

        if not sline:
            out.append("")
            i += 1
            continue
            
        if sline == "---":
            out.append(r"\vspace{4pt}\hrule height 0.4pt\vspace{4pt}")
            i += 1
            continue

        if sline.startswith("- "):
            bullet_body = clean_text(sline[2:])
            out.append(r"\begin{itemize}[leftmargin=15pt]")
            out.append(f"  \\item {bullet_body}")
            i += 1
            while i < len(lines) and lines[i].strip().startswith("- "):
                sub_b = clean_text(lines[i].strip()[2:])
                out.append(f"  \\item {sub_b}")
                i += 1
            out.append(r"\end{itemize}")
            continue

        if re.match(r'^\d+\.\s+', sline):
            m = re.match(r'^\d+\.\s+', sline)
            num_body = clean_text(sline[m.end():])
            out.append(r"\begin{enumerate}[leftmargin=15pt]")
            out.append(f"  \\item {num_body}")
            i += 1
            while i < len(lines) and re.match(r'^\d+\.\s+', lines[i].strip()):
                m2 = re.match(r'^\d+\.\s+', lines[i].strip())
                sub_n = clean_text(lines[i].strip()[m2.end():])
                out.append(f"  \\item {sub_n}")
                i += 1
            out.append(r"\end{enumerate}")
            continue

        if "Respectfully submitted" in sline:
            break
        out.append(clean_text(sline))
        i += 1

    closing = r"""
\vspace{16pt}
\noindent
\textbf{Respectfully submitted,}\\[6pt]
\textbf{The Authors of Paper ID 2202}
"""
    return PREAMBLE + "\n" + "\n".join(out) + "\n" + closing + "\n\\end{document}\n"

def build():
    md_content = (DOCS / "author_response.md").read_text(encoding="utf-8")
    tex_content = md_to_tex(md_content)
    tex_file = DOCS / "response_letter.tex"
    tex_file.write_text(tex_content, encoding="utf-8")
    print(f"Generated clean formal {tex_file}")
    
    cmd = ["/opt/homebrew/bin/tectonic", str(tex_file)]
    res = subprocess.run(cmd, cwd=DOCS, capture_output=True, text=True)
    if res.returncode == 0:
        print("Tectonic compilation SUCCESSFUL!")
    else:
        print("Tectonic compilation FAILED:")
        print(res.stderr[:1000])

if __name__ == "__main__":
    build()
