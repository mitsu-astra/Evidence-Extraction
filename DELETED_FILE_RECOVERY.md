# Deleted File Recovery & Content Extraction Guide

## Overview

This guide explains how to recover and view deleted files from DD and E01 forensic images using the Evidence-Extraction application.

## Features

### 1. **Automatic Deleted File Detection**
- Scans filesystem MFT (Master File Table) for deleted file entries
- Works with both active and deleted files
- Supports multiple filesystem types: NTFS, FAT32, exFAT, EXT2/3/4, HFS

### 2. **File Content Extraction**
- Extract content from any file (deleted or active) by inode number
- Smart text/binary detection
- Automatic truncation for large files (configurable, default 1MB)
- Shows hex dumps for binary files

### 3. **API Endpoints**

#### Get List of Deleted Files
```bash
GET /api/files/deleted
```

**Response:**
```json
{
  "total": 5,
  "files": [
    {
      "inode": 2048,
      "name": "important_document.docx",
      "path": "/Users/Documents/important_document.docx",
      "size": 524288,
      "modified": "2026-02-21 14:30:00",
      "is_deleted": true
    },
    ...
  ]
}
```

#### Extract File Content
```bash
GET /api/file/content/<inode>?max_bytes=1048576
```

**Parameters:**
- `inode` (required): Inode number of the file
- `max_bytes` (optional): Maximum bytes to extract (default: 1048576 = 1MB)

**Response for Text Files:**
```json
{
  "content": "File content as text...",
  "size": 524288,
  "read_bytes": 1048576,
  "inode": 2048,
  "file_name": "important_document.docx",
  "file_path": "/Users/Documents/important_document.docx",
  "is_deleted": true,
  "is_text": true,
  "preview": true,
  "truncated": true,
  "error": null
}
```

**Response for Binary Files:**
```json
{
  "content": "00000000  4d 5a 90 00 03 00 00 00  04 00 00 00 ff ff 00 00  MZ...............\n...",
  "size": 524288,
  "read_bytes": 1048576,
  "inode": 2048,
  "file_name": "malware.exe",
  "file_path": "/Windows/System32/malware.exe",
  "is_deleted": true,
  "is_text": false,
  "preview": true,
  "truncated": true,
  "error": null
}
```

## Usage Examples

### JavaScript/Frontend Example

```javascript
// Step 1: Get list of deleted files
async function getDeletedFiles() {
  const response = await fetch('/api/files/deleted');
  const data = await response.json();

  console.log(`Found ${data.total} deleted files:`);
  data.files.forEach(file => {
    console.log(`- ${file.name} (Inode: ${file.inode}, Size: ${file.size} bytes)`);
  });

  return data.files;
}

// Step 2: Extract content from a specific deleted file
async function viewDeletedFileContent(inode, maxBytes = 1048576) {
  const response = await fetch(`/api/file/content/${inode}?max_bytes=${maxBytes}`);
  const data = await response.json();

  if (data.error) {
    console.error('Error:', data.error);
    return null;
  }

  console.log(`File: ${data.file_name}`);
  console.log(`Path: ${data.file_path}`);
  console.log(`Size: ${data.size} bytes (Read: ${data.read_bytes})`);
  console.log(`Is Deleted: ${data.is_deleted}`);
  console.log(`Is Text: ${data.is_text}`);

  if (data.truncated) {
    console.log('⚠️  Content truncated (file is larger than max_bytes)');
  }

  // Display content
  if (data.is_text) {
    console.log('=== FILE CONTENT ===');
    console.log(data.content);
  } else {
    console.log('=== HEX DUMP ===');
    console.log(data.content);
  }

  return data;
}

// Full workflow example
async function recoverDeletedFile(fileName) {
  try {
    // Get all deleted files
    const deletedFiles = await getDeletedFiles();

    // Find the file we're looking for
    const targetFile = deletedFiles.find(f => f.name === fileName);
    if (!targetFile) {
      console.log(`File "${fileName}" not found in deleted files`);
      return;
    }

    // Extract its content
    const content = await viewDeletedFileContent(targetFile.inode);

    // Now you can do something with the content
    if (content && content.is_text) {
      // Parse or analyze the text content
      console.log('Successfully recovered file content');
    }

  } catch (error) {
    console.error('Error recovering file:', error);
  }
}

// Usage
recoverDeletedFile('important_document.txt');
```

### Python Backend Example

