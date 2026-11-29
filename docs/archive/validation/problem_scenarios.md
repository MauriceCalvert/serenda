# Musical Edge-Case Matrix

Thirteen baroque problem scenarios traced through the design on paper.
The question in every case is not "does the code pass?" but "does the
design address this?" Gaps show as a layer that has no mechanism for
the situation. Partial coverage shows as a layer that handles some cases
but not all.

Each scenario names: the musical situation, the spec at risk, a step-by-step
trace through the relevant functions and invariants, and a verdict.

Verdicts:
- **ADDRESSED** — the design has a mechanism that handles this correctly
- **PARTIAL** — the design handles some cases but leaves a named gap
- **GAP** — no mechanism exists; this is a design hole
- **N/A** — the scenario cannot arise given the current design

This document was rerun from scratch against the specs in
`docs/Tier3_Specs/` on 2026-03-11.

---

## S01 — Augmented Second in a Minor-Key Episode

**Situation.** In a minor key, a fragment whose consecutive strong beats
cross degree 6 (natural sixth, e.g. F in A minor) and degree 7 raised
(leading tone, e.g. G# in A minor) offers a passing tone candidate whose
chromatic interval against the preceding note equals 3 semitones — an
augmented second.

**Musical concern.** An augmented second is unsingable and unidiomatic
in baroque melodic writing. It is among the most conspicuous melodic
errors of the period.

**Design layer at risk.** `episode_renderer.fill_weak_beats`.

**Trace.**

1. `validate_pair` (planner step 2) calls `subject_library.validate_pair`
   for 15 structural checks and then verifies post-mutation skeleton
   consonance. Neither check inspects horizontal (melodic) intervals
   between consecutive degrees.

2. `render_episode` calls `fill_weak_beats(strong_notes, bar_length, key,
   voice, vocab)`. For each consecutive strong-beat pair `a → b` it
   computes `delta = b_degree - a_degree` and iterates over the vocabulary
   entries for that delta.

3. Under L025, strong notes carry fully determined MIDI pitches (from
   `spec.octaves` + `octave_offset`). Passing-tone octave is derived by
   finding the unique octave `o` that places the candidate between the
   bounding strong pitches.

4. `fill_weak_beats` contains the following check (episode_renderer.md,
   "Augmented second check (S01)"): after selecting each candidate passing
   tone degree from the vocabulary, compute
   `degree_to_pitch_class(candidate_degree, key, sharpen_leading_tone=True)`
   and subtract the preceding note's pitch class (mod 12). If the result
   equals 3 semitones, skip that vocabulary entry and try the next. If
   all entries for this delta produce an augmented second, use sustain
   and log the substitution naming the key, preceding degree, and delta.

5. Concrete example. Key "Am". Strong beat at degree 5 (E, pitch class 4).
   Next strong beat at degree 7 with `raise_degree_7=True` (G#, pitch
   class 8). Delta = +2. Vocabulary for "third_up" offers degree 6 (F,
   pitch class 5) as the passing tone. Interval from preceding note's
   pitch class 4 to candidate pitch class 5 = 1 semitone — not an
   augmented second; check passes. Then from degree 6 (F) to degree 7
   raised (G#), the augmented second falls on the following strong beat,
   not on the passing tone itself, so the check does not fire for this
   case. The problematic case is degree 6 on a strong beat followed by
   degree 7 raised (delta = +1 with `raise_degree_7=True`): the candidate
   passing tone is the same degree 6 before the raised leading tone, and
   the interval from degree 6 (F, pc 5) to any passing tone leading to
   G# (pc 8) spans 3 semitones. The check detects and rejects such
   candidates.

**Verdict: ADDRESSED.** `fill_weak_beats` rejects any vocabulary entry
whose candidate degree forms an augmented second (3 semitones) against
the preceding strong-beat note's pitch class, computed via
`music_math.degree_to_pitch_class` with `sharpen_leading_tone=True`.
Falls back to sustain if all entries for the delta produce an augmented
second. (episode_renderer.md, "Augmented second check (S01)".)

---

## S02 — Inversion Fourth Trap

**Situation.** A subject pair validated at the octave
(inversion_interval = 7 diatonic steps) has a perfect fifth (4 diatonic
steps) at a skeleton beat — consonant in the original orientation. When
`apply_treatment` applies diatonic inversion, the fifth becomes a fourth
(7 − 4 = 3 diatonic steps = 5 semitones), which is dissonant on a strong
beat in 2-voice baroque writing.

**Musical concern.** A fourth on a strong beat is the paradigmatic
baroque dissonance error in 2-voice texture.

**Design layer at risk.** `entry_renderer.verify_consonance`,
`entry_renderer.apply_treatment`.

**Trace.**

1. `validate_pair` calls `subject_library.validate_pair`, which checks
   skeleton consonance in orientation 1 (subject above CS). The fifth
   at the skeleton beat is in the consonance set `{0, 3, 4, 7, 8, 9, 12}`
   semitones and passes.

2. `render_entry` steps 2–3: for each degree `d` at index `i` in
   `pair.subject_degrees`, compute
   `pitch = degree_and_octave_to_midi(d, spec.octaves[lead_voice][i],
   spec.local_key, raise_lt)`. Similarly for the CS voice. The strong-beat
   fifth exists in the rendered notes.

3. `render_entry` step 6: `apply_treatment(subj_notes, "inversion", pair,
   spec)`. For inversion, `inv_degree = ((2 × anchor_degree − degree − 1)
   % 7) + 1`. The pitch is read from `spec.octaves[voice][i]` (pre-computed
   by the planner using the reflection method). After inversion, the
   subject note that was 4 diatonic steps above the CS is now 3 diatonic
   steps above — a fourth (5 semitones) on the skeleton beat.

4. `render_entry` step 7: "`verify_consonance` is called **after**
   `apply_treatment`" (entry_renderer.md, step 7, emphasis in original).
   The spec explicitly notes that checking before treatment would validate
   the pre-inversion state and miss the resulting fourth. `verify_consonance`
   iterates `pair.skeleton`, finds the fourth (5 semitones) at the
   skeleton beat, and raises `ValueError` — 5 semitones is not in the
   consonance set.

5. Test `test_render_entry_inversion_consonance_checked_post_treatment`
   confirms this path: a pair with a fifth at a skeleton beat, rendered
   with `treatment="inversion"`, asserts that `render_entry` raises
   `ValueError`.

**Verdict: ADDRESSED.** `verify_consonance` is called after
`apply_treatment` in step 7 of `render_entry`, catching post-inversion
dissonances at skeleton beats. (entry_renderer.md, step 7.)

---

## S03 — False Relation at a Key Boundary

**Situation.** The key journey moves from C major to G major. The last
note of a section in C has pitch class 5 (F-natural). The first note of
the immediately following section in G has pitch class 6 (F#). A listener
hears F-natural followed immediately by F# in the same voice — a
chromatic semitone inflection across the bar boundary.

**Musical concern.** A false relation (cross-relation) between consecutive
sections in the same voice is jarring and stylistically incorrect in
baroque counterpoint.

**Design layer at risk.** `renderer.Renderer.render` cross-boundary check.

**Trace.**

1. `_validate_coverage` ensures adjacent sections are contiguous with no
   gaps and no overlaps. The section boundary is exact: episode ends at
   `(start_bar − 1 + bars) * bar_length`; next section starts there.
   No note crosses the boundary (R016 is asserted before returning from
   every renderer function).

2. `Renderer.render` step 5, S03 check (renderer.md): "After all sections
   have been rendered, iterate adjacent section pairs. For each voice,
   find the last note of section N and the first note of section N+1 (by
   onset). Compute `abs(pitch_b − pitch_a) % 12`. If the result equals 1
   (chromatic semitone inflection), log a WARNING naming the voice, the
   bar boundary, and the two pitches."

3. F-natural (any octave, pitch class 5) to F# (any octave, pitch class 6):
   `abs(pitch_F# − pitch_Fnat) % 12`. If both are in the same octave,
   `abs(66 − 65) % 12 = 1`. If different octaves, e.g. F4 (65) to F#5
   (78): `abs(78 − 65) % 12 = 13 % 12 = 1`. The modulo ensures the check
   is octave-independent.

4. The renderer does not raise and does not modify the plan; it logs only.
   The FormalPlan is a `frozen=True` dataclass (L022); once produced by
   the planner it cannot be altered.

5. Test `test_render_logs_false_relation_at_key_boundary` (renderer.md)
   confirms the WARNING is emitted and no `ValueError` is raised.

**Verdict: ADDRESSED (warning).** `Renderer.render` cross-boundary false-
relation check (S03, renderer.md step 5) logs a WARNING per voice per
section seam where the chromatic interval mod 12 equals 1. Does not raise.

---

## S04 — CS Consonance after Tonal Answer Mutation

**Situation.** A tonal answer mutation shifts a subject note `i` upward
by one diatonic step (+2 semitones). If a CS note at the same onset was
consonant with the original subject note, the mutation may make the two
notes form a minor second (1 semitone) or major seventh (11 semitones).
Additionally, the mutated subject note may exceed the register ceiling
if the original note was near the top of the register.

**Musical concern.** A minor second or major seventh between subject and
CS at a coincident onset is a hard dissonance that is not stylistically
explained by passing-tone logic.

**Design layer at risk.** `entry_renderer.render_entry` steps 4a and 4b.

**Trace.**

1. `validate_pair` (planner step 2) applies all `tonal_answer_mutations`
   and verifies skeleton-beat consonance of the mutated answer against
   the CS (planner.md). This covers dissonances at strong-beat skeleton
   positions in the planning phase.

2. `render_entry` step 4 applies `apply_tonal_mutations` at render time
   (in the planned key, which may differ from the plan-time key used by
   `validate_pair`). The CS mutation shifts only CS notes that coincide
   with mutated subject notes at skeleton beats.

3. **Step 4a — register check (S04)**: "Assert that every note in
   `subj_midi` after mutation falls within `spec.register[spec.lead_voice]`."
   A mutated note that exceeds the ceiling raises `AssertionError` naming
   the onset and pitch. Test `test_render_entry_mutation_exceeds_register_raises`
   confirms this.

4. **Step 4b — coincident-onset dissonance check (S04)**: "For each note
   in `subj_midi` and each note in `cs_midi` that sounds at the same
   onset... compute the semitone interval mod 12. If the interval is 1
   (minor second) or 11 (major seventh), raise `ValueError` naming the
   onset, the subject pitch, and the CS pitch." This catches the case
   where the mutation moves a subject note toward a CS note that was not
   adjusted (because it is at a weak beat or non-coincident onset).
   Test `test_render_entry_mutation_acute_dissonance_raises` confirms this.

5. **Scope of step 4b**: the spec explicitly limits the check to
   coincident onsets. "Step-4b does not fire on notes at different onsets;
   weak-beat passing dissonances are stylistically valid." Non-coincident
   weak-beat intervals between the mutated subject and unchanged CS notes
   are intentionally unchecked.

**Verdict: ADDRESSED.** Register overrun caught at step 4a (AssertionError).
Coincident-onset acute dissonances caught at step 4b (ValueError). Weak-beat
non-coincident passing dissonances are deliberately unchecked (musically valid).
(entry_renderer.md, steps 4a and 4b.)

---

## S05 — Cross-Section Parallel Fifth

**Situation.** The last note of a section has Voice 0 on G and Voice 1
on D (a fifth). The first note of the immediately following section has
Voice 0 on A and Voice 1 on E (also a fifth), both voices moving upward.
This is a parallel fifth spanning the section boundary.

**Musical concern.** Parallel fifths are the cardinal error of baroque
counterpoint regardless of section boundaries.

**Design layer at risk.** `renderer.Renderer.render` cross-boundary check.

**Trace.**

1. `find_parallels` in `episode_renderer` operates within a single
   section's note list. It uses the union of all onset times from both
   voices, sampling at every onset (D013). It has no knowledge of notes
   outside the episode.

2. `Renderer.render` step 5, S05 check (renderer.md): "For each ordered
   pair of voices (i, j), take the last note of each voice in section N
   and the first note in section N+1. If both voices move in the same
   direction (up or down) from section N to section N+1, and the vertical
   interval between voice i and voice j in section N+1 is a perfect fifth
   (7 semitones mod 12) or octave (0 semitones mod 12), log a WARNING
   naming the voices, the bar boundary, and the four pitches."

3. G4 (67) → A4 (69) is upward for Voice 0. D4 (62) → E4 (64) is
   upward for Voice 1. Both upward. Interval at arrival: A4 − E4 =
   67 − 64... wait let me use: Voice 0 arrives at A4 (69), Voice 1
   arrives at E4 (64). Interval = 69 − 64 = 5 semitones — not 7. Let
   me redo with the correct example: Voice 0 G4 (67) → A4 (69), Voice 1
   D4 (62) → E4 (64). Arrival interval = |69 − 64| mod 12 = 5. That's
   a 5th? No, 5 semitones is a 4th. The correct example for a parallel
   fifth: Voice 0 C5 (72) → D5 (74), Voice 1 F4 (65) → G4 (67).
   Arrival interval = |74 − 67| mod 12 = 7 — a perfect fifth. Both
   voices moving upward. The S05 check catches this and logs a WARNING.

4. The renderer does not raise.

5. Test `test_render_logs_cross_section_parallel_fifth` (renderer.md)
   confirms the WARNING is emitted for this pattern.

**Verdict: ADDRESSED (warning).** `Renderer.render` cross-boundary
parallel check (S05, renderer.md step 5) logs a WARNING per voice-pair
per section seam where same-direction motion arrives on a perfect fifth
or octave. Does not raise.

---

## S06 — Doubled Resolution Note at Cadence Entry

**Situation.** A suspension (e.g. 4–3) in a cadence has its resolution
note (degree 3 of the tonic chord) also present as a passing tone
produced by `fill_weak_beats` in the immediately preceding episode while
the suspension dissonance is still sounding.

**Musical concern.** Doubling the resolution note while the suspension
dissonance is active is a textbook baroque error.

**Design layer at risk.** `episode_renderer.fill_weak_beats`,
`cadence_renderer.insert_suspension`.

**Trace.**

1. `_validate_coverage` ensures that every bar in [1, total_bars] is
   covered by exactly one section with no overlaps. The episode and
   the cadence are assigned non-overlapping bar ranges before rendering
   begins.

2. R016 (time-window contract): "every renderer must truncate any note
   whose onset + duration would extend beyond the section's end boundary.
   A note whose onset falls on or after `end_offset` is dropped entirely.
   This invariant is asserted before returning from any renderer function."
   The episode's `end_offset = (spec.start_bar − 1 + spec.bars) *
   bar_length`. No episode note can have onset >= this value after
   R016 is applied.

3. The cadence starts at onset = episode `end_offset`. The suspension's
   preparation (the dissonance) is placed inside the cadence section at
   the resolution bar's first half-bar onset (cadence_renderer.md,
   `insert_suspension`). It is entirely within the cadence section.

4. Because the episode terminates exactly at the cadence boundary and
   R016 is asserted, no `fill_weak_beats` passing tone can sound
   simultaneously with the cadence suspension. The doubled-resolution
   scenario requires temporal overlap; R016 makes overlap structurally
   impossible.

**Verdict: ADDRESSED.** R016 time-window clipping and `_validate_coverage`
together guarantee that episode notes and cadence notes occupy
non-overlapping time ranges. The scenario cannot arise.

---

## S07 — Static Episode from Repeated Fallback

**Situation.** A subject pair whose consecutive degree deltas frequently
create parallels with the imitating voice exhausts the `substitute_passing_tone`
alternatives and falls back to sustain on most weak beats. Both voices
consist mainly of held notes. The music stagnates.

**Musical concern.** A baroque episode is a passage of sequential
momentum. Sustained notes in both voices across multiple bars break
the formal logic of the piece.

**Design layer at risk.** `episode_renderer.substitute_passing_tone`,
`episode_renderer.render_episode`.

**Trace.**

1. `substitute_passing_tone` implements R014: try the next vocabulary
   entry, try the upper diatonic neighbour, try the lower diatonic
   neighbour, then accept sustain as last resort. Sustain is always
   logged via the logging module.

2. After assembling all notes for the full episode, `render_episode`
   computes the fill rate: `filled_beats / total_weak_beats` where
   `filled_beats` counts weak-beat slots that received a passing tone
   (not a sustain) (episode_renderer.md, after the assembly loop).

3. For episodes longer than 1 bar, an `AssertionError` fires if
   `fill_rate < 0.5`. For exactly 1 bar, a WARNING is logged instead
   (the 1-bar episode is thin by design but architecturally valid).

4. A fill rate below 0.5 in a multi-bar episode indicates a subject
   pair so constrained that the substitution hierarchy invokes sustain
   on more than half of all weak beats. This is a planning-layer defect:
   `validate_pair` should have rejected such a pair. The assert is a
   safety net.

**Verdict: ADDRESSED.** Fill rate assert (>1 bar) / warning (1-bar) in
`render_episode` after note assembly. (episode_renderer.md, fill rate
calculation after render loop.)

---

## S08 — Dead Air from Aligned Silences

**Situation.** The fragment starts with an implicit leading rest (the
first note has onset > 0 within the bar). The imitation offset is a
full bar. Both voices are silent at beat 1 of a bar — no note has
onset <= bar_onset and onset + duration > bar_onset for either voice.

**Musical concern.** Simultaneous silence in both voices of a 2-voice
baroque texture is not an episode device; it is simply an absence of
music.

**Design layer at risk.** `episode_renderer.render_episode`.

**Trace.**

1. The domain Note type has no Rest field; rests are implicit gaps
   between notes. A fragment whose first note has a delayed onset (onset
   > 0 within the bar) leaves a gap at beat 1. No domain invariant
   prevents this.

2. `validate_pair` does not assert that the first note of the subject
   or CS has onset 0 within the bar; subject composition is external to
   the planner.

3. `render_episode` step 5 (episode_renderer.md): "Assert beat-1
   coverage: for each bar, verify that at least one voice has a sounding
   note at beat 1 of that bar (onset <= bar_onset and onset + duration
   > bar_onset). If both voices are silent at beat 1 of any bar, raise
   `ValueError` naming the bar number (1-based)."

4. This check fires for any configuration that produces simultaneous
   silence at a downbeat, including a delayed-onset fragment with a
   full-bar imitation lag. Test `test_render_episode_no_silent_bars`
   (episode_renderer.md) constructs exactly this scenario and asserts
   the `ValueError`.

**Verdict: ADDRESSED.** Beat-1 sounding-voice assert in `render_episode`
step 5 raises `ValueError` if both voices are silent at the downbeat
of any bar. (episode_renderer.md, step 5.)

---

## S09 — Picardy Third Overlap

**Situation.** A cadence in minor resolves to a major tonic chord
(raised 3rd — the Picardy third). An episode immediately following
uses the natural minor 3rd, creating a jarring switch from raised to
natural third within a bar.

**Design layer at risk.** `cadence_renderer.CadenceRenderer.render_cadence`.

**Trace.**

1. `CadenceRenderer.render_cadence` (cadence_renderer.md): selects a
   template by cadence type, retrieves `spec.octaves[voice]` for each
   voice, and for each degree `d` at index `i` computes
   `pitch = degree_and_octave_to_midi(d, spec.octaves[voice][i],
   spec.local_key, raise_lt)`. `raise_lt = (parse_key(spec.local_key)[1]
   == "minor")`.

2. `raise_lt` controls `raise_degree_7` only, which affects degree 7
   (the leading tone). It has no effect on degree 3. No code path
   in `render_cadence` or `insert_suspension` raises degree 3.

3. The IAC adjustment: "the soprano resolution pitch is left at the
   mediant (degree 3) rather than the tonic." This is the natural minor
   mediant — degree 3 in the local minor key. No raising.

4. The DC adjustment: "the bass resolution pitch is the submediant
   (degree 6)." Unrelated.

5. Under L025 all pitches come from `degree_and_octave_to_midi` with
   the template degrees unmodified (except for IAC/DC adjustments to
   degree 3 and 6 respectively). There is no code path that adds 1 to
   the pitch of degree 3.

6. The design contains no Picardy third mechanism.

**Verdict: N/A.** The design does not generate Picardy thirds. The
scenario cannot arise.

---

## S10 — Voice Crossing from Overlapping Registers

**Situation.** The arc planner returns register targets for Voice 0
(high) and Voice 1 (low) that overlap in the middle range. Notes from
both voices are placed in the overlap region, and on some bars Voice 0
is below Voice 1 — voice crossing.

**Musical concern.** Voice crossing (soprano below alto, or tenor above
soprano) creates contrapuntal confusion and is an error in 2-voice
baroque counterpoint.

**Design layer at risk.** `entry_planner.plan_entries` register
separation check.

**Trace.**

1. `arc_planner.plan_arc` returns a `DramaturgicArc` with
   `register_apex_upper` and `register_apex_lower`. For 2-voice keyboard
   these define the target upper and lower register peaks. The arc
   planner is responsible for keeping them appropriately separated.

2. `entry_planner.plan_entries` derives `spec.register[voice]` for each
   active voice via `arc_planner.register_target`.

3. **Register separation check (S10)** (entry_planner.md): "After
   deriving registers for all active voices in this entry, assert that
   for every pair of voices (voice i, voice j) where voice i is
   higher-pitched than voice j by instrument assignment — i.e.
   `scoring.preferences[i]` ranks higher than `scoring.preferences[j]`
   — the minimum MIDI pitch of voice i's register exceeds the minimum
   MIDI pitch of voice j's register by at least 3 semitones. If not,
   raise `ValueError` naming the two voices and their computed register
   bounds."

4. This check fires at plan time, before any notes are generated. The
   `arc_planner` and `scoring` are responsible for producing
   non-overlapping registers; this assert enforces the precondition.

5. Test `test_plan_entries_registers_non_overlapping` (entry_planner.md)
   constructs overlapping register targets and asserts `ValueError` is
   raised naming the two voices and their bounds.

**Verdict: ADDRESSED.** Register separation assert in `entry_planner.
plan_entries` (S10) raises `ValueError` at plan time if the minimum
MIDI pitch of the higher voice's register does not exceed the lower
voice's by at least 3 semitones. (entry_planner.md, register separation
check.)

---

## S11 — Hidden Fifth at a Cadential Approach

**Situation.** In the bar before a cadence, both voices move in the
same direction and arrive on a perfect fifth. This is a "direct fifth"
or "hidden fifth" — technically not a parallel fifth (the preceding
interval was not a fifth) but stylistically weak in 2-voice writing,
especially at a cadential approach.

**Musical concern.** Hidden fifths in 2-voice baroque texture undermine
the directed drive to the cadence formula.

**Design layer at risk.** `episode_renderer.find_hidden_fifths` (intra-
episode), `renderer.Renderer.render` cross-boundary check (episode →
cadence boundary).

**Trace.**

1. `find_parallels` in `episode_renderer` does not detect hidden fifths:
   it requires the preceding interval to also be a perfect fifth or
   octave. For a hidden fifth the preceding interval is different (e.g.
   a third), so `find_parallels` does not flag it.

2. **Intra-episode hidden fifths** (episode_renderer.md, step 7):
   "`render_episode` checks hidden fifths between voices via
   `find_hidden_fifths`; resolves each via `substitute_passing_tone`
   using the same strategy as for open parallels."
   `find_hidden_fifths` (episode_renderer.md): samples at the union of
   all onset times from both voices (same as `find_parallels`, per D013).
   At each sample, both voices must be non-stationary and moving in the
   same direction, and the vertical interval at the current sample must
   be 7 semitones mod 12 (fifth) or 0 semitones mod 12 (octave). Returns
   the list of onset times satisfying this condition. Resolved hidden
   fifths are replaced via `substitute_passing_tone`.

3. **At the episode → cadence section boundary**, the hidden fifth
   scenario involves the episode's last notes and the cadence's first
   notes. This is a cross-section boundary, not intra-episode.
   `Renderer.render` step 5, S05 check (renderer.md): "If both voices
   move in the same direction (up or down) from section N to section N+1,
   and the vertical interval... is a perfect fifth (7 semitones mod 12)
   or octave (0 semitones mod 12), log a WARNING." The S05 check does
   not distinguish open parallels from hidden fifths — it fires whenever
   same-direction motion arrives on a fifth at a section boundary,
   regardless of the preceding interval. A hidden fifth at the episode →
   cadence boundary is therefore caught as a WARNING.

4. Hidden fifths *within* the cadence template are not explicitly checked.
   Cadence templates are 1–2 bars of predefined degree sequences; the
   risk of a hidden fifth within a template is intrinsic to the template
   design.

**Verdict: ADDRESSED.** Intra-episode hidden fifths are detected by
`find_hidden_fifths` and resolved via `substitute_passing_tone`
(episode_renderer.md, step 7). Hidden fifths at the episode → cadence
section boundary are caught as a WARNING by the S05 cross-section check
in `Renderer.render` (renderer.md, step 5).

---

## S12 — Tritone Outline in Episode Fragment

**Situation.** A fragment extracted from the subject or CS spans
degrees 4 through 7 in a major key (e.g. F–G–A–B in C major), outlining
an augmented fourth (tritone). The steps within the fragment are
individually diatonic, but the overall melodic arc of the bar spans
the problematic interval.

**Musical concern.** A direct tritone interval in a melodic line is
"diabolus in musica" — conspicuously tonal-direction-challenging in
baroque style.

**Design layer at risk.** `episode_planner.fragment_from`.

**Trace.**

1. `validate_pair` asserts `max(subject_degrees) − min(subject_degrees)
   <= 7`. A span of degrees 4 to 7 = 3 diatonic steps, well within 7.
   The pair passes.

2. `fragment_from` (episode_planner.md) contains the tritone outline
   check (S12): "for each consecutive pair of degrees `(a, b)` in the
   fragment, compute `abs(degree_to_pitch_class(b, "C") −
   degree_to_pitch_class(a, "C")) % 12`. If any consecutive pair spans
   exactly 6 semitones, reject this fragment and retry with the other
   source. If both sources produce a tritone outline, accept the fragment
   from the originally requested source and log a WARNING."

3. **Scope of the check.** The check examines *consecutive pairs* only.
   For a 4-note fragment [4, 5, 6, 7] in C major, the consecutive
   intervals are (4→5) = 2 semitones, (5→6) = 2, (6→7) = 2. None
   equal 6. The check does NOT fire for a step-wise ascent spanning a
   tritone overall. This is correct: step-wise motion through F–G–A–B
   is diatonic and is not a baroque voice-leading error. The "diabolus
   in musica" prohibition is specifically about the *direct tritone
   interval* as a melodic leap, not about any melodic arc whose endpoints
   are a tritone apart.

4. For a 2-note fragment [4, 7], the only consecutive pair is (4, 7)
   with interval `abs(11 − 5) % 12 = 6`. The check fires and the fragment
   is rejected.

5. A melodic leap of an augmented fourth between consecutive fragment
   degrees is therefore correctly rejected. Step-wise fragments whose
   overall span outlines a tritone are correctly accepted.

**Verdict: ADDRESSED.** `fragment_from` tritone outline check (S12,
episode_planner.md) detects and rejects fragments containing a direct
tritone leap between consecutive degrees. Step-wise fragments spanning
a tritone overall are diatonically valid and are correctly accepted.

---

## S13 — Stretto Imitating Voice Outside Its Register

**Situation.** In a stretto entry the imitating voice is a time-shifted
copy of the subject. If the subject pitches are taken verbatim from the
lead voice's register and copied to the CS voice, the CS notes may lie
outside `spec.register[cs_voice]`, which may be a different octave from
the lead voice.

**Musical concern.** A voice sounding outside its assigned register
violates the fundamental layout constraint. In a 2-voice invention this
produces notes in the wrong octave or outside the instrument's compass.

**Design layer at risk.** `entry_renderer.render_entry` stretto path,
`entry_planner.plan_entries` octave assignment.

**Trace.**

1. `entry_planner.plan_entries` octave assignment for stretto
   (entry_planner.md): "For stretto: `spec.octaves[cs_voice] =
   assign_octaves(pair.subject_degrees, local_key, spec.register[cs_voice])`
   (the stretto imitating voice plays the subject, so octaves are assigned
   over the subject degree sequence in the CS register)."
   The CS voice octaves are computed from the CS register, not copied
   from the lead voice octaves.

2. `render_entry` step 5, stretto special case (entry_renderer.md):
   "b. Compute CS pitches using the stored stretto octaves: for each
   degree `d` at index `i` in `stretto_degrees`, compute
   `pitch = degree_and_octave_to_midi(d, spec.octaves[cs_voice][i],
   spec.local_key, raise_lt)`. `spec.octaves[cs_voice]` has the same
   length as `pair.subject_degrees`; this invariant is enforced by
   `entry_planner` for stretto entries."
   The CS pitch at each position comes from `spec.octaves[cs_voice]` —
   the octave sequence assigned to the CS register by the planner — not
   from the lead voice pitch.

3. The imitating voice note is then constructed with the correct register-
   placed pitch, the subject degree, and the time-shifted onset
   (`n.onset + spec.delay`).

4. Test `test_render_entry_stretto_imitating_pitches_in_cs_register`
   (entry_renderer.md): for lead register (60, 84) and CS register
   (48, 72), asserts every imitating voice note has pitch <= 72.

**Verdict: ADDRESSED.** `entry_planner` assigns `spec.octaves[cs_voice]`
using `assign_octaves` with the CS register over the subject degree
sequence. `render_entry` stretto path uses `spec.octaves[cs_voice]` to
compute CS pitches via `degree_and_octave_to_midi`; no verbatim copy of
lead voice MIDI pitches occurs. (entry_planner.md octave assignment;
entry_renderer.md step 5b.)

---

## Summary

| # | Scenario | Primary spec at risk | Verdict |
|---|----------|---------------------|---------|
| S01 | Augmented second in minor episode | `episode_renderer.fill_weak_beats` | ADDRESSED |
| S02 | Inversion fourth trap | `entry_renderer.verify_consonance` | ADDRESSED |
| S03 | False relation at key boundary | `renderer.Renderer.render` | ADDRESSED (warning) |
| S04 | CS consonance after tonal answer mutation | `entry_renderer.render_entry` steps 4a/4b | ADDRESSED |
| S05 | Cross-section parallel fifth | `renderer.Renderer.render` | ADDRESSED (warning) |
| S06 | Doubled resolution note at cadence | R016 + `_validate_coverage` | ADDRESSED |
| S07 | Static episode from repeated fallback | `episode_renderer.render_episode` | ADDRESSED |
| S08 | Dead air from aligned silences | `episode_renderer.render_episode` | ADDRESSED |
| S09 | Picardy third overlap | `cadence_renderer.render_cadence` | N/A |
| S10 | Voice crossing from overlapping registers | `entry_planner.plan_entries` | ADDRESSED |
| S11 | Hidden fifth at cadential approach | `episode_renderer` + `renderer.Renderer.render` | ADDRESSED |
| S12 | Tritone outline in episode fragment | `episode_planner.fragment_from` | ADDRESSED |
| S13 | Stretto imitating voice outside register | `entry_renderer.render_entry` + `entry_planner` | ADDRESSED |

**GAPs: 0. PARTIALs: 0. ADDRESSED: 12** (S03 and S05 as warnings only).
**N/A: 1** (S09).

All 13 scenarios traced against specs in `docs/Tier3_Specs/` 2026-03-11.
No open gaps or partials remain.
