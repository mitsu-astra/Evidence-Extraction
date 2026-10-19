#!/usr/bin/env python3
"""
Convert author_response.md to response_letter.tex
"""

import re
from pathlib import Path

def escape_latex(text):
    """Escape special LaTeX characters"""
    # Order matters!
    replacements = [
        ('\\', '\\textbackslash{}'),
        ('&', '\\&'),
        ('%', '\\%'),
        ('$', '\\$'),
        ('#', '\\#'),
        ('_', '\\_'),
        ('{', '\\{'),
        ('}', '\\}'),
        ('~', '\\textasciitilde{}'),
        ('^', '\\textasciicircum{}'),
    ]
    
    for old, new in replacements:
        text = text.replace(old, new)
    
    # Fix textbackslash
    text = text.replace('\\textbackslash{}textbackslash{}', '\\textbackslash{}')
    
    return text

def convert_inline_math(text):
    """Convert $...$ to LaTeX math mode, but preserve already escaped $"""
    # Find all $...$ patterns that aren't escaped
    result = []
    i = 0
    while i < len(text):
        if text[i:i+2] == '\\$':
            result.append('$')
            i += 2
        elif text[i] == '$':
            result.append('$')
            i += 1
        else:
            result.append(text[i])
            i += 1
    
    return ''.join(result)

def process_markdown_to_latex(md_content):
    """Convert markdown content to LaTeX"""
    lines = md_content.split('\n')
    tex_lines = []
    in_table = False
    in_quote = False
    in_list = False
    
    i = 0
    while i < len(lines):
        line = lines[i].rstrip()
        
        # Skip YAML frontmatter if present
        if i == 0 and line == '---':
            while i < len(lines) and lines[i].strip() != '---':
                i += 1
            i += 1
            continue
        
        # Handle headers
        if line.startswith('# '):
            title = line[2:].strip()
            if i == 0 or 'REVISION COVER LETTER' in title:
                tex_lines.append(f"\\section*{{{escape_latex(title)}}}")
            else:
                tex_lines.append(f"\\section*{{{escape_latex(title)}}}")
        
        elif line.startswith('## '):
            tex_lines.append(f"\\subsection*{{{escape_latex(line[3:])}}}")
        
        elif line.startswith('### '):
            tex_lines.append(f"\\subsubsection*{{{escape_latex(line[4:])}}}")
        
        # Handle metadata block (**Key:** value)
        elif line.startswith('**') and ':**' in line:
            parts = line.split(':**', 1)
            key = parts[0].replace('**', '').strip()
            value = parts[1].strip() if len(parts) > 1 else ''
            tex_lines.append(f"\\noindent\\textbf{{{escape_latex(key)}:}} {convert_inline_math(escape_latex(value))}")
        
        # Handle horizontal rules
        elif line.strip() == '---':
            tex_lines.append('\\vspace{0.5em}\\noindent\\rule{\\textwidth}{0.4pt}\\vspace{0.5em}')
        
        # Handle blockquotes (reviewer quotes)
        elif line.startswith('> '):
            if not in_quote:
                tex_lines.append('\\begin{reviewerquote}')
                in_quote = True
            quote_text = line[2:].strip()
            # Remove italic markers if present
            quote_text = quote_text.replace('*', '')
            tex_lines.append(convert_inline_math(escape_latex(quote_text)))
        
        elif in_quote and not line.startswith('>') and line.strip():
            tex_lines.append('\\end{reviewerquote}')
            in_quote = False
            # Process this line normally
            continue
        
        # Handle tables
        elif '|' in line and not in_table:
            # Start of table
            in_table = True
            tex_lines.append('\\begin{xltabular}{\\textwidth}{lXX}')
            tex_lines.append('\\toprule')
            
            # Parse header
            cells = [c.strip() for c in line.split('|') if c.strip()]
            tex_cells = [f"\\textbf{{{escape_latex(c)}}}" for c in cells]
            tex_lines.append(' & '.join(tex_cells) + ' \\\\')
            tex_lines.append('\\midrule')
            i += 1
            # Skip separator line
            if i < len(lines) and '|---' in lines[i]:
                i += 1
            continue
        
        elif in_table and '|' in line:
            cells = [c.strip() for c in line.split('|') if c.strip()]
            tex_cells = [convert_inline_math(escape_latex(c)) for c in cells]
            tex_lines.append(' & '.join(tex_cells) + ' \\\\')
        
        elif in_table and not '|' in line:
            tex_lines.append('\\bottomrule')
            tex_lines.append('\\end{xltabular}')
            tex_lines.append('\\vspace{0.5em}')
            in_table = False
        
        # Handle numbered lists
        elif re.match(r'^\d+\.\s+\*\*', line):
            if not in_list:
                tex_lines.append('\\begin{enumerate}')
                in_list = True
            # Extract bold text and rest
            match = re.match(r'^\d+\.\s+\*\*([^*]+)\*\*:\s*(.*)', line)
            if match:
                bold_part = match.group(1)
                rest = match.group(2)
                tex_lines.append(f"\\item \\textbf{{{escape_latex(bold_part)}:}} {convert_inline_math(escape_latex(rest))}")
        
        elif in_list and not re.match(r'^\d+\.', line) and line.strip() and not line.startswith(' '):
            tex_lines.append('\\end{enumerate}')
            in_list = False
        
        # Handle bullet points with sub-items
        elif line.strip().startswith('- '):
            content = line.strip()[2:]
            # Check for bold markdown
            if content.startswith('*') and ':*' in content:
                parts = content.split(':*', 1)
                bold_text = parts[0].replace('*', '').strip()
                rest = parts[1].strip() if len(parts) > 1 else ''
                tex_lines.append(f"\\item \\textit{{{escape_latex(bold_text)}:}} {convert_inline_math(escape_latex(rest))}")
            else:
                tex_lines.append(f"\\item {convert_inline_math(escape_latex(content))}")
        
        # Regular paragraphs
        elif line.strip():
            # Handle bold **text**
            processed = line
            while '**' in processed:
                processed = re.sub(r'\*\*([^*]+)\*\*', r'\\textbf{\1}', processed, count=1)
            
            # Handle italic *text*
            while '*' in processed and '**' not in processed:
                processed = re.sub(r'\*([^*]+)\*', r'\\textit{\1}', processed, count=1)
            
            # Handle inline code `text`
            while '`' in processed:
                processed = re.sub(r'`([^`]+)`', r'\\texttt{\1}', processed, count=1)
            
            tex_lines.append(convert_inline_math(escape_latex(processed)))
        
        # Empty lines
        else:
            if in_quote:
                tex_lines.append('\\end{reviewerquote}')
                in_quote = False
            elif in_list:
                pass  # Keep list open
            elif not in_table:
                tex_lines.append('')
        
        i += 1
    
    # Close any open environments
    if in_table:
        tex_lines.append('\\bottomrule')
        tex_lines.append('\\end{xltabular}')
    if in_quote:
        tex_lines.append('\\end{reviewerquote}')
    if in_list:
        tex_lines.append('\\end{enumerate}')
    
    return '\n'.join(tex_lines)

