---
id: 143
slug: ly-crossstaff-shared-staff-no-voicexx
severity: medium
scope: src/output (LilyPond backend: ly_voice, ly_staves; consumers of staff_assign.voice_number)
rules: [A002, A007]
blocked_by: []
disposition: implemented
---

# LilyPond cross-staff migration collides voices: the shared-staff `\voiceOne`/`\voiceTwo` is never emitted

## Thesis

When a voice cross-migrates onto the other hand's staff (`staff_excursion` commits
an excursion, `staff_assign` moves the run to the destination staff), the two
voices SHARE that staff. `staff_assign.py`'s own docstring states the intent:

> "When the destination is occupied the two voices SHARE the staff with opposed
> stems and the S3.3 voice numbers -- exactly the invertible-counterpoint
> engraving the numbering scheme exists for."

`staff_assign.assign_staves` duly computes a `voice_number` per note for the
shared staff (soprano = 1, migrated bass = 2, native bass = 3). **The MusicXML
backend consumes it** (`<voice>`/`<staff>` + `<backup>`), so MuseScore renders the
two voices as separate layers — correct. **The LilyPond backend never consumes
it.** It emits per-note stem directions and `\change Staff` but no
`\voiceOne`/`\voiceTwo` (or `\shiftOn`), because `ly_staves.staff_block` sets
`\voiceOne`/`\voiceTwo` only when TWO voices are *native* to a staff
(`two = len(voice_blocks) == 2`); a cross-migrated voice arrives via
`\change Staff` from its home `Voice` context and is never a second native block.

Result: on every bar where a voice migrates onto the occupied staff, LilyPond has
two simultaneous voices in one staff with no collision-resolution setting. It
emits `warning: this Voice needs a \voiceXx or \shiftXx setting` and the
noteheads/stems collide — the engraved PDF is a mess exactly where the two hands
share a staff. To the reader the lower voice also looks "on the wrong staff":
its whole bar sits on the treble while the bass staff shows a whole rest.

The two backends therefore DISAGREE from the same (NotatedNote, LayoutTag) stream
(A002 "same engine for all transforms"): MusicXML realises the shared-staff voice
scheme, LilyPond drops it. The single computed `voice_number` (A007) is honoured
by one sink and ignored by the other.

## Repro (concrete, deterministic)

```
# from an external worktree, notation on:
SERENDA_NOTATION=1 python tools/compose.py --genre invention --home-key C --seed 13 --out out/x
lilypond -o out/x/score out/x/invention_C_13.ly
```

Observed (LilyPond 2.24.4):

- `grep -c 'voiceOne\|voiceTwo' out/x/invention_C_13.ly` -> **0** (never emitted).
- Compile prints `warning: this Voice needs a \voiceXx or \shiftXx setting` at the
  cross-staff bars (bars 8, 10 in the `downv0` voice: the `.ly` lines with
  `\change Staff = "up"`).
- The PDF shows colliding noteheads/stems at bars 8, 10, 13-15, and the lower
  voice engraved alone on the treble staff at bars 18-20 (bass staff resting).

Contrast — the SAME piece's `.mxl` (`invention_C_13.mxl`) at bar 8 carries
`<voice>` values `{1, 2, 3}` across `<staff>` `{1, 2}`: the migrated bass is a
distinct voice on staff 1, so MuseScore separates the layers and the collision
does not occur. The defect is LilyPond-specific.

The annotation system (`--annotate`) is NOT involved: the `.note`/`.mid` are
byte-identical with and without it, and the note-engraving tokens (`\change
Staff`, stems, beams) are byte-identical in the annotated and clean `.ly`. This
was surfaced while auditing an annotated PDF; the annotation only adds the header
markup and `\mark` lines above the staff.

## Root cause

`src/output/ly_staves.py:staff_block` gates `\voiceOne`/`\voiceTwo` on
*native*-voice count. `src/output/ly_voice.py` emits the migration
(`\change Staff`) and per-note stems but nothing tells the two now-cohabiting
`Voice` contexts how to offset colliding note columns. LilyPond needs, on any
staff that can be shared by a resident voice and a migrated voice, the resident
voice set `\voiceOne` and the visitor `\voiceTwo` (or `\shiftOn` on the visitor)
for the span of cohabitation — the LilyPond translation of the `voice_number`
scheme `staff_assign` already computes and MusicXML already uses.

## Fix direction (not yet implemented)

Realise the shared-staff `voice_number` in the LilyPond backend:

1. When any voice's excursion can put it on a staff with a resident voice, set
   `\voiceOne` on the upper voice and `\voiceTwo` on the lower for the shared
   region (or wrap the migrated run in `\voiceTwo ... \oneVoice`). Prefer a span
   setting keyed off `LayoutTag.voice_number` / `staff_index` transitions so it
   is driven by the same data MusicXML consumes (A007), not re-derived.
2. Add a falsifiable notation test (extend `notation_ly_beams_test` /
   `notation_stems_beams_test`): a two-voice fixture with a committed excursion
   must compile with **zero** `needs \voiceXx` warnings, and the emitted `.ly`
   must carry `\voiceOne`/`\voiceTwo` on the shared staff.

## Secondary considerations (out of this finding's scope)

- Whether the excursion trigger is too eager for a whole-bar high passage
  (`staff_excursion.committed_excursions` dwell/ledger thresholds) is a taste
  question separate from the collision defect; migrating is defensible once the
  shared staff renders cleanly. File separately if the calibration is wrong.
- The bass ascending to c'' (invention C, seed 13) is idiomatic two-voice
  keyboard writing (the lower voice visits the treble), not obviously a
  composition fault; the engraver must render crossing voices legibly regardless.

## Resolution

Fixed on two fronts (operator ruling 2026-07-09, "approach C" — keep both):

**(1) Avoid the ugly share at source — `staff_assign._destination_free`.** A
committed excursion now migrates onto the other staff ONLY when that staff is
free across the excursion's span; when it is OCCUPIED, the run stays HOME on
ledger lines (the way two-hand keyboard music is engraved) instead of piling two
dense, often-crossing lines into one staff. This removes the "mangled" bars the
operator rejected — the migration-onto-occupied case that motivated the finding
no longer happens.

**(2) Render a genuinely shared staff legibly — the `voice_number` `\voiceXx`
scheme.** Where two voices are NATIVELY on one staff (both home there), the
LilyPond backend now realises the shared-staff `voice_number` as a per-note
`\voiceOne`/`\voiceTwo` span, driven by the SAME datum MusicXML's `<voice>`
consumes (A007) — one numbering, both backends.

- **`ly_staves.shared_voice_slots(notes, tags)`** (new, pure): groups the tag
  stream into `(staff_index, bar)` cells; a cell with ≥2 voices is SHARED, and
  each note there gets a slot = its rank by `voice_number` within the cell
  (1 → `\voiceOne`, upper-register-first). A note alone on its staff is absent
  from the map (→ `\oneVoice`). This covers native cohabitation AND
  cross-migration with one mechanism, so the old `staff_block` `two`-native
  `\voiceOne`/`\voiceTwo` injection was removed (it never fired for a migrated
  visitor — the finding's root cause — and duplicated the new path, A007).
- **`ly_voice.voice_music` / `_prelude_tokens`**: thread a `slot` state; emit
  the slot command (`\voiceOne`..`\voiceFour` / `\oneVoice`) when it changes,
  right after any `\change Staff`. A voice setting re-defaults the stem, so the
  running stem state is reset and the explicit `\stemUp`/`\stemDown` (A2)
  re-asserts on the next note — the backend still never re-decides a stem.
- **`lilypond_writer`** computes the slots once (grand staff only) and passes
  them to every voice.

Also, per operator (2026-07-08): the annotation rehearsal marks are now
**left-aligned** — `layout_block(mark_left=True)` emits
`\override RehearsalMark.self-alignment-X = #LEFT` (only when an annotation is
engraved; the clean urtext omits it). `LAYOUT_BLOCK` became the function
`ly_score_frame.layout_block(*, mark_left=False)`.

**Verification** — `invention C seed 13` (the repro):
`grep -c 'voiceOne\|voiceTwo'` → 6 (was 0); `\change Staff` still 6; LilyPond
2.24.4 compiles the clean AND annotated `.ly` with **zero**
`needs a \voiceXx or \shiftXx setting` warnings; the shared bars (8, 10, 18–20)
render with offset columns and no notehead collision; the marks read from the
barline rightward. New falsifiable tests: `notation_layout_test`
`CheckSharedVoiceSlots` (migrant → slot 2, resident → slot 1, lone voice → no
slot); `notation_ly_beams_test` `CheckSharedStaffVoices` (emits
`\voiceOne`/`\voiceTwo`/`\oneVoice`; a non-sharing bar emits none) and
`CheckCompile.check_shared_staff_compiles_without_voicexx_warning` (LilyPond
oracle, zero warnings); `annotation_engrave_test.check_marks_are_left_aligned`
(+ urtext has no override). Docs updated: `notation_output.md` §6.3 (the
migrated-voice inline voice setting), `annotation.md` §7 (left-aligned marks).
