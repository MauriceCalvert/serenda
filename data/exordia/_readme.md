# exordia

One **exposition recipe** per file: `<name>.yaml` is a named opening layout for the imitative
Form — which voice states which material, and when. `exordium/exordium_recipe.py::load_recipe`
loads one by stem (the genre's `exordium:` key, default `standard_exposition`) and validates it;
`resolve_recipe` then binds each event to a concrete `GeneratedSubjectPair` and the brief,
emitting the timed `ExordiumEvent` list the exordium builder realises. A recipe is pure geometry —
it names materials and onsets, never pitches; the subject generator supplies the notes.

## The keys

- `name` — the recipe's own stem. **Must equal the filename** (`load_recipe` asserts
  `data["name"] == name`); a mismatch is a hard error.
- `voice_count` — `[min, max]`, two ints with `1 <= min <= max <= 8`. The admissible voice-count
  band. `resolve_recipe` asserts `min <= brief.voice_count <= max`; a brief outside the band is
  rejected. Three of the five shipped recipes carry `[2, 4]`; `three_part_exposition` carries `[3, 3]`,
  `four_part_exposition` `[4, 4]`.
- `description` — free text, human-facing only. Not read by the resolver.
- `events` — a **non-empty list** of entry specs, each a mapping of `voice` / `material` /
  `onset`. `(voice, onset)` must be unique across the list — a duplicated pair is a hard error.
  On resolution the events are sorted by resolved onset, so list order is documentary, not
  binding.

### Each `events[]` entry

- `voice` — non-negative int, the entering voice index (`0` = first-stated line). Must be
  `< brief.voice_count` at resolve time, else the event references a voice the brief does not have.
- `material` — one of the closed set `VALID_MATERIALS`
  (`exordium/exordium_recipe_material.py`): `subject`, `answer`, `counter_subject`,
  `counter_subject_with_answer`, `counter_subject_2`, `subject_inverted`, `silent`. `resolve_material` maps each to the
  corresponding degrees/durations/pitch-levels/alteration off the `GeneratedSubjectPair`
  (`answer` recomputes its pitch levels; `counter_subject_with_answer` transports CS1 to sound
  against the answer and asserts the pair is `answer_clean`; `silent` contributes no notes).
- `onset` — **when the material enters**, resolved by `resolve_onset`. Either a symbolic keyword
  from `VALID_SYMBOLIC_ONSETS` — `0`, `subject_end`, `answer_end`, `third_entry_end`, `stretto_offset`,
  `half_subject` — or a literal `Fraction` string (e.g. `1/8`) in bar-fractions. Symbolic values
  derive from the pair: `subject_end` = total subject duration, `answer_end` = subject+answer,
  `third_entry_end` = subject+answer+subject (the four-part exposition's fourth entry),
  `half_subject` = half the subject, `stretto_offset` = the pair's `stretto_offset` (asserted
  present, so only a stretto pair may use it). Any string absent from the keyword table is parsed
  as a Fraction and must be non-negative.

## The five shipped recipes

(Corrected 2026-09-15: this named three and omitted `three_part_exposition`.) `invention` and
`duetto` name `standard_exposition`, `sinfonia` names `three_part_exposition`, `fugue4` names
`four_part_exposition`; no genre names
`inverted_answer` or `stretto_exposition`. A brief can still name either (its `exordium:` key); the
seed knob `SEED_FORM_VARIES_EXORDIUM` that would draw among all four is frozen at `False`
(`common/constants_form.py`).

- `standard_exposition` — subject solo (voice 0), then answer in voice 1 at `subject_end`, with
  voice 0's counter-subject (`counter_subject_with_answer`) over it. The default when a genre names
  no `exordium:`.
- `inverted_answer` — as above, but voice 1 enters with `subject_inverted` instead of the answer,
  and voice 0 plays the untransported `counter_subject` (corrected 2026-09-15).
- `stretto_exposition` — voice 1's answer enters early at `stretto_offset` (before the subject
  finishes), counter-subject at `subject_end`.
- `three_part_exposition` — `[3, 3]`, the sinfonia's: subject in voice 0, answer in voice 1 at
  `subject_end` over voice 0's `counter_subject_with_answer`, then the subject in voice 2 at
  `answer_end` under `counter_subject` (voice 1) and `counter_subject_2` (voice 0).

- `four_part_exposition` — `[4, 4]`, the four-voice fugue's (`fugue4`): subject, answer, subject, answer
  down voices 0-3 (onsets `0`, `subject_end`, `answer_end`, `third_entry_end`), the earlier voices
  trailing CS1 and CS2. The complex has three lines, so at the fourth entry voice 0 is the FREE part, which
  the weave fills as the harmony's support (`weave.weave_free`).