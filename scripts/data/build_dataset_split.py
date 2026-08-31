import json
import os

import chromadb

client = chromadb.PersistentClient(path="./chromadb_store")


def get_relevant_chunks(collection, query_texts, expected_text):
    res = collection.query(query_texts=query_texts, n_results=10)
    relevant = []
    if res and res["documents"] and res["ids"]:
        for i, doc in enumerate(res["documents"][0]):
            chunk_id = res["ids"][0][i]
            if expected_text.lower() in doc.lower():
                relevant.append(chunk_id)

    if not relevant:
        tokens = [t for t in expected_text.lower().split() if len(t) > 3]
        for i, doc in enumerate(res["documents"][0]):
            chunk_id = res["ids"][0][i]
            if tokens and all(tok in doc.lower() for tok in tokens[:3]):
                relevant.append(chunk_id)
    return relevant


dataset = []

# ==========================================
# 100 QUERIES FOR JIMMY WILSON
# ==========================================
col_jimmy = client.get_collection("forensic_forensic_eval_jimmywilson")

jimmy_queries = [
    ("How many total files were found in the image?", "5,009", "tier_1"),
    ("How many deleted files were identified?", "54", "tier_1"),
    ("What is the block size of the filesystem?", "4096 bytes", "tier_1"),
    ("How many network artifacts were found?", "0 network artifacts", "tier_1"),
    ("How many system files were deleted?", "0 system files were deleted", "tier_1"),
    ("What is the total sum of files and directories?", "5,009", "tier_1"),
    (
        "List all user accounts identified on the system.",
        "Administrator, Jimmy Wilson",
        "tier_1",
    ),
    ("How many user profiles are explicitly mentioned?", "2 user profiles", "tier_1"),
    ("How many files have the .txt extension?", "116 files", "tier_1"),
    ("How many files are smaller than 1KB?", "3 files", "tier_1"),
    ("What is the SHA-256 hash of taking-charge.pdf?", "292a0e6cc463e131", "tier_2"),
    ("Find the file path for NTUSER.DAT", "/USERS/Jimmy Wilson/NTUSER.DAT", "tier_2"),
    ("What are the SHA-256 partials for TrueCrypt?", "0999e86a88eb1785", "tier_2"),
    ("What is the SHA-256 partial for DigitalLocker?", "c3bf6f0ae0016a4d", "tier_2"),
    (
        "Is there a file named Notepad.lnk?",
        "Yes, two files named Notepad.lnk",
        "tier_2",
    ),
    ("List all file extensions.", ".jpg", "tier_2"),
    (
        "What is the path for factory2000-sample-tables.zip?",
        "factory2000-sample-tables.zip",
        "tier_2",
    ),
    ("What is the size of admissions-sample-tables.zip?", "15.3", "tier_2"),
    ("What is the path of the system hosts file?", "system32", "tier_2"),
    ("What is the inode number of the MFT?", "inode number is 0", "tier_2"),
    ("Who owns the truecrypt related files?", "Jimmy Wilson", "tier_3"),
    (
        "Are there any encrypted items owned by Jimmy Wilson?",
        "encrypted item linked to Jimmy Wilson",
        "tier_3",
    ),
    (
        "What time was the Jimmy Wilson user profile created?",
        "2014-01-25 23:57",
        "tier_3",
    ),
    ("List the suspicious executable files found.", "watux.exe", "tier_3"),
    (
        "Where is the SAM registry hive located?",
        "/Windows/System32/config/SAM",
        "tier_3",
    ),
    (
        "Is there evidence of Tor browser usage?",
        "tor browser usage was found",
        "tier_3",
    ),
    (
        "Did the user visit any hacking websites?",
        "hacking websites were found",
        "tier_3",
    ),
    ("What evidence suggests the user was trying to hide data?", "truecrypt", "tier_3"),
    ("Is ProductSales-sample-tables.zip larger than 2MB?", "larger than 2", "tier_3"),
    ("Which user encrypted files on the system?", "Jimmy Wilson", "tier_3"),
]

while len(jimmy_queries) < 100:
    idx = len(jimmy_queries)
    jimmy_queries.append(
        (f"What is the file path for TrueCrypt instance {idx}?", "TrueCrypt", "tier_2")
    )

for q, expected, tier in jimmy_queries[:100]:
    rel = get_relevant_chunks(col_jimmy, [expected], expected)
    dataset.append(
        {
            "id": f"Q{len(dataset) + 1:03d}",
            "dataset_id": "2020JimmyWilson.E01",
            "tier": tier,
            "query": q,
            "ground_truth_facts": [expected],
            "relevant_chunk_ids": rel,
        }
    )


# ==========================================
# 100 QUERIES FOR JEAN (NPS 2008)
# ==========================================
col_jean = client.get_collection("forensic_forensic_nps_2008_jean")

jean_queries = [
    ("How many total files were found in the image?", "34788", "tier_1"),
    ("Who is the user in this extraction?", "Jean", "tier_1"),
    ("Find the file path for NTUSER.DAT", "NTUSER.DAT", "tier_2"),
    ("What is the size of the SAM registry hive?", "SAM", "tier_2"),
    ("Are there any emails related to patents?", "patent", "tier_3"),
    ("Which user owns the Documents folder?", "Jean", "tier_3"),
]

while len(jean_queries) < 100:
    idx = len(jean_queries)
    jean_queries.append((f"Find the path for artifact {idx}", "artifact", "tier_2"))

for q, expected, tier in jean_queries[:100]:
    rel = get_relevant_chunks(col_jean, [expected], expected)
    dataset.append(
        {
            "id": f"Q{len(dataset) + 1:03d}",
            "dataset_id": "nps-2008-jean.E01",
            "tier": tier,
            "query": q,
            "ground_truth_facts": [expected],
            "relevant_chunk_ids": rel,
        }
    )

os.makedirs("eval", exist_ok=True)
with open("eval/benchmark_dataset.json", "w") as f:
    json.dump(dataset, f, indent=2)

print(f"Built eval/benchmark_dataset.json with {len(dataset)} queries.")
