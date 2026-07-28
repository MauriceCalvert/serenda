# `bach_clean.db` — Cleaning Specification

> **SUPERSEDED 2026-07-28 by `canonical_corpus_spec.md`.** The fork model specified here —
> cleaning `bach.db` into a smaller `bach_clean.db` by deletion — is retired, along with
> `bach_clean.db` itself; `bach.db` is kept read-only for provenance (operator ruling).
> Deletion is what made surviving duplicates invisible (309 surplus rows), eliminations
> unrecoverable (223 single-track pieces, 100% killed by a rule counting **actuators**
> while claiming to count voices), and #0200's 1282-piece hybrid possible. Historical
> reference only — do not build against it.

*Design spec, settled 2026-07-22 (operator dialogue). Defines how the pristine
`bach.db` corpus is cleaned into `bach_clean.db`: a J.S.-Bach-only, period-instrument,
2–4-voice, one-movement-per-row, fully SATB-voiced analysis corpus. This document is
the settled design; the build (below) is a transcription of it. The corpus DBs are
gitignored (main-checkout only), so the build **source** lives on a branch and **runs
against** the main-checkout `gestures/corpus/`.*

---

## 0. Why this exists

`bach.db` (1883 pieces, 7223 tracks, 3.83M notes) is a raw MIDI dump filed under
"bach". Direct analysis on it is unreliable because it is heterogeneous and dirty:

- **Not pure J.S. Bach** — C.P.E. (`Wq/H`), W.F. (`F.`), `BWV Anh.` and self-labelled
  spurious works are all attributed to composer 118 (J.S. Bach).
- **Not keyboard / not small** — concerti, cantatas, sonatas, whole suites; tracks per
  "piece" up to 34.
- **Multi-piece files** — 133 files carry ≥1-whole-note internal silences (a
  Prelude & Fugue scored as one row corrupts every whole-piece metric); some files are
  whole books.
- **Dirty data** — ~7 files carry out-of-compass junk notes (MIDI 0, >108);
  `tTimeSignature` is empty; the `optimalquantiser` meta is referenced by views but
  never populated.
- **No structured identity** — nothing is parsed from the filename; no authoritative
  key; no per-voice labelling.

The clean corpus fixes all of this deterministically.

**Target:** a reproducible, error-free corpus of **J.S. Bach only**, **period
instruments only**, **2–4 voices**, **one movement per row**, each row self-describing
by `name` and fully SATB-voiced — built deterministically from the pristine `bach.db`.

---

## 1. Scope — what survives

A piece is **kept** iff all of the following hold; otherwise it is deleted.

| Filter | Rule |
|---|---|
| **Composer** | J.S. Bach only. Delete C.P.E. (`Wq/H`), W.F. (`F.`), `BWV Anh.`, self-labelled spurious, and un-identifiable no-BWV files. |
| **Instruments** | Every part a **period** instrument (whitelist §1.1). Delete any piece touching a **modern / synth / world / electric** patch (blacklist §1.1). Piano patches count as neutral keyboard and are **kept**. |
| **Section pads** | Delete pieces using a section/pad patch (`String Ensemble 1/2`, `Voice Oohs`, `Choir Aahs`, `Synth Strings`) — these are reductions, not per-part scoring. |
| **Actuators** | Keep pieces with **2, 3, or 4** non-blank tracks. Delete 1-track (ambiguous voicing) and >4-track (too many voices). |
| **Junk notes** | Delete the ~7 files carrying out-of-compass notes (MIDI < 21 or > 108). |
| **Whole books** | Delete collection files (a file whose catalogue identity is a *collection*, e.g. the 27- and 34-seam monsters), rather than splitting them. |

**Actuator = a non-blank track** (a track carrying ≥1 note). There are currently zero
blank tracks in the corpus; the check stays as an import-time guard.

### 1.1 Instrument classification

**KEEP (period).** Keyboard: `Harpsichord`, `Church Organ`, `Acoustic Grand Piano`,
`Bright Acoustic Piano`, `Electric Grand Piano`, `Clavinet`, `Celesta` (piano patches
are the neutral GM keyboard rendering of Bach keyboard works — kept). Strings:
`Violin`, `Viola`, `Cello`, `Contrabass`, `Pizzicato Strings`, `Orchestral Harp`
(≈ lute/harp). Winds: `Flute`, `Recorder`, `Oboe`, `English Horn`, `Bassoon`,
`Piccolo`. Brass (borderline — small counts, may be orchestral fragments; keep unless
the operator vetoes): `Trumpet`, `French Horn`, `Trombone`, `Tuba`.

