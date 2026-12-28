# First Words with McGuffey

Part of the Omega Home Library, Little Shelf (ages 4 to 7), by Omega Games. A Grok Bot template that gives a grown-up a five-minute read-together lesson a few days a week: two or three new words, one tiny sentence from McGuffey's primers to read aloud together, and a short word game, plus a Family Word Wall Page.

Local draft for Pair D. Not published.

## What the bot loads
- `plans/lessons.json`: the 36-lesson plan. Planned raw URL, once the repository exists and John approves it: https://raw.githubusercontent.com/Play-Omega-Games/first-words-with-mcguffey/main/plans/lessons.json

## The plan
- 36 lessons in three bands of 12: Letters, First words, Short sentences.
- Each lesson: two or three new words with a sound hint, one sentence quoted word for word, its source (book, Gutenberg number and lesson), a grown-up tip, and a word game with three steps.
- The reading level picks the order (`meta.orders`): Letters starts at lesson 1; First words starts at the first words band; Short sentences starts at the short sentences band. Each order visits all 36 lessons once.

## Sources
- McGuffey's Eclectic Primer, Revised Edition, Project Gutenberg #14642: https://www.gutenberg.org/ebooks/14642
- McGuffey's First Eclectic Reader, Revised Edition, Project Gutenberg #14640: https://www.gutenberg.org/ebooks/14640
- Both are public domain in the United States. The downloaded texts are in `src/`.
- New-word notes, sound hints, tips and word games are written by Omega Games.
- Lines left out on purpose, with reasons, are in `data/skipped.json`. No McGuffey sentence was rewritten.

## Build and check
```
python3 scripts/build_plan.py          # data/lessons_source.py + src/ -> data/lessons.json, data/skipped.json, plans/lessons.json
python3 tests/test_plan.py             # plan checks, including every sentence against its named lesson
python3 scripts/check_links.py         # live: both book pages, both texts, every Next shelf link
python3 scripts/check_links.py --raw   # after the repo is pushed: the raw plan equals the local file
```

## License
McGuffey sentences: public domain in the US. Notes, tips and word games: CC0 1.0. Code: MIT. See LICENSE.

Questions or ideas? Contact Omega Games at john@playomega.games.
