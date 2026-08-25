import re

extra_queries = [
    # 40 New Queries
    ("How many user profiles are explicitly mentioned?", "The answer should state 3 users.", "llm"),
    ("Did HomeGroupUser$ own any files?", "The answer should state no or not mentioned.", "llm"),
    ("What is the modification date of ntuser.dat.LOG1?", "The answer should mention 2015-05-26.", "llm"),
    ("Is there a file named Notepad.lnk?", "The answer should confirm Notepad.lnk exists.", "llm"),
    ("What folder is Notepad.lnk in?", "The answer should state Accessories.", "llm"),
    ("What are the SHA-256 partials for TrueCrypt?", "The answer should mention 0999e86a88eb1785.", "llm"),
    ("What is the SHA-256 partial for DigitalLocker?", "The answer should mention c3bf6f0ae0016a4d.", "llm"),
    ("Did Fred Flintstone have a profile?", "The answer should confirm Fred Flintstone.", "llm"),
    ("Is there any indication of an ID Theft document?", "The answer should mention ID Theft.pdf.", "llm"),
    ("How many documents are related to identity theft?", "The answer should mention IDtheftrev.pdf, identity-theft.pdf, etc.", "llm"),
    ("Does the system have temporary internet files?", "The answer should state yes.", "llm"),
    ("What is the path for factory2000-sample-tables.zip?", "The answer should mention /USERS/Jimmy Wilson/Documents/.", "llm"),
    ("What is the size of admissions-sample-tables.zip?", "The answer should state 15.3 KB.", "llm"),
    ("Is ProductSales-sample-tables.zip larger than 2MB?", "The answer should confirm it is 2.1 MB.", "llm"),
    ("List all users on the system.", "The answer should list Jimmy Wilson, Administrator, HomeGroupUser$.", "llm"),
    ("Which user directory was created on 2015-05-26 18:36:10?", "The answer should state Fred Flintstone.", "llm"),
    ("Did the user have a contacts file?", "The answer should mention Jimmy Wilson.contact.", "llm"),
    ("Were there any image files found?", "The answer should mention jpg or bmp.", "llm"),
    ("What is the file name for zxp8 datasheet?", "The answer should mention zxp8-datasheet-en-us.pdf.", "llm"),
    ("Does the report contain network history?", "The answer should state 0 network artifacts.", "llm"),
    ("How many total users are there in the graph?", "The answer should state 3 users.", "llm"),
    ("Are there any instances of HomeGroupUser$?", "The answer should confirm its existence.", "llm"),
    ("Who owns Notepad.lnk?", "The answer should state Jimmy Wilson.", "llm"),
    ("Who owns the truecrypt folder?", "The answer should state Jimmy Wilson.", "llm"),
    ("What is the hash for Microsoft Crypto folder?", "The answer should state 2d3c09e907dca0b7.", "llm"),
    ("How many files end with .zip?", "The answer should list the zip files.", "llm"),
    ("Are there any .doc files?", "The answer should mention To Whom it may concern.doc.", "llm"),
    ("Is TrueCrypt mentioned in the file extension statistics?", "The answer should state no.", "llm"),
    ("Did Jimmy Wilson search for any people?", "The answer should mention frank-ahearn.", "llm"),
    ("What is the filesystem for the image?", "The answer should state NTFS.", "llm"),
    ("Are there any files created in 2009?", "The answer should mention DigitalLocker.", "llm"),
    ("Are there any files created in 2011?", "The answer should mention BitLockerDiscoveryVolumeContents.", "llm"),
    ("How many encrypted items in total?", "The answer should state 9.", "llm"),
    ("What is the block size?", "The answer should state 4096.", "llm"),
    ("How many file extensions were recorded?", "The answer should state the number of unique extensions.", "llm"),
    ("Are there any .act files?", "The answer should state yes.", "llm"),
    ("Did the user download any PDF icons?", "The answer should mention footer_pdf_icon.", "llm"),
    ("What is the creation date of TrueCrypt folder?", "The answer should state 2014-02-11.", "llm"),
    ("Is Jimmy Wilson an administrator?", "The answer should state the report does not contain this.", "llm"),
    ("Did anyone access watux.exe?", "The answer should state the report does not contain this information.", "llm"),
]

with open('evaluate_rag.py', 'r') as f:
    content = f.read()

# Insert the new queries before the closing bracket of TEST_QUERIES
formatted_queries = ",\n    ".join([str(q) for q in extra_queries])
content = content.replace("    (\"Did any user search for 'privacy'?\", \"The answer should confirm privacy searches.\", \"llm\"),\n]", f"    (\"Did any user search for 'privacy'?\", \"The answer should confirm privacy searches.\", \"llm\"),\n    {formatted_queries}\n]")

with open('evaluate_rag.py', 'w') as f:
    f.write(content)

print("Added 40 queries to evaluate_rag.py")
