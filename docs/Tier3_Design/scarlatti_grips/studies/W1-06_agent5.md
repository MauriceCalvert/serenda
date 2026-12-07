> Historical record (G3d input study): it reads the code as it stood on 2026-10-09, before the grips landed. Its code facts are that day's; the built design is `../design.md`. Since then: a grip tone is marked by `Note.grip` (src/common/domain_note.py), and `theory.voice_line._line_note` (formerly `_chord_head`) reads a grip group's unmarked member as the line; the harpsichord hand span is 12 (operator ruling 2026-10-09, data/instruments/harpsichord.yaml); the toccata's two-part struck support (its chord members in `planner/support_plan.py` / `realizer/realize_support.py`) was deleted on 2026-10-09; and the genre `scarlatti` was renamed `essercizio` on 2026-10-11 (data/genres/essercizio.yaml). Names and paths below are corrected where a reader would follow them; the analysis is left as written.

===== summary
I read every module in the slice and changed nothing. The slice is safe for chords on one condition: the .note writer must put each chord tone on its own row, with the same track, offset and duration as its line note, and add no new column. Most consumers below are classified under that row encoding (R). Where it matters I also say what a new column (C) or an in-process-only Note.chord field (F) would do.

1. **The engine already writes hand-chords this way.** The duetto's Device D (src/episode/pseudo_third.py) and the toccata's struck support (src/realizer/realize_support.py:93-97, deleted 2026-10-09) both emitted chord members as sibling Notes in one voice, with equal onset and duration. These reach the .note as extra rows on the same track. So most re-readers already see such rows today: the E011/Q1 diff tools, check_piece_cli, repetition_cli, anticopy, the gesture floor, boredom, Bob.

2. **R keeps every other genre byte-identical.** An empty chord writes nothing, so other genres' .note files do not change. A universal column (C) would move every .note, failing q1_diff and publish_folder. It would crash the 7-field readers (section_join, note_movement, toccata_seq_study). It would also hide chord tones from probe_notes_moved, note_bar_diff and nvoice_note_delta, because DictReader drops a column it does not ask for.

3. **The premise about the wall is wrong for generated pieces.** `_assert_voices_monophonic` (corpus_check.py:122) runs only on canonical.db movements, inside `movement_notes`, for the R6 drivers. It never runs on a composed piece. The engine's own reading of generated pieces is `theory.voice_line.voice_lines`, used by the checker timeline, the artefact detector, the repetition gate and the cadence finals. It already accepts an equal-duration, co-onset, same-voice group as a chord. It takes the LOWEST member as the line (the head); the parts kinds (`part_slices._top_line`) read the TOP. That lowest-member rule is the real constraint: it misreads a right-hand melody with its thirds or sixths below it.

**must_change (in slice):**
- Three scorer measures read one pitch per voice, so they measure a reduction: `_harmonic_quality`, `_key_correlation`, and the density and dissonance carriers in `tension_measure`.
- `tools/check_piece_cli.py`: a .note row does not say which pitch is the line note, so the CLI judges the lowest member while the compose's gate reads Note.pitch.
- `tools/research/breath_census.py`: chord rows inflate the runner counts and break the arrival adjacency, so it disagrees with the driver's own breath-report line in the .trace.
- `tools/research/probe_notes_moved.py`: it counts only before-notes missing after, so adding chord tones over unchanged line notes reads 0% moved and prints "Revert it". E011 does not apply to this change in any case: the operator named the fault.

**must_audit:** the tracer's L3 note counts, the artefact sheet, video_beatmap's .mid vs .human.mid parity, the batch-summary note counts, the Bob prompt, duo trades, repetition_cli, device_recover, texture_gate, bach_ruler, and four tests.

**Spelling:** no re-reader recovers degree or local_key. Every .note→Note reader sets degree=1 and local_key=None. The precedent mints each member's own degree at emission (`degree_in_key(pitch, local_key)`, realize_support.py:97). A Note.chord holding bare pitches would therefore give the speller nothing. It needs (pitch, degree) pairs, or the engraver must mint the degree from the line note's local_key.

===== precedents
Hands already sound chords in generated pieces, and the WALL is not on the generated path.

(1) **Device D, the duetto's pseudo-third** (src/episode/pseudo_third.py; gated in src/episode/episode_pseudo_third.py on the actuator's max_simultaneous >= 2). It doubles the line a third or tenth above, as a separate Note with the SAME voice, onset and duration.

(2) **The toccata's struck support** (deleted 2026-10-09; src/planner/support_plan.py, src/realizer/realize_support.py:93-97). It plans bass+triad strikes up to the hand's max_simultaneous and emits every member as a sibling raw entry in the bass's voice. Each member gets its OWN degree from degree_in_key(pitch, local_key), which bears on spelling. The toccata's sectional_chordal and sectional_arioso ('entry struck in octaves') also write same-voice simultaneities.

