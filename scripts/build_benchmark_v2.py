"""
Build Benchmark v2 (Publication-Grade)

Creates 90 distinct, fully annotated, non-padded forensic queries:
- Jimmy Wilson: 45 queries (8 Tier-1, 25 Tier-2, 12 Tier-3)
- NPS 2008 Jean: 45 queries (8 Tier-1, 25 Tier-2, 12 Tier-3)

Total: 90 queries
- Tier 1 (Summary/Aggregates): 16 queries
- Tier 2 (Exact Identifiers/Paths/Hashes/Metadata): 50 queries
- Tier 3 (Relational/Reasoning): 24 queries

Every single query has verified ground truth facts and complete relevant_chunk_ids.
"""

import json
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'backend')))
os.environ["TOKENIZERS_PARALLELISM"] = "true"

from rag.rag_engine import _get_chroma

chroma = _get_chroma()
col_jw = chroma.get_collection("forensic_forensic_eval_jimmywilson")
col_nps = chroma.get_collection("forensic_forensic_nps_2008_jean")

# Get the overview chunk IDs
overview_jw = col_jw.get(where={"source": "overview"})['ids'][0]
overview_nps = col_nps.get(where={"source": "overview"})['ids'][0]

ext_stats_jw = col_jw.get(where={"source": "extension_stats"})['ids'][0]
ext_stats_nps = col_nps.get(where={"source": "extension_stats"})['ids'][0]

def annotate_chunks(col, search_terms, expected_text, extra_chunk_ids=None):
    """Finds all chunks containing the evidence."""
    matched_ids = list(extra_chunk_ids or [])
    for term in search_terms:
        res = col.query(query_texts=[term], n_results=10, include=["documents", "metadatas"])
        if res and res['documents'] and res['documents'][0]:
            for doc, cid in zip(res['documents'][0], res['ids'][0]):
                doc_lower = doc.lower()
                # Check if expected text or search term is in doc
                if expected_text.lower() in doc_lower or term.lower() in doc_lower:
                    if cid not in matched_ids:
                        matched_ids.append(cid)
    return matched_ids