def main():
    # Read markdown
    md_path = Path('docs/author_response.md')
    md_content = md_path.read_text(encoding='utf-8')
    
    # Convert to LaTeX body
    body_content = process_markdown_to_latex(md_content)
    
    # LaTeX preamble
    preamble = r'''\documentclass[11pt,a4paper]{article}
\usepackage[utf8]{inputenc}
\usepackage[margin=1in,top=0.9in,bottom=0.9in]{geometry}
\usepackage{xcolor}
\usepackage{amsmath,amssymb}
\usepackage{booktabs}
\usepackage{tabularx}
\usepackage{xltabular}
\usepackage{multirow}
\usepackage{array}
\usepackage{enumitem}
\usepackage{fancyhdr}
\usepackage{lastpage}
\usepackage{url}
\usepackage{microtype}
\usepackage{tcolorbox}
\tcbuselibrary{skins,breakable}
\usepackage{hyperref}

% Color Palette
\definecolor{navyblue}{RGB}{20, 50, 110}
\definecolor{deepblue}{RGB}{10, 35, 85}
\definecolor{accentblue}{RGB}{30, 80, 160}
\definecolor{revred}{RGB}{160, 25, 25}
\definecolor{quoteback}{RGB}{247, 249, 252}
\definecolor{quoteframe}{RGB}{180, 195, 215}
\definecolor{shadeheader}{RGB}{235, 240, 248}

% Hyperref setup
\hypersetup{
    colorlinks=true,
    linkcolor=accentblue,
    citecolor=accentblue,
    urlcolor=accentblue,
    pdfauthor={Authors of Paper ID 2202},
    pdftitle={Author Response and Revision Cover Letter - IEEE ICICSCS 2026 Paper ID 2202}
}

% Page Header and Footer
\pagestyle{fancy}
\fancyhf{}
\renewcommand{\headrulewidth}{0.4pt}
\renewcommand{\footrulewidth}{0.4pt}
\fancyhead[L]{\small\textsf{\textbf{\color{navyblue}IEEE ICICSCS 2026} \textbar\ Author Response \& Revision Letter}}
\fancyhead[R]{\small\textsf{Paper ID: \textbf{2202}}}
\fancyfoot[L]{\footnotesize\textsf{\textit{Confidential --- For Review and Program Committee Use Only}}}
\fancyfoot[R]{\footnotesize\textsf{Page \textbf{\thepage} of \pageref{LastPage}}}

% Reviewer Quote Box Environment
\newtcolorbox{reviewerquote}[1][]{
    colback=quoteback,
    colframe=quoteframe,
    boxrule=0.5pt,
    arc=2pt,
    left=6pt,
    right=6pt,
    top=4pt,
    bottom=4pt,
    fontupper=\small\itshape,
    breakable,
    #1
}

\begin{document}

'''
    
    postamble = r'''

\vspace{2em}
\noindent\textit{Respectfully submitted,}

\vspace{1em}
\noindent\textbf{The Authors of Paper ID 2202}

\end{document}
'''
    
    # Write output
    output_path = Path('docs/response_letter.tex')
    output_path.write_text(preamble + body_content + postamble, encoding='utf-8')
    
    print(f"✓ Converted {md_path} → {output_path}")
    print(f"✓ Generated {len(body_content)} characters of LaTeX body content")

if __name__ == '__main__':
    main()
