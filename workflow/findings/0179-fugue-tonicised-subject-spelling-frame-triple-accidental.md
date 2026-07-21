---
id: 0179
slug: fugue-tonicised-subject-spelling-frame-triple-accidental
severity: medium
disposition: open
scope: common/domain_note / output/spelling / all note emitters
rules: [L026, D008, L025, L017]
blocked_by: []
---

# The speller RE-DERIVES a note's letter by joining its degree against a separately-tracked grid key; when the two drift, engraving crashes (triple accidental)

## Repro

```
OPENBLAS_NUM_THREADS=1 python tools/compose.py --genre fugue --home-key Am --seed 1000 --out output/tmp
```

Aborts (hard) with:

```
AssertionError: note at onset 83/2 in voice 0 (midi 67) sits 5 semitones off letter D
  -- a triple accidental; the key region frame is wrong, extend key_regions to cover
  this tonicisation
```

Traceback: `driver.compose -> output/engrave.engrave_score -> output/score_source.build_score_source
-> output/spelling.spell_voice -> _fold`.

## Scope: ENGRAVING ONLY -- the composition is fine

The crash is gated on `annotate=True` / `SERENDA_NOTATION=1` (the notation/engraving path).
The composed `.note` and `.mid` are produced without error: `compose(brief_dict={"genre":
"fugue","home_key":"Am","seed":1000})` with the default `annotate=False` runs clean (it only
warns "no strettoable subject ... states the subject plainly"). So audio auditions are
unaffected; the bug blocks the ENGRAVED SCORE (LilyPond/MusicXML) and therefore `--publish`
and any `--annotate` run for this seed.

## Not #0160, not the cadence relaxation

- **Pre-existing on master** (dc53987): reproduces from the main checkout; the 2026-07-21
  cadence-law relaxation (`LastCadenceIsPAC` -> `LastCadenceIsAudible`) only touched
  cadence-type validation and is NOT the cause (both master and the relaxed branch crash
  identically under `annotate=True`).
- **Distinct from #0160** (`ricercar-voice0-register-overflow`, implemented): that is a
  register/compass overflow (L003, voice 0 above the instrument range). This is a spelling
  bug in the NOTATION layer -- a different subsystem, symptom, and root.
- **Seed-specific SYMPTOM, systemic CAUSE**: `fugue --home-key Am --seed 2000` engraves
  fine, but that is luck -- the seed just never drifts the two key frames apart (below).
  The bug is a whole class, not a seed.

## Root cause (REFRAMED 2026-07-21 -- operator ruling: "guess is illegal")

The note already carries a self-consistent tonal identity: its `pitch` and its `degree`
were minted TOGETHER by the emitter, from one key. `entry_renderer_treatments._emit_line`
is the proof -- `root_pc, mode = parse_key(key=K)` then `midi = diatonic_pos_to_midi(pos,
root_pc, scale)` and `degree = (pos % 7) + 1`: both the pitch AND the degree come from the
SAME key `K` (this is L025 -- every pitch is `f(degree, octave, key)`). But `K` is then
**discarded**; only `(pitch, degree)` survive on the `Note`.

At notation, `spell_voice` must recover the letter. It does not read the key the note was
minted in (that was thrown away) -- it RE-DERIVES it by joining the note's degree against a
SEPARATELY-maintained structure, the harmonic grid:

```python
letter = advance(base_letter_of(slot_at(grid, onset).local_key), degree - 1)
alter  = _fold(midi, letter)   # asserts the sounding pitch is within +/-2 of the letter
```

`grid.local_key` is produced by a DIFFERENT subsystem (the harmonic planner, from the key
journey) than the one that minted the note. Two denormalised copies of one fact ("the key
this degree is in"), re-joined by matching. Denormalised data re-joined by matching is the
classic drift bug -- and here it drifts:

At onset 83/2 the note sounds **G4** (pc 7) carrying **degree 4**, minted in a **Dm**
subdominant tonicisation (in Dm, degree 4 = G -- consistent, spells clean). The grid slot
for that bar records **Am** (the tonicisation was never written into `key_regions`). In Am,
degree 4 -> letter **D**; G is 5 semitones off D -> `_fold` rejects. **Right degree, right
pitch, wrong key** -- because the speller GUESSED the key from a structure that had moved
on, instead of reading the key the note was actually minted in.

The re-derivation is the defect. Re-deriving downstream what the generator already knew is
a guess (D008: generators construct correct output, nothing downstream re-derives it; L025:
the caller owns the value, no function infers it from context). The `_fold` assert is not
the bug -- it is the guard correctly refusing to guess (D010). The old fix direction
("extend `key_regions`") only fed the guess better data on one path; it kept the guess.

## Fix (canonical): the note carries its own key; the speller reads it, never re-derives

Add `local_key` to `Note` -- the key its `degree` is expressed in, set by the emitter from
the exact `key` it fed to the L025 pitch computation (always in scope; `_emit_line`'s `key`,
a figuration span's `from_key`, an entry's `spec.local_key`, an episode's transposition
key). `spell_voice` then reads `note.local_key` and computes `letter =
advance(base_letter_of(note.local_key), degree - 1)` -- from the note's OWN consistent
`(degree, local_key)`, which can never drift because it never consults a second structure.
The grid is dropped from `spell_voice` entirely (single source of truth, L017).

`_fold` STAYS, re-purposed as a **note-internal-consistency validator**: it now asserts the
sounding pitch agrees with the letter the note's OWN degree+local_key predict -- so a note
whose `(degree, local_key, pitch)` disagree at source (a genuine emitter bug) still fails
loudly, but a correctly-minted tonicised note spells cleanly with no grid involvement.

This eliminates the whole drift class, not one seed: no path (fugue tonicisation,
figuration modulation, episode sequence, secondary dominant) can crash on a key-frame
mismatch, because there is no second frame to mismatch.

### Blast radius (render-boundary stamp, not 40 Note sites)

`Note` is frozen (L022); `local_key` is added as `str | None = None` and `spell_voice`
asserts it is set (falsifiable: a note reaching the speller without its key names the
emitter that forgot it -- no silent grid fallback, which would reinstate the guess).

The key is stamped at each PUBLIC renderer's return, not at every `Note(...)`: a renderer
renders ONE span whose key it knows, so `render_figuration` stamps `spec.from_key`,
`render_entry` stamps `spec.local_key`, `render_cadence` the cadence key, etc. -- one edit
per renderer covers all its families (`render_figuration` alone covers arpeggio / chromatic
/ scalar / walk / chordal / bariolage / suspension / spun_* / pedal / head_descent). The
stamp only fills a note the renderer left unset (`local_key is None`), so a renderer that
keys a note itself (a per-note tonicisation) wins. Byte-identical wherever emission-key ==
grid-key (the common, non-tonicised case, where `from_key`/`spec.local_key` already equal
the grid key); correct (no crash) wherever they diverge.

The **episode** renderer is the exception AND the actual crash path: it sequences one span
through several transposition keys (the "travels through tonicised areas" of the repro), so
it stamps the PER-REPETITION key at note construction, not one key for the span. That
per-repetition key is the same transposition the episode planner already computes to
transpose the pitches -- the fact currently discarded.

## Resolution

_(to be filled when implemented -- disposition flips to `implemented`.)_