**How a hand-chord flows today:**
- Note list: N sibling Notes, one per pitch.
- Checker line reading: theory/voice_line.py `_chord_head` (now `_line_note`) takes the LOWEST member as the line and asserts equal duration, or else D008. It is used by piece_checker_timeline._split_by_voice, artefact_detect, repetition, piece_checker_final and cadence finals.
- Checker part kinds: part_slices._top_line reads the TOP.
- Engraving: output/chord_group.group_chords also takes the lowest as head, carrying the stem and beam. It asserts equal durations and no duplicate MIDI.
- Humaniser: humanisation/chords.snap_chord_onsets re-unites the members' onsets.
- Played length: exordium_played_length._performed_note returns 'inter <= 0' members unshaped. Earlier-sorted members keep their full length and the last one takes the fill, an existing inconsistency.
- Temperament: publisher/temperament tunes the patch precisely so a hand's double-stop is in tune.
- .note: `_write_note` writes one row per member, same track, sorted (onset, -pitch).
- .mid: one note_on per member.

**Corpus side:** the analysis readers already treat an actuator's double stop as one hand: beat_grid, strong_beat_dissonance (top), extract_canon_rhythm_io (collapse), final_sonority. corpus_check alone refuses it (simultaneity_refusal).

**Ornaments**, the precedent the design cites, behave the OPPOSITE way on disk. Note.ornament is planner-owned. The .note stays signed and never shows the realised notes (driver_outputs._score_render_events). Only the .mid sounds them (output/ornament_realise). A chord field that copied the ornament's .note behaviour would hide the chord from the .note, Bob and every re-reader. That is the rejected render-only doubling.

===== risks
1. **Disk encoding.** Write chord tones as extra rows (same track, offset, duration), never as a new column. A column moves every genre's .note bytes, so q1_diff and publish_folder fail. It crashes the 7-field readers (section_join:31, note_movement:52, toccata_seq_study:188, probe_hold_sides:77). DictReader readers drop it silently, so the E011 screen, nvoice_note_delta and check_piece_cli go blind. A ',' inside a chord cell would also garble parse_note's zip.

2. **Line vs chord tone is lost on disk.** Under R the .note does not say which row is the line note. Rows are sorted (onset, -pitch), so the top always prints first. Re-readers that rebuild Notes (check_piece_cli, repetition_load, exordium_checker) fall back on the engine convention: lowest member = head. That contradicts a right-hand melody with chord tones below it. Two ways out: fix one convention shared by voice_lines, the engraver and the re-readers; or write a `<stem>.chords` sidecar only when a piece has chords, as `.formation` is written beside the .note. The sidecar keeps every other genre byte-identical.

3. **Two representations.** A Note.chord field alongside Device D and the toccata's sibling Notes means every consumer must handle both shapes, which is a split authority (L017). Normalise at ONE seam: either flatten Note.chord into sibling Notes before every consumer, or move Device D and the struck support onto the field. Either choice must keep the lowest-head tests passing (duetto_devices_test 444-480, artefact_detect_test 220-280).

4. **Byte identity of shared text outputs.** Any new tally must print only when non-zero, or every genre's files move and Q1 reads them as moved. This covers the .trace L3 lines and L3 Total, `batch_summary.txt` (compared byte-for-byte: .txt is in q1_diff TEXT_SUFFIXES) and the Scores block.

5. **Render parity.** video_beatmap.quarter_anchors asserts the .mid and the .human.mid sound the same notes per (channel, pitch). The .mid comes from score_events (realise_ornaments of all_notes). The .human.mid comes from the humanise sidecar (performed_notes). Both paths must expand chord tones identically, or `publish --video` dies. The same holds for duo_trades.route_events, though not on scarlatti's path.

6. **E011 blind spot.** probe_notes_moved does not count added notes, so it would wrongly refute an additive chord change. Its 'Revert it' verdict must not be applied here: this fault was named by the operator, so the 2% bar does not apply.

7. **Bob.** bob.md says 'A part is a track' and never says a track may strike several keys at once. Bob has read toccata struck-support chords before (toccata.md S6d.6, Bob Dm/1002), but one sentence in bob.md and runbook S5 would stop a dyad being graded as two parts colliding.

8. **Speller.** No re-reader carries degree; every .note→Note reader sets degree=1. A chord field of bare pitches gives the engraver's speller no degree. It needs (pitch, degree), or the degree minted from the line note's local_key, as realize_support does at emission. That is outside this slice.

9. **Outside the slice but adjacent.** The surface unit tests count RawVoices entries (surface_figure_test 139-140, 191). They break if chord tones become extra raw entries rather than a field.

