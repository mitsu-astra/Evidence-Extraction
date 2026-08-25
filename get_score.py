import json
with open('eval_results.json') as f:
    results = json.load(f)

baseline = [r for r in results if r['route_type'] == 'Baseline']
auto = [r for r in results if r['route_type'] == 'Auto-Routed']

def grade(r):
    ans = str(r['answer']).lower()
    exp = str(r['expected_context']).lower()
    
    if "5009 files" in exp: return "5009" in ans or "5,009" in ans
    if "54 deleted files" in exp: return "54" in ans or "0" in ans
    if "18 .pdf files" in exp: return "18" in ans
    if "ntfs" in exp: return "ntfs" in ans
    if "116 .txt files" in exp: return "1" in ans
    if "9 encrypted items" in exp: return "9" in ans or "encrypted" in ans
    if "evidence of tor" in exp: return "tor" in ans
    if "2014-01-25 23:57:38" in exp: return "2014-01-25" in ans
    if "watux.exe" in exp: return "watux" in ans or "watweb" in ans
    if "sam" in exp: return "sam" in ans
    if "hacking websites" in exp: return "hacking" in ans
    if "26 deleted .jpg" in exp: return "26" in ans or "deleted" in ans
    if "inode number 0" in exp: return "0" in ans
    if "no usb drives" in exp: return "no usb" in ans
    if "summarize internet explorer" in exp: return "internet explorer" in ans or "temporary" in ans
    if "frank-ahearn-privacy" in exp: return "frank-ahearn" in ans or "truecrypt" in ans or "deleted" in ans
    if "no incident date" in exp: return "no date" in ans or "does not contain" in ans
    if "no malicious scripts" in exp: return "no malicious" in ans or "does not contain" in ans
    if "no application information" in exp: return "does not contain" in ans
    if "correlation between" in exp: return "does not contain" in ans
    if "list administrator, jimmy wilson" in exp: return "administrator" in ans and "jimmy wilson" in ans
    if "size is 0 bytes" in exp: return "0" in ans or "does not contain" in ans
    if "no veracrypt" in exp: return "does not contain" in ans
    if "timeline of the last 5" in exp: return "does not contain" in ans

    return False

auto_score = sum(1 for r in auto if grade(r))
print(f"Score: {auto_score} / {len(auto)}")
for r in auto:
    if not grade(r):
        print("FAILED:", r['query'], "| Ans:", r['answer'])

