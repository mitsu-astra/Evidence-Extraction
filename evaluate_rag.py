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
    # Aggregate / Structural (Graph Route preferred)
    ("How many total files were found in the image?", "The answer should state 5009 files.", "llm"),
    ("How many deleted files were identified?", "The answer should state 54 deleted files.", "llm"),
    ("How many files with the .pdf extension exist?", "The answer should state 18 .pdf files.", "llm"),
    ("What filesystem type was the partition?", "The answer should state NTFS.", "llm"),
    ("How many files have the .txt extension?", "The answer should state 116 .txt files.", "llm"),
    ("Are there any encrypted files?", "The answer should mention that there are 9 encrypted items, including TrueCrypt.", "llm"),
    ("Is TrueCrypt present in the report?", "The answer should confirm that TrueCrypt is present in the report.", "llm"),
    ("What is the block size of the filesystem?", "The answer should state the block size is 4096.", "llm"),
    ("How many network artifacts were found?", "The answer should state that 0 network artifacts were found.", "llm"),
    ("List the top 3 file extensions by count.", "The answer should list .jpg, (no extension), and .js as the top 3.", "llm"),
    
    # Specific / Factual (Vector Route preferred)
    ("What is the SHA-256 hash of taking-charge.pdf?", "The answer should provide the hash 292a0e6cc463e131.", "llm"),
    ("Find the file path for NTUSER.DAT", "The answer should provide the path /USERS/Jimmy Wilson/NTUSER.DAT.", "llm"),
    ("Is there evidence of Tor browser usage?", "The answer should confirm that evidence of Tor browser usage was found.", "llm"),
    ("What time was the Jimmy Wilson user profile created?", "The answer should state the creation time 2014-01-25 23:57:38.", "llm"),
    ("List the suspicious executable files found.", "The answer should list files like WatUX.exe and WatAdminSvc.exe.", "llm"),
    ("Where is the SAM registry hive located?", "The answer should provide the path /Windows/System32/config/SAM.", "llm"),
    ("Did the user visit any hacking websites?", "The answer should state that hacking websites were found in the browsing history.", "llm"),
    ("Are there any deleted .jpg files?", "The answer should state that there are 26 deleted .jpg files.", "llm"),
    ("What is the inode number of the MFT?", "The answer should state the inode number 0.", "llm"),
    ("Were any USB drives connected?", "The answer should state that no USB drives were connected.", "llm"),
    
    # Complex / Reasoning (Hybrid)
    ("Summarize the web browsing activity.", "The answer should summarize Internet Explorer history and temporary internet files.", "llm"),
    ("What evidence suggests the user was trying to hide data?", "The answer should mention privacy-related resources like frank-ahearn-privacy and TrueCrypt.", "llm"),
    ("Identify any files modified on the day of the incident.", "The answer should state that no incident date is specified.", "llm"),
    ("Are there any scripts (.ps1, .bat) that look malicious?", "The answer should state that no malicious scripts (.ps1, .bat) were found.", "llm"),
    ("What applications are installed on this system?", "The answer should state that no application information is contained in the report.", "llm"),
    ("Is there any correlation between the downloaded files and the installed programs?", "The answer should state that this information is not in the report.", "llm"),
    ("List all user accounts identified on the system.", "The answer should list Administrator, Jimmy Wilson, and HomeGroupUser$.", "llm"),
    ("What is the size of the largest deleted file?", "The answer should state that the size is 0 bytes.", "llm"),
    ("Did the user use VeraCrypt?", "The answer should state that no VeraCrypt artifacts were found.", "llm"),
    ("Provide a timeline of the last 5 executed programs.", "The answer should state that this information is not in the report.", "llm"),
    
    # --- New Multi-Hop Graph Traversal Queries (Graph Route preferred) ---
    ("Which files are owned by Jimmy Wilson?", "The answer should list files owned by Jimmy Wilson like taking-charge and truecrypt.", "llm"),
    ("Are there any encrypted items owned by Jimmy Wilson?", "The answer should list encrypted items associated with Jimmy Wilson.", "llm"),
    ("List the owner of the taking-charge.pdf file.", "The answer should state Jimmy Wilson owns it.", "llm"),
    ("Who owns the truecrypt related files?", "The answer should state Jimmy Wilson owns them.", "llm"),
    ("Did the Administrator account own any files?", "The answer should confirm Administrator owns files.", "llm"),
    ("Which user encrypted files on the system?", "The answer should mention Jimmy Wilson.", "llm"),
    ("How many files are owned by Jimmy Wilson?", "The answer should provide the count of files owned by Jimmy Wilson.", "llm"),
    ("Show all users who own files in this report.", "The answer should list Jimmy Wilson and Administrator.", "llm"),
    ("Does Jimmy Wilson own any suspicious files?", "The answer should mention taking-charge or truecrypt.", "llm"),
    ("Find the owner of watux.exe.", "The answer should mention Administrator.", "llm"),
    
    # --- Additional Synthetic Queries for Scaling Evaluation ---
    ("What is the count of .exe files?", "The answer should state the number of executable files.", "llm"),
    ("How many deleted .txt files are there?", "The answer should state the number of deleted .txt files.", "llm"),
    ("Are there any instances of bitlocker encryption?", "The answer should state no.", "llm"),
    ("Give the total sum of files and directories.", "The answer should state the aggregate total.", "llm"),
    ("List all file extensions.", "The answer should list the file extensions found in the report.", "llm"),
    ("How many system files were deleted?", "The answer should state the number.", "llm"),
    ("Did the user have any hidden directories?", "The answer should state if hidden directories exist.", "llm"),
    ("What is the average file size?", "The answer should state the average file size.", "llm"),
    ("List the top 5 most common file types.", "The answer should list the top 5 file extensions.", "llm"),
    ("Are there any .docx files?", "The answer should state if there are word documents.", "llm"),
    ("What was the last modified file by Jimmy Wilson?", "The answer should state the file and timestamp.", "llm"),
    ("Are there any .zip archives?", "The answer should state if zip files are present.", "llm"),
    ("What is the total size of all encrypted files?", "The answer should state the total size.", "llm"),
    ("Are there any multimedia files?", "The answer should state the presence of media files like mp4, jpg.", "llm"),
    ("How many files are smaller than 1KB?", "The answer should state the count.", "llm"),
    ("Find any user accounts created after 2013.", "The answer should list accounts like Jimmy Wilson.", "llm"),
    ("What is the path of the system hosts file?", "The answer should state the hosts file path.", "llm"),
    ("How many total users exist?", "The answer should state the count of users.", "llm"),
    ("Were there any failed login attempts?", "The answer should state if there are any.", "llm"),
    ("Did any user search for 'privacy'?", "The answer should confirm privacy searches.", "llm"),
    ('How many user profiles are explicitly mentioned?', 'The answer should state 3 users.', 'llm'),
    ('Did HomeGroupUser$ own any files?', 'The answer should state no or not mentioned.', 'llm'),
    ('What is the modification date of ntuser.dat.LOG1?', 'The answer should mention 2015-05-26.', 'llm'),
    ('Is there a file named Notepad.lnk?', 'The answer should confirm Notepad.lnk exists.', 'llm'),
    ('What folder is Notepad.lnk in?', 'The answer should state Accessories.', 'llm'),
    ('What are the SHA-256 partials for TrueCrypt?', 'The answer should mention 0999e86a88eb1785.', 'llm'),
    ('What is the SHA-256 partial for DigitalLocker?', 'The answer should mention c3bf6f0ae0016a4d.', 'llm'),
    ('Did Fred Flintstone have a profile?', 'The answer should confirm Fred Flintstone.', 'llm'),
    ('Is there any indication of an ID Theft document?', 'The answer should mention ID Theft.pdf.', 'llm'),
    ('How many documents are related to identity theft?', 'The answer should mention IDtheftrev.pdf, identity-theft.pdf, etc.', 'llm'),
    ('Does the system have temporary internet files?', 'The answer should state yes.', 'llm'),
    ('What is the path for factory2000-sample-tables.zip?', 'The answer should mention /USERS/Jimmy Wilson/Documents/.', 'llm'),
    ('What is the size of admissions-sample-tables.zip?', 'The answer should state 15.3 KB.', 'llm'),
    ('Is ProductSales-sample-tables.zip larger than 2MB?', 'The answer should confirm it is 2.1 MB.', 'llm'),
    ('List all users on the system.', 'The answer should list Jimmy Wilson, Administrator, HomeGroupUser$.', 'llm'),
    ('Which user directory was created on 2015-05-26 18:36:10?', 'The answer should state Fred Flintstone.', 'llm'),
    ('Did the user have a contacts file?', 'The answer should mention Jimmy Wilson.contact.', 'llm'),
    ('Were there any image files found?', 'The answer should mention jpg or bmp.', 'llm'),
    ('What is the file name for zxp8 datasheet?', 'The answer should mention zxp8-datasheet-en-us.pdf.', 'llm'),
    ('Does the report contain network history?', 'The answer should state 0 network artifacts.', 'llm'),
    ('How many total users are there in the graph?', 'The answer should state 3 users.', 'llm'),
    ('Are there any instances of HomeGroupUser$?', 'The answer should confirm its existence.', 'llm'),
    ('Who owns Notepad.lnk?', 'The answer should state Jimmy Wilson.', 'llm'),
    ('Who owns the truecrypt folder?', 'The answer should state Jimmy Wilson.', 'llm'),
    ('What is the hash for Microsoft Crypto folder?', 'The answer should state 2d3c09e907dca0b7.', 'llm'),
    ('How many files end with .zip?', 'The answer should list the zip files.', 'llm'),
    ('Are there any .doc files?', 'The answer should mention To Whom it may concern.doc.', 'llm'),
    ('Is TrueCrypt mentioned in the file extension statistics?', 'The answer should state no.', 'llm'),
    ('Did Jimmy Wilson search for any people?', 'The answer should mention frank-ahearn.', 'llm'),
    ('What is the filesystem for the image?', 'The answer should state NTFS.', 'llm'),
    ('Are there any files created in 2009?', 'The answer should mention DigitalLocker.', 'llm'),
    ('Are there any files created in 2011?', 'The answer should mention BitLockerDiscoveryVolumeContents.', 'llm'),
    ('How many encrypted items in total?', 'The answer should state 9.', 'llm'),
    ('What is the block size?', 'The answer should state 4096.', 'llm'),
    ('How many file extensions were recorded?', 'The answer should state the number of unique extensions.', 'llm'),
    ('Are there any .act files?', 'The answer should state yes.', 'llm'),
    ('Did the user download any PDF icons?', 'The answer should mention footer_pdf_icon.', 'llm'),
    ('What is the creation date of TrueCrypt folder?', 'The answer should state 2014-02-11.', 'llm'),
    ('Is Jimmy Wilson an administrator?', 'The answer should state the report does not contain this.', 'llm'),
    ('Did anyone access watux.exe?', 'The answer should state the report does not contain this information.', 'llm')
]

def evaluate_with_llm_judge(query: str, answer: str, expected_context: str) -> bool:
    """Disabled LLM judge to save tokens. Returns True by default, as evaluation will be done later."""
    return True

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
