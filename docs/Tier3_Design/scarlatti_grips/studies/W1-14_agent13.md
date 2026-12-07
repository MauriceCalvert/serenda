> Historical record (G3d input study): it reads the code as it stood on 2026-10-09, before the grips landed. Its code facts are that day's; the built design is `../design.md`. Since then: a grip tone is marked by `Note.grip` (src/common/domain_note.py), and `theory.voice_line._line_note` (formerly `_chord_head`) reads a grip group's unmarked member as the line; the harpsichord hand span is 12 (operator ruling 2026-10-09, data/instruments/harpsichord.yaml); the toccata's two-part struck support (its chord members in `planner/support_plan.py` / `realizer/realize_support.py`) was deleted on 2026-10-09; and the genre `scarlatti` was renamed `essercizio` on 2026-10-11 (data/genres/essercizio.yaml). Names and paths below are corrected where a reader would follow them; the analysis is left as written.

===== missed
[
 {
  "path": "src/driver_capability.py",
  "symbol": "part_instrument (Instrument.monophonic=True)",
  "line": 113,
  "role": "The one builder of a part's Instrument. It hard-coded monophonic=True for every part (since derived from max_simultaneous, G3d), harpsichord hands included. The field has no reader (playability.md §7 lists it under 'Declared but inert').",
  "classification": "must_audit",
  "chord_impact": "Once a hand sounds chords, the Instrument says the hand is monophonic, which is false. Any future gate that reads the flag would refuse every chord, and the domain object contradicts the design today.",
  "proposed_handling": "Either derive the flag from the actuator (max_simultaneous > 1 means not monophonic) or delete the inert field, in the same commit as the chord change. Update playability.md §7 to match."
 },
 {
  "path": "docs/Tier1_Normative/vocabulary.md",
  "symbol": "Voice (§4, l.82), Part (l.171), Opening member (l.264); no term for one hand's simultaneity",
  "line": 171,
  "role": "The terminology authority: it wins every disagreement. It defines a part as 'one line bound to one actuator' and has no word for several pitches struck together by one part.",
  "classification": "must_change",
  "chord_impact": "'Chord tone' already means a member of the SLOT's chord throughout the code (assert_accompaniment_chord_tones, _nearest_chord_tone, chord_tone_degrees), and 'chord member' already means a spun window's diatonic offset. A Note field named `chord` or 'chord tones' collides with both. Every later doc and comment would be ambiguous.",
  "proposed_handling": "Define the new term (e.g. 'struck member' or 'hand chord') before any code is written, as one gesture of one part, never a voice. Name the field after it, not `chord`, and record the operator's 'a chord is one harmonic gesture, not N voices'."
 },
 {
  "path": "docs/Tier4_Specs/domain.md",
  "symbol": "Note specification",
  "line": 252,
  "role": "The Tier4 spec of the Note dataclass.",
  "classification": "must_change",
  "chord_impact": "It is already stale: it lists Fraction onset and duration, with no local_key and no ornament. A new field widens the gap, and doc drift is a defect.",
  "proposed_handling": "Rewrite the spec from common/domain_note.py, including the new field's invariants (same onset and duration, distinct, never the line pitch, degree and key rule), in the same commit."
 },
 {
  "path": "docs/Tier4_Specs/piece_checker.md",
  "symbol": "Input invariants ('monophonic voices (no overlapping notes within a voice)')",
  "line": 273,
  "role": "The checker's stated preconditions.",
  "classification": "must_change",
  "chord_impact": "This is already false: theory/voice_line admits an equal-duration co-onset double-stop. With hand chords it states the opposite of the design.",
  "proposed_handling": "Restate it: one line per voice; a co-onset chord or a field chord is read per the chosen convention; overlaps are still refused. Name which kinds read lines and which read the sonority."
 },
 {
  "path": "docs/Tier2_Architecture/playability.md",
  "symbol": "§7 'one monophonic line per voice, no chords today' (l.385), §10 (l.514), the inert monophonic flag (l.397)",
  "line": 385,
  "role": "The architecture statement of playability coverage.",
  "classification": "must_change",
  "chord_impact": "It says nothing emits a chord and that body_can_hold / the reach model are unexercised. Hand chords make both statements false, and Device D and the toccata support already do.",
  "proposed_handling": "Update it with the per-hand reach check that the chord step introduces (or record its absence on keyboard_2), in the same commit."
 },
 {
  "path": "corpus/samples/README.md",
  "symbol": ".note column rules ('read a voice's line straight off this column', 'top pitch first at a tie')",
  "line": 65,
  "role": "The .note reading convention that agents and Bob are pointed to (CLAUDE.md 'Parsing .note').",
  "classification": "must_audit",
  "chord_impact": "With chord rows on a track, the line cannot be read 'straight off' the pitch column. The top-first tie order makes a right-hand dyad read top-first, which is right for the right hand but wrong for a left-hand octave whose line is its bottom.",
  "proposed_handling": "Add one rule: rows sharing a track and offset are one hand's chord, and say how the line note is identified (convention or sidecar). Keep it consistent with bob.md and runbook S5."
 },
 {
  "path": "workflow/tools/lawcheck/check_m008.py",
  "symbol": "M008 module/function caps over the must-change modules (measured with its own _statement_lines and gitdate --follow)",
  "line": 1,
  "role": "The commit gate on size, for modules first added after 2026-06-29.",
  "classification": "must_audit",
  "chord_impact": "theory/grid_harmony_spelling.py is NEW (2026-07-05) at 79/80 SLOC, so a chord channel in spell_lines does not fit without splitting the module. driver_outputs.py is NEW at 76/80. Function headroom: render_surface 20/30, engrave_score 24/30, build_score_source 24/30, spell_line 24/30, draw_figure_plan 23/30, check_piece 28 (grandfathered module, but its own comments treat 30 as the cap). The readers' handling ('add a keyword channel', 'expand here') ignores this.",
  "proposed_handling": "Plan the splits up front: the chord raise rule goes in its own spelling module, and the expansion goes in its own output module called from driver_outputs and engrave. Measure each touched function's statement count before trusting the hook (CLAUDE.md Testing)."
 },
 {
  "path": "src/driver_breath.py",
  "symbol": "trace_breath_report (runner_by_bar -> None for scarlatti) -> checker/breath_report_stops.interruptions",
  "line": 27,
  "role": "The .trace breath-report line, computed in process on all_notes. scarlatti declares no texture preset, so runner_by_bar is None and each bar's runner is the voice with the MOST ATTACKS (breath_report_stops.py:35).",
  "classification": "must_audit",
  "chord_impact": "In the co-onset representation, a left-hand triad counts three attacks, so the left hand can be named runner in bars the right hand runs, and articulated_arrivals reads a co-onset sibling as 'the previous attack'. In the field representation, the in-process report reads lines while breath_census reads the .note rows, so the two disagree.",
  "proposed_handling": "Decide one surface for the report (attacks = distinct onsets per voice) and build it from the same canonical view in the driver and in breath_census."
 },
 {
  "path": "src/mix/consort_keyboard_seat.py",
  "symbol": "seated_levels (+ data/humanisation/balance.yaml keyboard_bass_seat_db 0.0 and the lead/duck depth)",
  "line": 22,
  "role": "Static per-hand level of a keyboard body; the duck sets which hand sits at unity. Calibrated by ear on single-note hands.",
  "classification": "must_audit",
  "chord_impact": "Left-hand octaves and triads sum two or three samples on the hand's channel, so the left hand gets louder against the right where it chords. That is a mix-balance change Bob cannot measure (CLAUDE.md: outside him).",
  "proposed_handling": "No code change up front. Deliver a render for the operator's ear and re-tune the duck depth only if he names an imbalance."
 },
 {
  "path": "src/humanisation/engine.py",
  "symbol": "SourceNote Protocol / humanise (PerfNote at 199, HumanisedNote at 221/325)",
  "line": 36,
  "role": "The humaniser's input contract (pitch, onset, duration, voice) and the types it rebuilds per note.",
  "classification": "must_audit",
  "chord_impact": "This is a silent-drop point for a field on Note. Anything not expanded before humanise() vanishes from the .human.mid. Under the writers reader's 'carry chord on the sidecar note, humanise the line, then copy timing onto the tones' design, none of these types has a slot, so the chord is lost between the sidecar and the events.",
  "proposed_handling": "Pick the seam. Either expand before humanise (and make the melodic, inégales and motor walks line-aware), or add a chord tuple to the sidecar note and to HumanisedNote and expand in humanise_events_and_articulation_from_sidecar. Add a must-reject test: a chorded note yields N .human.mid notes."
 },
 {
  "path": "src/humanisation/analysis_phrase.py",
  "symbol": "analyze_phrases (melody part's highest pitch per phrase = the phrase peak)",
  "line": 61,
  "role": "The per-phrase peak and boundary notes that shape timing and dynamics.",
  "classification": "must_audit",
  "chord_impact": "If expanded chord tones reach it, a chord tone above the right-hand line, or any tone on the melody part, can become the phrase peak, which moves the agogic and dynamic shaping off the melody.",
  "proposed_handling": "Read the peak from line notes only (the same line-only humanisation decision as analysis_melodic_voice)."
 },
 {
  "path": "tools/humanise_midi.py",
  "symbol": "main -> tools/midi_read.read_midi (each channel a voice)",
  "line": 78,
  "role": "Re-humanises a standalone .mid through the shipped humaniser.",
  "classification": "must_audit",
  "chord_impact": "Chord tones in a .mid come back as co-onset same-channel Notes with no line marker. The melodic walk, inégales and snap_chord_onsets (lowest head) then misread a right-hand chord.",
  "proposed_handling": "Document the limitation, or apply the same head convention the engine chooses. Low priority: an operator tool, not on the compose path."
 },
 {
  "path": "src/chromatic/panel_render.py",
  "symbol": "_humanised_events / _mechanical_events (also weave/weave_render_midi.write_surface_midi, subject_generator/subject_dcp_render, tools/weave_demo.py, tools/paired_ideas_demo.py)",
  "line": 147,
  "role": "Writers of .note/.mid events that read n.pitch directly and bypass driver_outputs.",
  "classification": "unaffected",
  "chord_impact": "None of their inputs carry chords, but each would silently drop a Note field: the exact failure that got render-only doubling rejected.",
  "proposed_handling": "With the field design, give the canonical expansion one home (output/), and have these writers call it or assert the field is empty."
 },
 {
  "path": "src/realizer/realize_support.py",
  "symbol": "realize_support (two-part support deleted 2026-10-09; members appended at line 97, degree from degree_in_key; certify drops members)",
  "line": 76,
  "role": "The toccata's struck-support producer: same-voice co-onset chord members in the bass's voice, through spell_and_emit (sectional.py:130-133).",
  "classification": "must_audit",
  "chord_impact": "The map cites it only as a precedent. A Note field leaves two representations of one fact (L017). Its certify DROPS a member that makes a parallel perfect, a WARNING kind, which the 2026-10-07 ruling makes a cost and never a veto or filter. Copying it for Scarlatti would break that ruling. Its members also go through spell_lines as melodic neighbours.",
  "proposed_handling": "Decide migration with the representation. Do not copy its veto: price chord-tone parallels as a cost. Under the field design, either move it onto the field or make the expansion the only form readers see."
 },
 {
  "path": "src/realizer/realize_chordal.py",
  "symbol": "realize_chordal (struck octave members at line 33; + planner/arioso_struck.struck_arrivals:39, composition_model/sectional_chordal)",
  "line": 19,
  "role": "The third live co-onset producer: the arioso bass doubled an octave BELOW at arrivals, so the ADDED note becomes the 'lowest = head' line.",
  "classification": "must_audit",
  "chord_impact": "Here the head convention is already inverted relative to the planned line (the doubling is the head). An octave member of a raised bass goes through spell_lines next to its partner, so the two can be spelled differently (needs a repro). This breaks any 'lowest member is the line' rule the Scarlatti design might adopt.",
  "proposed_handling": "Include it in the head-convention decision and in the joint spelling fix. Add a fixture: a raised-leading-tone bass struck in octaves must spell both members alike."
 },
 {
  "path": "src/realizer/realize_degree.py",
  "symbol": "degree_in_key",
  "line": 17,
  "role": "The mint-time pitch-to-degree helper (about 20 call sites). A raised chromatic maps to the degree below, so it spells sharp-side.",
  "classification": "must_audit",
  "chord_impact": "It is the existing way a co-onset member gets its degree (realize_support:97, realize_chordal:33). This contradicts the domain reader's claim that a degree 'cannot be derived from the pitch': it can at the producer, and only the writer is forbidden to derive it. A LOWERED chord tone (Neapolitan bII, which Scarlatti uses) would come out sharp-side (C# for Db) and misspell.",
  "proposed_handling": "Mint chord-tone degrees from the slot's own chord degrees (arioso_voicing.chord_tone_degrees) or the position arithmetic, not from degree_in_key, wherever a lowered tone can occur. Add a fixture for a bII chord tone."
 },
 {
  "path": "src/brief/brief_keys.py",
  "symbol": "GENRE_FILE_KEYS (closed top-level genre key set, #0380)",
  "line": 57,
  "role": "Refuses any top-level genre YAML key no reader reads.",
  "classification": "must_audit",
  "chord_impact": "If the chord opt-in is a top-level scarlatti.yaml (now essercizio.yaml) key rather than a surface: family, the genre load refuses it.",
  "proposed_handling": "Prefer the surface: block (surface_recipe), the only per-genre surface switch. Otherwise register the key here, with a must-reject fixture in tests/genre_block_keys_test.py."
 },
 {
  "path": "tools/research/mine_keyboard_texture.py",
  "symbol": "_staff_bars",
  "line": 35,
  "role": "The scarlatti.db reader behind figure_plan.yaml. It takes the upper STAFF's TOP note and the lower STAFF's BOTTOM note per onset and discards every other pitch.",
  "classification": "must_change",
  "chord_impact": "No chord fact can be mined without it (R10: study, then rules, then compose). A DCML actuator is a STAFF, not a hand (scarlatti_genre.md l.16; hand crossing is unmodelled, l.250), so 'right-hand chords 15%' is really upper-staff simultaneities, inner-voice polyphony included.",
  "proposed_handling": "Mine chord facts per staff onset beside the figure: size, interval to the line, position above or below, equal or unequal release, metric position. Report the staff/hand caveat and the unequal-release share, and keep the line = top (upper) / bottom (lower) convention it already uses."
 },
 {
  "path": "tests/surface_figure_test.py",
  "symbol": "check_beat_bass_strikes_on_the_planned_lower_cell (l.132) / check_beat_bass_moves_on_every_pulse (l.183)",
  "line": 183,
  "role": "Fixtures on the Scarlatti path. They assert len(lower)==onsets, 'never re-strikes a pitch' over consecutive tuples, and read the lead at an onset as max(..., key=onset).",
  "classification": "must_audit",
  "chord_impact": "If chord tones become extra RawVoices tuples (the co-onset route), these fixtures fail or silently pick an arbitrary co-onset member as 'the right hand above'.",
  "proposed_handling": "Keep the line fixtures on the line. Add separate chord fixtures, including must-reject ones (a chord tone out of compass, beyond the hand's span, or doubling the line pitch)."
 },
 {
  "path": "docs/Tier3_Design/scarlatti_genre.md",
  "symbol": "S4 G3 'What G3 does not address' (chords and octaves in either hand), S2.7",
  "line": 250,
  "role": "The live design and prediction record for the genre.",
  "classification": "must_change",
  "chord_impact": "The chord stage needs its study numbers (S2), rules, written prediction and recompose record here (way_of_working: analysis first, predict before run).",
  "proposed_handling": "Add a G-stage section: mined chord facts, the representation chosen, the head convention, veto vs cost per kind, and the written prediction for the four-piece recompose (E012)."
 },
 {
  "path": "docs/Tier3_Design/surface_algebra.md",
  "symbol": "family tables (DEPLOY/ACCOMPANY ... S4)",
  "line": 189,
  "role": "The documented closed set of surface families and their primitives.",
  "classification": "must_audit",
  "chord_impact": "If chords become a sixth surface family (the scarlatti-path option), the algebra's family list and recipe contract change.",
  "proposed_handling": "Update it in the same commit if a family is added; otherwise state that chords ride the figure plan."
 }
]

