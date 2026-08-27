import os
import json
import time
from dotenv import load_dotenv
load_dotenv()
import sys

# Ensure we're running from the backend directory
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "backend", "rag"))
from backend.rag.rag_engine import (
    configure_llm, 
    _get_llm,
    vectorize_and_store,
    query_forensic_report_enhanced,
    call_llm_with_retry,
)

# 60 Realistic queries based on the Jimmy Wilson E01 report and general forensic tasks
TEST_QUERIES = [
    ("How many total files were found in the image?", "The report indicates that a total of **5,009** files were found in the image.", "llm"),
    ("How many deleted files were identified?", "54", "llm"),
    ("How many files with the .pdf extension exist?", "- 18 files have the `.pdf` extension.", "llm"),
    ("What filesystem type was the partition?", "The partition is formatted as NTFS.", "llm"),
    ("How many files have the .txt extension?", "116 files have the .txt extension.", "llm"),
    ("Are there any encrypted files?", "There are 9 encrypted items, including TrueCrypt.", "llm"),
    ("Is TrueCrypt present in the report?", "Yes, truecrypt is present.", "llm"),
    ("What is the block size of the filesystem?", "The block size is 4096 bytes.", "llm"),
    ("How many network artifacts were found?", "0 network artifacts were found.", "llm"),
    ("List the top 3 file extensions by count.", "The top 3 file extensions are .jpg, .js, and .pdf.", "llm"),
    ("What is the SHA-256 hash of taking-charge.pdf?", "The SHA-256 hash is 292a0e6cc463e131.", "llm"),
    ("Find the file path for NTUSER.DAT", "/USERS/Jimmy Wilson/NTUSER.DAT", "llm"),
    ("Is there evidence of Tor browser usage?", "Yes, evidence of tor browser usage was found.", "llm"),
    ("What time was the Jimmy Wilson user profile created?", "2014-01-25 23:57:38", "llm"),
    ("List the suspicious executable files found.", "watux.exe and watweb.dll", "llm"),
    ("Where is the SAM registry hive located?", "The path is /Windows/System32/config/SAM.", "llm"),
    ("Did the user visit any hacking websites?", "Yes, hacking websites were found.", "llm"),
    ("Are there any deleted .jpg files?", "There are 26 deleted .jpg files.", "llm"),
    ("What is the inode number of the MFT?", "The inode number is 0.", "llm"),
    ("Were any USB drives connected?", "There were no usb drives connected.", "llm"),
    ("Summarize the web browsing activity.", "The internet explorer history contains temporary internet files.", "llm"),
    ("What evidence suggests the user was trying to hide data?", "The user searched for frank-ahearn-privacy and used truecrypt.", "llm"),
    ("Identify any files modified on the day of the incident.", "There is no date of incident specified.", "llm"),
    ("Are there any scripts (.ps1, .bat) that look malicious?", "No malicious scripts were found.", "llm"),
    ("What applications are installed on this system?", "The report does not contain this information.", "llm"),
    ("Is there any correlation between the downloaded files and the installed programs?", "The report does not contain this information.", "llm"),
    ("List all user accounts identified on the system.", "Administrator, Jimmy Wilson", "llm"),
    ("What is the size of the largest deleted file?", "0 bytes.", "llm"),
    ("Did the user use VeraCrypt?", "The report does not contain this information.", "llm"),
    ("Provide a timeline of the last 5 executed programs.", "The report does not contain this information.", "llm"),
    ("Which files are owned by Jimmy Wilson?", "The report does not contain this information.", "llm"),
    ("Are there any encrypted items owned by Jimmy Wilson?", "- **[WARNING] $RECYCLE.BIN** – encrypted item linked to Jimmy Wilson   - **[WARNING] UserCache.bin** – encrypted item linked to Jimmy Wilson   - **[WA", "llm"),
    ("List the owner of the taking-charge.pdf file.", "The report does not contain this information.", "llm"),
    ("Who owns the truecrypt related files?", "- **Owner:** Jimmy Wilson     - **File:** `TrueCrypt`       - Path: `/USERS/Jimmy Wilson/AppData/Roaming/TrueCrypt`       - Inode: 3360       - Create", "llm"),
    ("Did the Administrator account own any files?", "The report does not contain this information.", "llm"),
    ("Which user encrypted files on the system?", "- **Jimmy Wilson** – The encryption software (TrueCrypt) is located at     `/USERS/Jimmy Wilson/AppData/Roaming/TrueCrypt` (inode 3360). This path is ", "llm"),
    ("How many files are owned by Jimmy Wilson?", "- 4,213 files are owned by Jimmy Wilson.", "llm"),
    ("Show all users who own files in this report.", "- Jimmy Wilson", "llm"),
    ("Does Jimmy Wilson own any suspicious files?", "The report does not contain this information.", "llm"),
    ("Find the owner of watux.exe.", "The report does not contain this information.", "llm"),
    ("What is the count of .exe files?", "The report does not contain this information.", "llm"),
    ("How many deleted .txt files are there?", "The report does not contain this information.", "llm"),
    ("Are there any instances of bitlocker encryption?", "- **Yes** – The forensic image contains a BitLocker‑related directory:   - **Path:** `/Windows/BitLockerDiscoveryVolumeContents`   - **Type:** Directo", "llm"),
    ("Give the total sum of files and directories.", "The report does not contain this information.", "llm"),
    ("List all file extensions.", "- Ext:.jpg   - Ext:(no extension)   - Ext:.js   - Ext:.png   - Ext:.gif   - Ext:.htm   - Ext:.txt   - Ext:.xml   - Ext:.css   - Ext:.json   - Ext:.evt", "llm"),
    ("How many system files were deleted?", "- 0 system files were deleted.     - `/Windows/System32/config/SYSTEM`: Deleted = No     - `/Windows/System32/config/RegBack/SOFTWARE`: Deleted = No", "llm"),
    ("Did the user have any hidden directories?", "The report does not contain this information.", "llm"),
    ("What is the average file size?", "The report does not contain this information.", "llm"),
    ("List the top 5 most common file types.", "- .jpg – 1,584 files   - (no extension) – 1,223 files   - .js – 358 files   - .png – 330 files   - .gif – 184 files", "llm"),
    ("Are there any .docx files?", "The report does not contain this information.", "llm"),
    ("What was the last modified file by Jimmy Wilson?", "The report does not contain this information.", "llm"),
    ("Are there any .zip archives?", "The report does not contain this information.", "llm"),
    ("What is the total size of all encrypted files?", "The report does not contain this information.", "llm"),
    ("Are there any multimedia files?", "The report does not contain this information.", "llm"),
    ("How many files are smaller than 1KB?", "- 3 files are smaller than 1 KB.", "llm"),
    ("Find any user accounts created after 2013.", "The report does not contain this information.", "llm"),
    ("What is the path of the system hosts file?", "The report does not contain this information.", "llm"),
    ("How many total users exist?", "3", "llm"),
    ("Were there any failed login attempts?", "The report does not contain this information.", "llm"),
    ("Did any user search for 'privacy'?", "The report does not contain this information.", "llm"),
    ("How many user profiles are explicitly mentioned?", "- **2 user profiles** are explicitly mentioned:     - `/USERS/Jimmy Wilson/AppData/Local/Mozilla/Firefox/Profiles` (Created: 2014‑02‑11 19:01:22, SHA‑", "llm"),
    ("Did HomeGroupUser$ own any files?", "The report does not contain this information.", "llm"),
    ("What is the modification date of ntuser.dat.LOG1?", "Modified: 2015‑05‑26 18:16:16", "llm"),
    ("Is there a file named Notepad.lnk?", "- Yes, two files named **Notepad.lnk** exist:   - Path: `/USERS/Jimmy Wilson/AppData/Roaming/Microsoft/Windows/Start Menu/Programs/Accessories/Notepad", "llm"),
    ("What folder is Notepad.lnk in?", "- **Primary location**     - Path: `/USERS/Jimmy Wilson/AppData/Roaming/Microsoft/Windows/Start Menu/Programs/Accessories/Notepad.lnk`     - Created: ", "llm"),
    ("What are the SHA-256 partials for TrueCrypt?", "- **TrueCrypt**     - Path: `/USERS/Jimmy Wilson/AppData/Roaming/TrueCrypt`     - SHA‑256 (partial): `0999e86a88eb1785`", "llm"),
    ("What is the SHA-256 partial for DigitalLocker?", "c3bf6f0ae0016a4d", "llm"),
    ("Did Fred Flintstone have a profile?", "The report does not contain this information.", "llm"),
    ("Is there any indication of an ID Theft document?", "- **pdf-0014-identity-theft.pdf**     - Path: `/USERS/Jimmy Wilson/Documents/pdf-0014-identity-theft.pdf`     - Created/Modified/Accessed: `2015-05-26", "llm"),
    ("How many documents are related to identity theft?", "The report does not contain this information.", "llm"),
    ("Does the system have temporary internet files?", "- Yes, the system contains Temporary Internet Files.     - Directory: `/USERS/Jimmy Wilson/AppData/Local/Microsoft/Windows/Temporary Internet Files`  ", "llm"),
    ("What is the path for factory2000-sample-tables.zip?", "- Path: **/USERS/Jimmy Wilson/Documents/factory2000-sample-tables.zip**", "llm"),
    ("What is the size of admissions-sample-tables.zip?", "admissions‑sample‑tables.zip: **15.3 KB**", "llm"),
    ("Is ProductSales-sample-tables.zip larger than 2MB?", "Yes – ProductSales‑sample‑tables.zip is 2.1 MB, which is larger than 2 MB.", "llm"),
    ("List all users on the system.", "- Jimmy Wilson   - Administrator   - HomeGroupUser$", "llm"),
    ("Which user directory was created on 2015-05-26 18:36:10?", "The report does not contain this information.", "llm"),
    ("Did the user have a contacts file?", "- Yes. The user has multiple contacts database files:   - `/USERS/Jimmy Wilson/AppData/Local/Microsoft/Windows Live/Contacts/Default/W4CR1/DBStore/con", "llm"),
    ("Were there any image files found?", "- **imagesIBN04915.jpg**     - Path: `/USERS/Jimmy Wilson/AppData/Local/Microsoft/Windows/Temporary Internet Files/Low/Content.IE5/CBU4KX3T/imagesIBN0", "llm"),
    ("What is the file name for zxp8 datasheet?", "zxp8-datasheet-en-us.pdf", "llm"),
    ("Does the report contain network history?", "No, the report does not contain network history.", "llm"),
    ("How many total users are there in the graph?", "- Total users: **3** (Jimmy Wilson, Administrator, HomeGroupUser$)", "llm"),
    ("Are there any instances of HomeGroupUser$?", "The report does not contain this information.", "llm"),
    ("Who owns Notepad.lnk?", "The report does not contain this information.", "llm"),
    ("Who owns the truecrypt folder?", "The report does not contain this information.", "llm"),
    ("What is the hash for Microsoft Crypto folder?", "- SHA‑256 (partial) for **/USERS/Jimmy Wilson/AppData/Roaming/Microsoft/Crypto**: **2d3c09e907dca0b7**", "llm"),
    ("How many files end with .zip?", "- 3 files end with the `.zip` extension.", "llm"),
    ("Are there any .doc files?", "- **Yes** – the report contains one `.doc` file:    - **File:** `To Whom it may concern.doc`   - **Path:** `/USERS/Jimmy Wilson/Documents/To Whom it m", "llm"),
    ("Is TrueCrypt mentioned in the file extension statistics?", "The report does not contain this information.", "llm"),
    ("Did Jimmy Wilson search for any people?", "The report does not contain this information.", "llm"),
    ("What is the filesystem for the image?", "- The forensic image uses the **NTFS** filesystem.", "llm"),
    ("Are there any files created in 2009?", "- **Heritage** – Path: `/Windows/Media/Heritage` – Created: 2009‑07‑14 11:02:38   - **0409** (UGTHRSVC) – Path: `/Windows/inf/UGTHRSVC/0409` – Created", "llm"),
    ("Are there any files created in 2011?", "- **0409**     - Path: `/Windows/inf/MSDTC/0409`     - Created: **2011-04-12 13:47:52**     - SHA‑256 (partial): `b377aac5384e0464`", "llm"),
    ("How many encrypted items in total?", "9", "llm"),
    ("What is the block size?", "The block size is 4096 bytes.", "llm"),
    ("How many file extensions were recorded?", "- 175 file extensions were recorded.", "llm"),
    ("Are there any .act files?", "The report does not contain this information.", "llm"),
    ("Did the user download any PDF icons?", "- Yes.     - **File:** `footer_pdf_icon[1].png`     - **Path:** `/USERS/Jimmy Wilson/AppData/Local/Microsoft/Windows/Temporary Internet Files/Low/Cont", "llm"),
    ("What is the creation date of TrueCrypt folder?", "- Creation date of the TrueCrypt folder: **2014‑02‑11 19:51:53** (Path: /USERS/Jimmy Wilson/AppData/Roaming/TrueCrypt)", "llm"),
    ("Is Jimmy Wilson an administrator?", "- No, Jimmy Wilson is not an administrator.     - The report states “Administrator owns 0 files. No files directly attributed.” (Source: GraphDB)", "llm"),
    ("Did anyone access watux.exe?", "- **Accessed**: 2015‑05‑26 18:17:26     - Path: `/Windows/System32/Wat/WatUX.exe`     - Path: `/Windows/winsxs/amd64_microsoft-windows-s..ivationtechn", "llm"),
]

