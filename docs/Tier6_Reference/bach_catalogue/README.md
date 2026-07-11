# Bach works catalogue — with key, time signature & meter

Three CSVs, built 2026-07-11 from public web sources. UTF-8.

## The problem
No single online catalogue carries **time signature** and **meter** for all of Bach's
works — those are per-*movement* score properties, not work-level catalogue fields.
So this combines two sources:

- a **complete BWV catalogue** (title, key, scoring, date) — from Wikipedia;
- **real per-piece time-signature + meter + key-signature** — parsed from digitised
  **kern scores (Humdrum), which encode `*M4/4` (time sig), `*k[...]` (key sig),
  `*G:` (key) and often `!!!AMT:` (metric class) inline.

## Files

### 1. `bach_catalogue_wikipedia.csv` — the complete list (1,917 rows)
Every BWV entry from the Wikipedia master table.
Columns: `bwv, bwv_kind, bwv_int, date, title, key, scoring`
- `bwv_kind` ∈ {`work` (1,379), `movement` (271, e.g. `2/6` = a movement of a work),
  `section` (267, BWV-chapter headers like *Cantatas*, *Organ works*)}.
- `bwv_int` — the integer BWV, for joining.
- `key` — tonal key (e.g. `F major`, `G minor`, `E♭ major`, `G Dorian`); **no time
  signature** here. 1,048 of 1,379 works carry a key (many multi-movement vocal works
  list none).

### 2. `bach_meter_kern.csv` — per-piece meter data (728 pieces)
One row per digitised piece/movement, parsed from seven kern collections.
Columns: `bwv, collection, title, parent_work, number, key, key_signature,
key_sig_count, time_signature, time_signatures_all, meter, mensuration, genre,
style, voices_kern, file`
- `time_signature` = opening; `time_signatures_all` = every distinct one in the piece.
- `meter` = metric class (`simple triple`, `compound duple`, `alla breve …`) — taken
  from the score's `!!!AMT:` record where present, else derived from the time signature.
- `key_signature` = e.g. `3 sharps`, `1 flat`, `none`; `key_sig_count` = signed int
  (+sharps / −flats).
- Coverage: BWV 728/728, time_signature 728/728, meter 728/728, key 726/728
  (the 2 blanks are the genuinely key-open *Musical Offering* trio movements).

Collections: `chorales-370` (370), `chorales-185` (185), `wtc` (96, both books of the
Well-Tempered Clavier), `inventions` (30, incl. the 15 Sinfonias), `brandenburg` (21
movements), `art-of-the-fugue` (20), `musical-offering` (6).

### 3. `bach_catalogue_joined.csv` — the merged reference (1,917 rows)
The Wikipedia catalogue (file 1) with score meter data (file 2) grafted on by integer
BWV. Adds: `score_time_signatures, score_meters, score_keys, score_key_signatures,
score_movements, score_source, has_score`.
- 674 rows (388 distinct BWV works) have score data.
- `score_*` aggregate **all digitised movements** of that BWV (e.g. BWV 846 → prelude
  + fugue; BWV 1080 → 20 contrapuncti; BWV 1046 → 7 movements).
- **Caveat:** for large multi-movement works only the *digitised* movement(s) are
  represented. When `score_source=chorales-370/185`, the meter is that of the work's
  **chorale movement** (the only part in those corpora), not the whole cantata — so
  `has_score=yes` on a cantata means "its chorale is digitised", read `score_movements`
  and `score_source`.

## Provenance & licence
- Catalogue: **[List of compositions by J.S. Bach — Wikipedia](https://en.wikipedia.org/wiki/List_of_compositions_by_Johann_Sebastian_Bach)** (CC-BY-SA 4.0).
- Scores: Humdrum **kern editions —
  craigsapp/{bach-370-chorales, art-of-the-fugue, bach-musical-offering},
  humdrum-tools/{bach-wtc, inventions}, musedata/{humdrum-bach-chorales-185,
  humdrum-bach-brandenburg}, aggregated by
  [humdrum-tools/humdrum-data](https://github.com/humdrum-tools/humdrum-data).
- Rebuild: `python parse_kern.py && python build_all.py` (needs the seven repos cloned
  under `kern/` and `wiki_list.html` saved). Deterministic.