===== reclassified
[
 {
  "path": "src/output/spelling.py",
  "symbol": "spell_voice",
  "was": "unaffected (domain-emission)",
  "should_be": "must_audit",
  "why": "Two passes read co-onset members as the line's neighbours. (1) The 'repeated pitch, same frame' shortcut compares note i with i-1, so a member between two equal line notes breaks it, and a line note that was respelled sharp-side is no longer held. (2) _resolves_up_semitone picks the NEAREST note at the next onset, so a flat-folded line note can be respelled sharp because a chord MEMBER of the next chord sits a semitone above it. The writers reader already rated it must_audit; the two readers disagree."
 },
 {
  "path": "src/humanisation/chords.py",
  "symbol": "snap_chord_onsets",
  "was": "unaffected (domain-emission)",
  "should_be": "must_audit",
  "why": "It snaps a group onto the LOWEST member's shaped onset. A right-hand chord expanded before humanisation therefore takes the timing of the tone under the melody, not the melody's. Changing the head rule moves the duetto and toccata .human.mid bytes."
 },
 {
  "path": "src/checker/piece_checker_parallels.py (+ piece_checker_beat_octaves.py, metric_parallels)",
  "symbol": "_check_parallel_perfects / find_pair_parallels; _check_beat_octaves; _check_metric_parallels",
  "was": "unaffected (checker-playability)",
  "should_be": "must_audit",
  "why": "Keeping these on lines is a DESIGN choice that needs an operator ruling, not a fact. Under 'Out of the rut', veto-or-cost is read from the checker's own severity (fault_cost), so a generator can price a parallel made by a chord tone (e.g. a left-hand octave doubling against the right-hand line) only if some checker reading reports it, or the operator rules it out. Both precedents (pseudo_third._drop_parallels, realize_support.certify) VETO this WARNING kind, which the 2026-10-07 ruling forbids."
 },
 {
  "path": "src/checker/breath_report.py",
  "symbol": "surface_of / measure_breath",
  "was": "unaffected (checker-playability)",
  "should_be": "must_audit",
  "why": "scarlatti has no texture preset, so runner_by_bar is None and breath_report_stops.interruptions picks each bar's runner by ATTACK COUNT. In the co-onset representation a left-hand triad counts 3. Under the field, in-process (lines) and breath_census (.note rows) disagree. See driver_breath under missed."
 },
 {
  "path": "src/checker/piece_checker_chromatic.py, src/checker/piece_checker_geometry.py",
  "symbol": "_check_chromatic_warrant (unwarranted_chromatic ERROR), _check_ranges (range ERROR)",
  "was": "no change needed (implied by the scarlatti-path verdict that on the co-onset route 'every downstream reader already exists')",
  "should_be": "must_change under EITHER representation",
  "why": "check_piece passes both ERROR kinds `by_voice` from _split_by_voice -> voice_lines, which collapses each co-onset group to its head. Co-onset members are therefore invisible to two ERROR gates. Range is caught only by the render-time range_guard assert; an unwarranted chromatic member is caught nowhere. The scarlatti-path claim that the co-onset route needs no checker teaching does not hold."
 },
 {
  "path": "src/publisher/video_beatmap.py",
  "symbol": "quarter_anchors (per (channel, pitch) count parity .mid vs .human.mid)",
  "was": "unaffected (writers-engraving)",
  "should_be": "must_audit",
  "why": "The .mid comes from score_events and the .human.mid from the humanise sidecar. Under the writers reader's own recommended design (carry chords on the sidecar note, expand after humanising), the two renders expand at different seams. Any divergence fails `publish --video`. The note-readers reader rated it must_audit."
 },
 {
  "path": "src/surface/melody_fill.py",
  "symbol": "fill_line (third-statement guard) -- rationale only",
  "was": "must_audit, on the stated ground that 'the checker's literal-repeat gate reads chords intact (checker.repetition.notes_by_voice)'",
  "should_be": "must_audit, with the ground corrected",
  "why": "check_piece passes literal_repeat `by_voice` LINE heads (piece_checker.py:200). Only the .note pre-audition gate (tools/research/repetition_load -> find_loops via notes_by_voice) reads chord rows, as consecutive (onset, -pitch) events. Chords that vary under a literally repeated line do not rescue the compose gate, and the CLI gate can disagree with it."
 }
]