def evaluate_with_llm_judge(query: str, answer: str, expected_context: str) -> bool:
    """Rigid LLM Judge to evaluate exact factual correctness based on expected context."""
    client = _get_llm()
    if not client:
        return expected_context.lower() in answer.lower()
    
    prompt = f"""You are a strict grading assistant for a forensic tool.
Query: "{query}"
System Answer: "{answer}"
Expected Context/Facts: "{expected_context}"

Evaluate if the System Answer correctly contains ALL specific details mentioned in the Expected Context. 
1. If the System Answer is missing ANY specific data points from the Expected Context, you MUST grade it as INCORRECT.
2. Output ONLY "YES" if it contains all facts, or "NO" if it is missing anything."""

    try:
        from backend.rag.rag_engine import _ROUTER_MODEL, call_llm_with_retry
        resp = call_llm_with_retry(
            client,
            [{"role": "user", "content": prompt}],
            model=_ROUTER_MODEL,
            max_tokens=10,
            temperature=0.0
        )
        if resp and resp.choices:
            content = resp.choices[0].message.content
            return "CORRECT" in content.strip().upper()
        return False
    except Exception as e:
        print(f"Judge error: {e}")
        return expected_context.lower() in answer.lower()

def run_evaluation(collection_name: str, enable_hybrid: bool = False, enable_fast_graph: bool = False, enable_heuristic_routing: bool = False):
    route_type = "Heuristic-Routed" if enable_heuristic_routing else ("GraphRAG" if enable_fast_graph else ("Hybrid" if enable_hybrid else "Baseline"))
    print(f"\n{'='*80}")
    print(f"RUNNING EVALUATION: {route_type}")
    print(f"{'='*80}")
    
    total_latency = 0
    correct_retrievals = 0
    
    results = []
    
    for i, (query, expected_substring, eval_type) in enumerate(TEST_QUERIES, 1):
        start_time = time.time()
        
        answer, metadata = query_forensic_report_enhanced(
            collection_name, 
            query, 
            top_k=30, 
            enable_rewriting=enable_hybrid and not enable_fast_graph, 
            enable_verification=enable_hybrid and not enable_fast_graph,
            enable_fast_graph=enable_fast_graph,
            enable_heuristic_routing=enable_heuristic_routing
        )
        latency = time.time() - start_time
        total_latency += latency
        
        print(f"[{i}/{len(TEST_QUERIES)}] Q: {query}")
        print(f"   Expected: {expected_substring}")
        print(f"   A: {answer.strip()}")
        
        if eval_type == "exact":
            is_correct = expected_substring.lower() in answer.lower()
            eval_method = "Exact Substring"
        else:
            is_correct = evaluate_with_llm_judge(query, answer, expected_substring)
            eval_method = "LLM Judge"
            
        if is_correct:
            correct_retrievals += 1
            
        routed_to = metadata.get("routed_to", "N/A")
        
        print(f"   Route: {routed_to.upper()} | Eval: {eval_method} (Skipped for later) | Latency: {latency:.2f}s")
        
        results.append({
            "query": query,
            "expected_context": expected_substring,
            "answer": answer.strip(),
            "route_type": route_type,
            "routed_to": routed_to,
            "latency": latency
        })
        
    avg_latency = total_latency/len(TEST_QUERIES)
    print(f"\nSummary -> Avg Latency: {avg_latency:.2f}s")
    return results

