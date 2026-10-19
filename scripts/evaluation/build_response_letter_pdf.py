#!/usr/bin/env python3
"""
build_response_letter_pdf.py
Converts docs/author_response.md to docs/response_letter.tex and compiles it to PDF via tectonic.
"""

from pathlib import Path
import subprocess
import re

ROOT = Path("/Users/anuragkrishnavennela/Projects/Evidence-Extraction/Evidence-Extraction")
DOCS = ROOT / "docs"

PREAMBLE = r"""\documentclass[10pt,a4paper]{article}
\usepackage[utf8]{inputenc}
\usepackage[margin=0.85in,top=0.8in,bottom=0.8in]{geometry}
\usepackage{xcolor}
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
\usepackage{hyperref}

\definecolor{navyblue}{RGB}{20, 50, 110}
\definecolor{accentblue}{RGB}{30, 80, 160}
\definecolor{boxbg}{RGB}{246, 248, 252}
\definecolor{boxframe}{RGB}{195, 210, 235}

\hypersetup{
    colorlinks=true,
    linkcolor=accentblue,
    citecolor=accentblue,
    urlcolor=accentblue,
    pdfauthor={Authors of Paper ID 2202},
    pdftitle={Author Response - IEEE ICICSCS 2026 Paper ID 2202}
}

\pagestyle{fancy}
\fancyhf{}
\renewcommand{\headrulewidth}{0.4pt}
\renewcommand{\footrulewidth}{0.4pt}
\fancyhead[L]{\small\textsf{\textbf{\color{navyblue}IEEE ICICSCS 2026} \textbar\ Author Response}}
\fancyhead[R]{\small\textsf{Paper ID: \textbf{2202}}}
\fancyfoot[L]{\footnotesize\textsf{\textit{Confidential --- For Review Purposes Only}}}
\fancyfoot[R]{\footnotesize\textsf{Page \textbf{\thepage} of \pageref{LastPage}}}

\setlist{itemsep=1.5pt, topsep=2pt, parsep=0pt, leftmargin=18pt}

\newtcolorbox{concernbox}[1]{
  colback=boxbg,
  colframe=boxframe,
  fonttitle=\bfseries\small\color{navyblue},
  title={#1},
  boxrule=0.7pt,
  arc=2pt,
  left=6pt, right=6pt, top=4pt, bottom=4pt,
  before skip=5pt, after skip=5pt
}

\begin{document}
"""

def clean_text(text: str) -> str:
    # 1. Protect math blocks
    math_blocks = []
    def math_sub(m):
        math_blocks.append(m.group(0))
        return f"QQQMATH{len(math_blocks)-1}ZZZ"
    text = re.sub(r'\$[^$]+\$', math_sub, text)

    # 2. Protect code blocks
    code_blocks = []
    def code_sub(m):
        code_blocks.append(m.group(1))
        return f"QQQCODE{len(code_blocks)-1}ZZZ"
    text = re.sub(r'`([^`]+)`', code_sub, text)

    # 3. Escape LaTeX special chars
    text = re.sub(r'(?<!\\)#', r'\#', text)
    text = re.sub(r'(?<!\\)%', r'\%', text)
    text = re.sub(r'(?<!\\)&', r'\&', text)
    text = text.replace('_', r'\_')
    text = text.replace("§", r"\S~")
    text = text.replace("–", "--").replace("—", "---")

    # 4. Bold and italics
    text = re.sub(r'\*\*([^*]+)\*\*', r'\\textbf{\1}', text)
    text = re.sub(r'(?<!\*)\*([^*]+)\*(?!\*)', r'\\emph{\1}', text)

    # 5. Restore code blocks with \texttt and escaped underscores
    for idx, cb in enumerate(code_blocks):
        clean_cb = cb.replace('_', r'\_').replace('&', r'\&').replace('%', r'\%').replace('#', r'\#')
        text = text.replace(f"QQQCODE{idx}ZZZ", f"\\texttt{{{clean_cb}}}")

    # 6. Restore math blocks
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
        line = lines[i]
        sline = line.strip()
        
        # Title block
        if line.startswith("# Author Response"):
            out.append(r"{\LARGE \textbf{\color{navyblue}Author Response \& Revision Overview}}\\[6pt]")
            i += 1
            continue
            
        if line.startswith("**Date:**"):
            out.append(r"\noindent\textbf{Date:} September 25, 2026 \quad\textbar\quad \textbf{Conference:} IEEE ICICSCS 2026 (Record \#70339)\\")
            out.append(r"\textbf{Paper ID:} 2202 \quad\textbar\quad \textbf{Decision:} Major Revision\\")
            out.append(r"\textbf{Title:} \emph{Evaluating Graph-Enabled and Hybrid Retrieval for Question Answering Over Complex Digital Forensic Disk Images}\\[8pt]")
            out.append(r"\hrule\vspace{8pt}")
            while i < len(lines) and not lines[i].startswith("### To the"):
                i += 1
            continue
            
        if line.startswith("### To the Program Committee"):
            out.append(r"\noindent\textbf{To the Program Committee Chairs, Track Chairs, and Reviewers:}\\[4pt]")
            i += 1
            continue
            
        if line.startswith("## Master Revision Matrix"):
            out.append(r"\vspace{4pt}\section*{\color{navyblue}Master Revision Matrix}\vspace{-4pt}")
            i += 1
            continue
            
        if line.startswith("## Reviewer #"):
            r_num = line.replace("##", "").strip()
            r_num_clean = clean_text(r_num)
            out.append(f"\\vspace{{8pt}}\\section*{{\\color{{navyblue}}{r_num_clean}}}\\vspace{{-2pt}}")
            i += 1
            continue
            
        if line.startswith("### Concern "):
            c_title = line.replace("###", "").strip()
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
                out.append(r"\end{concernbox}\vspace{-2pt}")
            i += 1
            continue

        # Handle Markdown Tables
        if "|" in line:
            if re.match(r'^\s*\|?\s*:?-+:?\s*\|', line):
                # separator line like |:---|:---|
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
            # Emit table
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
            out.append(r"\vspace{4pt}\hrule\vspace{4pt}")
            i += 1
            continue

        # Bullets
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

        out.append(clean_text(sline))
        i += 1

    return PREAMBLE + "\n" + "\n".join(out) + "\n\\end{document}\n"

def build():
    md_content = (DOCS / "author_response.md").read_text(encoding="utf-8")
    tex_content = md_to_tex(md_content)
    tex_file = DOCS / "response_letter.tex"
    tex_file.write_text(tex_content, encoding="utf-8")
    print(f"Generated {tex_file}")
    
    cmd = ["/opt/homebrew/bin/tectonic", str(tex_file)]
    res = subprocess.run(cmd, cwd=DOCS, capture_output=True, text=True)
    if res.returncode == 0:
        print("Tectonic compilation SUCCESSFUL!")
    else:
        print("Tectonic compilation FAILED:")
        print(res.stderr[:1000])

if __name__ == "__main__":
    build()
