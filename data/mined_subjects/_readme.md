# mined_subjects

**Committed `.note` subject fixtures for the subject miner.** Three files —
`bwv553_fugue.note`, `bwv953_fugue_c.note`, `duet_allegro.note` — each a hand/tool-authored
excerpt of a real two-voice Bach opening. They are `.note` text (a CSV-with-header notation),
NOT YAML.

Loaded once by **`src/subject_mining/source.py`** (`_PAIRS_DIR = <root>/data/mined_subjects`),
which mines each file into a subject/answer pair for the subject-generation path;
`tests/mined_source_test.py` asserts each fixture mines to a well-formed pair. These are
FROZEN fixtures (MEMORY: mined Bach artefacts and `samples/` `.note` files are frozen until
regenerated) — treat them as reference input, not scratch.

## The `.note` grammar

Do not re-document it here. A `.note` file is a `##`-prefixed header block (`sourceFile`,
`notes`, `polyphony`, `timenum`/`timeden`, `tempo`, `tracks`, `instruments`, ...) followed by
a CSV note table with the column line `offset,midi,duration,track,length,bar,beat,pitch,lyric`
and one row per note. The full grammar is in **`samples/README.md`** — read it there.

Note (CLAUDE.md, ruling 2026-07-10): musical ANALYSIS reads the corpus DB, never `.note`
samples. `.note` is for gesture / head-motif work only, which is exactly what these three
subject fixtures feed.