===== design_questions
[
 "REPRESENTATION (L017): which single form carries a hand chord? Options: a Note field; the existing co-onset sibling Notes plus an explicit line marker; or the field with Device D (pseudo_third), toccata support (realize_support) and arioso struck octaves (realize_chordal / arioso_struck) migrated onto it. Three live producers already use co-onset Notes, so a field without migration means two representations.",
 "HEAD / LINE CONVENTION: voice_line._chord_head (now _line_note), chord_group and snap_chord_onsets all take the LOWEST member as the line. The miner reads the upper staff's TOP and the lower staff's BOTTOM. Should the head be read from the part's formation `function` (line -> top, foundation -> bottom)? What happens to arioso_struck, whose added octave-below member is the head today? Can a right-hand chord tone ever sit ABOVE the line, or a left-hand one below it, and if so which is the 'real bass' for unrooted_arrival and final_sonority?",
 "NAMING: 'chord tone' and 'chord member' already mean slot-chord members in code and in vocabulary.md. What is the new term (vocabulary.md wins), and what is the field called?",
 "DEGREE: must each chord tone carry its own degree? Every engraving path needs one (spell_voice and NotatedNote assert 1..7). Is it minted from the slot's chord degrees (chord_tone_degrees) or from degree_in_key? degree_in_key is the producer precedent, but it spells a lowered tone such as bII sharp-side. Must it share the line note's local_key, given that render_surface stamps spec.from_key after minting degrees in frame.local_keys[i] (the dominant-prep re-key)?",
 "SPELLING: chord tones must be spelled in the SAME spell_lines call as the lines (cross-voice natural suppression) but never as line neighbours. spell_and_emit already mis-spells co-onset members (the toccata survives only because no member is a raised natural). Is the fix shared, with toccata and duetto bytes allowed to move? grid_harmony_spelling.py is at 79/80 SLOC under M008, so where does the code go?",
 "INTRA-HAND CROSS RELATION: if a chord tone is raised (G#) while its own hand's line sounds or just sounded the natural (G), is that a fault, a cost, or legal? Measure it on scarlatti.db first.",
 "CHECKER SCOPE: which kinds see chord tones? The ERRORs (range, unwarranted_chromatic, final_sonority, unresolved_struck_second across hands) almost certainly must. Do parallel_perfect, beat_octaves and metric_parallels see them? If not, how is a doubling's parallel priced as a generator cost, when fault_cost reads only checker severity? Does literal_repeat's cell include chord tones? Do voice_crossing and voice_unison use the hand ENVELOPE (one key in two hands)?",
 "INTRA-HAND DISSONANCE: Scarlatti's acciaccatura seconds (6.0% of left-hand chords, 1.4% right-hand) and inner sevenths: legal, a cost, or refused at the producer until a rule is designed? None of them may become an ERROR kind without an operator ruling.",
 "PLAYABILITY: keyboard_2 states hand_span null, so no reach check runs on a two-hand piece. Add a per-hand check from the voice's own actuator (ActuatorReach.can_hold)? The harpsichord span is 10, which refuses the octave (30.8% of left-hand chord spans), so does the operator rule 12 (R8's precedent) or a measured value? Do 4-note chords (3.3% of left-hand) exceed max_simultaneous 3? Is one key struck by both hands HARD?",
 "DURATION: the field (and the co-onset convention) requires equal duration. In scarlatti.db, 38% of right-hand co-onset groups release unequally (held note under a moving line). Is that in or out of scope? Part of it is the DCML actuator being a STAFF, not a hand: what is the hand-attribution rule for mined chord facts, given that hand crossing is unmodelled?",
 "WHERE IT IS PLANNED: does the figure plan draw which onsets carry chords (pre-grid, new salt, RESTATE copies the bar before's pattern), or a post-grid stamp, if chords must follow arrivals or cadential bars? Which surface step picks the pitches: before or after beat_bass, which reads only one right-hand pitch per onset? Is it a sixth surface family or a figure-plan fact?",
 "FALLBACKS: when a planned chord has no admissible tone (compass, span, ERROR kinds), is it dropped and traced, as the precedents do? Under 'fallbacks are illegal' and 'no greedy completion', does a dropped tone count as a fallback, or must it be a priced choice in the search?",
 ".NOTE / RE-READ PARITY: chord tones are written as extra rows (no new column, so every other genre stays byte-identical). How does check_piece_cli, repetition_cli or breath_census tell the line row from the chord rows: by convention, or by a `<stem>.chords` sidecar written only for chorded pieces? The CLI and the compose gate must give the same faults; who owns the test?",
 "HUMANISATION: either humanise the line only and copy its onset, duration and velocity onto the chord tones (the sidecar and HumanisedNote then need a chord slot), or expand first and teach the melodic, inégales, motor-offset, phrase-peak and snap walks the head. Struck together or rolled? Rolling is the operator's taste, and the only rolling target groups across voices.",
 "MIX: left-hand octaves and triads sum on one channel. Bob cannot judge balance (CLAUDE.md), so is a render delivered for the operator's ear on the duck depth?",
 "ORNAMENT + CHORD: refuse it at construction, or define a trill over held chord tones? ornament_realise._trill rebuilds Notes and drops any field, and assert_performable refuses a held tone under 32nds.",
 "FINAL CHORD: Scarlatti closes on thick chords and left-hand octaves, but the cadence stamp is shared code (soprano and bass only). Is a final chord in scope, gated so that every other genre stays byte-identical?",
 "COUNTS AND TRACE: does '.trace L3 N notes', batch_summary `notes=` and the publish log count line attacks or sounding pitches? Can a chord tally appear only when non-zero (Q1 byte-identity)? Are the chord-plan draws traced (D003)? The figure-plan draw itself is not traced today.",
 "SHARED CHORD-PATH BUGS: the LilyPond member accidental takes the head's glyph, stems are read from the head only, a chord can split across staves at an excursion's edge, and played length phrases only the last member. Fixing them moves toccata, duetto and prelude bytes. Fix them in this change (Scarlatti's density will expose them) or gate the fix on provenance?",
 "E011: the 2% screen (probe_notes_moved) counts only REMOVED notes, so an additive chord change reads 0% moved and prints 'Revert it'. Confirm that the bar does not apply to a fault the operator named, and decide whether to fix the tool.",
 "DOC DRIFT TO CLEAR IN THE SAME COMMIT: vocabulary.md, Tier4 domain.md (already stale), piece_checker.md input invariants, Tier2 playability.md, humanisation.md:37, notation_output.md S3.10, bob.md and runbook S5, corpus/samples/README.md, the playability.py and voice_line.py docstrings, domain_note.py:33-35 (the ornament comment is already wrong), scarlatti_genre.md, and surface_algebra.md if a family is added. Also Instrument.monophonic=True hard-coded for the hands."
]