===== consumers
[
 {
  "path": "tools/check_piece_cli.py",
  "symbol": "load_note_csv",
  "line": 33,
  "role": "Re-reads a composed .note as one Note per row (degree=1, local_key=None) and runs check_piece over it; tools/capriccio_fugue.py:123 runs it on joined toccata+fugue works.",
  "classification": "must_change",
  "chord_impact": "R: every chord tone becomes a sibling Note in the hand's voice. check_piece reads the line through voice_lines (head = LOWEST member) and the part kinds through _top_line (TOP). For a RH dyad with the melody on top, the CLI checks the lower third as the line, while the compose's in-process gate (F) reads Note.pitch as the line, so the off-line and in-process verdicts diverge. C: DictReader drops the column, so the chord tones vanish from the check.",
  "proposed_handling": "Rebuild Note(chord=...) from each co-onset, equal-duration same-track group. Name the line note by the shared convention, or by a `<stem>.chords` sidecar written only for pieces with chords. Keep refusing unequal-duration groups (D008). Add an accept fixture and a must-reject fixture in tests/check_piece_cli_test.py."
 },
 {
  "path": "tools/research/breath_census.py",
  "symbol": "measure",
  "line": 64,
  "role": "Breath report over a Q1 root: read_voices(.note) -> surface -> checker.breath_report.measure_breath, which the driver also traces from line Notes (driver_breath / surface_of).",
  "classification": "must_change",
  "chord_impact": "R: chord rows enter the surface. breath_report_stops.interruptions (L35) picks each bar's runner by attack count per (bar, voice) wherever the trace names no turns, and scarlatti traces name none. A LH triad then counts 3, so the census can pick the LH as runner where the driver picked the RH. breath_report_arrival reads bass[i-1] and top[k-1]/top[k-2] by position, so a co-onset sibling is taken as 'the previous attack'. The census then disagrees with the .trace's own Breath report line.",
  "proposed_handling": "Collapse each co-onset same-track group to one attack (the line note) before measure_breath: the surface the driver reads."
 },
 {
  "path": "tools/research/probe_notes_moved.py",
  "symbol": "_notes / compare",
  "line": 66,
  "role": "The E011 screen: a multiset of (offset, midi, track) per piece, 'moved' = before-notes absent after.",
  "classification": "must_change",
  "chord_impact": "R: chord tones are counted as notes (correct), but compare (L72) counts only `a - b`. Adding chord tones over unchanged line notes reads 0% moved and prints 'REFUTES the change. Revert it.' C: chord tones are invisible altogether.",
  "proposed_handling": "Count max(one-sided differences), the nvoice_cells.changed arithmetic, and report added notes. Add an additive-only fixture to tests/probe_notes_moved_test.py. The chord change itself is an operator-named fault, so E011 does not bind it."
 },
 {
  "path": "src/scorer/evaluation_scorer_harmonic.py",
  "symbol": "_harmonic_quality / _sounding_note",
  "line": 30,
  "role": "Dashboard harmonic quality: one sounding note per voice per attack, interval class weighted by metric position (.trace Scores, batch_summary harm_q).",
  "classification": "must_change",
  "chord_impact": "F: chord tones are never in the vertical. Intra-hand intervals and chord-tone-vs-other-hand intervals are missed, so the score measures a reduction. With sibling Notes, _sounding_note returns whichever co-onset member sorts first.",
  "proposed_handling": "Score the sounding set per voice (line + chord tones): every cross-voice pitch pair, plus the intra-hand pairs. Byte-neutral when chord is empty."
 },
 {
  "path": "src/scorer/evaluation_scorer_key.py",
  "symbol": "_key_correlation",
  "line": 11,
  "role": "Krumhansl profile correlation over duration-weighted pitch classes.",
  "classification": "must_change",
  "chord_impact": "F: chord-tone pitch classes carry no weight, so a chordal texture's key profile is under-read.",
  "proposed_handling": "Add each chord tone's pitch class at the line note's duration. Byte-neutral when chord is empty."
 },
 {
  "path": "src/scorer/tension_measure.py",
  "symbol": "carriers / _sounding / _dissonance_of",
  "line": 67,
  "role": "Realised tension curve (register, density, dissonance per bar), DTW against the planned arc.",
  "classification": "must_change",
  "chord_impact": "F: density counts Notes, so chords add no density. _sounding lists n.pitch only, so a dissonant chord tone (an acciaccatura second, a seventh in a LH triad) never registers. The curve misses a carrier the texture actually has. Register (the top voice's mean line pitch) is fine.",
  "proposed_handling": "Expand chord tones in _sounding and in the density count, or count attacks by an explicit choice. Byte-neutral when chord is empty."
 },
 {
  "path": "src/scorer/evaluation_scorer_smoothness.py",
  "symbol": "_melodic_intervals",
  "line": 11,
  "role": "Huron step share and mean melodic interval per voice.",
  "classification": "unaffected",
  "chord_impact": "F: reads the line only, which is the right reading of a melodic interval. With sibling Notes it would be wrong: sorted by onset alone, the last-sorted member supplies the interval to the next line note.",
  "proposed_handling": "None under F. If chords are flattened into sibling Notes, read voice_lines first."
 },
 {
  "path": "src/scorer/evaluation_scorer.py",
  "symbol": "score_piece",
  "line": 85,
  "role": "Builds PieceScores from all_notes (driver_pipeline.py:355); its output goes to the .trace and the batch summary.",
  "classification": "must_audit",
  "chord_impact": "Passes the same note list to every measure; hard_fault_count comes from the checker.",
  "proposed_handling": "Build one 'sounding' view (line + chord tones) once and hand it to harmonic, key and tension; smoothness keeps the line view."
 },
 {
  "path": "src/driver_scoring.py",
  "symbol": "scoring_from_formation / resolve_tension_curve / _effective_humanise_profile",
  "line": 40,
  "role": "Instrument binding and humanise profile (the name says 'scoring', but it is the Scoring object, not evaluation).",
  "classification": "unaffected",
  "chord_impact": "Reads no notes.",
  "proposed_handling": "None."
 },
 {
  "path": "src/tracer_plan_lines.py",
  "symbol": "render_span_line",
  "line": 66,
  "role": "The .trace L3 line: Note count per voice per span (periodic.py:456/464 for scarlatti's figuration spans).",
  "classification": "must_audit",
  "chord_impact": "F: counts line Notes only, so the chords are invisible in the .trace (D003). With sibling Notes it counts pitches.",
  "proposed_handling": "Append a chord-tone tally ONLY when non-zero, so every other genre's .trace stays byte-identical. The planner traces its chord decisions itself."
 },
 {
  "path": "src/tracer_pipeline.py",
  "symbol": "trace_render_total",
  "line": 110,
  "role": "'L3 Total: N notes' (driver.py:436 len(all_notes)).",
  "classification": "must_audit",
  "chord_impact": "Same as render_span_line: line attacks only under F.",
  "proposed_handling": "As above: print a chord-tone count only when non-zero."
 },
 {
  "path": "src/tracer.py",
  "symbol": "Tracer / NullTracer / PipelineTracer facade (+ tracer_tree.py, tracer_faults.py, tracer_buffer.py, tracer_recording.py)",
  "line": 34,
  "role": "Trace sink: forwards lines, faults and scores; tree mode renders a device plan.",
  "classification": "unaffected",
  "chord_impact": "Reads no notes beyond the two counters above.",
  "proposed_handling": "None."
 },
 {
  "path": "src/annotation/annotation_build.py",
  "symbol": "_artefact_labels (-> theory/artefact_detect.detect L89 -> output/engrave._write_artefact_sheet L52)",
  "line": 55,
  "role": "The dissonance-artefact labels engraved under notes and indexed in the <stem>.artefacts sheet, the operator's way into the PDF.",
  "classification": "must_audit",
  "chord_impact": "F: chord tones are never labelled, so a chord tone foreign to the slot is invisible on the sheet and the PDF. Sibling Notes: voice_lines makes the LOWEST member the line, so for a RH melody with a third below, the third's 'line' is labelled, not the melody.",
  "proposed_handling": "Either certify at the planner that every chord tone is a slot member (then there is nothing to label), or add a 'chord tone foreign to its slot' label. Never classify a chord tone by line geometry (#0378)."
 },
 {
  "path": "src/annotation/build_header.py",
  "symbol": "_opening_register",
  "line": 38,
  "role": "Plan-header 'Opening register': voice 0's first note.",
  "classification": "unaffected",
  "chord_impact": "F: reads the line note. With sibling Notes, min by (onset, pitch) would pick the LOWEST member of the RH's first chord and state the wrong register.",
  "proposed_handling": "None under F."
 },
 {
  "path": "src/annotation/build_running.py",
  "symbol": "_figuration_spans",
  "line": 86,
  "role": "Running Fortspinnung spans: reads only the bars of voices >= 2.",
  "classification": "unaffected",
  "chord_impact": "Bar membership only; a two-hand piece has no voice >= 2.",
  "proposed_handling": "None."
 },
 {
  "path": "src/annotation/formation_line.py",
  "symbol": "formation_line_of_binding (+ model.py, validate.py, tonal.py, tonal_bands.py, vocab.py)",
  "line": 1,
  "role": "Formation sidecar line and the plan/slot-derived annotation.",
  "classification": "unaffected",
  "chord_impact": "No notes are read.",
  "proposed_handling": "None."
 },
 {
  "path": "tools/bob_sheet.py",
  "symbol": "assemble / PROMPT",
  "line": 63,
  "role": "Copies the composed .note byte for byte under a neutral name and writes the blind-read prompt (the runbook's S5 sentence).",
  "classification": "must_audit",
  "chord_impact": "R: Bob reads a track sounding several pitches at one offset. Bob has read toccata struck-support chords before (toccata.md S6d.6, 'Bob Dm/1002'), but bob.md:32 says only 'A part is a track', so a dyad risks being graded as a collision. C: PROMPT's column list (L29) would be wrong.",
  "proposed_handling": "Under R, add one sentence to bob.md and runbook S5: rows sharing a track and offset are one hand's chord. No code change."
 },
 {
  "path": "tools/q1_diff.py",
  "symbol": "diff / _verdict",
  "line": 67,
  "role": "Byte-compares two compose trees (.note, .trace, .txt incl. batch_summary, .artefacts...) and recomposed bundles.",
  "classification": "unaffected",
  "chord_impact": "This is the instrument that proves every other genre stays byte-identical. Under R and empty chords nothing moves. Under C every .note moves and every bundle reads MOVES.",
  "proposed_handling": "Keep the .note header and every chordless row unchanged."
 },
 {
  "path": "tools/q1.py",
  "symbol": "q1 / q1_compose / q1_guard / q1_sets",
  "line": 1,
  "role": "Q1 orchestration: sets, composes, crash guard.",
  "classification": "unaffected",
  "chord_impact": "No .note parsing.",
  "proposed_handling": "None."
 },
 {
  "path": "tools/note_bar_diff.py",
  "symbol": "_bars",
  "line": 16,
  "role": "Bars whose (offset, midi, duration, track) sets differ between two .note files.",
  "classification": "must_audit",
  "chord_impact": "R: chord rows are distinct set members, so moved bars are right. 'changed' = symmetric difference // 2, which halves pure additions. C: invisible.",
  "proposed_handling": "Optionally use the max one-sided count. Nothing required under R."
 },
 {
  "path": "tools/research/nvoice_note_delta.py",
  "symbol": "note_cells",
  "line": 46,
  "role": "Per (bar, track) multiset delta classifier.",
  "classification": "unaffected",
  "chord_impact": "R: chord tones are counted, and nvoice_cells.changed takes the max of the one-sided differences, so additions count. C: invisible.",
  "proposed_handling": "None under R."
 },
 {
  "path": "tools/compose_run.py",
  "symbol": "_compose_seed",
  "line": 102,
  "role": "batch_summary.txt row: notes=len(result.notes) plus the scorer columns (compared byte-wise by Q1).",
  "classification": "must_audit",
  "chord_impact": "F: 'notes' counts line attacks. The score columns inherit the scorer's changes.",
  "proposed_handling": "Keep the format: a new column moves every genre's summary. State what 'notes' counts."
 },
 {
  "path": "src/publisher/publish.py",
  "symbol": "publish_piece",
  "line": 113,
  "role": "Copies .note verbatim into the bundle; logs len(result.notes) (L250); device attestation for scheduled genres (L190).",
  "classification": "must_audit",
  "chord_impact": "The verbatim copy is unaffected. The logged count is line attacks under F.",
  "proposed_handling": "Nothing beyond a decision on the count."
 },
 {
  "path": "tools/allgenres_survey.py",
  "symbol": "(survey row)",
  "line": 96,
  "role": "Survey log line with len(result.notes).",
  "classification": "must_audit",
  "chord_impact": "Same count question as compose_run.",
  "proposed_handling": "As compose_run."
 },
 {
  "path": "src/publisher/video_beatmap.py",
  "symbol": "quarter_anchors (+ assert_same_timeline L152)",
  "line": 89,
  "role": "Syncs the score video: pairs the .mid's and the .human.mid's notes per (channel, pitch) and asserts equal counts.",
  "classification": "must_audit",
  "chord_impact": "The .mid comes from score_events (realise_ornaments(all_notes)); the .human.mid comes from the humanise sidecar's performed_notes. If one path expands Note.chord and the other does not, `publish --video` asserts. assert_same_timeline compares onset SETS and is unaffected, because chord tones share onsets.",
  "proposed_handling": "Expand chord tones at ONE seam that feeds both renders."
 },
 {
  "path": "src/publisher/temperament_measure.py",
  "symbol": "voice_notes / sounding_notes",
  "line": 111,
  "role": "Reads the rendered MIDI's notes to measure a recording's temperament.",
  "classification": "unaffected",
  "chord_impact": "Temperament is tuned into the patch so that a hand's double-stop is in tune (publisher/temperament.py docstring).",
  "proposed_handling": "None."
 },
 {
  "path": "tools/publish_folder.py",
  "symbol": "_piece / publish check",
  "line": 58,
  "role": "Byte-compares the bundle's .note with the folder's.",
  "classification": "unaffected",
  "chord_impact": "Bytes only.",
  "proposed_handling": "None."
 },
 {
  "path": "src/mix/duo_trades.py",
  "symbol": "seat_routing / route_events",
  "line": 104,
  "role": "Two-player trades: routes each line's k-th note to a seat, asserting score and performance carry the same notes per line.",
  "classification": "must_audit",
  "chord_impact": "Chord tones must appear identically in the score events and the humanised events, or the per-line count assert fires. scarlatti (keyboard_2, no trades) never reaches this.",
  "proposed_handling": "Covered by the single expansion seam."
 },
 {
  "path": "src/mix/duo_trades_plan.py",
  "symbol": "_seat_move",
  "line": 102,
  "role": "A hand's move across an exchange bar line: the last pitch before vs the first after.",
  "classification": "must_audit",
  "chord_impact": "With chord events, 'last' is the chord's top and 'first' the next chord's bottom, so the move is mis-measured. Not on scarlatti's path.",
  "proposed_handling": "Read the line note per onset if trades ever meet chords."
 },
 {
  "path": "src/mix/resolve.py",
  "symbol": "resolve_mix_plan (+ consort*, mix_resolve_*, instrument_mix, mix_fill, mix_string_ring, balance_house, reaper_host)",
  "line": 116,
  "role": "Consort mix plan: lead/duck timelines, fills, rides (scarlatti renders through consort harpsichord).",
  "classification": "unaffected",
  "chord_impact": "Plan-level timelines and per-instrument fills. The per-note gap logic is in exordium_played_length (render slice), which already passes a co-onset member through unshaped.",
  "proposed_handling": "None here (see risks on unequal member release)."
 },
 {
  "path": "src/brief/brief_dump.py",
  "symbol": "dump_brief (+ all src/brief/*)",
  "line": 1,
  "role": "Brief resolution and the .brief sidecar.",
  "classification": "unaffected",
  "chord_impact": "Upstream of the notes; reads none.",
  "proposed_handling": "None."
 },
 {
  "path": "src/analysis/proof/corpus_check.py",
  "symbol": "_assert_voices_monophonic (via movement_notes L143/174)",
  "line": 122,
  "role": "R6: runs the engine checker over canonical.db movements; refuses an actuator that double-stops.",
  "classification": "unaffected",
  "chord_impact": "Corpus only. Its callers are check_movement, tools/analysis/corpus_check_cli.py:42, tools/research/metric_regions_read.py:94/128, tools/research/mine_spun_cost_rates.py:95/107, tools/research/nvoice_checker_calibration.py:443/467 and tests/analysis/corpus_check_test.py. It NEVER runs on a composed piece. It is stricter than the engine's own voice_line, which admits equal-duration co-onset chords. Its Notes carry chord=().",
  "proposed_handling": "None required. Optional later: build Note(chord=...) from an actuator's equal-duration co-onset group instead of the simultaneity refusal."
 },
 {
  "path": "src/common/note_parse.py",
  "symbol": "parse_note",
  "line": 12,
  "role": "Shared .note parser (header dict + CSV row dicts) behind note_stream_reader and nvoice_note_delta.",
  "classification": "unaffected",
  "chord_impact": "R: rows are rows. C: a chord cell containing ',' would silently garble zip().",
  "proposed_handling": "None under R."
 },
 {
  "path": "src/checker/note_stream_reader.py",
  "symbol": "read_voices",
  "line": 67,
  "role": "Per-track NoteRows sorted (onset, -midi) for canon metrics, breath_census and the writer contract test.",
  "classification": "unaffected",
  "chord_impact": "R: chord tones arrive as extra NoteRows in their track; the consumers decide what to do with them.",
  "proposed_handling": "None."
 },
 {
  "path": "src/analysis/io/note_reader.py",
  "symbol": "load_note / parse_text (+ note_metre.verify L94)",
  "line": 69,
  "role": "Composed .note -> harness Piece/Row for boredom, gesture floor and anticopy.",
  "classification": "unaffected",
  "chord_impact": "One Row per row. Chord rows share offset, bar and beat, so the metre verify holds.",
  "proposed_handling": "None."
 },
 {
  "path": "src/analysis/piece/piece_boredom.py",
  "symbol": "profile (+ piece_harmony_stasis bar_pc_sets L36 / bar_bass_pcs L48)",
  "line": 162,
  "role": "Boredom profile, ours vs Bach, from Rows.",
  "classification": "unaffected",
  "chord_impact": "R: pitch-class sets, lowest bass and bar signatures cover all rows, the same as Bach's chord rows from canonical_reader. Under C/F-only our chords would vanish while Bach's still count, a biased comparison.",
  "proposed_handling": "None under R."
 },
 {
  "path": "src/analysis/gesture/gesture_note_set.py",
  "symbol": "note_set_vectors (-> gesture_features._reduce L26)",
  "line": 40,
  "role": "Gesture-floor vectors of a compose folder.",
  "classification": "unaffected",
  "chord_impact": "Reduces each part to top (melody) / bottom (bass) per onset, so chords are already handled.",
  "proposed_handling": "None."
 },
 {
  "path": "src/analysis/anticopy/anticopy_line.py",
  "symbol": "note_line / line_of",
  "line": 43,
  "role": "Anti-copy line: highest pitch per onset.",
  "classification": "unaffected",
  "chord_impact": "Chords are read as their top note by design.",
  "proposed_handling": "None."
 },
 {
  "path": "src/analysis/device/device_recover.py",
  "symbol": "read_note / recover",
  "line": 28,
  "role": "Recovers device-schedule devices from a composed .note.",
  "classification": "must_audit",
  "chord_impact": "Density counts rows, so a LH striking triads looks 3x denser and 'trade' detection (dense voice migrates) can misfire. Roots use the min pitch, which is fine. Device-schedule genres only, not scarlatti.",
  "proposed_handling": "Collapse co-onset same-track rows to one attack if ever pointed at a chordal piece."
 },
 {
  "path": "src/assembly/section_join.py",
  "symbol": "join_notes",
  "line": 26,
  "role": "Joins toccata + fugue .note texts (capriccio_fugue).",
  "classification": "unaffected",
  "chord_impact": "R: rows are rows, already carrying the struck-support chords. C: the 7-field assert (L31) crashes.",
  "proposed_handling": "None under R."
 },
 {
  "path": "tools/research/note_movement.py",
  "symbol": "read_rows (+ tools/research/toccata_seq_study.py read_note L185)",
  "line": 45,
  "role": "Our 4/4 .note read as a movement for the toccata study rulers.",
  "classification": "unaffected",
  "chord_impact": "R: each row is a sounding note, as Bach's are. C: the 7-field asserts crash. 4/4 only, so never scarlatti.",
  "proposed_handling": "None under R."
 },
 {
  "path": "tools/research/repetition_load.py",
  "symbol": "load_note (-> repetition_cli, figure_memory_report_read)",
  "line": 52,
  "role": "Pre-audition literal-loop gate from a .note.",
  "classification": "must_audit",
  "chord_impact": "R: chord rows become sibling Notes. checker.repetition.find_loops already orders a track's chord block (onset, -pitch) and says a .note track 'may carry chords'. But if the in-process literal_repeat reads line Notes only (F), the CLI and the gate can disagree on a bar whose line repeats while its chord tones change.",
  "proposed_handling": "Feed the in-process gate the same expanded view, or collapse here; decide once."
 },
 {
  "path": "tools/texture_gate.py",
  "symbol": "_read_note / _bar_ratio_metrics",
  "line": 86,
  "role": "Two-voice invention texture gate: per-bar attack counts per track.",
  "classification": "must_audit",
  "chord_impact": "Counts every chord row as an attack, which skews the busy:quiet ratio and the drone bars. Invention-only.",
  "proposed_handling": "Count attacks (distinct onsets) per track if ever run on chordal output."
 },
 {
  "path": "tools/bach_ruler.py",
  "symbol": "piece_counts",
  "line": 75,
  "role": "Line interval/duration/pitch-class KL against Bach .note samples.",
  "classification": "must_audit",
  "chord_impact": "Successive rows within a track turn vertical chord intervals into 'melodic' ones. The Bach samples suffer the same. Invention ruler.",
  "proposed_handling": "Collapse co-onset rows to the line before counting intervals."
 },
 {
  "path": "src/canon/canon_metrics.py",
  "symbol": "(NoteRow consumers) + tools/canon_measure.py",
  "line": 30,
  "role": "Canon metrics over read_voices.",
  "classification": "unaffected",
  "chord_impact": "Canons only (dropped 2026-09-30); their .note files are unchanged.",
  "proposed_handling": "None."
 },
 {
  "path": "src/analysis/proof/roundtrip.py",
  "symbol": "(executor .note reader)",
  "line": 68,
  "role": "Round-trip of the grammar executor's .note.",
  "classification": "unaffected",
  "chord_impact": "Reads tools/analysis/grammar_executor output, not a compose.",
  "proposed_handling": "None."
 },
 {
  "path": "src/corpus/pipeline/notesload.py",
  "symbol": "_parse_note (+ corpus/tools/subject_extract.parse_note L45, build_subjects, tools/corpus/run_extract_vocab)",
  "line": 24,
  "role": "Corpus sample .note readers.",
  "classification": "unaffected",
  "chord_impact": "Read corpus/samples from the DBs, never generated output.",
  "proposed_handling": "None."
 },
 {
  "path": "tools/exordium/exordium_checker.py",
  "symbol": "load_notes",
  "line": 47,
  "role": "Checks output/exordium .note files.",
  "classification": "unaffected",
  "chord_impact": "Exordium output only; byte-identical.",
  "proposed_handling": "None."
 },
 {
  "path": "tools/research/figure_memory_report.py",
  "symbol": "measure_piece (+ figure_memory_report_read/_vertical/_surface)",
  "line": 57,
  "role": "Spun-prelude reporter from .note/.trace/.brief.",
  "classification": "unaffected",
  "chord_impact": "Prelude family only; the plan mirror refuses another genre's compose.",
  "proposed_handling": "None."
 },
 {
  "path": "tools/research/probe_bar_repeats.py",
  "symbol": "_content / read_piece (group: probe_hold_sides, probe_hand_gap, probe_episode_*, probe_lower_led_seam, probe_sequence_joint_register, probe_weave_support, probe_repeat_runs, nvoice_parts_ours, fortspinnung/*, toccata_* tools, capriccio_fugue)",
  "line": 121,
  "role": "Genre-specific census and probe readers of composed .note files (prelude, fugue, episode, toccata, nvoice).",
  "classification": "unaffected",
  "chord_impact": "They read genres whose .note stays byte-identical. Several already meet chord rows from the toccata and duetto. Scarlatti's trace modes are refused by the ones that parse traces.",
  "proposed_handling": "None; audit only if one is ever pointed at scarlatti."
 },
 {
  "path": "tests/note_writer_contract_test.py",
  "symbol": "(writer round trip via read_voices)",
  "line": 116,
  "role": "Pins the .note writer's bytes and the decimal round trip.",
  "classification": "must_audit",
  "chord_impact": "Existing bytes stay unchanged; there is no chord fixture.",
  "proposed_handling": "Add a chord-row round trip: same track, offset and duration per member, sorted (onset, -pitch)."
 },
 {
  "path": "tests/check_piece_cli_test.py",
  "symbol": "(fixtures)",
  "line": 46,
  "role": "CLI fixtures.",
  "classification": "must_audit",
  "chord_impact": "Fixtures have no chords.",
  "proposed_handling": "Add accept and must-reject chord fixtures paired with the load_note_csv change."
 },
 {
  "path": "tests/probe_notes_moved_test.py",
  "symbol": "(fixtures)",
  "line": 25,
  "role": "E011 screen fixtures.",
  "classification": "must_audit",
  "chord_impact": "No additive fixture, so the blind spot is untested.",
  "proposed_handling": "Add rows-added-none-removed; it must not read 0 moved."
 },
 {
  "path": "tests/duetto_devices_test.py",
  "symbol": "chord tolerance checks (+ tests/artefact_detect_test.py 220-280)",
  "line": 448,
  "role": "Pin the engine's chord reading: equal-duration co-onset same-voice group = chord, LOWEST member = head; unequal duration refused.",
  "classification": "must_audit",
  "chord_impact": "Unaffected by an empty chord field. Load-bearing: a design that reads a RH chord's TOP as the line contradicts them if chords travel as sibling Notes.",
  "proposed_handling": "Keep the convention, or change it deliberately together with voice_lines, chord_group and these tests."
 },
 {
  "path": "tests/analysis/corpus_check_test.py",
  "symbol": "check_a_double_stopped_actuator_is_refused_by_name",
  "line": 39,
  "role": "Pins the corpus refusal of double-stops.",
  "classification": "unaffected",
  "chord_impact": "Corpus path only.",
  "proposed_handling": "None."
 },
 {
  "path": "tests/analysis/note_reader_test.py",
  "symbol": "(fixtures; also tests/repetition_test.py, tests/note_movement_test.py, tests/gesture_floor_test.py, tests/analysis/anticopy_test.py, tools/bob_sheet_test.py, tools/research/nvoice_note_delta_test.py, tools/q1_test.py, tests/publish_folder_test.py, tests/publisher_bundle_test.py, tests/score_video_test.py, tests/periodic_test.py)",
  "line": 87,
  "role": "Re-read hand-made or composed .note fixtures, or minuet composes.",
  "classification": "unaffected",
  "chord_impact": "No chord rows, and no scarlatti compose asserting one pitch per voice per onset.",
  "proposed_handling": "None."
 }
]
