#!/usr/bin/env python3
"""Offline checks for plans/lessons.json (First Words with McGuffey), the skipped list, and the two skills.
Run from the repo root: python3 tests/test_plan.py"""
import json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
plan = json.load(open(os.path.join(ROOT, "plans", "lessons.json"), encoding="utf-8"))
data = json.load(open(os.path.join(ROOT, "data", "lessons.json"), encoding="utf-8"))
skipped = json.load(open(os.path.join(ROOT, "data", "skipped.json"), encoding="utf-8"))["skipped"]
res = []
def check(name, ok, info=""):
    res.append((name, bool(ok), info))

def norm(t):
    return re.sub(r"\s+", " ", t).strip()

HEAD = re.compile(r"^\s*(?:LESSON|Lesson)\s+([IVXLC]+|1)\b", re.M)
def lesson_texts(fname):
    raw = open(os.path.join(ROOT, "src", fname), encoding="utf-8").read()
    body = raw[raw.index("*** START OF THE PROJECT GUTENBERG"):raw.index("*** END OF THE PROJECT GUTENBERG")]
    marks = list(HEAD.finditer(body))
    out = {}
    for i, m in enumerate(marks):
        end = marks[i + 1].start() if i + 1 < len(marks) else len(body)
        out["Lesson " + m.group(1)] = out.get("Lesson " + m.group(1), "") + " " + norm(body[m.start():end])
    return out, raw

BOOKS = {14642: lesson_texts("pg14642.txt"), 14640: lesson_texts("pg14640.txt")}
meta, LS = plan["meta"], plan["lessons"]
ids = [x["id"] for x in LS]

check("plans/lessons.json equals data/lessons.json", plan == data)
check("36 lessons", len(LS) == 36 and meta["lessons"] == 36, len(LS))
check("ids fw-01 to fw-36 in order", ids == ["fw-%02d" % i for i in range(1, 37)])
for b in ("letters", "first_words", "short_sentences"):
    check("12 lessons in band " + b, sum(x["band"] == b for x in LS) == 12 and meta["bands"][b] == 12)
check("bands run in order: letters, first words, short sentences", [x["band"] for x in LS] == ["letters"] * 12 + ["first_words"] * 12 + ["short_sentences"] * 12)
for k, o in meta["orders"].items():
    check("orders.%s lists all 36 once" % k, sorted(o) == sorted(ids) and len(o) == 36)
check("orders.letters is lesson order", meta["orders"]["letters"] == ids)
check("orders.first_words starts at fw-13", meta["orders"]["first_words"][0] == "fw-13")
check("orders.short_sentences starts at fw-25", meta["orders"]["short_sentences"][0] == "fw-25")
check("shelf is Little Shelf, ages 4 to 7", meta["shelf"] == "Little Shelf" and meta["ages"] == "4 to 7")
check("contact line", meta["contact"] == "Questions or ideas? Contact Omega Games at john@playomega.games.")
picks = meta["next_shelf"]["picks"]
check("Next shelf picks have store links", len(picks) >= 2 and all(p["url"].startswith("https://x.ai/bot/") for p in picks))
check("both McGuffey books are used", {x["source"]["gutenberg"] for x in LS} == {14642, 14640})
for b in meta["sources_detail"]:
    raw = BOOKS[b["gutenberg"]][1]
    check("%s: rights line says public domain in the USA" % b["gutenberg"], b["rights"] == "Public domain in the USA." and "Public domain in the USA." in open(os.path.join(ROOT, "src", "pg%d.rdf" % b["gutenberg"]), encoding="utf-8").read())
    check("%s: title in the downloaded text" % b["gutenberg"], b["title"] in raw)

seen_words = []
for x in LS:
    i = x["id"]
    check(i + ": fields", all(x.get(k) for k in ("band", "new_words", "sentence", "source", "grown_up_tip", "word_game")) and x["minutes"] == 5)
    check(i + ": two or three new words", 2 <= len(x["new_words"]) <= 3, len(x["new_words"]))
    low = x["sentence"].lower()
    for w in x["new_words"]:
        check(i + ": new word %r is in the sentence, with a sound hint" % w["word"], re.search(r"\b" + re.escape(w["word"].lower()) + r"\b", low) and w["sound_hint"])
        seen_words.append(w["word"].lower())
    src = x["source"]
    les = BOOKS[src["gutenberg"]][0]
    check(i + ": sentence is word for word in %s %s" % (src["gutenberg"], src["lesson"]), src["lesson"] in les and x["sentence"] in les.get(src["lesson"], ""), x["sentence"])
    check(i + ": sentence is short (at most 14 words)", len(x["sentence"].split()) <= 14, len(x["sentence"].split()))
    g = x["word_game"]
    check(i + ": word game has a name and 3 steps", g.get("name") and len(g.get("steps", [])) == 3)
    own = " ".join([x["grown_up_tip"], g.get("name", "")] + g.get("steps", []) + [w["sound_hint"] for w in x["new_words"]])
    check(i + ": no em dash or ' -- ' in our own words", "\u2014" not in own and " -- " not in own)
    check(i + ": no small choking-size pieces in the game", not re.search(r"\b(coins?|beads?|buttons?|marbles?|beans?|letter tiles)\b", own, re.I))

check("lesson sentences are unique", len({x["sentence"] for x in LS}) == len(LS))
check("at least 33 skipped lines recorded", len(skipped) >= 33, len(skipped))
for s in skipped:
    les = BOOKS[s["gutenberg"]][0]
    check("skipped line found in %s %s: %r" % (s["gutenberg"], s["lesson"], s["text"][:40]), s["lesson"] in les and norm(s["text"]) in les.get(s["lesson"], ""))
    check("skipped line has a reason: %r" % s["text"][:40], bool(s["reason"]))
used = {norm(x["sentence"]) for x in LS}
check("no skipped line is used as a lesson sentence", not any(norm(s["text"]) in used for s in skipped))
FLAG = re.compile(r"\b(drown|kill|whip|God|Lord|church|fire|wolf|pipe|hurt)\b", re.I)
check("no lesson sentence uses a flagged dated word", not any(FLAG.search(x["sentence"]) for x in LS), [x["id"] for x in LS if FLAG.search(x["sentence"])])
check("no lesson sentence teases a body", not any("too fat" in x["sentence"] for x in LS))

SK = os.path.join(ROOT, "skills")
gs = open(os.path.join(SK, "first-words-with-mcguffey-getting-started", "SKILL.md"), encoding="utf-8").read()
ls_ = open(os.path.join(SK, "first-words-with-mcguffey-lesson", "SKILL.md"), encoding="utf-8").read()
check("skill card 2 counts match the plan", '"36 lessons in three bands: 12 for letters, 12 for first words and 12 for short sentences."' in gs)
check("lesson skill progress line out of 36", "of 36" in ls_)
check("skills never put a sentence on the Page", "Never put a McGuffey sentence on the Page" in gs and "Never put a McGuffey sentence on the Page" in ls_)
check("skills say it is not a reading program", "not a reading program" in gs)
for name, t in (("getting-started", gs), ("lesson", ls_)):
    check(name + ": no em dash or ' -- '", "\u2014" not in t and " -- " not in t)
    check(name + ": contact line", meta["contact"] in t)
own_meta = json.dumps({k: v for k, v in meta.items()}, ensure_ascii=False)
check("plan meta has no em dash", "\u2014" not in own_meta)

bad = [r for r in res if not r[1]]
print("%d of %d plan checks passed" % (len(res) - len(bad), len(res)))
for n, ok, info in bad: print("FAIL", n, info)
sys.exit(1 if bad else 0)