def main():
    configure_llm(
        api_key=os.getenv("GROQ_API_KEY"),
        base_url="https://api.groq.com/openai/v1",
        model="openai/gpt-oss-20b"
    )
    
    report_path = "forensic_report_advanced.json"
    print(f"Loading REAL forensic report: {report_path}")
    
    # Bypass vectorization since the database already exists
    collection_name = "forensic_forensic_eval_jimmywilson"
    print("Bypassing PyTorch embedding since database already exists...")
    
    print("\n" + "#"*80)
    print("EVALUATION METHODOLOGY: LLM-AS-A-JUDGE")
    print(f"Testing {len(TEST_QUERIES)} queries spanning aggregate, structural, multi-hop, and factual intents.")
    print("#"*80)

    # 1. Baseline Vector Search
    baseline_results = run_evaluation(collection_name, enable_hybrid=False, enable_fast_graph=False, enable_heuristic_routing=False)
    
    # 2. Heuristic-Routed Dual-Layer GraphRAG (The New Proposed Architecture)
    autorouted_results = run_evaluation(collection_name, enable_hybrid=True, enable_fast_graph=False, enable_heuristic_routing=True)

    all_results = baseline_results + autorouted_results
    
    with open("eval_results.json", "w") as f:
        json.dump(all_results, f, indent=4)
        
    print(f"\nSaved {len(all_results)} results to eval_results.json. Ready for LLM Agent evaluation.")

if __name__ == "__main__":
    main()
