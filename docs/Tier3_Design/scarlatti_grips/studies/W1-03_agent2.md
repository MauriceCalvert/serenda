> Historical record (G3d input study): it reads the code as it stood on 2026-10-09, before the grips landed. Its code facts are that day's; the built design is `../design.md`. Since then: a grip tone is marked by `Note.grip` (src/common/domain_note.py), and `theory.voice_line._line_note` (formerly `_chord_head`) reads a grip group's unmarked member as the line; the harpsichord hand span is 12 (operator ruling 2026-10-09, data/instruments/harpsichord.yaml); the toccata's two-part struck support (its chord members in `planner/support_plan.py` / `realizer/realize_support.py`) was deleted on 2026-10-09; and the genre `scarlatti` was renamed `essercizio` on 2026-10-11 (data/genres/essercizio.yaml). Names and paths below are corrected where a reader would follow them; the analysis is left as written.

===== summary
VERDICT for the writers/engraver/publisher slice: the stated wall is narrower than the brief assumes. Only CORPUS analysis is held to one note per voice: `analysis/proof/corpus_check._assert_voices_monophonic` asserts it. The COMPOSED surface already carries same-voice chords as SIBLING Notes that share (onset, voice, duration), with the LOWEST as head. Three producers make them today: the duetto's Device D (episode/pseudo_third.py), the toccata's struck support (deleted 2026-10-09; realizer/realize_support.py + planner/support_plan.py, capped by Instrument.max_simultaneous = 3 for each harpsichord hand) and the prelude's close_pac (notation_output.md S3.10; no `close_pac` exists in src/, prelude_planner.md). Every writer already handles that form.
- The .note writer writes one row per event, so a chord is several rows sharing offset, duration and track.
- The .mid writer writes one note_on/note_off pair per event on channel = voice.
- The engraver groups chords (chord_group.py), giving LilyPond `<...>` and MusicXML `<chord/>`.
- Humanisation strikes each chord as one gesture (chords.snap_chord_onsets).
- The playability guard and the written-rest test are already chord-aware.
- Temperament is tuned into the patch precisely so that a hand's double-stop is in tune.

So in this slice `Note.chord` needs no new writer machinery, only ONE pure expansion function used at two places.
- In `driver_outputs._score_render_events`, before `note_events` and before `realise_ornaments`.
- In `output.engrave.engrave_score`, before `build_score_source`. The annotation keeps the unexpanded line Notes.

The function turns the line Note plus each chord tone into sibling Notes that copy the line's onset, duration, voice and local_key, take the tone's own pitch and degree, and carry no ornament. With an empty chord it returns its input unchanged, so every chordless genre stays byte-identical. The publisher engraves through engrave_score (score_pdf.engrave_ly), so it is covered by the same seam.

HARD REQUIREMENT on the field's shape: `chord: tuple[int, ...]` (pitches only) cannot be engraved. `spell_voice` asserts a degree (1-7) and a local_key on every note (score_source.py:146-152, spelling.py:92-101), and `NotatedNote` asserts degree on every sounding note. Re-deriving the degree from the pitch in the writer is exactly what finding 0179 and L017 forbid. Make it something like `chord: tuple[ChordTone(pitch, degree), ...]`, minted by the planner with the same L025 computation as the line, with local_key shared with the line note.

The shared chord path has defects that Scarlatti's density of chords (15% of right-hand onsets, 18% of left-hand onsets) would expose. Fix them in the same change.
1. **Member accidentals (LilyPond).** `ly_note_tokens.note_token` prints the HEAD's accidental glyph on every member and never the member's own. Automatic accidentals are disabled (ly_score_frame.VOICE_PREAMBLE), so a chromatic member such as a raised leading tone over an unaltered head loses its sharp, and an unaltered member under an altered head gets a forced natural. This is a live bug for the toccata's chords too, and no test covers it.
2. **Stem direction (A2).** `stem_assign._solo` and `_group_direction` read only the head. Spec S3.10 says the member farthest from the middle line decides. `_opposed` compares the head against the other voice's top, while the layout check's REJECT 2 compares chord tops, so a chord that straddles the other hand on a shared staff can make engraving refuse the score.
3. **Chords split across staves (A1).** The excursion code decides each note's side on its own, so at the edge of an excursion a chord can be split: head on one staff, member on the other. MusicXML then writes `<chord/>` with a different `<staff>`, LilyPond keeps the whole chord on the head's staff, the shared-voice slot logic misfires, and the flicker check can refuse the score.
4. **Humanisation reads chord tones as melodic neighbours.** The melodic analysis, the motor offsets and the notes inégales pairing walk each voice in onset order, so they misread the LINE. The baroque style turns inégales on at 1.5. Recommended fix: carry chord tones through the humanise sidecar on their line note, humanise the line only, then give each chord tone the line's humanised onset, duration and velocity.
5. **Consort played length.** `exordium_played_length._performed_note` phrases only the LAST member of each co-onset group. The other members keep their humanised length and velocity, so a chord releases unevenly.
6. **Trills on chords.** A trill on a chorded note gives a held chord tone under 32nd-note trill notes. Humanisation's input guard (`assert_performable`) then refuses it. `ornament_realise._trill` also builds new Notes with `Note(...)`, which would silently drop the field.

