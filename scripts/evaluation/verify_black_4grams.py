import re

with open('paper.tex', 'r') as f:
    latex = f.read()

with open('scratch_uploaded_pdf_text.txt', 'r') as f:
    pdf_text = f.read()

# Normalize PDF text: remove linebreaks, multiple spaces, fix common PDF ligatures
pdf_norm = pdf_text.replace('\n', ' ')
pdf_norm = re.sub(r'\s+', ' ', pdf_norm)
# remove hyphens at word breaks
pdf_norm = re.sub(r'(\w+)-\s+(\w+)', r'\1\2', pdf_norm)

pos = latex.find(r'\begin{document}')
black_chunks = []
curr = pos + len(r'\begin{document}')
n = len(latex)

while curr < n:
    idx = latex.find(r'{\color{red}', curr)
    if idx == -1:
        black_chunks.append(latex[curr:])
        break
    else:
        black_chunks.append(latex[curr:idx])
        brace_count = 1
        c = idx + len(r'{\color{red}')
        while c < n and brace_count > 0:
            if latex[c] == '{':
                brace_count += 1
            elif latex[c] == '}':
                brace_count -= 1
            c += 1
        curr = c

def clean_toks(s):
    # Strip comments
    s = re.sub(r'%.*', '', s)
    # Strip table / tabular / figure / tikzpicture / lstlisting
    s = re.sub(r'\\begin\{(tabular|table|figure|tikzpicture|lstlisting)\*?\}.*?\\end\{\1\*?\}', '', s, flags=re.DOTALL)
    # Strip bibitem
    s = re.sub(r'\\bibitem\{[^}]*\}.*?(?=(\\bibitem|\Z))', '', s, flags=re.DOTALL)
    # Strip latex commands like \section{...}, \caption{...}, \label{...}, \cite{...}, \ref{...}
    s = re.sub(r'\\(section|subsection|subsubsection|paragraph|caption|label|cite|ref|pageref|eqref)\*?\{[^}]*\}', '', s)
    s = re.sub(r'\\(textbf|textit|emph|textsc|texttt)\{([^}]*)\}', r'\2', s)
    s = re.sub(r'\\[a-zA-Z]+', ' ', s)
    s = re.sub(r'[\{\}\$~&_#\^]', ' ', s)
    tokens = [w for w in re.findall(r'[a-zA-Z0-9]+', s) if len(w) > 1]
    return tokens

pdf_tokens = [w for w in re.findall(r'[a-zA-Z0-9]+', pdf_norm) if len(w) > 1]
pdf_token_str = ' ' + ' '.join(pdf_tokens).lower() + ' '

print(f'Total PDF tokens: {len(pdf_tokens)}')

unmatched = []
total_grams = 0
for i, chunk in enumerate(black_chunks):
    toks = clean_toks(chunk)
    if not toks:
        continue
    for j in range(0, len(toks) - 3):
        total_grams += 1
        gram = ' ' + ' '.join(toks[j:j+4]).lower() + ' '
        if gram not in pdf_token_str:
            unmatched.append((i, toks[j:j+4], chunk[:100].replace('\n', ' ')))

print(f'Total 4-grams checked across black chunks: {total_grams}')
print(f'Unmatched 4-grams: {len(unmatched)}')
if unmatched:
    print('Sample unmatched 4-grams:')
    seen = set()
    for chunk_id, g, ctx in unmatched:
        g_str = ' '.join(g)
        if g_str not in seen:
            seen.add(g_str)
            print(f'Chunk {chunk_id}: "{g_str}" in ctx: {ctx[:60]}...')
            if len(seen) > 20:
                break
