# Spec: entry_renderer.py

**Responsibility:** Render an EntrySpec to Notes by transposing the subject
pair to the local key and octave, verifying consonance, and applying
the treatment transformation. No musical decisions. No search.

**File:** `entry_renderer.py`

---

## Precondition

`render_entry` requires that `spec.octaves` is correctly populated by
`entry_planner`. For each active voice, `spec.octaves[voice]` must have
length equal to the degree sequence that voice will render (subject
degrees for the lead voice, CS degrees for the CS voice, subject degrees
for the stretto CS voice). For inversion entries the lead-voice octaves
correspond to the *inverted* degree sequence, pre-computed by the planner.
No octave selection occurs at render time; the renderer calls
`degree_and_octave_to_midi` with the stored octave, producing a single
deterministic result per note.

---

## Functions

### `render_entry(spec: EntrySpec, pair: SubjectPair, scoring: Scoring, is_answer: bool) -> list[Note]`

Returns notes for all active voices in this entry (lead + CS voices).

**Anacrusis (v1.2 Phase R item 6).** `render_entry` takes an
`anacrusis: Fraction` (the brief's entrance breath, genre data with
brief override). SUBJECT-bearing lines (statement/inversion leads,
both stretto lines) delay and shorten their FIRST note by the
breath; later onsets, the CS line and fragmentation cells are
untouched, so line totals and two-voice alignment are preserved. A
first note no longer than the breath takes a half-length breath
instead (16th rest + 16th pickup on an eighth-note opening). The
exordium applies the same rule to subject/answer/subject_inverted
events (driver.render_exordium), and the entry planner's realisation
gate renders candidates WITH the breath so it judges what will
sound. Anacrusis is placement, not subject content: the v8 generator
stays frozen.

**Active voice derivation:** The set of voices in this entry is
`set(spec.register.keys())`. The CS voice set is derived as
`set(spec.register.keys()) - {spec.lead_voice}`. For N > 2 voices this
produces a set of CS voices; the current implementation renders one CS
voice per entry and iterates if multiple are assigned. This generalises
correctly to N voices without arithmetic on voice indices.

Let `raise_lt: bool = (parse_key(spec.local_key)[1] == "minor")`.

Steps:
1. Derive the CS voice set as above.
2. For each degree `d` at index `i` in `pair.subject_degrees`, compute
   `pitch = degree_and_octave_to_midi(d, spec.octaves[spec.lead_voice][i], spec.local_key, raise_lt)`
   and construct `Note(pitch=pitch, onset=Fraction(0), duration=pair.subject_durations[i], voice=spec.lead_voice, degree=d)`.
   Collect as `subj_notes`.
3. For each CS voice, for each degree `d` at index `i` in `pair.cs_degrees`, compute
   `pitch = degree_and_octave_to_midi(d, spec.octaves[cs_voice][i], spec.local_key, raise_lt)`
   and construct `Note(pitch=pitch, onset=Fraction(0), duration=pair.cs_durations[i], voice=cs_voice, degree=d)`.
   Collect as `cs_notes`.