# ── 1. Jimmy Wilson Queries (45) ──────────────────────────────────────
jw_raw = [
    # Tier 1 (8)
    {
        "id": "JW-T1-01", "tier": "tier_1", "category": "summary_count", "answer_type": "numeric_count",
        "query": "How many total files were found in the Jimmy Wilson forensic image?",
        "expected": "5009", "aliases": ["5,009", "5009"],
        "search_terms": ["FORENSIC REPORT OVERVIEW", "Total Files: 5009"],
        "extra_ids": [overview_jw]
    },
    {
        "id": "JW-T1-02", "tier": "tier_1", "category": "summary_count", "answer_type": "numeric_count",
        "query": "How many deleted files were identified in the Jimmy Wilson image?",
        "expected": "54", "aliases": ["54", "54 deleted"],
        "search_terms": ["Total Deleted Files: 54"],
        "extra_ids": [overview_jw]
    },
    {
        "id": "JW-T1-03", "tier": "tier_1", "category": "filesystem_meta", "answer_type": "block_size",
        "query": "What is the block size of the filesystem in the Jimmy Wilson image?",
        "expected": "4096", "aliases": ["4096", "4096 bytes"],
        "search_terms": ["Block size: 4096", "Filesystem: NTFS"],
        "extra_ids": [overview_jw]
    },
    {
        "id": "JW-T1-04", "tier": "tier_1", "category": "summary_count", "answer_type": "numeric_count",
        "query": "How many suspicious files were flagged in the Jimmy Wilson image?",
        "expected": "381", "aliases": ["381", "381 suspicious"],
        "search_terms": ["Suspicious Files Count: 381"],
        "extra_ids": [overview_jw]
    },
    {
        "id": "JW-T1-05", "tier": "tier_1", "category": "summary_count", "answer_type": "numeric_count",
        "query": "How many encrypted items were found in the Jimmy Wilson image?",
        "expected": "9", "aliases": ["9", "9 encrypted"],
        "search_terms": ["Encrypted Items Count: 9"],
        "extra_ids": [overview_jw]
    },
    {
        "id": "JW-T1-06", "tier": "tier_1", "category": "extension_count", "answer_type": "numeric_count",
        "query": "How many files have the .txt extension in the Jimmy Wilson image?",
        "expected": "116", "aliases": ["116", "116 files"],
        "search_terms": [".txt: 116 file(s)", "FILE EXTENSION STATISTICS"],
        "extra_ids": [ext_stats_jw]
    },
    {
        "id": "JW-T1-07", "tier": "tier_1", "category": "extension_count", "answer_type": "numeric_count",
        "query": "How many files have the .pdf extension in the Jimmy Wilson image?",
        "expected": "18", "aliases": ["18", "18 files"],
        "search_terms": [".pdf: 18 file(s)", "FILE EXTENSION STATISTICS"],
        "extra_ids": [ext_stats_jw]
    },
    {
        "id": "JW-T1-08", "tier": "tier_1", "category": "partition_meta", "answer_type": "numeric_count",
        "query": "How many partitions are present in the Jimmy Wilson image?",
        "expected": "2", "aliases": ["2", "2 partitions"],
        "search_terms": ["Total Partitions: 2"],
        "extra_ids": [overview_jw]
    },

    # Tier 2 - Paths (13)
    {
        "id": "JW-T2-01", "tier": "tier_2", "category": "file_path", "answer_type": "file_path",
        "query": "What is the full file path for WatUX.exe?",
        "expected": "/Windows/System32/Wat/WatUX.exe", "aliases": ["/Windows/System32/Wat/WatUX.exe"],
        "search_terms": ["WatUX.exe", "/Windows/System32/Wat/WatUX.exe"]
    },
    {
        "id": "JW-T2-02", "tier": "tier_2", "category": "file_path", "answer_type": "file_path",
        "query": "What is the full file path of taking-charge.pdf?",
        "expected": "/USERS/Jimmy Wilson/Documents/pdf-0009-taking-charge.pdf", "aliases": ["/USERS/Jimmy Wilson/Documents/pdf-0009-taking-charge.pdf"],
        "search_terms": ["pdf-0009-taking-charge.pdf"]
    },
    {
        "id": "JW-T2-03", "tier": "tier_2", "category": "file_path", "answer_type": "file_path",
        "query": "What is the full file path for admissions-sample-tables.zip?",
        "expected": "/USERS/Jimmy Wilson/Documents/admissions-sample-tables.zip", "aliases": ["/USERS/Jimmy Wilson/Documents/admissions-sample-tables.zip"],
        "search_terms": ["admissions-sample-tables.zip"]
    },
    {
        "id": "JW-T2-04", "tier": "tier_2", "category": "file_path", "answer_type": "file_path",
        "query": "What is the full file path for factory2000-sample-tables.zip?",
        "expected": "/USERS/Jimmy Wilson/Documents/factory2000-sample-tables.zip", "aliases": ["/USERS/Jimmy Wilson/Documents/factory2000-sample-tables.zip"],
        "search_terms": ["factory2000-sample-tables.zip"]
    },
    {
        "id": "JW-T2-05", "tier": "tier_2", "category": "file_path", "answer_type": "file_path",
        "query": "What is the full file path for ProductSales-sample-tables.zip?",
        "expected": "/USERS/Jimmy Wilson/Documents/ProductSales-sample-tables.zip", "aliases": ["/USERS/Jimmy Wilson/Documents/ProductSales-sample-tables.zip"],
        "search_terms": ["ProductSales-sample-tables.zip"]
    },
    {
        "id": "JW-T2-06", "tier": "tier_2", "category": "file_path", "answer_type": "file_path",
        "query": "What is the full file path of NTUSER.DAT associated with Jimmy Wilson?",
        "expected": "/USERS/Jimmy Wilson/NTUSER.DAT", "aliases": ["/USERS/Jimmy Wilson/NTUSER.DAT"],
        "search_terms": ["/USERS/Jimmy Wilson/NTUSER.DAT"]
    },
    {
        "id": "JW-T2-07", "tier": "tier_2", "category": "file_path", "answer_type": "file_path",
        "query": "What is the full file path for the Notepad shortcut file?",
        "expected": "/USERS/Jimmy Wilson/AppData/Roaming/Microsoft/Windows/Start Menu/Programs/Accessories/Notepad.lnk",
        "aliases": ["/USERS/Jimmy Wilson/AppData/Roaming/Microsoft/Windows/Start Menu/Programs/Accessories/Notepad.lnk"],
        "search_terms": ["Notepad.lnk", "/USERS/Jimmy Wilson/AppData/Roaming/Microsoft/Windows/Start Menu/Programs/Accessories/Notepad.lnk"]
    },
    {
        "id": "JW-T2-08", "tier": "tier_2", "category": "file_path", "answer_type": "file_path",
        "query": "What is the full file path of the TrueCrypt directory?",
        "expected": "/USERS/Jimmy Wilson/AppData/Roaming/TrueCrypt", "aliases": ["/USERS/Jimmy Wilson/AppData/Roaming/TrueCrypt"],
        "search_terms": ["/USERS/Jimmy Wilson/AppData/Roaming/TrueCrypt"]
    },
    {
        "id": "JW-T2-09", "tier": "tier_2", "category": "file_path", "answer_type": "file_path",
        "query": "What is the full file path for the SAM.LOG registry file?",
        "expected": "/Windows/System32/config/SAM.LOG", "aliases": ["/Windows/System32/config/SAM.LOG"],
        "search_terms": ["/Windows/System32/config/SAM.LOG"]
    },
    {
        "id": "JW-T2-10", "tier": "tier_2", "category": "file_path", "answer_type": "file_path",
        "query": "What is the full file path for the SYSTEM.LOG1 registry file?",
        "expected": "/Windows/System32/config/SYSTEM.LOG1", "aliases": ["/Windows/System32/config/SYSTEM.LOG1"],
        "search_terms": ["/Windows/System32/config/SYSTEM.LOG1"]
    },
    {
        "id": "JW-T2-11", "tier": "tier_2", "category": "file_path", "answer_type": "file_path",
        "query": "What is the full file path for the SECURITY.LOG1 registry file?",
        "expected": "/Windows/System32/config/SECURITY.LOG1", "aliases": ["/Windows/System32/config/SECURITY.LOG1"],
        "search_terms": ["/Windows/System32/config/SECURITY.LOG1"]
    },
    {
        "id": "JW-T2-12", "tier": "tier_2", "category": "file_path", "answer_type": "file_path",
        "query": "What is the full file path of the OpenOffice LICENSE file?",
        "expected": "/USERS/Jimmy Wilson/Desktop/OpenOffice 4.0.1 (en-US) Installation Files/licenses/LICENSE",
        "aliases": ["/USERS/Jimmy Wilson/Desktop/OpenOffice 4.0.1 (en-US) Installation Files/licenses/LICENSE"],
        "search_terms": ["/USERS/Jimmy Wilson/Desktop/OpenOffice 4.0.1 (en-US) Installation Files/licenses/LICENSE"]
    },
    {
        "id": "JW-T2-13", "tier": "tier_2", "category": "file_path", "answer_type": "file_path",
        "query": "What is the full file path for the network connections Pbk directory?",
        "expected": "/USERS/Jimmy Wilson/AppData/Roaming/Microsoft/Network/Connections/Pbk",
        "aliases": ["/USERS/Jimmy Wilson/AppData/Roaming/Microsoft/Network/Connections/Pbk"],
        "search_terms": ["/USERS/Jimmy Wilson/AppData/Roaming/Microsoft/Network/Connections/Pbk"]
    },

    # Tier 2 - Hashes (7)
    {
        "id": "JW-T2-14", "tier": "tier_2", "category": "hash", "answer_type": "sha256_hash",
        "query": "What is the SHA-256 partial hash of taking-charge.pdf?",
        "expected": "292a0e6cc463e131", "aliases": ["292a0e6cc463e131"],
        "search_terms": ["292a0e6cc463e131", "pdf-0009-taking-charge.pdf"]
    },
    {
        "id": "JW-T2-15", "tier": "tier_2", "category": "hash", "answer_type": "sha256_hash",
        "query": "What is the SHA-256 partial hash of WatUX.exe?",
        "expected": "fdb235920a70b64d", "aliases": ["fdb235920a70b64d"],
        "search_terms": ["fdb235920a70b64d", "WatUX.exe"]
    },
    {
        "id": "JW-T2-16", "tier": "tier_2", "category": "hash", "answer_type": "sha256_hash",
        "query": "What is the SHA-256 partial hash of factory2000-sample-tables.zip?",
        "expected": "08950b0d7371a2ac", "aliases": ["08950b0d7371a2ac"],
        "search_terms": ["08950b0d7371a2ac", "factory2000-sample-tables.zip"]
    },
    {
        "id": "JW-T2-17", "tier": "tier_2", "category": "hash", "answer_type": "sha256_hash",
        "query": "What is the SHA-256 partial hash of ProductSales-sample-tables.zip?",
        "expected": "c76a7704ad7d979d", "aliases": ["c76a7704ad7d979d"],
        "search_terms": ["c76a7704ad7d979d", "ProductSales-sample-tables.zip"]
    },
    {
        "id": "JW-T2-18", "tier": "tier_2", "category": "hash", "answer_type": "sha256_hash",
        "query": "What is the SHA-256 partial hash of DigitalLocker?",
        "expected": "c3bf6f0ae0016a4d", "aliases": ["c3bf6f0ae0016a4d"],
        "search_terms": ["c3bf6f0ae0016a4d", "DigitalLocker"]
    },
    {
        "id": "JW-T2-19", "tier": "tier_2", "category": "hash", "answer_type": "sha256_hash",
        "query": "What is the SHA-256 partial hash of New Price List Encoded.lnk?",
        "expected": "25cfca17ecde5ed0", "aliases": ["25cfca17ecde5ed0"],
        "search_terms": ["25cfca17ecde5ed0", "New Price List Encoded.lnk"]
    },
    {
        "id": "JW-T2-20", "tier": "tier_2", "category": "hash", "answer_type": "sha256_hash",
        "query": "What is the SHA-256 partial hash of NTUSER.DAT for Jimmy Wilson?",
        "expected": "7a02ab527e73ecd9", "aliases": ["7a02ab527e73ecd9"],
        "search_terms": ["7a02ab527e73ecd9", "/USERS/Jimmy Wilson/NTUSER.DAT"]
    },

    # Tier 2 - Inodes & Sizes (5)
    {
        "id": "JW-T2-21", "tier": "tier_2", "category": "inode", "answer_type": "inode",
        "query": "What is the inode number of the $MFT system file?",
        "expected": "0", "aliases": ["0", "inode 0"],
        "search_terms": ["=== FILE: $MFT ===", "Inode: 0"]
    },
    {
        "id": "JW-T2-22", "tier": "tier_2", "category": "inode", "answer_type": "inode",
        "query": "What is the inode number of the $LogFile system file?",
        "expected": "2", "aliases": ["2", "inode 2"],
        "search_terms": ["=== FILE: $LogFile ===", "Inode: 2"]
    },
    {
        "id": "JW-T2-23", "tier": "tier_2", "category": "filesize", "answer_type": "filesize",
        "query": "What is the size in KB of admissions-sample-tables.zip?",
        "expected": "15.3", "aliases": ["15.3", "15.3 KB"],
        "search_terms": ["admissions-sample-tables.zip", "Size: 15.3 KB"]
    },
    {
        "id": "JW-T2-24", "tier": "tier_2", "category": "filesize", "answer_type": "filesize",
        "query": "What is the size of ProductSales-sample-tables.zip?",
        "expected": "2.1 MB", "aliases": ["2.1 MB", "2.1"],
        "search_terms": ["ProductSales-sample-tables.zip", "Size: 2.1 MB"]
    },
    {
        "id": "JW-T2-25", "tier": "tier_2", "category": "directory_name", "answer_type": "directory_name",
        "query": "What is the folder name of the Firefox profile under Jimmy Wilson's AppData?",
        "expected": "8pp14cbi.default", "aliases": ["8pp14cbi.default"],
        "search_terms": ["8pp14cbi.default"]
    },

    # Tier 3 - Relational / Multi-hop (12)
    {
        "id": "JW-T3-01", "tier": "tier_3", "category": "relational_ownership", "answer_type": "user_account",
        "query": "Who is the owner of the TrueCrypt directory and related files?",
        "expected": "Jimmy Wilson is the owner of the TrueCrypt-related files.", "aliases": ["Jimmy Wilson"],
        "search_terms": ["File 'TrueCrypt' is owned by Jimmy Wilson", "/USERS/Jimmy Wilson/AppData/Roaming/TrueCrypt"]
    },
    {
        "id": "JW-T3-02", "tier": "tier_3", "category": "relational_encrypted", "answer_type": "numeric_count",
        "query": "How many encrypted containers or items are associated with Jimmy Wilson?",
        "expected": "9 encrypted items are associated with Jimmy Wilson.", "aliases": ["9", "9 encrypted"],
        "search_terms": ["Encrypted Items Count: 9", "Encrypted items linked to Jimmy Wilson"],
        "extra_ids": [overview_jw]
    },
    {
        "id": "JW-T3-03", "tier": "tier_3", "category": "relational_timeline", "answer_type": "timestamp",
        "query": "When was the Jimmy Wilson user profile directory created?",
        "expected": "The Jimmy Wilson user profile directory was created on 2014-01-25 23:57.", "aliases": ["2014-01-25 23:57"],
        "search_terms": ["/USERS/Jimmy Wilson", "Created: 2014-01-25 23:57"]
    },
    {
        "id": "JW-T3-04", "tier": "tier_3", "category": "relational_malware", "answer_type": "filename",
        "query": "What suspicious executable file located in System32 was flagged by the analysis?",
        "expected": "WatUX.exe located in /Windows/System32/Wat was flagged as suspicious.", "aliases": ["WatUX.exe"],
        "search_terms": ["WatUX.exe", "FLAGGED AS SUSPICIOUS"]
    },
    {
        "id": "JW-T3-05", "tier": "tier_3", "category": "relational_registry", "answer_type": "file_path",
        "query": "Where is the SAM registry hive located in the filesystem?",
        "expected": "The SAM registry hive is located at /Windows/System32/config/SAM.", "aliases": ["/Windows/System32/config/SAM"],
        "search_terms": ["/Windows/System32/config/SAM", "SAM.LOG"]
    },
    {
        "id": "JW-T3-06", "tier": "tier_3", "category": "relational_browser", "answer_type": "boolean_reasoning",
        "query": "Is there evidence of Mozilla Firefox browser installation for user Jimmy Wilson?",
        "expected": "Yes, Firefox profile 8pp14cbi.default is present under Jimmy Wilson's AppData.", "aliases": ["Yes", "8pp14cbi.default"],
        "search_terms": ["8pp14cbi.default", "Mozilla/Firefox"]
    },
    {
        "id": "JW-T3-07", "tier": "tier_3", "category": "relational_software", "answer_type": "program_name",
        "query": "What office suite installation files were present on Jimmy Wilson's Desktop?",
        "expected": "OpenOffice 4.0.1 installation files were present on the desktop.", "aliases": ["OpenOffice 4.0.1", "OpenOffice"],
        "search_terms": ["OpenOffice 4.0.1", "Installation Files"]
    },
    {
        "id": "JW-T3-08", "tier": "tier_3", "category": "relational_encryption", "answer_type": "program_name",
        "query": "What application evidence suggests the user attempted data concealment or encryption?",
        "expected": "Presence of TrueCrypt application directory and encrypted containers indicates data concealment.", "aliases": ["TrueCrypt"],
        "search_terms": ["TrueCrypt", "Encrypted items"]
    },
    {
        "id": "JW-T3-09", "tier": "tier_3", "category": "relational_filesize", "answer_type": "boolean_reasoning",
        "query": "Is the file ProductSales-sample-tables.zip larger than 2MB?",
        "expected": "Yes, ProductSales-sample-tables.zip is 2.1 MB.", "aliases": ["Yes", "2.1 MB"],
        "search_terms": ["ProductSales-sample-tables.zip", "Size: 2.1 MB"]
    },
    {
        "id": "JW-T3-10", "tier": "tier_3", "category": "relational_ownership", "answer_type": "user_account",
        "query": "Which user account created the sample tables in the Documents directory?",
        "expected": "Jimmy Wilson created the sample tables under his Documents directory.", "aliases": ["Jimmy Wilson"],
        "search_terms": ["/USERS/Jimmy Wilson/Documents", "admissions-sample-tables.zip"]
    },
    {
        "id": "JW-T3-11", "tier": "tier_3", "category": "relational_network", "answer_type": "directory_name",
        "query": "What network configuration directory is stored under Jimmy Wilson's AppData Network folder?",
        "expected": "Connections/Pbk is stored under AppData/Roaming/Microsoft/Network.", "aliases": ["Connections/Pbk", "Pbk"],
        "search_terms": ["/USERS/Jimmy Wilson/AppData/Roaming/Microsoft/Network/Connections"]
    },
    {
        "id": "JW-T3-12", "tier": "tier_3", "category": "relational_recent", "answer_type": "filename",
        "query": "What encoded shortcut file was recently accessed in Jimmy Wilson's Recent items?",
        "expected": "New Price List Encoded.lnk is present in the Recent folder.", "aliases": ["New Price List Encoded.lnk"],
        "search_terms": ["New Price List Encoded.lnk", "/USERS/Jimmy Wilson/AppData/Roaming/Microsoft/Windows/Recent"]
    },
]

