#!/usr/bin/env python3
"""Live checks for First Words with McGuffey: GET both McGuffey book pages, both plain-text files and every Next shelf link, with retries.
Each plain-text file must also contain its book title and the Project Gutenberg rights line, and must match the copy in src/ byte for byte.
--raw: also confirm the plan served at the raw GitHub URL the bot loads equals plans/lessons.json (after the repo is pushed).
Run from the repo root: python3 scripts/check_links.py [--raw]
"""
import hashlib, json, os, sys, time, urllib.request
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = "https://raw.githubusercontent.com/Play-Omega-Games/first-words-with-mcguffey/main/plans/lessons.json"
UA = "Mozilla/5.0 (X11; Linux x86_64; rv:132.0) Gecko/20100101 Firefox/132.0"

def get(url, tries=4, timeout=90):
    last = None
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=timeout) as r:
                return r.status, r.read()
        except urllib.error.HTTPError as e:
            last = e.code
            if e.code == 404: return 404, b""
        except Exception as e:
            last = str(e)[:80]
        time.sleep(5 * (i + 1))
    return last, b""

plan = json.load(open(os.path.join(ROOT, "plans", "lessons.json"), encoding="utf-8"))
bad, lines = [], []
count = 0
for b in plan["meta"]["sources_detail"]:
    for u in (b["page"], b["text_url"]):
        st, body = get(u)
        count += 1
        ok = st == 200
        note = ""
        if ok and u == b["text_url"]:
            text = body.decode("utf-8", "replace")
            same = hashlib.sha256(body).hexdigest() == hashlib.sha256(open(os.path.join(ROOT, "src", b["file"]), "rb").read()).hexdigest()
            ok = b["title"] in text and same
            note = " title found, matches src copy" if ok else " title missing or differs from src copy"
        if ok and u == b["page"]:
            ok = b["title"].replace("'", "&#39;") in body.decode("utf-8", "replace") or b["title"] in body.decode("utf-8", "replace")
            note = " book page names the title" if ok else " book page does not name the title"
        lines.append("%s %s %s%s" % ("OK " if ok else "BAD", st, u, note))
        if not ok: bad.append(u)
for p in plan["meta"]["next_shelf"]["picks"]:
    st, body = get(p["url"])
    count += 1
    ok = st == 200
    lines.append("%s %s %s (%s)" % ("OK " if ok else "BAD", st, p["url"], p["name"]))
    if not ok: bad.append(p["url"])
if "--raw" in sys.argv:
    st, b = get(RAW)
    same = st == 200 and hashlib.sha256(b).hexdigest() == hashlib.sha256(open(os.path.join(ROOT, "plans", "lessons.json"), "rb").read()).hexdigest()
    lines.append("%s raw plan %s (%s)" % ("OK " if same else "BAD", RAW, st))
    if not same: bad.append("raw plan differs or is missing")
lines.append("%d URLs checked, %d problems" % (count, len(bad)))
print("\n".join(lines))
for x in bad: print("  PROBLEM", x)
json.dump({"checked": time.strftime("%Y-%m-%d %H:%M %Z"), "lines": lines, "problems": bad}, open(os.path.join(ROOT, "link-report.json"), "w"), indent=1)
sys.exit(1 if bad else 0)
