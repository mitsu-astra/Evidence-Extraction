# Features Overview (June 2026)

This document summarizes current platform capabilities and highlights recent additions: case history and deleted file recovery.

## Core Capabilities

- Disk image analysis (RAW, DD, E01, ISO, IMG)
- Recursive file scanning, hashing, timeline reconstruction
- Suspicious file detection, encryption detection, network artifacts
- Reports: JSON, PDF, DOCX, timeline, extensions

## Case Management and History

- Persistent case records and reports stored in Supabase
- History UI route: `/history`
- Full case recovery includes RAG chat history
- API endpoints:
  - `POST /api/supabase/cases`
  - `GET /api/supabase/cases/<uid>`
  - `GET /api/supabase/cases/<case_id>/details`
- Requirements:
  - `SUPABASE_URL` and `SUPABASE_KEY` configured
  - Database schema applied

## Deleted File Recovery

- Deleted files detected during analysis using filesystem metadata.
- List deleted files:
  - `GET /api/files/deleted`
- Extract content by inode:
  - `GET /api/file/content/<inode>?max_bytes=1048576`
- UI:
  - `DeletedFileViewer` component for listing and previewing content.
- Notes:
  - Recovery depends on whether sectors were overwritten
  - Large files are truncated by default (1MB)
  - Binary content is returned as hex preview

## Quick Workflows

### Case History Retrieval

1. Create a case and run analysis.
2. List cases by user ID.
3. Fetch case details and chat history for review.

### Deleted File Recovery

1. Run analysis on an image.
2. Call `/api/files/deleted` to get deleted files.
3. Call `/api/file/content/<inode>` to preview content.

## Related Documentation

- [docs/api/README.md](docs/api/README.md)
- [docs/setup/SUPABASE_SETUP.md](docs/setup/SUPABASE_SETUP.md)
- [docs/guides/START_HERE.txt](docs/guides/START_HERE.txt)
- [guides/DELETED_FILE_RECOVERY.md](guides/DELETED_FILE_RECOVERY.md)
- [guides/QUICK_START_DELETED_FILES.md](guides/QUICK_START_DELETED_FILES.md)

## Last Updated

June 3, 2026
