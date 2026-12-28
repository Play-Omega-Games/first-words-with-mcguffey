#!/usr/bin/env python3
"""Build the First Words with McGuffey lesson plan (Omega Home Library, Little Shelf, ages 4 to 7).

Reads data/lessons_source.py (the curated lessons) and the two McGuffey texts in src/, checks that every
lesson sentence and every skipped line is in its named lesson, word for word (only line breaks and runs of
spaces are ignored, because the texts wrap lines), then writes:
  data/lessons.json        the plan with source records
  data/skipped.json        the lines left out, with reasons
  plans/lessons.json       the same plan, the file the bot loads
Run from the repo root: python3 scripts/build_plan.py
"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "data"))
import lessons_source as L

BANDS = ["letters", "first_words", "short_sentences"]
HEAD = re.compile(r"^\s*(?:LESSON|Lesson)\s+([IVXLC]+|1)\b", re.M)

def norm(t):
    return re.sub(r"\s+", " ", t).strip()

def lessons_of(book):
    raw = open(os.path.join(ROOT, "src", L.BOOKS[book]["file"]), encoding="utf-8").read()
    s = raw.index("*** START OF THE PROJECT GUTENBERG")
    e = raw.index("*** END OF THE PROJECT GUTENBERG")
    body = raw[s:e]
    marks = list(HEAD.finditer(body))
    out = {}
    for i, m in enumerate(marks):
        end = marks[i + 1].start() if i + 1 < len(marks) else len(body)
        name = "Lesson " + m.group(1)
        out.setdefault(name, "")
        out[name] += " " + norm(body[m.start():end])
    return out, body

BOOK_LESSONS = {b: lessons_of(b) for b in L.BOOKS}
problems = []

def in_lesson(book, lesson, text):
    les = BOOK_LESSONS[book][0]
    if lesson not in les:
        return False
    return norm(text) in les[lesson]

plan_lessons = []
for n, l in enumerate(L.LESSONS, 1):
    lid = "fw-%02d" % n
    if l["band"] not in BANDS:
        problems.append("%s: unknown band %s" % (lid, l["band"]))
    if not in_lesson(l["book"], l["lesson"], l["sentence"]):
        problems.append("%s: sentence not found in %s %s: %r" % (lid, l["book"], l["lesson"], l["sentence"]))
    if not 2 <= len(l["words"]) <= 3:
        problems.append("%s: needs two or three new words" % lid)
    low = l["sentence"].lower()
    for w in l["words"]:
        if not re.search(r"\b" + re.escape(w["word"].lower()) + r"\b", low):
            problems.append("%s: new word %r is not in the sentence" % (lid, w["word"]))
    b = L.BOOKS[l["book"]]
    plan_lessons.append({
        "id": lid,
        "number": n,
        "band": l["band"],
        "new_words": l["words"],
        "sentence": l["sentence"],
        "source": {"book": b["title"], "gutenberg": b["gutenberg"], "lesson": l["lesson"],
                   "page": b["page"], "text_url": b["text_url"], "verified": "found word for word in the named lesson"},
        "grown_up_tip": l["tip"],
        "word_game": l["game"],
        "minutes": 5,
    })

skipped = []
for s in L.SKIPPED:
    if not in_lesson(s["book"], s["lesson"], s["text"]):
        problems.append("skipped line not found in %s %s: %r" % (s["book"], s["lesson"], s["text"]))
    skipped.append({"book": L.BOOKS[s["book"]]["title"], "gutenberg": L.BOOKS[s["book"]]["gutenberg"],
                    "lesson": s["lesson"], "text": s["text"], "reason": s["reason"]})

used = {norm(l["sentence"]) for l in L.LESSONS}
for s in L.SKIPPED:
    if norm(s["text"]) in used:
        problems.append("a skipped line is also a lesson sentence: %r" % s["text"])

ids = [x["id"] for x in plan_lessons]
by_band = {b: [x["id"] for x in plan_lessons if x["band"] == b] for b in BANDS}
orders = {
    "letters": ids,
    "first_words": by_band["first_words"] + by_band["short_sentences"] + by_band["letters"],
    "short_sentences": by_band["short_sentences"] + by_band["letters"] + by_band["first_words"],
}

meta = {
    "plan": "First Words with McGuffey",
    "shelf": "Little Shelf",
    "ages": "4 to 7",
    "length": "about 5 minutes a lesson, a few days a week",
    "lessons": len(plan_lessons),
    "bands": {"letters": len(by_band["letters"]), "first_words": len(by_band["first_words"]), "short_sentences": len(by_band["short_sentences"])},
    "band_names": {"letters": "Letters", "first_words": "First words", "short_sentences": "Short sentences"},
    "orders": orders,
    "order_note": "The reading level picks the order. Letters starts at lesson 1 and goes straight through. First words starts at the first words band, then the short sentences, then the letters band as review. Short sentences starts at the short sentences band, then reviews the letters and first words bands.",
    "usual": "Age 5; First words; 3 days (Mon, Wed, Fri); Morning, 9:00 AM; Today",
    "sources": "Lesson sentences word for word from McGuffey's Eclectic Primer, Revised Edition, and McGuffey's First Eclectic Reader, Revised Edition (1879 to 1881), public domain in the United States. New-word notes, tips and word games by Omega Games.",
    "sources_detail": [dict(v, rights="Public domain in the USA.") for v in L.BOOKS.values()],
    "skipped_note": "Some lines in the older lessons were left out on purpose (chasing and hurting, danger, teasing about a body, religious teaching). They are listed with reasons in data/skipped.json. No McGuffey sentence was rewritten.",
    "next_shelf": {"heading": "When you're ready for the next shelf", "picks": [
        {"name": "Count With Me", "why": "Five-minute counting, shapes and pattern games for ages 3 to 6.", "url": "https://x.ai/bot/YaqyI5vdwA6R2ZatjcUV0"},
        {"name": "Sing-Along Song of the Week", "why": "A song a week to sing together, a verse at a time.", "url": "https://x.ai/bot/-t7cC7t0wsARfhI8ZAKk3"},
        {"name": "Story of America", "why": "Short stories from American history for ages 6 to 12.", "url": "https://x.ai/bot/xkJs5oOBYvS1yMpIlFvwa"}]},
    "contact": "Questions or ideas? Contact Omega Games at john@playomega.games.",
    "license": "McGuffey sentences are public domain in the US. Notes, tips and word games by Omega Games, CC0 1.0.",
}

if problems:
    print("\n".join(problems))
    sys.exit("build stopped: %d problems" % len(problems))

plan = {"meta": meta, "lessons": plan_lessons}
text = json.dumps(plan, indent=1, ensure_ascii=False) + "\n"
for p in ("data/lessons.json", "plans/lessons.json"):
    open(os.path.join(ROOT, p), "w", encoding="utf-8").write(text)
open(os.path.join(ROOT, "data", "skipped.json"), "w", encoding="utf-8").write(json.dumps({"skipped": skipped}, indent=1, ensure_ascii=False) + "\n")
print("wrote %d lessons (%s) and %d skipped lines; every sentence and skipped line found in its named lesson" % (
    len(plan_lessons), ", ".join("%s %d" % (b, len(by_band[b])) for b in BANDS), len(skipped)))
