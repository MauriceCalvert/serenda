> Historical record (G3d input study): it reads the code as it stood on 2026-10-09, before the grips landed. Its code facts are that day's; the built design is `../design.md`. Since then: a grip tone is marked by `Note.grip` (src/common/domain_note.py), and `theory.voice_line._line_note` (formerly `_chord_head`) reads a grip group's unmarked member as the line; the harpsichord hand span is 12 (operator ruling 2026-10-09, data/instruments/harpsichord.yaml); the toccata's two-part struck support (its chord members in `planner/support_plan.py` / `realizer/realize_support.py`) was deleted on 2026-10-09; and the genre `scarlatti` was renamed `essercizio` on 2026-10-11 (data/genres/essercizio.yaml). Names and paths below are corrected where a reader would follow them; the analysis is left as written.

===== summary
VERDICT: the proposed field is byte-safe for every other genre, but as specified it is wrong in one place and it is not the smallest change.

(1) Byte-safety, measured. I built a copy of Note with a trailing `chord: tuple = ()` in a scratch probe (Python 3.14, repo untouched). Equality, replace() and pickle are all unchanged, and an old pickle loads with chord=(). The writers (.note, .mid, the humanise sidecar JSON, the trace and the score source) name their fields explicitly, so their bytes are unchanged too. Hash VALUES do change, but the only place a Note is hashed is checker/piece_checker_beat_octaves.py:177-179. That is set/dict membership only, and its output is sorted by t2, not by hash. repr changes, but no repr is ever serialised. No test reads fields(Note).

(2) Pitch-only `tuple[int, ...]` is NOT enough. A chord tone must carry its own DEGREE. The engraving speller (output/spelling.spell_voice:68) takes the letter as the local key's tonic letter advanced by degree-1, and the accidental by folding pitch against that letter. Rule S4.1-1 lets a chromatic note carry its TARGET's degree, so a degree cannot be derived back from the pitch. Deriving it at the writer would repeat the re-derivation that finding 0179 removed. The chord tone shares the line note's local_key: same hand, same instant, and replace(local_key=...) carries it along. It needs no accidental of its own (alter = _fold). Its natural pre-raise MIDI is needed only at emission, as input to spell_lines. So the shape is `chord: tuple[tuple[int, int], ...]` of (pitch, degree), sorted, distinct, never the line pitch, with the same duration as the line note.

(3) The stated wall does not hold on the composing path. `_assert_voices_monophonic` guards only the corpus R6 reader (analysis/proof/corpus_check.movement_notes). On the composing side a voice is explicitly "monophonic EXCEPT for an equal-duration double-stop" (theory/voice_line.py, checker/piece_checker_timeline._split_by_voice). Device D, the duetto's pseudo-third (episode/pseudo_third.py), already sounds chords in ONE voice as extra co-onset, equal-duration Notes. That representation already flows end to end: checker, the part-kind and final-sonority readers, humanisation, chord roll, the engraver, .note/.mid, and the .note re-read. It is one voice, not N voices, so it meets the operator's rule. It has exactly one defect for Scarlatti: the line is taken to be the LOWEST member (voice_line._chord_head, now `_line_note`; chord_group, snap_chord_onsets), which is wrong for right-hand thirds/sixths under the melody.