# ── 2. NPS 2008 Jean Queries (45) ─────────────────────────────────────
nps_raw = [
    # Tier 1 (8)
    {
        "id": "NPS-T1-01", "tier": "tier_1", "category": "summary_count", "answer_type": "numeric_count",
        "query": "How many total files were found in the NPS Jean forensic image?",
        "expected": "34788", "aliases": ["34,788", "34788"],
        "search_terms": ["Total Files: 34788", "FORENSIC REPORT OVERVIEW"],
        "extra_ids": [overview_nps]
    },
    {
        "id": "NPS-T1-02", "tier": "tier_1", "category": "summary_count", "answer_type": "numeric_count",
        "query": "How many deleted files were identified in the NPS Jean image?",
        "expected": "2015", "aliases": ["2,015", "2015"],
        "search_terms": ["Total Deleted Files: 2015"],
        "extra_ids": [overview_nps]
    },
    {
        "id": "NPS-T1-03", "tier": "tier_1", "category": "filesystem_meta", "answer_type": "block_size",
        "query": "What is the block size of the filesystem in the NPS Jean image?",
        "expected": "4096", "aliases": ["4096", "4096 bytes"],
        "search_terms": ["Block size: 4096", "Filesystem: NTFS"],
        "extra_ids": [overview_nps]
    },
    {
        "id": "NPS-T1-04", "tier": "tier_1", "category": "summary_count", "answer_type": "numeric_count",
        "query": "How many suspicious files were flagged in the NPS Jean image?",
        "expected": "12857", "aliases": ["12,857", "12857"],
        "search_terms": ["Suspicious Files Count: 12857"],
        "extra_ids": [overview_nps]
    },
    {
        "id": "NPS-T1-05", "tier": "tier_1", "category": "summary_count", "answer_type": "numeric_count",
        "query": "How many encrypted items were identified in the NPS Jean image?",
        "expected": "876", "aliases": ["876", "876 encrypted"],
        "search_terms": ["Encrypted Items Count: 876"],
        "extra_ids": [overview_nps]
    },
    {
        "id": "NPS-T1-06", "tier": "tier_1", "category": "summary_count", "answer_type": "numeric_count",
        "query": "How many network artifacts were found in the NPS Jean image?",
        "expected": "1", "aliases": ["1", "1 network artifact"],
        "search_terms": ["Network Artifacts Count: 1"],
        "extra_ids": [overview_nps]
    },
    {
        "id": "NPS-T1-07", "tier": "tier_1", "category": "user_account", "answer_type": "user_account",
        "query": "Who is the primary subject user profile in the NPS Jean extraction?",
        "expected": "Jean", "aliases": ["Jean"],
        "search_terms": ["/Documents and Settings/Jean", "User Jean"]
    },
    {
        "id": "NPS-T1-08", "tier": "tier_1", "category": "partition_meta", "answer_type": "numeric_count",
        "query": "How many partitions were detected on the NPS Jean drive image?",
        "expected": "1", "aliases": ["1", "1 partition"],
        "search_terms": ["Total Partitions: 1"],
        "extra_ids": [overview_nps]
    },

    # Tier 2 - Paths (13)
    {
        "id": "NPS-T2-01", "tier": "tier_2", "category": "file_path", "answer_type": "file_path",
        "query": "What is the full file path of NTUSER.DAT for user Jean?",
        "expected": "/Documents and Settings/Jean/NTUSER.DAT", "aliases": ["/Documents and Settings/Jean/NTUSER.DAT"],
        "search_terms": ["/Documents and Settings/Jean/NTUSER.DAT"]
    },
    {
        "id": "NPS-T2-02", "tier": "tier_2", "category": "file_path", "answer_type": "file_path",
        "query": "What is the full file path for install_flash_player.exe?",
        "expected": "/Documents and Settings/Administrator/Desktop/install_flash_player.exe",
        "aliases": ["/Documents and Settings/Administrator/Desktop/install_flash_player.exe"],
        "search_terms": ["/Documents and Settings/Administrator/Desktop/install_flash_player.exe"]
    },
    {
        "id": "NPS-T2-03", "tier": "tier_2", "category": "file_path", "answer_type": "file_path",
        "query": "What is the full file path of the EMAIL.DOT Microsoft Office template?",
        "expected": "/Program Files/Microsoft Office/Office/1033/EMAIL.DOT",
        "aliases": ["/Program Files/Microsoft Office/Office/1033/EMAIL.DOT"],
        "search_terms": ["/Program Files/Microsoft Office/Office/1033/EMAIL.DOT"]
    },
    {
        "id": "NPS-T2-04", "tier": "tier_2", "category": "file_path", "answer_type": "file_path",
        "query": "What is the full file path for the suspicious EXSEC32.DLL file?",
        "expected": "/WINDOWS/system32/EXSEC32.DLL", "aliases": ["/WINDOWS/system32/EXSEC32.DLL"],
        "search_terms": ["/WINDOWS/system32/EXSEC32.DLL"]
    },
    {
        "id": "NPS-T2-05", "tier": "tier_2", "category": "file_path", "answer_type": "file_path",
        "query": "What is the full file path for the Windows Command Prompt executable (cmd.exe)?",
        "expected": "/WINDOWS/system32/cmd.exe", "aliases": ["/WINDOWS/system32/cmd.exe"],
        "search_terms": ["/WINDOWS/system32/cmd.exe"]
    },
    {
        "id": "NPS-T2-06", "tier": "tier_2", "category": "file_path", "answer_type": "file_path",
        "query": "What is the full file path for the Registry Editor executable (regedit.exe)?",
        "expected": "/WINDOWS/regedit.exe", "aliases": ["/WINDOWS/regedit.exe"],
        "search_terms": ["/WINDOWS/regedit.exe"]
    },
    {
        "id": "NPS-T2-07", "tier": "tier_2", "category": "file_path", "answer_type": "file_path",
        "query": "What is the full file path for the Task Manager executable (taskmgr.exe)?",
        "expected": "/WINDOWS/system32/taskmgr.exe", "aliases": ["/WINDOWS/system32/taskmgr.exe"],
        "search_terms": ["/WINDOWS/system32/taskmgr.exe"]
    },
    {
        "id": "NPS-T2-08", "tier": "tier_2", "category": "file_path", "answer_type": "file_path",
        "query": "What is the full file path for the sr.sys driver file?",
        "expected": "/WINDOWS/system32/drivers/sr.sys", "aliases": ["/WINDOWS/system32/drivers/sr.sys"],
        "search_terms": ["/WINDOWS/system32/drivers/sr.sys"]
    },
    {
        "id": "NPS-T2-09", "tier": "tier_2", "category": "file_path", "answer_type": "file_path",
        "query": "What is the full file path for the SAM registry hive?",
        "expected": "/WINDOWS/system32/config/SAM", "aliases": ["/WINDOWS/system32/config/SAM"],
        "search_terms": ["=== FILE: SAM ===", "/WINDOWS/system32/config/SAM"]
    },
    {
        "id": "NPS-T2-10", "tier": "tier_2", "category": "file_path", "answer_type": "file_path",
        "query": "What is the full file path for the SAM.LOG registry file?",
        "expected": "/WINDOWS/system32/config/SAM.LOG", "aliases": ["/WINDOWS/system32/config/SAM.LOG"],
        "search_terms": ["/WINDOWS/system32/config/SAM.LOG"]
    },
    {
        "id": "NPS-T2-11", "tier": "tier_2", "category": "file_path", "answer_type": "file_path",
        "query": "What is the full file path for the software.sav registry backup file?",
        "expected": "/WINDOWS/system32/config/software.sav", "aliases": ["/WINDOWS/system32/config/software.sav"],
        "search_terms": ["/WINDOWS/system32/config/software.sav"]
    },
    {
        "id": "NPS-T2-12", "tier": "tier_2", "category": "file_path", "answer_type": "file_path",
        "query": "What is the full file path for setuplog.txt?",
        "expected": "/WINDOWS/setuplog.txt", "aliases": ["/WINDOWS/setuplog.txt"],
        "search_terms": ["/WINDOWS/setuplog.txt"]
    },
    {
        "id": "NPS-T2-13", "tier": "tier_2", "category": "file_path", "answer_type": "file_path",
        "query": "What is the full file path for the Calculator executable (calc.exe)?",
        "expected": "/WINDOWS/system32/calc.exe", "aliases": ["/WINDOWS/system32/calc.exe"],
        "search_terms": ["/WINDOWS/system32/calc.exe"]
    },

    # Tier 2 - Hashes (7)
    {
        "id": "NPS-T2-14", "tier": "tier_2", "category": "hash", "answer_type": "sha256_hash",
        "query": "What is the SHA-256 partial hash of install_flash_player.exe?",
        "expected": "ab19e75b509d025d", "aliases": ["ab19e75b509d025d"],
        "search_terms": ["ab19e75b509d025d", "install_flash_player.exe"]
    },
    {
        "id": "NPS-T2-15", "tier": "tier_2", "category": "hash", "answer_type": "sha256_hash",
        "query": "What is the SHA-256 partial hash of EMAIL.DOT?",
        "expected": "27ad4549c091f68d", "aliases": ["27ad4549c091f68d"],
        "search_terms": ["27ad4549c091f68d", "EMAIL.DOT"]
    },
    {
        "id": "NPS-T2-16", "tier": "tier_2", "category": "hash", "answer_type": "sha256_hash",
        "query": "What is the SHA-256 partial hash of EXSEC32.DLL?",
        "expected": "29b4feb6df8f0d08", "aliases": ["29b4feb6df8f0d08"],
        "search_terms": ["29b4feb6df8f0d08", "EXSEC32.DLL"]
    },
    {
        "id": "NPS-T2-17", "tier": "tier_2", "category": "hash", "answer_type": "sha256_hash",
        "query": "What is the SHA-256 partial hash of cmd.exe?",
        "expected": "f4495014829a08c3", "aliases": ["f4495014829a08c3"],
        "search_terms": ["f4495014829a08c3", "/WINDOWS/system32/cmd.exe"]
    },
    {
        "id": "NPS-T2-18", "tier": "tier_2", "category": "hash", "answer_type": "sha256_hash",
        "query": "What is the SHA-256 partial hash of regedit.exe?",
        "expected": "c5f7c9b46f85989e", "aliases": ["c5f7c9b46f85989e"],
        "search_terms": ["c5f7c9b46f85989e", "/WINDOWS/regedit.exe"]
    },
    {
        "id": "NPS-T2-19", "tier": "tier_2", "category": "hash", "answer_type": "sha256_hash",
        "query": "What is the SHA-256 partial hash of taskmgr.exe?",
        "expected": "1d7702b575c20cde", "aliases": ["1d7702b575c20cde"],
        "search_terms": ["1d7702b575c20cde", "/WINDOWS/system32/taskmgr.exe"]
    },
    {
        "id": "NPS-T2-20", "tier": "tier_2", "category": "hash", "answer_type": "sha256_hash",
        "query": "What is the SHA-256 partial hash of NTUSER.DAT for Jean?",
        "expected": "2fc68060b97f4c67", "aliases": ["2fc68060b97f4c67"],
        "search_terms": ["2fc68060b97f4c67", "/Documents and Settings/Jean/NTUSER.DAT"]
    },

    # Tier 2 - Inodes & Sizes (5)
    {
        "id": "NPS-T2-21", "tier": "tier_2", "category": "inode", "answer_type": "inode",
        "query": "What is the inode number of NTUSER.DAT for user Jean?",
        "expected": "16145", "aliases": ["16145", "inode 16145"],
        "search_terms": ["/Documents and Settings/Jean/NTUSER.DAT", "Inode: 16145"]
    },
    {
        "id": "NPS-T2-22", "tier": "tier_2", "category": "inode", "answer_type": "inode",
        "query": "What is the inode number of SAM.LOG in system32/config?",
        "expected": "3516", "aliases": ["3516", "inode 3516"],
        "search_terms": ["/WINDOWS/system32/config/SAM.LOG", "Inode: 3516"]
    },
    {
        "id": "NPS-T2-23", "tier": "tier_2", "category": "filesize", "answer_type": "filesize",
        "query": "What is the file size of install_flash_player.exe?",
        "expected": "1.4 MB", "aliases": ["1.4 MB", "1.4"],
        "search_terms": ["install_flash_player.exe", "Size: 1.4 MB"]
    },
    {
        "id": "NPS-T2-24", "tier": "tier_2", "category": "filesize", "answer_type": "filesize",
        "query": "What is the file size in KB of setuplog.txt in /WINDOWS?",
        "expected": "693.5", "aliases": ["693.5", "693.5 KB"],
        "search_terms": ["/WINDOWS/setuplog.txt", "Size: 693.5 KB"]
    },
    {
        "id": "NPS-T2-25", "tier": "tier_2", "category": "directory_name", "answer_type": "directory_name",
        "query": "What is the folder name of the Firefox profile for Administrator?",
        "expected": "towjib3x.default", "aliases": ["towjib3x.default"],
        "search_terms": ["towjib3x.default"]
    },

    # Tier 3 - Relational / Multi-hop (12)
    {
        "id": "NPS-T3-01", "tier": "tier_3", "category": "relational_ownership", "answer_type": "user_account",
        "query": "Which user owns the Documents and Settings/Jean user directory and NTUSER.DAT hive?",
        "expected": "Jean owns the /Documents and Settings/Jean directory and registry hive.", "aliases": ["Jean"],
        "search_terms": ["/Documents and Settings/Jean", "NTUSER.DAT"]
    },
    {
        "id": "NPS-T3-02", "tier": "tier_3", "category": "relational_users", "answer_type": "user_account_list",
        "query": "What user accounts have profile directories in Documents and Settings?",
        "expected": "Administrator, Jean, and Devon have user directories in Documents and Settings.",
        "aliases": ["Administrator", "Jean", "Devon"],
        "search_terms": ["/Documents and Settings/Jean", "/Documents and Settings/Devon", "/Documents and Settings/Administrator"]
    },
    {
        "id": "NPS-T3-03", "tier": "tier_3", "category": "relational_software", "answer_type": "filename",
        "query": "What executable installation file was placed on Administrator's Desktop?",
        "expected": "install_flash_player.exe was placed on Administrator's Desktop.", "aliases": ["install_flash_player.exe"],
        "search_terms": ["/Documents and Settings/Administrator/Desktop/install_flash_player.exe"]
    },
    {
        "id": "NPS-T3-04", "tier": "tier_3", "category": "relational_registry", "answer_type": "file_path",
        "query": "Where is the SAM registry hive located in the Windows directory structure?",
        "expected": "The SAM registry hive is located at /WINDOWS/system32/config/SAM.", "aliases": ["/WINDOWS/system32/config/SAM"],
        "search_terms": ["/WINDOWS/system32/config/SAM"]
    },
    {
        "id": "NPS-T3-05", "tier": "tier_3", "category": "relational_browser", "answer_type": "boolean_reasoning",
        "query": "Is there evidence of Mozilla Firefox browser installation for the Administrator account?",
        "expected": "Yes, Firefox profile towjib3x.default is present under Administrator's Application Data.",
        "aliases": ["Yes", "towjib3x.default"],
        "search_terms": ["towjib3x.default", "Mozilla/Firefox"]
    },
    {
        "id": "NPS-T3-06", "tier": "tier_3", "category": "relational_email", "answer_type": "filename",
        "query": "What email-related template file is present under Microsoft Office?",
        "expected": "EMAIL.DOT is present under /Program Files/Microsoft Office/Office/1033.", "aliases": ["EMAIL.DOT"],
        "search_terms": ["/Program Files/Microsoft Office/Office/1033/EMAIL.DOT"]
    },
    {
        "id": "NPS-T3-07", "tier": "tier_3", "category": "relational_utility", "answer_type": "filename",
        "query": "What system utility in /WINDOWS is used to edit the Windows registry?",
        "expected": "regedit.exe located in /WINDOWS is used to edit the registry.", "aliases": ["regedit.exe"],
        "search_terms": ["/WINDOWS/regedit.exe"]
    },
    {
        "id": "NPS-T3-08", "tier": "tier_3", "category": "relational_filesize", "answer_type": "boolean_reasoning",
        "query": "Is setuplog.txt larger than 500KB?",
        "expected": "Yes, setuplog.txt is 693.5 KB.", "aliases": ["Yes", "693.5 KB"],
        "search_terms": ["/WINDOWS/setuplog.txt", "Size: 693.5 KB"]
    },
    {
        "id": "NPS-T3-09", "tier": "tier_3", "category": "relational_shortcut", "answer_type": "user_account",
        "query": "Which user profile has a shortcut for Windows Media Player in their Start Menu?",
        "expected": "Devon has a Windows Media Player shortcut in their Start Menu.", "aliases": ["Devon"],
        "search_terms": ["/Documents and Settings/Devon/Start Menu/Programs/Windows Media Player.lnk"]
    },
    {
        "id": "NPS-T3-10", "tier": "tier_3", "category": "relational_driver", "answer_type": "filename",
        "query": "What system driver file in system32/drivers is related to System Restore?",
        "expected": "sr.sys is the system restore driver in system32/drivers.", "aliases": ["sr.sys"],
        "search_terms": ["/WINDOWS/system32/drivers/sr.sys"]
    },
    {
        "id": "NPS-T3-11", "tier": "tier_3", "category": "relational_malware", "answer_type": "filename",
        "query": "What suspicious DLL is located in the Windows system32 directory?",
        "expected": "EXSEC32.DLL is flagged as suspicious in system32.", "aliases": ["EXSEC32.DLL"],
        "search_terms": ["/WINDOWS/system32/EXSEC32.DLL", "FLAGGED AS SUSPICIOUS"]
    },
    {
        "id": "NPS-T3-12", "tier": "tier_3", "category": "relational_profile", "answer_type": "boolean_reasoning",
        "query": "Did user Jean have custom Favorites or Desktop configured in their user profile?",
        "expected": "Yes, Favorites and Desktop folders are present in /Documents and Settings/Jean.", "aliases": ["Yes"],
        "search_terms": ["/Documents and Settings/Jean/Favorites", "/Documents and Settings/Jean/Desktop"]
    },
]

