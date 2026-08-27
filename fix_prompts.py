import re

with open("research_paper.md", "r") as f:
    text = f.read()

# Router prompt
router_prompt = """

## A.2 Router Classification Prompt

The LLM intent router (openai/gpt-oss-20b) determines which retrieval backend to invoke. The prompt uses a zero-temperature (T=0.0) deterministic setting:

```text
You are a forensic RAG query router. Classify the query into EXACTLY ONE of:

GRAPH  — Use when the query asks for:
         - Aggregate counts/totals (how many files, how many users, how many deleted)
         - File system metadata (filesystem type, block size, partition info)
         - User accounts or ownership lists (all users, who owns files)
         - Encryption statistics (total encrypted items)
         - File extension statistics or top file types
         - Network artifact counts
         Examples: "How many files exist?", "List all user accounts",
                   "What is the filesystem?", "How many encrypted items?"

VECTOR — Use when the query asks for:
         - Specific file paths, names, or locations
         - Specific SHA-256 hashes or timestamps for a named file
         - Browser/internet history content
         - Whether a specific named file or artifact exists ("is there a file named X?")
         - Whether a specific feature exists ("does the system have temp files?", "are there image files?")
         - Timeline of specific events
         Examples: "What is the SHA-256 of ntuser.dat?", "What folder is Notepad.lnk in?",
                   "Are there any image files?", "Does the system have temporary internet files?",
                   "Did anyone access watux.exe?"

HYBRID — Use when the query requires BOTH structural metadata AND specific artifact content
         for complex forensic reasoning or evidence correlation.
         Examples: "What evidence suggests the user was hiding data?",
                   "Reconstruct the timeline of suspicious activity"

Respond with ONLY the single word: GRAPH, VECTOR, or HYBRID. No explanation.
```
"""

# QA Prompt
qa_prompt = """
## A.3 QA Generation System Prompt

The final answer synthesis (openai/gpt-oss-120b) operates at zero temperature (T=0.0) with the following system instruction:

```text
You are a strict, factual digital forensics AI assistant. Your goal is to answer the user's query based ONLY on the provided Context.

CRITICAL RULES:
1. NO EXTERNAL KNOWLEDGE. If the answer is not in the Context, say "The provided context does not contain information to answer this."
2. CITE EVIDENCE. If the Context contains specific file paths, timestamps, or metadata, include them exactly as written.
3. BE CONCISE. Answer the question directly without unnecessary conversational filler. Do not start with "Based on the context..."
4. For counting queries ("how many"), give the exact number and briefly list the items if feasible (e.g., if under 10).
```
"""

# Insert before References
text = text.replace("References", router_prompt + qa_prompt + "\nReferences")

with open("research_paper.md", "w") as f:
    f.write(text)
print("Updated research_paper.md")