```python
import requests
import json

BASE_URL = 'http://localhost:5000'

def get_deleted_files():
    """List all deleted files in current analysis."""
    response = requests.get(f'{BASE_URL}/api/files/deleted')
    return response.json()

def get_file_content(inode, max_bytes=1048576):
    """Extract file content by inode."""
    response = requests.get(
        f'{BASE_URL}/api/file/content/{inode}',
        params={'max_bytes': max_bytes}
    )
    return response.json()

def recover_file_contents():
    """Example: Recover all deleted files."""
    deleted_files = get_deleted_files()

    print(f"\nRecovering {deleted_files['total']} deleted files...\n")

    for file_info in deleted_files['files'][:5]:  # Get first 5
        print(f"Processing: {file_info['name']}")
        print(f"  Inode: {file_info['inode']}")
        print(f"  Size: {file_info['size']} bytes")
        print(f"  Modified: {file_info['modified']}")

        # Extract content
        content = get_file_content(file_info['inode'], max_bytes=524288)  # 512KB

        if content['error']:
            print(f"  ❌ Error: {content['error']}")
        else:
            print(f"  ✓ Retrieved {content['read_bytes']} bytes")
            if content['truncated']:
                print(f"  ⚠️  Content truncated (full size: {content['size']} bytes)")

            # Show preview
            if content['is_text']:
                preview = content['content'][:200].replace('\n', ' ')
                print(f"  Preview: {preview}...")
            else:
                print(f"  [Binary file - {len(content['content'])} chars of hex dump]")

        print()

# Run the recovery
recover_file_contents()
```

### CURL Examples

```bash
# List all deleted files
curl http://localhost:5000/api/files/deleted

# Extract content from a deleted file (inode 2048)
curl http://localhost:5000/api/file/content/2048

# Extract content with custom size limit (512KB)
curl "http://localhost:5000/api/file/content/2048?max_bytes=524288"
```

## Technical Details

### How It Works

1. **Detection Phase**
   - Scans filesystem directory entries
   - Checks allocation flag: `TSK_FS_NAME_FLAG_ALLOC`
   - If flag is not set → file is marked as deleted

2. **Content Extraction**
   - Uses pytsk3's `open_meta()` to open inode
   - Reads data using `read_random(offset, size)`
   - Works for both active and deleted files
   - Data recovery depends on whether sectors have been reused

3. **Type Detection**
   - Samples first 8KB of file
   - Counts text vs. binary ratio
   - If >70% text characters → treated as text
   - Otherwise → displayed as hex dump

### Supported Formats

| Format | Support | Notes |
|--------|---------|-------|
| DD (raw image) | ✅ Full | Direct filesystem access |
| E01 (EnCase) | ✅ Full | Uses pyewf bridge |
| IMG | ✅ Full | Treated as raw |
| ISO | ✅ Full | ISO9660 filesystem |
| RAW | ✅ Full | Default format |

### Limitations

1. **Data Recovery Constraints**
   - Can only recover data if sectors haven't been reused
   - Fragmented files may be incomplete
   - Depends on filesystem type (NTFS better than FAT32)

2. **Performance**
   - Large files (>1MB) are truncated by default
   - Can be increased via `max_bytes` parameter
   - Hashing is skipped for very large files (>10MB)

3. **Binary Files**
   - Displayed as hex dump (not raw download)
   - First 1MB shown by default
   - Can extract up to the limit specified

## Troubleshooting

### Issue: "No active analysis available"
- Make sure to run forensic analysis first
- Analysis must complete successfully
- Deleted files list is populated during scan

### Issue: Empty file content returned
- File may have been overwritten
- Sectors may have been reallocated
- Deleted data may be unrecoverable

### Issue: Incorrect content in deleted files
- Partial data recovery is expected
- Verify with file signatures/headers
- Use for forensic context, not complete restoration

## Performance Notes

- Scanning 50,000 files: ~5-10 minutes
- Extracting 1MB of content: <1 second
- Storage: Results cached in memory during session
- Extraction is read-only (no disk modification)

## Security Considerations

- ✅ Read-only operations (no data modification)
- ✅ Forensically sound (preserves evidence)
- ✅ No network transmission of raw file content
- ⚠️ Ensure proper access controls on API endpoints
- ⚠️ Handle sensitive file content appropriately

## API Response Codes

| Code | Meaning |
|------|---------|
| 200 | Success |
| 400 | Bad request / No active analysis |
| 404 | File not found |
| 500 | Server error / Extraction failed |

---

**Last Updated:** April 2026
**Version:** 1.0
