---
id: 0179
slug: fugue-tonicised-subject-spelling-frame-triple-accidental
severity: medium
disposition: implemented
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

Two families stamp the GRID SLOT's key per onset rather than a single span key, because
they compute each note's degree AGAINST the grid slot it sounds over (so that slot's local
key IS the note's frame, not a separate span key): the ritornello **grammar**
(`grammar.emit` chord-spells every pitch against the slot at its onset) and the
fortspinnung **tower** (`fortspinnung_render.events_to_notes` derives the degree in
`slot_at(...).local_key`). Both stamp off the SAME slot the emitter already read, so it is
the frame the generator used, not a downstream re-derivation.

The **episode** renders its whole span in ONE key (`render_episode`'s `key = spec.from_key`;
the sequence transposes WITHIN that key's scale, mode/scale derived from it once), so it
stamps `spec.from_key` like the others. It is the crash path only because that `from_key`
(a tonicised area) can differ from the grid the journey recorded -- exactly what carrying
the key on the note fixes.

## Resolution

Implemented on `s/spelling-explicit` (off master). The note now carries its own key; the
speller reads it and never touches the grid.

- **`common/domain_note.Note`**: gains `local_key: str | None = None` -- the key its degree
  is expressed in.
- **`output/spelling.spell_voice`**: signature `(midis, degrees, local_keys, onsets, voice)`
  -- the `grid` param is GONE. The letter is `advance(base_letter_of(local_key), degree-1)`
  off the note's own key. `local_key is None` asserts (the emitter forgot it -- no grid
  fallback). `_fold` stays as a note-internal-consistency validator (its message reframed).
- **`output/score_source`**: passes `local_keys=[n.local_key for n in line]`.
- **Emitters stamp their frame at the render boundary** (the frame the emitter actually
  used): `render_figuration` (all figuration families incl. spun_*), `render_entry`,
  `render_episode`, `render_cadence`, `render_exordium`, `render_variation` (ground),
  `render_arioso`, `render_surface`, `render_melody_core`, `render_gait` +
  `render_gait_development`, `render_segment` (ritornello) and `dialogue_model.render_body`
  stamp their span key (`spec.from_key` / `spec.local_key` / `pair.home_key`). The two
  degree-against-the-slot emitters stamp the per-onset slot key: the ritornello grammar
  (`grammar/render_dispatch`) and the fortspinnung tower
  (`fortspinnung_render.events_to_notes`).

**Verification.** The repro now engraves: `compose --genre fugue --home-key Am --seed 1000`
writes `fugue_Am_1000.mxl`/`.ly` with 0 errors (the tonicised G spells G-natural in its Dm
frame). A full 48-genre engraving sweep: **39 engrave**; the rest fail for PRE-EXISTING
reasons confirmed identical on master and unrelated to spelling -- planner bar-count
infeasibility at seed 1000 (arioso/continuo/siciliano), the `GestureSeed.minor_affinity`
signature drift (wtc_prelude), unusual-metre errors (hornpipe/loure/passepied), the grammar
degree/pitch inconsistency (bwv1054, a SEPARATE latent engraving bug the `_fold` validator
now surfaces -- see below), and a 3-voice staff-distribution limit (fortspinnung, which now
passes spelling). `tests/notation_spelling_test.py`: 21 pass, including the tonicised-note
positive (`degree 4 / Dm -> G natural`), the missing-`local_key` reject, and the
degree/key/pitch-inconsistency reject.

**Follow-on (out of scope, NOT this finding):** bwv1054 has a pre-existing engraving crash
(`emit` stores the pre-reseat degree, so a `_seat_in_compass` move leaves degree and pitch
inconsistent -- 9 semitones off). It fails identically on master; the new `_fold` validator
surfaces it as an emitter bug rather than a grid-frame guess. Worth its own finding.
