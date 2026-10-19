# Repository agent instructions

This file is the tracked, repo-level entry point for agents working in this
repository. Higher-priority system, developer, and user instructions always
take precedence. If a deeper directory contains another `AGENTS.md`, the
more-specific file applies to files under that directory.

## Before starting work

1. Read this file and inspect the current repository state with `git status`.
2. When the local `.agents/` directory exists, read **all** files in
   `.agents/rules/` and `.agents/memory.md` before making changes. Those files
   contain the project's detailed workflow, forensic RAG, scientific-rigor,
   and paper-revision constraints. `.agents/` is intentionally ignored by
   Git; do not commit it unless the user explicitly asks.
3. Check the relevant README, Makefile, tests, and source files before
   changing behavior. Preserve unrelated user work, including existing
   modified, deleted, and untracked files.
4. State the smallest user-visible outcome and the check that will prove it.

## Repository and reproducibility rules

- This project must rebuild on a clean Linux machine. Keep required project
  files in the repository; do not rely on machine-specific absolute paths,
  global packages, or untracked setup.
- Use the pinned runtimes: Python `3.12.8` from `.python-version` and Node.js
  `20.19.1` from `.nvmrc`.
- Keep and use the committed lockfiles: `requirements_web.lock` for the
  locked web/API Python environment and `package-lock.json` for the frontend.
  Install Python packages in the project virtual environment and use `npm ci`.
  Do not install dependencies globally or use `sudo` outside the Dockerfile.
- Keep `Dockerfile`, `Makefile`, and the reproducible setup, run, test, and
  deployment instructions in `README.md` consistent with the implementation.
  Do not add a starter kit or replace the existing stack without a request.
- The one repository-wide offline verification command is:

  ```bash
  make test
  ```

  It must not install packages, call cloud services, send mail, make network
  requests, or download models. Run it after every change. If it fails, report
  the exact failure and do not claim the change is verified.

## Safety and data integrity

- Forensic evidence is immutable. Never modify raw disk images, uploaded
  evidence, or extracted JSON artifact stores. RAG and analysis operations
  must use read-only inputs, copies, or vectorized chunks.
- Treat `uploads/`, `analysis_output/`, `chromadb_store/`, `chroma_db/`, and
  generated evidence/report artifacts as runtime or generated data unless a
  task explicitly requires a tracked fixture. Do not commit real evidence,
  credentials, API keys, tokens, `.env` files, or private payloads.
- Keep examples redacted and use `.env.example` for configuration shape.
- Avoid broad cleanup, regeneration, or formatting changes. Stage only files
  intentionally changed for the current task; never overwrite unrelated work.

## Forensic RAG rules

- Prefer high-impact, measurable changes over speculative new architecture.
- RAG answers must require specific evidence citations such as filenames,
  inode numbers, or hashes. If the retrieved context is insufficient, the
  system must refuse to answer rather than inventing evidence.
- Prefer the configured local or fast existing provider when practical; do not
  introduce a new provider or secret-handling path without a clear need.
- Evaluate retrieval changes with objective measures such as precision,
  recall, and hallucination rate. Do not modify the evidence source to make a
  result look better.

## Scientific and paper-writing rules

- Do not make causal claims unless the experiment isolates the relevant
  variable. Describe observed contrasts and limitations plainly.
- Use statistically appropriate paired analyses for paired categorical data;
  report exact numbers and uncertainty where applicable. Do not claim that a
  modality is necessary or that an ablation is a full factorial analysis
  unless those claims were actually tested.
- Keep metrics distinct: retrieval Hit@k does not guarantee exact answer
  generation. Avoid unsupported marketing language and acknowledge dataset,
  leakage, and sample-size limitations when relevant.
- For revision-marked papers, every modified or newly added element must be
  highlighted in red in `paper.tex`, including revised tables, figures,
  captions, and bibliography entries. Keep `paper_clean.tex` semantically
  identical with no color markup.

## Editing, testing, and Git workflow

- Make the smallest focused edit with clear, portable paths. Do not hide
  failures by weakening tests or changing expected results without evidence.
- After each working change, run `make test`; for code changes also run the
  narrowest relevant test or lint command when one exists. Use `git diff
  --check` and inspect the final diff before committing.
- Once the change and its checks are complete, create a focused conventional
  commit (`feat:`, `fix:`, `docs:`, `test:`, `refactor:`, or `chore:`) when
  repository work is being committed. Never include secrets, ignored local
  agent memory, generated evidence, or unrelated user changes. Do not amend,
  force-push, reset, or discard user work unless explicitly requested.
- If a check cannot run because a dependency or credential is missing, say so
  clearly, preserve the failure output, and list the exact next step.

## Completion checklist

Before reporting completion, confirm:

- the requested behavior or documentation is present;
- no raw evidence, secrets, or unrelated work was changed;
- `make test` was run after the final edit and its result is reported;
- `git diff --check` is clean;
- the final diff contains only intended files; and
- any commit created is named clearly and contains only the completed change.
