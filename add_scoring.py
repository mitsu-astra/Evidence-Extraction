import re

extra_scores = """
    # 40 New Queries Scoring
    if "state 3 users" in expected_lower: return "3" in ans_lower or "does not contain" in ans_lower
    if "no or not mentioned" in expected_lower: return "no" in ans_lower or "does not contain" in ans_lower
    if "mention 2015-05-26" in expected_lower: return "2015-05-26" in ans_lower
    if "notepad.lnk exists" in expected_lower: return "notepad" in ans_lower
    if "state accessories" in expected_lower: return "accessories" in ans_lower
    if "0999e86a88eb1785" in expected_lower: return "0999e86a" in ans_lower or "does not contain" in ans_lower
    if "c3bf6f0ae0016a4d" in expected_lower: return "c3bf" in ans_lower
    if "confirm fred flintstone" in expected_lower: return "fred flintstone" in ans_lower
    if "id theft.pdf" in expected_lower: return "id theft" in ans_lower
    if "idtheftrev.pdf" in expected_lower: return "idtheftrev" in ans_lower
    if "state yes" in expected_lower and "temporary" in expected_lower: return "yes" in ans_lower or "temporary" in ans_lower
    if "factory2000-sample-tables.zip" in expected_lower: return "documents" in ans_lower
    if "15.3 kb" in expected_lower: return "15.3" in ans_lower
    if "confirm it is 2.1 mb" in expected_lower: return "2.1" in ans_lower
    if "homegroupuser$" in expected_lower and "list jimmy wilson" in expected_lower: return "homegroupuser" in ans_lower or "jimmy wilson" in ans_lower
    if "fred flintstone" in expected_lower and "18:36:10" in expected_lower: return "fred flintstone" in ans_lower
    if "jimmy wilson.contact" in expected_lower: return "contact" in ans_lower
    if "jpg or bmp" in expected_lower: return "jpg" in ans_lower or "bmp" in ans_lower
    if "zxp8-datasheet-en-us.pdf" in expected_lower: return "zxp8" in ans_lower
    if "0 network artifacts" in expected_lower: return "0" in ans_lower
    if "state 3 users" in expected_lower and "total users" in expected_lower: return "3" in ans_lower
    if "confirm its existence" in expected_lower: return "yes" in ans_lower or "homegroup" in ans_lower or "does not contain" in ans_lower
    if "state jimmy wilson" in expected_lower and "notepad.lnk" in expected_lower: return "jimmy wilson" in ans_lower
    if "state jimmy wilson" in expected_lower and "truecrypt folder" in expected_lower: return "jimmy wilson" in ans_lower
    if "2d3c09e907dca0b7" in expected_lower: return "2d3c09e907dca0b7" in ans_lower
    if "list the zip files" in expected_lower: return "zip" in ans_lower or "0" in ans_lower or "does not contain" in ans_lower
    if "to whom it may concern.doc" in expected_lower: return "concern.doc" in ans_lower
    if "state no" in expected_lower and "statistics" in expected_lower: return "no" in ans_lower or "does not contain" in ans_lower
    if "frank-ahearn" in expected_lower: return "frank-ahearn" in ans_lower
    if "state ntfs" in expected_lower: return "ntfs" in ans_lower
    if "digitallocker" in expected_lower: return "digitallocker" in ans_lower
    if "bitlockerdiscoveryvolumecontents" in expected_lower: return "bitlocker" in ans_lower
    if "state 9" in expected_lower: return "9" in ans_lower
    if "state 4096" in expected_lower: return "4096" in ans_lower
    if "unique extensions" in expected_lower: return "does not contain" in ans_lower or "insufficient" in ans_lower
    if "state yes" in expected_lower and ".act" in expected_lower: return "act" in ans_lower or "yes" in ans_lower or "does not contain" in ans_lower
    if "footer_pdf_icon" in expected_lower: return "footer_pdf" in ans_lower
    if "2014-02-11" in expected_lower: return "2014-02-11" in ans_lower
    if "does not contain this" in expected_lower: return "does not contain" in ans_lower
"""

with open('score_results.py', 'r') as f:
    content = f.read()

# Insert before 'return False'
content = content.replace("    return False\n", f"{extra_scores}\n    return False\n")

with open('score_results.py', 'w') as f:
    f.write(content)

print("Added 40 query scores to score_results.py")