(4) The field approach therefore adds a SECOND representation of the same musical fact. Every reader of sounding pitch has to learn it, or the chord tones silently vanish from .note (Bob's input), .mid, the score and the sidecar — the "hidden from the checker and Bob" failure that got render-only doubling rejected. The must-change readers are: driver_outputs._score_render_events, driver_sidecar.build_humanise_sidecar, output/score_source.build_score_source, output/ornament_realise, range_guard.assert_in_range, the surface contracts, part_slices._top_line and piece_checker_final. The .note re-read (tools/check_piece_cli.load_note_csv) always returns the co-onset form, so the checker would see different surfaces in memory and after a re-read.

Either way, two changes are required. spell_and_emit (the shared tail of surface, gait, VM, sectional and solo_line) needs a separate chord channel; RawNote must not be widened, because 72 files unpack its 4-tuple. spell_lines must spell chord tones in the SAME call as the lines but never as line neighbours, because its passes read the next note in the line.

The cleanest design is probably: carry the field on the Note for the line, and expand it through ONE canonical sounding-notes function into the co-onset form at every reader of sound. The alternative is to keep the co-onset form and add an explicit line marker, so voice_line stops picking the lowest pitch. That choice is the orchestrator's.

Ornament precedent, every hop:
1. Planner: cadence_planner._tells_for:93-105 draws CADENCE_TELL_TRILL (device_schedule_model.py:428 strips it).
2. Producer: cadence_render_pipeline._assemble_notes:266 sets Note.ornament.
3. replace(local_key) at :382 keeps it.
4. harmony_realise.tie_suspensions:109 refuses to tie it away.
5. The checker, humanisation and playability never read it.
6. driver_outputs: note_events (99) leave it out of the .note; realise_ornaments (109) expands it for the .mid and the humanise sidecar.
7. score_source._split_one:80 puts the sign on the first tied piece; NotatedNote validates it; mx_note:62 and ly_note_tokens:62 engrave it (ly is already chord-aware).

RawNote has two homes under one name:
- common/domain_line_plan.py:32 `tuple[Fraction, Fraction, int, int]` (onset, duration, natural MIDI, degree).
- surface/melody_fill.py:41, a dataclass with the same fields. surface_figure.sequence_head:120 converts it to the tuple; surface_accompany:56 converts the tuple back.

RawVoices is defined twice, identically: emission/emit.py:26 and surface/surface_types.py:28. RawNote becomes a Note in emission.emit.spell_and_emit (Note built at :51, no local_key; callers stamp it, the surface at surface_render:115). exordium_span_assembly:57 and entry_renderer_register:81 spell their own; surface_contract and spun_* build probe Notes.

Doc drift found (read-only, not fixed; since fixed): common/domain_note.py:33-35 said the .mid writer ignores the ornament. It sounds it (ornament_realise; driver_outputs docstring).

===== precedents
1. DEVICE D, the duetto pseudo-third: the live same-voice chord. episode/pseudo_third.doubled_notes:68 mints extra Notes in the leader's OWN voice, co-onset and equal-duration, each with its own degree. They are spelled as their own line in a SEPARATE spell_lines call (pseudo_third.py:178), which is uncoordinated with the real voices, so a cross-voice false relation is possible. They are bound to a real attack's duration (_bind_to_real_attacks), certified at the seat (no leap, no parallels, compass) and appended AFTER the ties (render_finalise.py:190). Downstream:
- Checker vertical checks read the LOWEST member as the line: theory/voice_line._chord_head:23 (now `_line_note`:35) via piece_checker_timeline._split_by_voice. Upper members are "deliberately invisible to the vertical checks".
- The part kinds read each part by its TOP (checker/part_slices._top_line:66).
- Final sonority (piece_checker_final._final_pitches:56) and repeat runs (piece_checker_repeat_runs._onsets:95) read every pitch, chords intact.
- Humanisation re-unites the members on the head's onset before articulation (humanisation/chords.snap_chord_onsets:16, engine.py:213).
- Performance chord roll spreads any vertical of 3+ attacks (exordium_perf._apply_chord_roll:32; inert in the shipped mixes).
- The .note and .mid get one row or event per member (driver_outputs:99/112; .note sorted (onset, -pitch)).
- The engraver groups (onset, voice) with the lowest member as head (output/chord_group.group_chords:13, which asserts equal durations and distinct midi), passes it through staff_layout.resolve_layout:134 to stems and beams, and writes it as mx_measure:118 <chord/> and ly_voice/ly_note_tokens <...>. layout_check_rules REJECTs an ungrouped same-voice chord.
- Re-reading the .note (tools/check_piece_cli.load_note_csv:33) gives back the same co-onset form.

2. Note.ornament, a sign carried on the Note: planner (cadence_planner._tells_for) -> cadence_render_pipeline._assemble_notes:266 -> replace keeps it (:382) -> tie_suspensions refuses to drop it (harmony_realise:109) -> the checker ignores it -> left out of the .note -> realise_ornaments for the .mid and the sidecar -> score_source._split_one:80 -> mx_note:62 / ly_note_tokens:62. The difference that matters: an ornament is DELIBERATELY absent from the .note and the checker. Chord tones are sounding pitches and must reach both.

3. Keyboard bodies with a hand_span (keyboard_3/4_hands): one hand holds more than one PART. That is the N-voices form the operator refused for Scarlatti. It is judged by playability_hand_reach and piece_checker_hand_reach:21. keyboard_2 (Scarlatti) states hand_span null, so its hands are never judged.

4. Instrument.max_simultaneous: harpsichord hands allow 3, span 10 (data/instruments/harpsichord.yaml:30/43; now 12). The playability vertical veto is built, but its own docstring (playability/playability.py) says "nothing triggers it yet".

5. Corpus side: double-stops are refused whole (corpus_check.simultaneity_refusal), and written-out trills are collapsed to signs (analysis/io/ornament_collapse). Retrieved cadences refuse co-onset voices (cadence_retrieval_voices.py:49).

===== risks
- TWO REPRESENTATIONS. A Note.chord field next to Device D's co-onset Notes means every reader must handle both. The .note re-read always produces co-onset Notes, so in-memory checking and re-read checking diverge unless one canonical expansion feeds the checker. Either migrate Device D or make the expansion the only form readers see.
- SILENT LOSS. driver_outputs, the sidecar, score_source and range_guard read n.pitch only. A forgotten expansion drops the chord from .note, .mid and the score with no error — the exact failure the operator rejected. Each needs a must-reject test, e.g. "a chorded Note yields N .note rows".
- SPELLING. spell_lines is line-scope: pass 1 reads midis[i+1], pass 2, _revert_augmented_seconds and _leads all read neighbours. Chord tones put into a line corrupt that logic. Chord tones left out of the call escape the cross-voice suppression (_sounds_natural), so an octave-doubled leading tone can come out natural in one member and raised in the other. Device D's separate call is exactly that hole; do not copy it.
- DEGREE. A pitch-only field cannot be engraved: NotatedNote asserts degree 1..7, and spell_voice needs the degree for the letter. Deriving it would be a guess that breaks the S4.1-1 target-degree convention.
- HEAD CONVENTION. voice_line, chord_group and snap_chord_onsets all take the LOWEST member. In the co-onset form a right-hand third below the melody becomes the checker's "line".
- CHECKER BLINDNESS. In both designs the vertical checks read one note per voice, so chord tones are judged only where a reader is taught (part TOP, final sonority, repeat runs) or certified at the producing seat. The surface contracts (surface_contract.assert_accompaniment_chord_tones, introduced_parallels) must then cover chord tones, e.g. left-hand octaves making parallel octaves with the right hand.
- PLAYABILITY. keyboard_2 has no hand_span, so nothing checks that a left-hand triad fits one hand (max_simultaneous 3, span 10).
- ORNAMENT + CHORD. ornament_realise._trill rebuilds the notes and drops the chord; refuse the combination or define it.
- TIE MERGE. tie_suspensions would merge a re-struck chorded note and silently drop its chord. It is not on the Scarlatti path; mirror the ornament assert there.
- HOT PATH. __post_init__ runs on every Note and every replace(); validate only under `if self.chord`.
- REPR AND HASH change value but not equality. Verified that nothing orders by hash or serialises repr.
- TRACE COUNTS. tracer_plan_lines.render_span_line and trace_render_total count Notes, so a chorded Note counts once. Decide what the count should mean.
- DOC DRIFT, present then (since fixed): domain_note.py:33-35 said the .mid ignores ornaments.
- RawNote/RawVoices names are duplicated (domain_line_plan vs melody_fill; emit vs surface_types). Widening RawNote touches 72 files, so the chord channel has to ride beside it.

===== consumers
[
 {
  "path": "src/common/domain_note.py",
  "symbol": "Note",
  "line": 21,
  "role": "The frozen domain record: pitch, onset, duration (Ticks), voice, degree, local_key, ornament.",
  "classification": "must_change",
  "chord_impact": "There is no field for extra pitches. A pitch-only tuple could not be engraved: the speller needs each tone's degree, and the degree cannot be derived from the pitch (S4.1-1 target-degree rule, 0179).",
  "proposed_handling": "Add a trailing `chord: tuple[tuple[int,int], ...] = ()` of (pitch, degree). Same duration and local_key as the line note, no accidental of its own. Validate only under `if self.chord` (hot path): sorted, distinct, never the line pitch, MIDI range, degree 1..7. Verified in a scratch probe: equality, replace and pickle (old pickles load with ()) are unchanged; hash values change but nothing orders by them. Also fix the stale ornament comment at lines 33-35."
 },
 {
  "path": "src/emission/emit.py",
  "symbol": "spell_and_emit / RawVoices",
  "line": 29,
  "role": "Shared spell-and-emit tail for surface_render, gait_span, realize_emit, sectional, solo_line and solo_line_passage: per-voice (onset, dur, natural_midi, degree) -> spell_lines -> Note (no local_key), sorted by (onset, voice).",
  "classification": "must_change",
  "chord_impact": "The 4-tuple has no slot for chord tones. Appending them as extra tuples in a voice's list puts them inside the LINE that spell_lines reads with neighbour logic.",
  "proposed_handling": "Add an optional keyword channel (per voice and onset: a tuple of (natural_midi, degree)), spell it in the same spell_lines call, and attach it to the Note. Empty by default, so byte-identical. Never widen RawNote (72 files unpack it)."
 },
 {
  "path": "src/theory/grid_harmony_spelling.py",
  "symbol": "spell_lines / spell_line / _sounds_natural / _revert_augmented_seconds",
  "line": 264,
  "role": "The L025 raise component: line-scope passes that read neighbours, plus cross-voice suppression run to a fixpoint.",
  "classification": "must_change",
  "chord_impact": "Outside the call, a chord tone goes unraised and unsuppressed, giving a false relation inside one hand. Inside a line, it corrupts the descent, augmented-second and _leads logic.",
  "proposed_handling": "Accept chord tones per line index as non-line members. Raise them by the slot (their raised form is a chord pc). An octave or unison of the line note takes the line note's final spelling. They suppress and are suppressed in _sounds_natural, and are never a neighbour. Default empty, so byte-identical. Do not copy pseudo_third.py:178's separate call."
 },
 {
  "path": "src/surface/surface_render.py",
  "symbol": "render_surface",
  "line": 67,
  "role": "The Scarlatti emission point: raw from deploy and accompany -> contracts -> spell_and_emit -> assert_in_range -> parallels log -> replace(local_key=from_key) at line 115.",
  "classification": "must_change",
  "chord_impact": "Chord tones from the deployment or accompaniment have no route to the Note.",
  "proposed_handling": "Thread the families' chord channel into spell_and_emit. The replace at 115 already keeps the field. The contracts and the range guard must also see chord tones."
 },
 {
  "path": "src/surface/surface_contract.py",
  "symbol": "assert_accompaniment_chord_tones / introduced_parallels / assert_lead_in_band",
  "line": 33,
  "role": "S6 construction contracts on RawNotes, run at the mint point.",
  "classification": "must_change",
  "chord_impact": "A non-chord-pc or out-of-band chord tone, or parallels made by a left-hand octave doubling, pass unseen.",
  "proposed_handling": "Run each contract over the chord tones too. Build the parallels probe from the line plus its chord tones."
 },
 {
  "path": "src/common/range_guard.py",
  "symbol": "assert_in_range",
  "line": 14,
  "role": "Born-in-compass guard; reads n.pitch.",
  "classification": "must_change",
  "chord_impact": "An out-of-compass chord tone passes.",
  "proposed_handling": "Check every chord pitch against the voice's instrument."
 },
 {
  "path": "src/driver_outputs.py",
  "symbol": "_score_render_events (note_events, score_events)",
  "line": 82,
  "role": "One _Event per Note from n.pitch, for the .note (Bob's input) and the .mid.",
  "classification": "must_change",
  "chord_impact": "Chord tones are silently missing from the .note and the .mid: the hidden-from-Bob failure.",
  "proposed_handling": "Expand every Note through ONE canonical sounding-notes function into co-onset, equal-duration events on the same channel (the form Device D already writes). Rows are sorted (onset, -pitch), so order is not output-bearing."
 },
 {
  "path": "src/driver_sidecar.py",
  "symbol": "build_humanise_sidecar",
  "line": 114,
  "role": "Serialises performed notes as pitch/onset/duration/voice JSON for the .human.mid and the lab replay.",
  "classification": "must_change",
  "chord_impact": "Chord tones are absent from the humanised render.",
  "proposed_handling": "Use the same expansion. snap_chord_onsets then handles the co-onset members. Byte-identical when there are no chords."
 },
 {
  "path": "src/output/ornament_realise.py",
  "symbol": "realise_ornaments / _trill",
  "line": 59,
  "role": "Expands a trill sign into 32nd notes for the .mid renders.",
  "classification": "must_change",
  "chord_impact": "_trill builds new Notes, so a trilled note's chord tones are dropped.",
  "proposed_handling": "Refuse ornament plus chord at Note construction, or realise the chord tones as held notes under the trill. Expand chords after this pass."
 },
 {
  "path": "src/output/score_source.py",
  "symbol": "build_score_source / _split_one",
  "line": 86,
  "role": "Per-voice line -> spell_voice(midis, degrees, local_keys) -> tied NotatedNotes (assert degree 1..7 and midi == spelling).",
  "classification": "must_change",
  "chord_impact": "Chord tones are never engraved.",
  "proposed_handling": "Before spell_voice, expand each chorded Note into extra per-voice entries: chord pitch, its own degree, the note's local_key, same onset and duration, no ornament. Everything downstream is already chord-aware."
 },
 {
  "path": "src/output/spelling.py",
  "symbol": "spell_voice",
  "line": 68,
  "role": "Letter = tonic letter advanced by degree-1; alter = fold(pitch, letter); upward chromatics re-spelled sharp.",
  "classification": "unaffected",
  "chord_impact": "Already handles co-onset members: _resolves_up_semitone looks at the next onset, and the repeated-pitch shortcut is harmless.",
  "proposed_handling": "None. It only REQUIRES each chord tone to carry a degree and to share the note's local_key."
 },
 {
  "path": "src/output/chord_group.py",
  "symbol": "group_chords",
  "line": 13,
  "role": "Groups same (onset, voice) notes into one stemmed chord, lowest member as head; asserts equal durations and distinct midi.",
  "classification": "unaffected",
  "chord_impact": "Works as soon as score_source expands. Its asserts are exactly the field's invariants.",
  "proposed_handling": "None."
 },
 {
  "path": "src/output/ly_note_tokens.py",
  "symbol": "note_token (+ ly_voice._chord_members, mx_note.build_note:83, mx_measure:118, layout_check_rules:86)",
  "line": 49,
  "role": "Backends: LilyPond <...> chord tokens, ornament on a chord, MusicXML <chord/>, REJECT on an ungrouped same-voice chord.",
  "classification": "unaffected",
  "chord_impact": "Already render same-voice chords.",
  "proposed_handling": "None. Optional degree lyrics on chord members stack; check they read well."
 },
 {
  "path": "src/theory/voice_line.py",
  "symbol": "_line_note (then _chord_head) / voice_lines",
  "line": 35,
  "role": "The one reading of a voice as its line (checker verticals, artefact detector): each co-onset group collapses to its LOWEST member; other overlaps are refused.",
  "classification": "must_audit",
  "chord_impact": "With the field: one Note, so the line note is read correctly in any register, and chord tones are invisible to vertical checks (as Device D members are today). With the co-onset form: lowest = line is WRONG for right-hand dyads below the melody.",
  "proposed_handling": "Field: no change; document that chord tones are certified at the seat and invisible to vertical checks. Co-onset form: choose the head by an explicit line marker, not by pitch."
 },
 {
  "path": "src/checker/part_slices.py",
  "symbol": "_top_line",
  "line": 66,
  "role": "The part kinds (fusion, collision) read each part by its TOP across co-onset groups.",
  "classification": "must_change",
  "chord_impact": "With the field, a left-hand chord's upper tones never reach the top, so fusion and collision are misread.",
  "proposed_handling": "Include chord pitches in struck/tops (via the expansion)."
 },
 {
  "path": "src/checker/piece_checker_final.py",
  "symbol": "_final_pitches",
  "line": 56,
  "role": "Final sonority (an ERROR kind) read from every sounding pitch.",
  "classification": "must_change",
  "chord_impact": "Final chord tones carried on a Note are missed: a full chord can read as a bare interval, or a fourth goes unseen.",
  "proposed_handling": "Read chord pitches."
 },
 {
  "path": "src/checker/piece_checker_repeat_runs.py",
  "symbol": "_onsets",
  "line": 95,
  "role": "Repeat-run law read with chords intact (a chord breaks a run); bowed solo only.",
  "classification": "must_audit",
  "chord_impact": "Silent on keyboard. On a bowed body, field chords would no longer break runs.",
  "proposed_handling": "Read through the expansion."
 },
 {
  "path": "src/checker/piece_checker_hand_reach.py",
  "symbol": "hand_reach_faults",
  "line": 21,
  "role": "Whether a hand-spanned body can hold each vertical.",
  "classification": "must_audit",
  "chord_impact": "keyboard_2 (Scarlatti) states hand_span null, so it is never judged. Where it is judged, field chord tones would be missed.",
  "proposed_handling": "Count chord tones via the expansion. Decide on a per-hand chord check for two-hand pieces (max_simultaneous 3, span 10; the playability vertical veto is still untriggered)."
 },
 {
  "path": "src/humanisation/chords.py",
  "symbol": "snap_chord_onsets",
  "line": 16,
  "role": "Re-unites a co-onset same-voice group on the head's shaped onset before articulation.",
  "classification": "unaffected",
  "chord_impact": "Correct once the sidecar is expanded; a chordless surface is byte-identical.",
  "proposed_handling": "None."
 },
 {
  "path": "src/exordium/exordium_perf.py",
  "symbol": "_apply_chord_roll",
  "line": 32,
  "role": "Spreads any vertical of 3+ attacks at the event level.",
  "classification": "unaffected",
  "chord_impact": "Sees expanded events. Inert in the shipped mixes.",
  "proposed_handling": "None."
 },
 {
  "path": "src/exordium/exordium_buildmid.py",
  "symbol": "_write_note / RealNoteWriter (+ midi/subject_writer_midi.write_note:75)",
  "line": 294,
  "role": ".note CSV from events, rows sorted (onset, -pitch).",
  "classification": "unaffected",
  "chord_impact": "Event-level: writes whatever events it is given.",
  "proposed_handling": "None; the expansion upstream does the work."
 },
 {
  "path": "src/tracer_plan_lines.py",
  "symbol": "render_span_line (+ driver.py trace_render_total:436)",
  "line": 67,
  "role": "L3 trace: notes per voice and the piece total.",
  "classification": "must_audit",
  "chord_impact": "A chorded Note counts as one, so the .trace understates sounding notes.",
  "proposed_handling": "Decide the count's meaning (line notes vs sounding pitches) and state it in the trace line."
 },
 {
  "path": "src/theory/harmony_realise.py",
  "symbol": "tie_suspensions",
  "line": 50,
  "role": "Merges a re-struck same-pitch suspension into the held note (replace duration) and refuses an ornamented re-strike (line 109).",
  "classification": "must_audit",
  "chord_impact": "A chorded re-strike would be merged and its chord silently dropped. Not on the Scarlatti path.",
  "proposed_handling": "Mirror the ornament assert: refuse unless both notes' chords are equal."
 },
 {
  "path": "src/episode/pseudo_third.py",
  "symbol": "doubled_notes / _candidates_from_seeds",
  "line": 68,
  "role": "Device D: the existing same-voice chord producer (co-onset Notes, spelled in a separate call).",
  "classification": "must_audit",
  "chord_impact": "With the field, the engine holds two representations of one fact.",
  "proposed_handling": "Migrate it to the field, or make the canonical expansion the only form readers see. Its separate spell_lines call is a coordination gap either way."
 },
 {
  "path": "tools/check_piece_cli.py",
  "symbol": "load_note_csv (+ checker/note_stream_reader.read_voices, tools/midi_read.py:102)",
  "line": 33,
  "role": "Rebuilds Notes from .note rows (degree 1).",
  "classification": "must_audit",
  "chord_impact": "Always yields chord tones as co-onset Notes, never the field.",
  "proposed_handling": "Add a test that the checker gives identical faults for in-memory field chords and their .note re-read."
 },
 {
  "path": "src/checker/piece_checker_beat_octaves.py",
  "symbol": "find_pair_metric_parallels (reported set, members dict)",
  "line": 177,
  "role": "The only place Notes are hashed: set/dict membership of (Note, Note).",
  "classification": "unaffected",
  "chord_impact": "Equality semantics are unchanged; output is sorted by t2, not hash.",
  "proposed_handling": "None."
 },
 {
  "path": "src/surface/surface_render.py",
  "symbol": "replace(n, local_key=...) stampers",
  "line": 115,
  "role": "Key stamps that leave the other fields alone; also cadence_render_pipeline:382, sectional:132, solo_line:144, realize_emit:62, realize_spun_delegate:81, entry_renderer:187, episode_renderer:277, exordium_span:217, gait_span:304.",
  "classification": "unaffected",
  "chord_impact": "replace keeps the chord; chord-tone degrees inherit the stamped key, which is correct.",
  "proposed_handling": "None."
 },
 {
  "path": "src/weave/weave_note.py",
  "symbol": "to_notes (+ weave_walk_seat.as_notes:95, render_finalise:94/118, corpus_check.movement_notes:169, tools/research/nvoice_checker_calibration:242)",
  "line": 51,
  "role": "Rebuild Notes by naming fields one by one.",
  "classification": "unaffected",
  "chord_impact": "Their inputs never carry chords; they would silently drop one if fed a chorded Note.",
  "proposed_handling": "None now; any future chorded path must not route through them."
 },
 {
  "path": "src/theory/stack_seat.py",
  "symbol": "seat (replace pitch by voice shift) (+ weave_stamp:79, weave_ep_nodes:75/95, weave_ep_sound:87, weave_alteration:76, weaver:64)",
  "line": 98,
  "role": "Pitch transposition by replace(pitch=...).",
  "classification": "unaffected",
  "chord_impact": "Subject-demo, certify and weave paths, never chorded. replace(pitch=) would leave chord tones untransposed.",
  "proposed_handling": "None now. Any transposer that can meet a chord must shift the chord too."
 },
 {
  "path": "src/playability/breath.py",
  "symbol": "_release_early (+ render_finalise:64, pseudo_third:146, cantus_variation_render:72/127, weave_presence:34, harmony_realise:115, episode_exchange:286, canon_image_cache:54)",
  "line": 130,
  "role": "Edits a note's duration or onset via replace.",
  "classification": "unaffected",
  "chord_impact": "The field shares onset and duration, so these edits stay consistent (an advantage over co-onset Notes, where only the head would shorten). Keyboards come back verbatim from apply_breaths.",
  "proposed_handling": "None."
 },
 {
  "path": "src/planner/spun_line_span.py",
  "symbol": "probe and plan Note constructors (+ spun_corun_fill:164/169, spun_corun_successor:71, spun_line_families:113/115, spun_line_gates:88, spun_line_problem:115, spun_runner_solve:51, realize_parallel_filter:34, spun_vertical:185/220/222, support_cost:25, playability_hand_reach:96, render_certified_context:42/90/92, weave_ep_join:63-64)",
  "line": 110,
  "role": "Keyword-built probe and plan Notes for vetoes and costs.",
  "classification": "unaffected",
  "chord_impact": "Default (); byte-identical.",
  "proposed_handling": "None."
 },
 {
  "path": "src/cadence/cadence_render_pipeline.py",
  "symbol": "_assemble_notes and other producers (cadence_gesture_render:196, canon_line:77/106, counterpoint/extract:43, entry_renderer_register:81, exordium_span_assembly:57, harmony_realise:162, arioso_accompaniment:49/76)",
  "line": 266,
  "role": "Note producers on the other genres' paths (266 is the ornament producer).",
  "classification": "unaffected",
  "chord_impact": "Default (); byte-identical.",
  "proposed_handling": "None. A future Scarlatti final chord would go through the cadence path."
 },
 {
  "path": "src/common/testing/dto_builders.py",
  "symbol": "a_note",
  "line": 61,
  "role": "Test builder for Notes.",
  "classification": "must_audit",
  "chord_impact": "Cannot build a chorded fixture.",
  "proposed_handling": "Add an optional chord kwarg. Must-reject fixtures: a duplicate tone, a tone equal to the line pitch, a degree out of range, ornament plus chord."
 },
 {
  "path": "src/common/domain_line_plan.py",
  "symbol": "RawNote (+ surface/melody_fill.RawNote:41, surface_types.RawVoices:28, emit.RawVoices:26)",
  "line": 32,
  "role": "The pre-spelling note: one alias tuple and a second dataclass with the same name; RawVoices is defined twice.",
  "classification": "must_audit",
  "chord_impact": "Widening it touches 72 files of 4-way unpacking.",
  "proposed_handling": "Leave it as it is. The chord channel rides beside it. The producers (melody_fill.fill_line via sequence_head, surface_beat_bass.beat_bass:62) belong to the surface slice."
 },
 {
  "path": "src/driver.py",
  "symbol": "all_notes.sort / apply_breaths",
  "line": 421,
  "role": "Canonical sort by (onset, voice); the breath pass.",
  "classification": "unaffected",
  "chord_impact": "Sort keys are explicit fields; keyboards come back verbatim.",
  "proposed_handling": "None."
 },
 {
  "path": "src/driver_weave_walk.py (deleted since)",
  "symbol": "ProcessPoolExecutor (Notes pickled between workers)",
  "line": 44,
  "role": "Pickles Notes across processes in memory.",
  "classification": "unaffected",
  "chord_impact": "Pickle round-trip verified with the extra field.",
  "proposed_handling": "None."
 },
 {
  "path": "src/analysis/proof/corpus_check.py",
  "symbol": "movement_notes / _assert_voices_monophonic / simultaneity_refusal",
  "line": 122,
  "role": "Corpus R6 reader; refuses double-stopped movements whole.",
  "classification": "unaffected",
  "chord_impact": "Corpus path only, never reached by composed chords. This is NOT the composing-path wall the task describes.",
  "proposed_handling": "None. The field could later express corpus double-stops, which is a separate question."
 }
]
