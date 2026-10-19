import re

with open('paper.tex', 'r') as f:
    latex = f.read()

with open('scratch_uploaded_pdf_text.txt', 'r') as f:
    pdf_raw = f.read()

# Normalize PDF text: remove hyphenation at line breaks, collapse spaces
pdf_clean = re.sub(r'(\w+)-\n(\w+)', r'\1\2', pdf_raw)
pdf_clean = re.sub(r'\s+', ' ', pdf_clean)

pos = latex.find(r'\begin{document}')
if pos != -1:
    pos += len(r'\begin{document}')
else:
    pos = 0

n = len(latex)
black_chunks = []
while pos < n:
    idx = latex.find(r'{\color{red}', pos)
    if idx == -1:
        black_chunks.append(latex[pos:])
        break
    else:
        black_chunks.append(latex[pos:idx])
        brace_count = 1
        curr = idx + len(r'{\color{red}')
        while curr < n and brace_count > 0:
            if latex[curr] == '{':
                brace_count += 1
            elif latex[curr] == '}':
                brace_count -= 1
            curr += 1
        pos = curr

def strip_latex(s):
    s = re.sub(r'%.*', '', s)
    s = re.sub(r'\\begin\{(tabular|table|figure|equation|lstlisting)\*?\}.*?\\end\{\1\*?\}', ' ', s, flags=re.DOTALL)
    s = re.sub(r'\\(cite|ref|label|pageref|eqref)\{[^}]*\}', '', s)
    s = re.sub(r'\\(textbf|textit|emph|textsc|texttt|section|subsection|subsubsection)\{([^}]*)\}', r'\2', s)
    s = re.sub(r'\\[a-zA-Z]+', ' ', s)
    s = re.sub(r'[\{\}\$~&_#\^]', ' ', s)
    s = re.sub(r'[^a-zA-Z0-9\s]', ' ', s)
    s = re.sub(r'\s+', ' ', s).strip()
    return s

checked = 0
matches = 0
failures = []

for idx, chunk in enumerate(black_chunks):
    paras = chunk.split('\n\n')
    for p in paras:
        p_clean = strip_latex(p)
        words = p_clean.split()
        if len(words) >= 8:
            checked += 1
            found = False
            for start in range(0, min(len(words)-5, 20)):
                sub = ' '.join(words[start:start+6])
                if sub.lower() in pdf_clean.lower():
                    found = True
                    break
            if found:
                matches += 1
            else:
                failures.append((idx, ' '.join(words[:12])))

print(f'Checked paragraphs/blocks: {checked}')
print(f'Matches in PDF: {matches}')
print(f'Failures: {len(failures)}')
for idx, fail in failures:
    print(f'Chunk {idx}: {fail}')