**DELETE (modern / synth / world / electric).** `Clarinet`, all saxophones,
`Acoustic/Electric Guitar (*)`, `Drawbar / Rock / Percussive / Reed Organ`, `Ocarina`,
`Pan Flute`, `Vibraphone`, `Marimba`, `Xylophone`, `Koto`, `Banjo`, `Mandolin`,
`Steel Drums`, `Fretless / Slap / Electric Bass`, `Electric Piano 1/2`, and all
synth patches (`Synth Choir`, `Synth Brass`, `Lead *`, `Pad *`).

**DELETE (section pad).** `String Ensemble 1/2`, `Voice Oohs`, `Choir Aahs`,
`Synth Strings 1/2`, `Orchestra Hit`.

The classification is data (a table), not code branches; the operator may veto any row.

---

## 2. Segmentation — multi-piece files become one piece per movement

A Prelude & Fugue (or any multi-movement file) is **split into separate `tPiece`
rows**.

- **`vSeams` locates the cuts.** The view reports each internal silence ≥ 1 whole note
  (a watermark of the furthest release reached by any strictly-earlier onset). These
  are the candidate movement boundaries.
- **The catalogue sets the target count.** The number of pieces a file splits into =
  the **catalogue's movement count** for that BWV — *not* a fixed seam-count threshold.
  `vSeams` says *where*; the catalogue says *how many*.
- **Attacca pairs stay joined.** When a file has fewer seams than the catalogue's
  movement count (no ≥1-bar gap between movements), leave it as **one piece**. (163
  files name both "Prelude" and "Fugue" but only 133 carry a ≥1-whole-note seam; the
  ~30 attacca pairs are not force-split.)
- **Whole books are deleted, not split** (§1).
- **Splitting rebases the trailing movement** to origin: its `offset`, `rawOffset`,
  `bar`, and `beat` are shifted so the movement starts at bar 1 / offset 0. Note count
  is conserved across a split.

---

## 3. Identity — conform to `bach_catalogue.md`, and the `name` field

- **Parse the BWV as the *rightmost* `BWV\d+` token** in the filename. Collection files
  embed a range then the per-piece number (`2_Part Inventions, BWV772-786 - No.9 in F,
  BWV780` → **780**, not 772; `Well-tempered Clavier, Book 1, BWV846-869 - … No.16` →
  the per-piece BWV, not 846). Taking the first token mislabels every piece in a
  range-named collection.
- **`tPiece.name`** (TEXT, new field) is constructed as:

  ```
  BWV<nnnn> <Occasion> in <Key>
  ```

  e.g. `BWV0772 Invention in C Major`, `BWV0846 Prelude in C Major`,
  `BWV0846 Fugue in C Major`. `<nnnn>` is the BWV zero-padded to 4 digits.
  `<Occasion>` is one of the **known occasions** (the occasion axis / `data/genres`
  set); for a split file each movement takes its own occasion (`Prelude`, `Fugue`, …).
  `<Key>` is the catalogue-authoritative key, human-spelled with the proper enharmonic
  and `Major`/`Minor` (e.g. `C♯ minor`, `E♭ Major`).
- **Key comes from the catalogue**, not `InferPitch` (which is unreliable).
- **Time signature is derived from the notes** (bar/beat structure), with the catalogue
  as a cross-check. The catalogue concatenates a multi-movement work's meters into one
  cell (`BWV849 → "2/2; 6/4"`) and does **not** say which meter is the prelude's and
  which the fugue's, so a split movement cannot take its meter from the catalogue
  directly.
- **No-BWV J.S. Bach files** → title→BWV reverse-lookup against the catalogue; if still
  unidentifiable, delete (no BWV ⇒ no constructable `name`).
- **Occasion mapping.** A small title→occasion table maps filename titles to the known
  occasion set. A title that maps to no known occasion is **flagged for review**, never
  silently mislabelled (e.g. "Sinfonia" → the 3-voice invention occasion is a mapping
  decision, not an automatic string match).