Rolled or not: the chord is struck at one onset (snap_chord_onsets; the 'one struck gesture' of duetto_genre S3.3a). The scarlatti consort's harpsichord mix uses the vcsl target, which does not roll. The only rolling target (pianoteq_harpsichord, 12 ms) groups three or more attacks ACROSS voices, so switching it on would also move other genres' output.

.note format: a chord stays as extra rows with the same offset, track and duration. This is the existing form and the corpus convention, so no new column is needed and every other genre is byte-identical. Adding a column to mark the line note would change the header row of every genre.

Docs that already disagree with the code: Tier5_Guides/humanisation.md:37 says 'the composed voices are monophonic', and notation_output.md S3.10's stem rule does not match stem_assign. Nothing was run; this is read-only work.

===== precedents
LIVE SAME-VOICE CHORDS ON THE COMPOSED SURFACE, AS SIBLING NOTES. Each is several Notes sharing (onset, voice, duration), with the LOWEST pitch as head.
(1) Duetto Device D, the pseudo-third. src/episode/pseudo_third.py (module docstring, Note built at line 181) doubles the leader a diatonic tenth above, in its own hand: 'a double-stop in the leader's hand, engraved as a chord (output.chord_group) and read by the piece checker ... as its head'. Member degree comes from `_pl_to_midi`, its pitch from `spell_lines`.
(2) Toccata struck support (deleted 2026-10-09). src/realizer/realize_support.py (docstring and line 97) and src/planner/support_plan.py (chord_members, capped at the hand's max_simultaneous; harpsichord hands = 3 in data/instruments/harpsichord.yaml). 'The struck members share the bass's onset and length, in the bass's voice: a chord, which the checker reads by its head and the engraver groups'. Member degree = `degree_in_key(pitch, local_key)`.
(3) Prelude close_pac (no such code in src/; prelude_planner.md) and the held/pedal textures. docs/Tier4_Specs/notation_output.md S3.10 says they put simultaneous pitches in ONE voice by construction.

THE DOWNSTREAM CHAIN THEY ALREADY RUN THROUGH:
- theory/voice_line.py `_line_note` (then `_chord_head`)/`voice_lines` (head = lowest unless a grip marks the line; asserts equal durations).
- checker/piece_checker_timeline.py.
- output/chord_group.py `group_chords` (A0: head = lowest; asserts equal duration and distinct midi), then staff_layout passes A1-A5 via member_of. LilyPond `<...>dur` comes from ly_voice._chord_members + ly_note_tokens.note_token. MusicXML `<chord/>` is the first child, and the member does not advance the cursor (mx_note.build_note:97-98, mx_measure.voice_run:118). rest_fill._voice_cover dedupes the coinciding spans. layout_check_rules.check_chord_grouping is REJECT 11.
- humanisation/chords.py `snap_chord_onsets` re-unites member onsets on the head before articulation. humanisation/performable.py `_overruns` measures co-onset notes against the next strictly-later onset. engine._written_rest_follows reads 'a chord's longest member'. articulation._available_time skips co-onset successors.
- exordium/exordium_played_length.py: `inter <= 0` returns the event unchanged ('a chord member: its partner phrases the attack').
- exordium/exordium_perf.py `_apply_chord_roll` (perf-render P4; no shipped mix uses a rolling target).
- publisher/temperament.py: temperament moved from pitch bend into the patch (#0469) precisely so that 'a keyboard hand's double-stop, the duetto's pseudo-third voice' are both in tune.
- publisher/video_beatmap.py pairs notes by (channel, pitch, order) 'so the pairing never reads the order of a chord'.

The '1 voice = monophonic' assert the brief calls the wall is analysis/proof/corpus_check._assert_voices_monophonic. It governs CORPUS movements only.

ORNAMENTS: Note.ornament is planner-owned. The engravers print the sign (ly_note_tokens.note_token, mx_note._notations). The .note writer ignores it. The .mid writers sound it through output/ornament_realise.realise_ornaments, a deterministic upper-auxiliary trill in 32nds. That is the field-precedent the brief names.

ARPEGGIOS are not a simultaneity precedent: counterpoint/arpeggiate.py breaks the triad across successive onsets of one monophonic voice.

===== risks
1. **The new field duplicates an existing representation (L017).** The surface already represents a chord as sibling Notes. Adding Note.chord creates a second way to say the same thing, and the two can drift. What the field genuinely adds is LINE IDENTITY. The sibling convention takes the LOWEST member as head, which would make every head-reader (theory.voice_line for the checker and the artefact detector, snap_chord_onsets) read the chord tone UNDER a right-hand melody as the line. A narrower alternative: a boolean on the sibling Note marking it a chord tone, with head = the unflagged note. The parent should weigh this against the field.
2. **Byte-identity versus fixing the shared chord path.** Duetto (Device D), toccata (struck support) and prelude (close_pac) already emit same-voice chords through these writers. Correcting any of the following moves their .ly/.mxl/.human.mid bytes: LilyPond member accidentals, chord-aware stems, keeping a chord on one staff, phrasing every member in the played-length pass, line-aware humanisation walks. The member-accidental fix is a bug fix for the released toccata pieces (missing sharps in the PDF). The alternative is to gate the new behaviour on Note.chord provenance, which needs a marker the NoteEvent/NotatedNote layers do not carry.
3. **Silent loss of chord tones.** Any producer or pass that rebuilds a Note with `Note(...)` instead of `dataclasses.replace` drops the field silently. In this slice that is ornament_realise._trill (line 49); upstream there will be more. Assert in the expansion that a chorded note reaches the writers intact, and refuse an ornament on a chorded note.
4. **Chord tones need their own degree.** Pitch alone cannot be spelled: spell_voice and NotatedNote assert degree, and finding 0179 forbids re-deriving it in the writer. The planner must mint each tone's degree with the same L025 computation as the line.
5. **Unison chord tones are refused.** A chord tone at the line's own pitch is refused by chord_group (duplicate midi) and by humanisation._assert_distinct. The planner must never emit one.
6. **Annotation must read line Notes only.** If engrave_score expanded the notes before build_annotation, the artefact detector would read the lowest right-hand chord tone as the line.
7. **Humanisation would misread the line if it sees chord tones as notes.** If chord tones reach humanisation as plain co-onset notes, they become melodic neighbours of the line note. Inégales (on at 1.5 in the baroque style, threshold an eighth), the motor offsets and the leap/peak contexts would all shape the LINE wrongly. This is a cause recurring on every chorded note, not a one-seed flaw.
8. **The .note file does not mark the line note.** Anything that re-reads .note and collapses chords to the lowest head (the checker CLI, tools that read it back) will treat a right-hand chord tone as the line. That is outside this slice, but the format cannot fix it without adding a column, which would break byte-identity for every genre.
9. **Rolling chords would move other genres.** The only rolling target groups three or more attacks across voices, so enabling it for Scarlatti would also roll every three-voice vertical of other genres on that target.
10. **Doc drift already exists.** humanisation.md:37 says 'composed voices are monophonic'. notation_output.md S3.10 states a stem rule that stem_assign does not implement. Both must be updated in the same commit as any fix.
11. **Nothing was run (read-only).** The LilyPond member-accidental and staff-split defects are read from code, with no reproduction. A fixture with a chromatic member over an unaltered head, and one with a chord straddling the split at the edge of an excursion, would confirm them (E-law: validators need reject fixtures).

===== consumers
[
 {
  "path": "src/driver_outputs.py",
  "symbol": "_score_render_events",
  "line": 82,
  "role": "Builds the writers' event streams one-to-one from Notes: note_events at lines 99-107 for the .note, performed_notes = realise_ornaments at line 109, and score_events at lines 112-120 for the .mid. Each event gets pitch = n.pitch and channel = n.voice.",
  "classification": "must_change",
  "chord_impact": "With Note.chord carried but not expanded, chord tones never reach the .note, the .mid or the humanise sidecar. The piece sounds and reads as one note per hand, which is the operator's complaint left unfixed.",
  "proposed_handling": "Call one pure expand_chords(notes) here. It returns the line Note plus one sibling Note per ChordTone, copying the line's onset, duration, voice and local_key, with the tone's own pitch and degree and ornament=None. Run it before building note_events and before realise_ornaments. It is the identity on an empty chord, so chordless genres stay byte-identical. For the humanise path see build_humanise_sidecar: either expand before the sidecar and make humanisation line-aware, or carry the chord on the sidecar note and expand after humanise."
 },
 {
  "path": "src/output/engrave.py",
  "symbol": "engrave_score",
  "line": 90,
  "role": "The one engraving entry: build_score_source, resolve_layout, check_layout, write_musicxml and write_lilypond. Also build_annotation(notes=notes) at line 167. The publisher reaches it through score_pdf.engrave_ly.",
  "classification": "must_change",
  "chord_impact": "Without expansion the score shows only line notes. If the expanded notes reached build_annotation, the artefact detector, which reads voice lines with head = lowest, would take a right-hand chord tone for the line.",
  "proposed_handling": "Pass expand_chords(notes) to build_score_source. Keep the unexpanded line notes for build_annotation and assert_annotation_valid."
 },
 {
  "path": "src/exordium/exordium_buildmid.py",
  "symbol": "_write_note",
  "line": 286,
  "role": "The .note writer. One CSV row offset,midi,duration,track,bar,beat,pitch per event, sorted by (onset, -pitch), ASCII.",
  "classification": "unaffected",
  "chord_impact": "None once fed expanded events. A chord is several rows sharing offset, duration and track, the corpus .note convention and how the duetto and toccata double-stops are written today.",
  "proposed_handling": "No change. This is the backward-compatible representation: extra rows, no new column. Every chordless genre writes identical bytes. Do NOT add a column marking the line note, because the header row would change for every genre."
 },
 {
  "path": "src/exordium/exordium_buildmid.py",
  "symbol": "_build_channel_track",
  "line": 33,
  "role": "The .mid and .human.mid writer. One note_on/note_off pair per event on channel = voice, sorted by (tick, kind) with note_off before note_on at a tick.",
  "classification": "unaffected",
  "chord_impact": "None once fed expanded events. MIDI is polyphonic per channel, and temperament is tuned into the patch (#0469) so simultaneous notes on one channel are each in tune.",
  "proposed_handling": "No change. A chord tone is one more note_on/note_off pair at the same ticks on the hand's channel."
 },
 {
  "path": "src/output/ornament_realise.py",
  "symbol": "realise_ornaments / _trill",
  "line": 59,
  "role": "Expands a trill sign into alternating 32nd-note Notes for the .mid renders. _trill builds fresh Note(...) objects at line 49.",
  "classification": "must_change",
  "chord_impact": "A fresh Note(...) silently drops Note.chord. If the chord tones were expanded first, a held chord tone sits under the 32nd trill notes. That is a same-voice overlap, and humanisation's input guard (assert_performable) refuses the piece.",
  "proposed_handling": "Assert that a note with an ornament carries no chord tones. The planner owns both fields, so it never puts a trill on a chorded note. The alternative, defining a trill over held chord tones, would also need the playability guard to accept a sustained tone under a moving line in one voice."
 },
 {
  "path": "src/driver_sidecar.py",
  "symbol": "build_humanise_sidecar",
  "line": 114,
  "role": "Flattens the performed Notes to {pitch, onset, duration, voice} for the humanisation replay. Written to .humanise.json only for the lab.",
  "classification": "must_change",
  "chord_impact": "Pitch only, so chord tones are lost unless expanded first. If expanded first, the humanisation models read them as melodic neighbours of the line.",
  "proposed_handling": "Recommended: give each sidecar note an optional 'chord' list of pitches, present only when non-empty, so chordless sidecars stay byte-identical. Humanise the line only. In humanise_events_and_articulation_from_sidecar (line 172), give each chord tone the line note's humanised onset, duration and velocity, so the chord is one struck gesture by construction."
 },
 {
  "path": "src/humanisation/analysis_melodic_voice.py",
  "symbol": "analyze_melodic",
  "line": 23,
  "role": "Walks each voice in onset order to derive interval_from_previous, leap, peak, trough and contour. These feed the timing, articulation labels and dynamics.",
  "classification": "must_change",
  "chord_impact": "Co-onset chord tones become 'previous' and 'next' of the line note. A third or sixth under a melody reads as a leap or peak on every chorded onset, so the line's own articulation and agogic shaping change.",
  "proposed_handling": "Humanise the line only, as under build_humanise_sidecar. If chord tones are expanded before humanisation, walk one note per onset (the line) and give chord tones their line note's context."
 },
 {
  "path": "src/humanisation/timing_inegales.py",
  "symbol": "_inegales",
  "line": 45,
  "role": "Pairs consecutive notes of a voice for the long-short swing. The baroque style has notes_inegales_ratio 1.5 and threshold 1/8.",
  "classification": "must_change",
  "chord_impact": "It pairs a chord's member with the next chord's head and swings them individually. The members of one chord then get different durations, and snap_chord_onsets realigns onsets but not durations.",
  "proposed_handling": "Pair along the line only; chord tones follow their line note. The line-only humanisation handles this."
 },
 {
  "path": "src/humanisation/timing_offsets.py",
  "symbol": "_motor_offsets",
  "line": 148,
  "role": "Per-voice 'previous pitch' walk; intervals over an octave add delay, repeats rush.",
  "classification": "must_change",
  "chord_impact": "A chord sibling becomes the previous pitch. An octave dyad followed by a leap from its top member makes spurious motor delays and repeat-rushes on the line.",
  "proposed_handling": "Line-only walk, as above."
 },
 {
  "path": "src/humanisation/chords.py",
  "symbol": "snap_chord_onsets",
  "line": 16,
  "role": "Re-unites co-onset same-voice notes onto the head's shaped onset before articulation: one struck gesture.",
  "classification": "must_audit",
  "chord_impact": "The head is the LOWEST pitch, so a right-hand chord adopts the timing of the chord tone under the melody, not the melody's.",
  "proposed_handling": "With line-only humanisation and chord tones copying their line note, it becomes a no-op for field chords. If expanded chords reach it, snap to the line note, not the lowest. Changing the head rule moves the duetto and toccata bytes."
 },
 {
  "path": "src/humanisation/engine.py",
  "symbol": "_note_articulations",
  "line": 126,
  "role": "One NoteArticulation per performed note, keyed by (voice, humanised onset tick).",
  "classification": "must_audit",
  "chord_impact": "The members of a chord share a tick, so the last member's record overwrites the others. Harmless only while all members share one context.",
  "proposed_handling": "Check that chord members carry identical label, shaping and rest_follows, which holds with line-only humanisation. Otherwise key the record on the line note."
 },
 {
  "path": "src/humanisation/engine.py",
  "symbol": "_written_rest_follows / humanise_with_articulation (assert_performable input/output)",
  "line": 106,
  "role": "Written-rest detection, plus the playability guard on humanisation's input and output.",
  "classification": "unaffected",
  "chord_impact": "Already chord-aware: a chord's longest member, co-onset notes are not successors, and two equal pitches on one tick are refused.",
  "proposed_handling": "None. The one exception is a trill over chord tones, refused upstream in ornament_realise."
 },
 {
  "path": "src/humanisation/articulation.py",
  "symbol": "_available_time",
  "line": 134,
  "role": "Room to the next attack in the voice, which the articulation gate multiplies.",
  "classification": "unaffected",
  "chord_impact": "Already chord-aware: a co-onset successor is skipped and every member measures to the next strictly-later onset.",
  "proposed_handling": "None."
 },
 {
  "path": "src/humanisation/dynamics.py",
  "symbol": "_contour_offsets / _fit_to_window",
  "line": 105,
  "role": "Register-relative velocity per note against the voice's median, then one global fit into the velocity window.",
  "classification": "must_audit",
  "chord_impact": "Chord tones shift each voice's median and the global distribution, so the line's velocities move in chorded pieces, and members of one chord get different velocities. The harpsichord patch ignores velocity (consort note), so this is inaudible for Scarlatti.",
  "proposed_handling": "With line-only humanisation, chord tones take the line note's velocity. Otherwise leave it and log it."
 },
 {
  "path": "src/humanisation/analysis_harmonic.py",
  "symbol": "_is_prepared / _slice_tension",
  "line": 60,
  "role": "Vertical tension per simultaneity, and prepared dissonance read from the voice's previous note.",
  "classification": "must_audit",
  "chord_impact": "Tension correctly includes the chord tones. The 'previous note in voice' can land on a chord tone of the previous chord.",
  "proposed_handling": "With line-only humanisation, compute tension over the expanded set but take the voice predecessor along the line."
 },
 {
  "path": "src/exordium/exordium_played_length.py",
  "symbol": "_performed_note / _apply_played_length",
  "line": 125,
  "role": "Consort played length (inter x fill) and lead/duck velocity per note. 'inter <= 0' leaves a chord member unchanged.",
  "classification": "must_change",
  "chord_impact": "Only the LAST member in sort order is phrased. The other members keep their humanised length and velocity, so a chord's notes release at different times. The harpsichord consort carries records, so this runs for Scarlatti.",
  "proposed_handling": "Phrase every member of a co-onset group alike: inter to the next strictly-later onset, the same fill and the same role velocity. This moves the existing duetto and toccata .human.mid bytes; flag it to the parent."
 },
 {
  "path": "src/exordium/exordium_perf.py",
  "symbol": "_apply_chord_roll",
  "line": 32,
  "role": "Optional end-preserving arpeggiation of three or more attacks at one tick, grouped ACROSS voices, with a top-note velocity lift.",
  "classification": "must_audit",
  "chord_impact": "Inactive for Scarlatti: the harpsichord mix uses the vcsl target, which does not roll. If enabled, a left-hand dyad plus a right-hand note would roll, and so would every three-voice vertical of other genres on that target.",
  "proposed_handling": "Answer to 'same onset or rolled?': same onset. If a roll is ever wanted, base it on chord membership within one voice and give Scarlatti its own target; never switch on pianoteq_harpsichord's cross-voice roll."
 },
 {
  "path": "src/exordium/exordium_ccrender.py",
  "symbol": "_append_keyswitch",
  "line": 58,
  "role": "Arms a keyswitch one tick before each note on a keyswitch dialect.",
  "classification": "must_audit",
  "chord_impact": "Each chord member emits an identical arm at the same tick, which duplicates bytes. Not reached for Scarlatti, whose harpsichord dialect has no keyswitches.",
  "proposed_handling": "Optional: arm once per (channel, tick)."
 },
 {
  "path": "src/exordium/exordium_shape.py",
  "symbol": "shape_for_render (assert_no_stolen_note, velocity floor)",
  "line": 53,
  "role": "Final render-time guard: no re-attack of a pitch that is still sounding, and no velocity below the floor.",
  "classification": "unaffected",
  "chord_impact": "Chords pass. It would only fire if a fill above 1 overlapped a chord tone into the same pitch, and the harpsichord consort's fill is 1.0.",
  "proposed_handling": "None."
 },
 {
  "path": "src/output/score_source.py",
  "symbol": "build_score_source / _split_one / _validate",
  "line": 86,
  "role": "Spells each voice (spell_voice), splits every sound at barlines and beats into tied NotatedNotes, and fills rests.",
  "classification": "must_audit",
  "chord_impact": "If expanded upstream there is nothing to change: chord tones split identically, so ties match. If Note.chord reached it unexpanded, it would engrave only the line.",
  "proposed_handling": "Expand before this function (engrave_score). Each sibling Note must carry degree and local_key, or spell_voice asserts at lines 92-101."
 },
 {
  "path": "src/output/spelling.py",
  "symbol": "spell_voice",
  "line": 68,
  "role": "Fixes each note's letter from (degree, local_key) and its alter from the pitch (finding 0179, L025).",
  "classification": "must_audit",
  "chord_impact": "It needs a degree for every chord tone. Its co-onset handling is already fine (_resolves_up_semitone looks at strictly later onsets).",
  "proposed_handling": "The field must be ChordTone(pitch, degree) with local_key shared with the line. Never derive the degree from the pitch in the writer."
 },
 {
  "path": "src/output/chord_group.py",
  "symbol": "group_chords",
  "line": 13,
  "role": "A0: groups same-(onset, voice) notes; head = lowest, which carries stem, beam and cursor.",
  "classification": "unaffected",
  "chord_impact": "It already groups expanded chords. It asserts equal durations, which hold by construction for Note.chord, and distinct midis, so a chord tone at the line's own pitch is refused.",
  "proposed_handling": "None. The planner must never emit a unison chord tone."
 },
 {
  "path": "src/output/staff_assign.py",
  "symbol": "_grand_staff (with staff_excursion.committed_excursions / _migrating)",
  "line": 101,
  "role": "A1: home staff per voice plus committed excursions, decided from each sounding note's side of the split.",
  "classification": "must_change",
  "chord_impact": "Each member's side is decided on its own, so at an excursion's edge the head can migrate and its member stay home, or the reverse. Then MusicXML writes <chord/> with a different <staff>, LilyPond prints the chord on the head's staff, shared_voice_slots, _shared_staves and vacant_bars see the voice on both staves, and REJECT 1 (flicker) can fire.",
  "proposed_handling": "Decide excursions on heads, or on the chord as a unit, and copy the head's staff and clef onto members via member_of, as A2 and A3 already do. Add a reject fixture for a chord straddling the split."
 },
 {
  "path": "src/output/stem_assign.py",
  "symbol": "_solo / _group_direction / _opposed",
  "line": 60,
  "role": "A2: stem direction. Members copy the head's stem (line 130).",
  "classification": "must_change",
  "chord_impact": "Direction is read from the head alone. notation_output.md S3.10 requires the member farthest from the middle line, so a left-hand octave such as C3+C4 stems up from C3 when C4 is far above. _opposed compares the head's midi with the other voice's top, while layout_check REJECT 2 uses chord tops, so a chord straddling the other hand on a shared staff can be refused.",
  "proposed_handling": "Use head plus members: farthest from the middle in _solo and _group_direction, and the chord's top in _opposed. This moves bytes for the duetto, toccata and prelude chords."
 },
 {
  "path": "src/output/ly_note_tokens.py",
  "symbol": "note_token",
  "line": 49,
  "role": "Emits <p1 p2 ...>dur with the accidental glyph, ornament and tie.",
  "classification": "must_change",
  "chord_impact": "`suffix` comes from the HEAD's tag and is appended to every member (line 57). With autoAccidentals off, a member's own glyph never prints: a raised member over an unaltered head loses its sharp, and an unaltered member under an altered head gets a forced natural. A live bug for existing toccata chords.",
  "proposed_handling": "Pass each member's own LayoutTag and suffix the member from its own tag.accidental and courtesy. The tie (~) and \\trill stay chord-level."
 },
 {
  "path": "src/output/ly_voice.py",
  "symbol": "_chord_members / voice_music",
  "line": 25,
  "role": "Gathers each head's member NotatedNotes and emits one chord event per head; members are skipped as events.",
  "classification": "must_change",
  "chord_impact": "It hands note_token the member notes without their tags, which causes the accidental bug above. It is otherwise correct, beam brackets included.",
  "proposed_handling": "Return member indices (or (note, tag) pairs) so note_token can read each member's tag."
 },
 {
  "path": "src/output/mx_note.py",
  "symbol": "build_note",
  "line": 83,
  "role": "One MusicXML <note>: <chord/> first on a member, then pitch, duration, ties, voice, type, the note's own <accidental>, the copied stem, the staff and beams (members carry none).",
  "classification": "unaffected",
  "chord_impact": "Correct per member as long as A1 keeps the member on its head's staff.",
  "proposed_handling": "None, beyond the staff_assign fix."
 },
 {
  "path": "src/output/mx_measure.py",
  "symbol": "voice_run",
  "line": 77,
  "role": "Writes one voice across a bar; chord members do not advance the cursor.",
  "classification": "unaffected",
  "chord_impact": "Stream order is (onset, voice, midi), so the head precedes its <chord/> members, as MusicXML requires.",
  "proposed_handling": "None."
 },
 {
  "path": "src/output/cross_staff.py",
  "symbol": "flag_cross_staff",
  "line": 26,
  "role": "A4: flags beam groups spanning both staves and sets beam positions from the first and last group notes.",
  "classification": "must_audit",
  "chord_impact": "members_by_group includes chord members, which carry their head's group. So members[-1] can be the top member of the last chord, and the slope is read from it.",
  "proposed_handling": "Skip chord members (member_of) when choosing the first and last group notes."
 },
 {
  "path": "src/output/beam_units.py",
  "symbol": "build_groups",
  "line": 65,
  "role": "Beam grouping over heads; members take their head's group.",
  "classification": "unaffected",
  "chord_impact": "Chord-aware already.",
  "proposed_handling": "None."
 },
 {
  "path": "src/output/beam_assign.py",
  "symbol": "assign_beams",
  "line": 71,
  "role": "Beam levels per head; 'chord members and rests carry none'.",
  "classification": "unaffected",
  "chord_impact": "Chord-aware already.",
  "proposed_handling": "None."
 },
 {
  "path": "src/output/accidental_state.py",
  "symbol": "assign_accidentals",
  "line": 24,
  "role": "A5: glyph per note from the per-(voice, letter, octave) state within the bar.",
  "classification": "unaffected",
  "chord_impact": "Each member is spelled independently, as S3.10 requires. Only the LilyPond token drops the member's glyph.",
  "proposed_handling": "None."
 },
 {
  "path": "src/output/rest_fill.py",
  "symbol": "fill_rests / _voice_cover",
  "line": 64,
  "role": "Rests for every uncovered span per voice.",
  "classification": "unaffected",
  "chord_impact": "Coinciding chord spans are deduped (a set), and partial overlaps are refused.",
  "proposed_handling": "None."
 },
 {
  "path": "src/output/layout_check_rules.py",
  "symbol": "check_staff_and_stem_rules / check_chord_grouping",
  "line": 14,
  "role": "REJECT 1 flicker staff, REJECT 2 shared-staff stem opposition, REJECT 11 ungrouped chord.",
  "classification": "must_audit",
  "chord_impact": "REJECT 1 walks a voice's consecutive sounding notes, members included, so a split chord trips it. REJECT 2 reads chord tops while the assigner reads heads, so they can disagree.",
  "proposed_handling": "Cleared by the staff_assign and stem_assign fixes. Add fixtures for a chord-straddling excursion and a chord crossing on a shared staff."
 },
 {
  "path": "src/output/ly_staves.py",
  "symbol": "shared_voice_slots",
  "line": 43,
  "role": "LilyPond \\voiceOne/\\voiceTwo where two voices render in one (staff, bar) cell.",
  "classification": "must_audit",
  "chord_impact": "A member split onto the other staff marks the voice present there, which opens voice slots LilyPond never uses because the chord renders on the head's staff.",
  "proposed_handling": "Resolved by keeping chords on the head's staff."
 },
 {
  "path": "src/output/staff_layout.py",
  "symbol": "vacant_bars / sounding_shared_cells / resolve_layout",
  "line": 123,
  "role": "Shared projections of tags plus the A0-A5 fold.",
  "classification": "unaffected",
  "chord_impact": "Correct once chords stay on one staff.",
  "proposed_handling": "None."
 },
 {
  "path": "src/output/annotation_ly.py",
  "symbol": "artefact_lyric_lines / span_lyric_lines / band_lyric_lines",
  "line": 87,
  "role": "Analysis overlays as time-anchored \\new Lyrics skips, not attached to notes.",
  "classification": "unaffected",
  "chord_impact": "Time-anchored, so chord tones do not change the alignment.",
  "proposed_handling": "None, provided the annotation is built from line Notes (engrave_score)."
 },
 {
  "path": "src/publisher/score_pdf.py",
  "symbol": "engrave_ly / engrave_pdf",
  "line": 58,
  "role": "The publish engraving of result.notes through output.engrave.engrave_score.",
  "classification": "unaffected",
  "chord_impact": "Gets chords exactly when engrave_score expands them.",
  "proposed_handling": "Put the expansion inside engrave_score, not in driver_outputs, so the publish path is covered too."
 },
 {
  "path": "src/publisher/video_beatmap.py",
  "symbol": "quarter_anchors / assert_same_timeline",
  "line": 89,
  "role": "Pairs .mid and .human.mid notes by (channel, pitch, order); compares the onset sets of the .mid and LilyPond's MIDI.",
  "classification": "unaffected",
  "chord_impact": "Chord-safe by design ('never reads the order of a chord'). The counts match as long as the .mid and .human.mid carry the same chord tones, which they do if both come from the same expansion.",
  "proposed_handling": "None. Both renders must expand identically (score_events and the humanised events)."
 },
 {
  "path": "src/publisher/temperament.py",
  "symbol": "Temperament / temper_patch (sfz_temper)",
  "line": 1,
  "role": "Werckmeister III tuned into each voice's patch.",
  "classification": "unaffected",
  "chord_impact": "Built so that two notes sounding together on one channel are each in tune (#0469).",
  "proposed_handling": "None."
 },
 {
  "path": "src/publisher/recording_pitch.py",
  "symbol": "per-note pitch reading (measure_temperament diagnostic)",
  "line": 1,
  "role": "Reads each note's fundamental from the recording within ±40 cents of the note's own pitch.",
  "classification": "unaffected",
  "chord_impact": "Diagnostic only. A chord tone a third away lies outside the per-note window. An octave's upper note coincides with the lower note's second harmonic, but both are the same pitch class and the same tempered offset.",
  "proposed_handling": "None."
 },
 {
  "path": "src/midi/midi_played.py",
  "symbol": "is_played_note_on / is_switch_arm",
  "line": 23,
  "role": "Tells a played note from a keyswitch arm by velocity.",
  "classification": "unaffected",
  "chord_impact": "Not note-count dependent.",
  "proposed_handling": "None."
 },
 {
  "path": "src/common/note_event.py",
  "symbol": "NoteEvent",
  "line": 19,
  "role": "The lowered event: one pitch per event.",
  "classification": "unaffected",
  "chord_impact": "Chord tones become more events; no field is needed.",
  "proposed_handling": "None. Do not add a chord field to the event type."
 },
 {
  "path": "src/driver_outputs.py",
  "symbol": "_seat_routing (mix.duo_trades)",
  "line": 136,
  "role": "Routes lines to player seats for formations with trades.",
  "classification": "unaffected",
  "chord_impact": "keyboard_2, the Scarlatti formation, has no trades, so this is never reached. plan_trades reads each line as (onset, duration, pitch) rows.",
  "proposed_handling": "None for Scarlatti. Audit only if a trading formation ever chords."
 },
 {
  "path": "docs/Tier5_Guides/humanisation.md",
  "symbol": "playability guard paragraph",
  "line": 37,
  "role": "States that 'the composed voices are monophonic — the model relies on it'.",
  "classification": "must_change",
  "chord_impact": "Already false (equal-duration double-stops pass the guard), and more so with Note.chord.",
  "proposed_handling": "Restate it as monophonic apart from an equal-duration chord, and describe the chord-tone handling, in the same commit (doc drift is a defect)."
 },
 {
  "path": "docs/Tier4_Specs/notation_output.md",
  "symbol": "S3.10 A0 same-voice chords",
  "line": 674,
  "role": "The chord engraving contract: head = lowest, A2 stem from the member farthest from the middle line, A5 spells each member independently.",
  "classification": "must_audit",
  "chord_impact": "The code departs from it in two places: stem_assign uses the head only, and LilyPond prints the head's glyph on every member.",
  "proposed_handling": "Bring the code to the spec, and add the rule that a chord stays on one staff (A1) to S3.10."
 }
]