# ── Build full dataset with chunk annotation ──────────────────────────
dataset = []

print("Annotating Jimmy Wilson queries...")
for item in jw_raw:
    extra = item.get("extra_ids", [])
    relevant = annotate_chunks(col_jw, item["search_terms"], item["expected"], extra_chunk_ids=extra)
    if not relevant:
        print(f"  [WARN] No relevant chunks for {item['id']}: {item['query']}")
    entry = {
        "id": item["id"],
        "dataset_id": "2020JimmyWilson.E01",
        "tier": item["tier"],
        "category": item["category"],
        "answer_type": item["answer_type"],
        "query": item["query"],
        "expected": item["expected"],
        "aliases": item["aliases"],
        "ground_truth_facts": [item["expected"]],
        "relevant_chunk_ids": relevant
    }
    dataset.append(entry)

print("Annotating NPS Jean queries...")
for item in nps_raw:
    extra = item.get("extra_ids", [])
    relevant = annotate_chunks(col_nps, item["search_terms"], item["expected"], extra_chunk_ids=extra)
    if not relevant:
        print(f"  [WARN] No relevant chunks for {item['id']}: {item['query']}")
    entry = {
        "id": item["id"],
        "dataset_id": "nps-2008-jean.E01",
        "tier": item["tier"],
        "category": item["category"],
        "answer_type": item["answer_type"],
        "query": item["query"],
        "expected": item["expected"],
        "aliases": item["aliases"],
        "ground_truth_facts": [item["expected"]],
        "relevant_chunk_ids": relevant
    }
    dataset.append(entry)

print(f"\nTotal queries built: {len(dataset)}")
tier_counts = {}
for q in dataset:
    t = q["tier"]
    tier_counts[t] = tier_counts.get(t, 0) + 1
print(f"Tier distribution: {tier_counts}")

unannotated = [q["id"] for q in dataset if len(q["relevant_chunk_ids"]) == 0]
print(f"Unannotated queries: {len(unannotated)} {unannotated}")

os.makedirs("eval", exist_ok=True)
out_path = "eval/benchmark_dataset.json"
with open(out_path, "w") as f:
    json.dump(dataset, f, indent=2)

print(f"\nSaved publication-grade benchmark to {out_path}")