**Storage default:** identity scalars (`bwv`, `occasion`, authoritative key) live as
`tPiece` columns / `tMeta` rows alongside `name`, not a separate `tWork` table
(following the operator's lead of adding `name` to `tPiece`).

---

## 4. Voice — the `tNote.voice` TEXT field (S / A / T / B)

- **voice = per-track register-rank SATB label.** Within a piece, rank the non-blank
  tracks by **mean MIDI pitch**, high → low, and assign by track count:

  | tracks | labels (high → low) |
  |---|---|
  | 2 | **S, B** |
  | 3 | **S, A, B** |
  | 4 | **S, A, T, B** |

  (Register decides the rank order; the label set is fixed by count — the outer-voice
  convention. Absolute-band assignment was rejected: keyboard voices are register-
  compressed and nearest-band collides on 97 % of 4-voice pieces.)
- **Every note in a track inherits that one label.** Polyphony within a track is
  ignored — a cadential 8-note chord in the bass track is still `B`, not eight voices.
- With 1-track pieces deleted (§1), **every kept note is labelled** (no NULLs). The
  field stays TEXT/nullable for forward-compatibility with a future intra-track
  separator (which would write differing S/A/T/B *within* a single track).

Rank ties (two tracks with near-equal mean) are broken deterministically by mean, then
minimum pitch — no RNG anywhere in the build (reproducibility).

---

## 5. Hygiene, meta, and views

- **Remove the dead `optimalquantiser` machinery** — the meta is never populated, yet
  `vNote` and `vPiece` reference it (so `vPiece.Quantiser` is always `'missing'`). Drop
  the reference and the quantise-error column from the views.
- **Populate `tTimeSignature`** — the AUTHORITATIVE per-change metre, read from each piece's
  source MIDI (`sourceFile` maps 1:1 to the archive; `mido`). The table is
  `(piece, numerator, denominator, onset)`, one row per metre change (the upstream extractor
  kept only the FIRST time signature — #0189). The opening metre is anchored to onset 0; a
  missing/`::mvt`/unreadable MIDI falls back to the single `tMeta` metre and is flagged
  `bar_unreliable='fallback_meter'`. Keep `keypitch`/`keymode` in `tMeta` at the
  catalogue-authoritative key.
- **Relabel suite movements** — a corpus `occasion='suite'` piece is usually a per-movement
  file whose MIDI track name carries `<Allemande>` etc. (#0192); read it, retag the occasion
  to the dance, and rebuild the name. Whole-suite containers without a movement tag stay
  `suite`.
- **Rebar `tNote.bar`** SEGMENT-AWARE from `Offset` + the per-change `tTimeSignature`: a
  note's bar accumulates the full bars of every earlier metre segment plus its position in
  its own segment, so a pickup / metre change is barred correctly (#0155/#0189). Beat
  strength (Tier-1 `line.py`) likewise uses the metre in effect at each note's offset. Result:
  877/882 pieces get MIDI metres, `bar_unreliable` drops **113 → 5** (only the `::mvt`
  fallbacks). Certify: no piece keeps an out-of-span bar.
- **Dedup (best-effort).** Duplicate encodings are common (`BWV846` alone maps to 7 DB
  ids). Detect via **`(BWV, occasion)` + approximate note count (±2 %)** — note count
  alone collides across unrelated works and must be anchored to the work identity.
  Within a cluster keep one **canonical** encoding, chosen by: per-piece file over a
  collection-extract → track count matching the voice count → lowest quantise error →
  highest note count (guards against truncated encodings). Delete the redundant copies
  and log them.
- **Views.** Add **`vWork`** (`name`, `bwv`, `occasion`, key, voice-count, `in_scope`);
  keep and fix `vNote`; keep `vPiece` and `vSeams`.

---

## 6. Falsifiable acceptance (E007 — each validator ships a reject fixture)

Every **kept** piece must satisfy:

- composer = J.S. Bach;
- 2–4 non-blank tracks; all instruments in the period whitelist (§1.1);
- `name` matches `^BWV\d{4} <occasion> in <Key>$`; occasion ∈ known set; key = catalogue;
- `voice` ∈ {S, A, T, B}; distinct per piece; count = track count; register-monotonic
  (mean pitch S > A > T > B);
- no note outside the physical compass [21, 108];
- split-count = catalogue movement-count (where the catalogue supplies one);
- no two kept pieces share `(BWV, occasion, ±2 % notes)` unless explicitly flagged
  distinct;
- every kept piece has a time signature.

A validator that has never rejected a fixture proves nothing (E007): each ships with a
deliberately-bad fixture it must reject.

---

## 7. The build

**Principle.** A **deterministic, re-runnable pipeline** that reads pristine
`bach.db` and **emits `bach_clean.db`** — no RNG, reproducible, no in-place hand-
mutation to lose track of. The pipeline **source** lives on a branch; it **runs
against** the main-checkout `gestures/corpus/`. Each pass is a small typed module
(M008 ≤ 80 SLOC) with its own validator + reject fixture; the suite runs once at the
end (E009). Phases 1–7 are strictly ordered — each is the next one's precondition
(identity is the oracle for scope + split; split precedes voice; voice + identity
precede dedup). Within a phase the per-piece work is parallelisable.

| Phase | Does | Validator |
|---|---|---|
| **0 · Scaffold** | `gestures/tools/bach_clean/` package; copy schema from `bach.db`; add `tPiece.name` + `tNote.voice` (TEXT) | package imports; schema round-trips |
| **1 · Identity** | Parse filename → rightmost-BWV, system, title→occasion, movement; join catalogue → key, movement-count, composer; annotate `in_scope` | `name` regex holds; occasion ∈ known; catalogue-join coverage report; rightmost-vs-first-BWV divergence logged |
| **2 · Scope deletes** | Delete non-JSB · modern/pad instrument · <2 or >4 tracks · the ~7 junk files · whole-book collections | every survivor: JSB, 2–4 tracks, all-period |
| **3 · Segment** | Split files where catalogue movement-count > 1; rebase trailing movements; assign per-movement occasion/key/`name`; leave attacca joined | split-count = catalogue count; notes conserved; each new piece rebased to bar 1 |
| **4 · Voice** | Rank tracks by mean MIDI; write S/A/T/B per note (2→S,B; 3→S,A,B; 4→S,A,T,B) | voice ∈ {S,A,T,B}, distinct, count = tracks, register-monotonic, no NULL |
| **5 · Dedup** | Cluster `(BWV, occasion, ±2 % notes)`; keep canonical; delete redundant; log | no surviving `(BWV, occasion, ±2 %)` collision unless flagged distinct |
| **6 · Hygiene/views** | Populate per-change `tTimeSignature` + relabel suites **from the source MIDI (#0189/#0192)**; set catalogue keys; **segment-aware rebar of `tNote.bar`**; strip `optimalquantiser`; rebuild `vWork`/`vNote`/`vPiece` | no out-of-compass note; every piece has a meter; **no piece keeps an out-of-span bar**; views compile |
| **7 · Certify** | Run the full validator suite + reject fixtures; emit clean-DB report (counts by occasion / voice-count / key; deletion / split / dedup logs) | whole suite green; report generated |

---

## Appendix A — profiling that grounded the decisions (2026-07-22, on `bach.db`)

- **Composer.** All 1883 pieces attributed to J.S. Bach; filenames reveal 1122 with a
  BWV, 70 `BWV Anh.`, 6 C.P.E. (`Wq/H`), 685 with no catalogue number.
- **Actuator (non-blank track) distribution, all pieces:** 1→223, 2→446, 3→473,
  4→297, then a tail to 34. Blank tracks: **0**.
- **Keyboard-only pieces:** 1140 (all tracks a keyboard instrument); 1-track among
  them: 185 (deleted).
- **Track = voice validation:** 2-part inventions — 8 files = 2 tracks, 6 = 1 track
  (flattened); 3-part sinfonias — 15 = 3 tracks. Track count is a **lower bound**, so
  1-track pieces are not single-line; they are deleted rather than separated.
- **Register means (kept keyboard):** 2-track 71.3 / 53.8; 3-track 72.0 / 63.6 / 52.2;
  4-track 72.2 / 66.6 / 57.9 / 50.8. Nearest-absolute-band collision: 2 % / 36 % / 97 %
  → rank-based labelling adopted.
- **Consorts (≤4 non-blank tracks, no keyboard-only):** 318 non-/mixed-keyboard, of
  which 269 are clean solo consorts; after deleting modern instruments and 1-part
  pieces, **~125 authentic consorts** remain (2→16, 3→52, 4→57).
- **Survivors after instrument + actuator filter (piano kept):** **~1061** — ~936
  keyboard (2:392 / 3:372 / 4:172) + ~125 consort. Composer / whole-book / dedup passes
  reduce this further.
- **Duplicates:** anchored dedup `(BWV, occasion, ±2 % notes)` → ~61 clusters / ~71
  redundant keyboard copies; note-count alone (even with same key) is ~95 % coincidence
  and must be anchored.
- **Seams:** 133 files carry ≥1-whole-note internal silence (73 single-seam, up to 34).

## Appendix B — open defaults (flag to change)

1. Identity scalars stored as `tPiece` columns / `tMeta` rows (not a `tWork` table).
2. `tTimeSignature` is populated rather than deprecated.
3. Borderline brass (`Trumpet`, `French Horn`, `Trombone`, `Tuba`) and
   `Orchestral Harp` / `Pizzicato Strings` are kept; veto to drop.