4. If `is_answer`: apply `apply_tonal_mutations(subj_midi, pair.tonal_answer_mutations)`.
   Also apply CS mutation: for each mutation `(i, delta)`, if a CS
   strong-beat note coincides with subject note `i`, shift that CS
   pitch by the same `delta` in semitones. (Mechanical; preserves
   invertibility consonance at the mutation point.)

   **4a. Post-mutation register check.** Assert that every note in
   `subj_midi` after mutation falls within `spec.register[spec.lead_voice]`.
   A mutated note that exceeds the register ceiling indicates that
   `entry_planner.register_fits` was run before mutations were applied;
   this is a planning-layer bug, not a musical situation.

   **4b. Post-mutation acute dissonance check.** For each note in
   `subj_midi` and each note in `cs_midi` that sounds at the same onset
   (i.e. both notes' onsets are equal), compute the semitone interval
   mod 12. If the interval is 1 (minor second) or 11 (major seventh),
   raise `ValueError` naming the onset, the subject pitch, and the CS
   pitch. This catches non-skeleton-beat dissonances introduced when a
   tonal mutation shifts a subject note toward a coincident CS note that
   was not itself adjusted. Step-4b does not fire on notes at different
   onsets; weak-beat passing dissonances are stylistically valid.

5. **Stretto special case:** When `spec.treatment == "stretto"`,
   cs_notes are replaced before calling `apply_treatment`. The imitating
   voice is a time-shifted copy of the subject, but its pitches must be
   re-placed into the CS voice register (not copied verbatim from the
   lead voice register, which may be a different octave):

   a. Extract subject degrees: `stretto_degrees = [n.degree for n in subj_midi]`.
   b. Compute CS pitches using the stored stretto octaves:
      for each degree `d` at index `i` in `stretto_degrees`, compute
      `pitch = degree_and_octave_to_midi(d, spec.octaves[cs_voice][i], spec.local_key, raise_lt)`.
      `spec.octaves[cs_voice]` has the same length as `pair.subject_degrees`; this invariant
      is enforced by `entry_planner` for stretto entries.
   c. Construct time-shifted notes:
      `cs_notes = [Note(pitch=p, onset=n.onset + spec.delay, duration=n.duration, voice=cs_voice, degree=d)`
      `for n, d, p in zip(subj_notes, stretto_degrees, stretto_pitches)]`.

   The `degree` field is taken from `subj_midi`; the pitch is taken from
   `stretto_midi` (properly registered in the CS voice's register); the
   onset is the subject note's relative onset plus `spec.delay`. Then
   apply the R016 boundary trim to these time-shifted cs_notes (truncate
   at the entry end boundary). `apply_treatment` is then called with
   `treatment="stretto"` but its stretto branch performs identity (the
   shift has already been applied); it merely returns the notes unchanged.

6. `subj_notes = apply_treatment(subj_notes, spec.treatment, pair, spec)`.

7. **`verify_consonance` is called after `apply_treatment`** so that
   post-treatment intervals are checked against the consonance set.
   For inversion, `apply_treatment` changes the subject pitches at
   skeleton beats; checking before treatment would validate the
   pre-inversion state and miss the resulting 4th. For all other
   treatments that preserve pitches (augmentation, diminution, stretto,
   etc.) the check is equivalent to a pre-treatment call.
   `verify_consonance(subj_notes, cs_notes, pair, spec.local_key, spec.bar)`.

8. Assemble notes with correct onsets derived from
   `(spec.bar - 1) * pair.bar_length` as the entry onset.
8a. **Voice-crossing check.** For each distinct onset where both voices
    have a sounding note, retrieve the concurrent MIDI pitches of the
    higher-assigned voice (lower voice index) and the lower-assigned voice
    (higher voice index). If the higher-assigned voice's pitch is strictly
    below the lower-assigned voice's pitch, record a Fault via
    `tracer.log_fault` naming the onset, both voice indices, and their
    pitches. Log and continue; do not abort (D015). Voice crossing at this
    point indicates that `assign_octaves` drifted outside the register
    despite S11; the fault log surfaces it for diagnosis without suppressing
    the full output.
9. Apply the R016 time-window contract: the entry's `end_offset =
   (spec.bar - 1 + spec.entry_bars) * pair.bar_length`. Any note whose onset >= end_offset is
   dropped. Any note whose onset + duration > end_offset has its
   duration truncated to end_offset - onset. Assert no returned note
   violates the boundary before returning.

`is_answer` is True for alternating exposition entries (indices 1, 3, 5…)
and False for all development/peroration entries.

### `degrees_to_midi` — REMOVED

Removed per L025. All pitch computation uses `degree_and_octave_to_midi`
via `spec.octaves`. Any reference to `degrees_to_midi` in code or specs
is a bug.

### `apply_tonal_mutations(midi_pitches: list[int], mutations: list[tuple[int, int]]) -> list[int]`

Applies tonal answer mutations. Each mutation is `(note_index,
delta_diatonic)`. For this implementation, `delta_diatonic` of +1
= +2 semitones and −1 = −2 semitones (whole-step approximation).
For each mutation `(note_index, delta_diatonic)`: compute
`new_pitch = original_pitch + delta_diatonic * 2` and
`new_degree = ((original_degree + delta_diatonic - 1) % 7) + 1`.
Construct a replacement Note with both `pitch=new_pitch` and
`degree=new_degree`. All unmutated notes are returned unchanged.
Returns a new list; the input is not mutated (L014).

### `apply_treatment(notes: list[Note], treatment: str, pair: SubjectPair, spec: EntrySpec) -> list[Note]`

Transforms subject notes for the treatment. Returns a new list.

| treatment       | transformation |
|---|---|
| statement       | identity |
| imitation       | identity (imitation is a plan-level property) |
| stretto         | identity (time-shifting and register placement of the imitating voice is done in render_entry before this call; see stretto special case above) |
| inversion       | diatonic inversion: for each note at index `i`, `inv_degree = ((2 × anchor_degree − degree − 1) % 7) + 1` where `anchor_degree = notes[0].degree`. The pitch is read directly from `spec.octaves[voice][i]` via `degree_and_octave_to_midi(inv_degree, spec.octaves[voice][i], key, raise_lt)`. The planner has pre-computed the correct octave for each inverted degree (using the reflection method: find `o` such that `degree_and_octave_to_midi(inv_degree, o, ...)` is nearest to `2 × anchor_midi − original_midi`). The renderer trusts these stored octaves; it does not recompute them. MIDI arithmetic on pitches is forbidden; `place_near` is forbidden (L025). |
| augmentation    | double all durations |
| diminution      | halve all durations |
| fragmentation   | keep first `ceil(len(notes) / 2)` notes |
| dialogue_invert | reverse rhythm: apply durations in reverse order to existing pitches |

### `verify_consonance(subj_notes: list[Note], cs_notes: list[Note], pair: SubjectPair, key: str, entry_bar: int) -> None`

Raises `ValueError` if any strong-beat onset stored in `pair.skeleton`
has a vertical interval (semitones mod 12) not in the consonance set.

Uses the stored skeleton to identify which onsets to check: iterates
`pair.skeleton` and for each `(beat_offset, expected_vertical)` finds
the subject note and CS note sounding at that offset, computes the
actual semitone interval, and raises if it falls outside
`{0, 3, 4, 7, 8, 9, 12}`.

The skeleton is the authoritative source of consonance requirements.
This function does not independently recompute which onsets are
"strong beats" — that logic lives in the subject composer and is
already encoded in the skeleton at pair-construction time.

Called after `apply_treatment` (step 7 of `render_entry`) so that
post-treatment intervals are what is checked. See the rationale in
step 7 above.

---

## Tests

### `test_render_entry_note_count`
Assert total notes == `len(pair.subject_degrees) + len(pair.cs_degrees)`.

### `test_render_entry_voices`
Assert notes for `lead_voice` have `note.voice == spec.lead_voice` and
notes for the CS voice have the correct CS voice index.

### `test_render_entry_pitches_in_register`
Assert every note pitch is within `spec.register[note.voice]`.

### `test_render_entry_consonance_passes`
Assert `render_entry` does not raise for a correctly constructed pair.

### `test_render_entry_degrees_preserved`
Assert every Note returned has a `degree` in [1, 7].

### `test_render_entry_stretto_imitating_voice_delayed`
For a pair with a valid stretto offset and an EntrySpec with
`treatment="stretto"` and `delay=Fraction(2)`: assert that the CS
voice's first note has `onset == lead_voice_onset + Fraction(2)`.

### `test_render_entry_stretto_imitating_is_subject`
For the same stretto entry: assert that the pitch sequence of the CS
voice matches the pitch sequence of the lead voice (subject, not CS
degrees).

### `test_render_entry_stretto_imitating_pitches_in_cs_register`
For a stretto entry where `spec.register[lead_voice] = (60, 84)` and
`spec.register[cs_voice] = (48, 72)`: assert every imitating voice note
has `pitch <= 72`. (Verifies that stretto copies re-place pitches into
the CS register, not the lead register — S13.)

### `test_render_entry_inversion_consonance_checked_post_treatment`
Construct a pair where the original orientation has a 5th at a skeleton
beat. Render with `treatment="inversion"`. Assert that if the resulting
4th (inversion of the 5th) falls outside the consonance set, `render_entry`
raises `ValueError`. (Verifies that `verify_consonance` is called after
`apply_treatment` — S02.)

### `test_render_entry_mutation_exceeds_register_raises`
Construct a tonal answer mutation that shifts the last subject note above
`spec.register[spec.lead_voice][1]`. Assert `render_entry` raises
`AssertionError` at step 4a. (S04.)

### `test_render_entry_mutation_acute_dissonance_raises`
Construct a pair where a tonal mutation shifts a subject note to be
exactly 1 semitone above a coincident CS note at the same onset. Assert
`render_entry` raises `ValueError` at step 4b. (S04.)

### `test_render_entry_explicit_octaves_used`
For a subject with degrees [1, 3, 5] and `spec.octaves[lead_voice] = [4, 4, 4]`
in key "C": assert the returned lead-voice notes have pitches [60, 64, 67].

### `test_render_entry_cs_explicit_octaves`
For CS degrees [5, 3, 1] and `spec.octaves[cs_voice] = [3, 3, 3]` in key "C":
assert the returned CS notes have pitches [55, 52, 48].

### `test_apply_tonal_mutations`
For mutations=[(2, 1)], pitch at index 2 = 65:
assert result[2] == 67.

### `test_apply_treatment_inversion_diatonic`
For notes with degrees [1, 3, 5] in C major, anchor_degree=1:
diatonic inversion gives degrees [1, 6, 4]
(`((2×1−3−1)%7)+1=6`, `((2×1−5−1)%7)+1=4`).
Assert result Note degrees are [1, 6, 4], and pitches are
recomputed from those degrees, not from MIDI arithmetic.

### `test_apply_treatment_augmentation`
For durations [Fraction(1), Fraction(1,2)]:
result is [Fraction(2), Fraction(1)].

### `test_apply_treatment_fragmentation`
For 8 notes: result has 4 notes.

### `test_verify_consonance_uses_skeleton`
For a pair with a skeleton entry at beat 0 with vertical_interval=2
(a third): assert `verify_consonance` checks beat 0 only and does not
raise for a consonant interval there.

### `test_verify_consonance_raises_on_second`
For a minor second (1 semitone) at a skeleton beat: raises `ValueError`.

### `test_render_entry_no_voice_crossing`
For a correctly constructed 2-voice entry with non-overlapping registers,
assert that no onset in the returned notes has the higher-assigned voice
(voice 0) at a lower pitch than voice 1. This verifies that the S11
proximity check and the `assign_octaves` range-preferring algorithm
together prevent crossing.

### `test_apply_tonal_mutations_updates_degree`
For a Note with `degree=5, pitch=67` and mutation `(0, -1)` (shift down
one diatonic step): assert the returned Note has `pitch=65` and
`degree=4`. Verifies that the degree field tracks the mutated pitch.
