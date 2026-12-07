> Historical record (G3d input study): it reads the code as it stood on 2026-10-09, before the grips landed. Its code facts are that day's; the built design is `../design.md`. Since then: a grip tone is marked by `Note.grip` (src/common/domain_note.py), and `theory.voice_line._line_note` (formerly `_chord_head`) reads a grip group's unmarked member as the line; the harpsichord hand span is 12 (operator ruling 2026-10-09, data/instruments/harpsichord.yaml); the toccata's two-part struck support (its chord members in `planner/support_plan.py` / `realizer/realize_support.py`) was deleted on 2026-10-09; and the genre `scarlatti` was renamed `essercizio` on 2026-10-11 (data/genres/essercizio.yaml). Names and paths below are corrected where a reader would follow them; the analysis is left as written.

===== summary
VERDICT: the proposed `Note.chord: tuple[int, ...]` field is not needed, and it is the more invasive of the two routes. The generation path already has a canonical one-hand chord: extra `Note`s in the SAME voice, at the SAME onset, with the SAME duration (the "equal-duration double-stop path"). The duetto's Device D uses it (`src/episode/pseudo_third.py`), and so did the toccata's chord technique (`src/realizer/realize_support.py`, whose members were deleted 2026-10-09; `realize_chordal.py`, `planner/arioso_struck.py`, via `composition_model/sectional.py:130-133`). The toccata route goes through the same `emission.emit.spell_and_emit` the scarlatti surface uses.

The operator's rule is met: the members share the voice id, so a chord is one gesture, not N voices. The cited monophonic assert (`src/analysis/proof/corpus_check.py:122 _assert_voices_monophonic`) is analysis-only and refuses corpus movements. The generation line reader, `src/theory/voice_line.py:3-7`, explicitly admits "an equal-duration double-stop".

Every downstream reader already exists:
- checker heads: `piece_checker_timeline._split_by_voice`
- crossing never pairs a voice with itself
- part kinds read the TOP (`part_slices._top_line`)
- harmony, repetition and final-sonority checks read every note
- `output.chord_group` engraves the chord
- `output.spelling.spell_voice` spells each note from its own degree and local_key
- `humanisation.chords.snap_chord_onsets` strikes the members with the head

A chord field would instead need a per-tone degree (for the speller, finding 0179) and a raise decision. It would also need every writer and every checker kind taught a second pitch channel, and it would hide the tones from every one of them until each was taught.

WHERE THE CHORD PLAN IS DECIDED. Two stages.

(1) WHICH NOTES (seeded draw, A005).
- Where: `planner.figure_plan.draw_figure_plan` (figure_plan.py:118). It is called from `PeriodicModel.build_spans` through `figure_plan_for_piece` (periodic.py:371).
- How: new per-metre chord facts mined into `data/mined/scarlatti_binary/figure_plan.yaml`:
  - per hand, the chord rate by onset position and duration in the cell;
  - the size;
  - the kind (RH third or sixth below the line; LH octave, third or sixth, triad).
- The draw runs on its own salt beside `_SALT` 911 and `_LOWER_SALT` 919, so roles, cells and shifts stay identical. The result is stored as new `FigurePlan` fields, aligned to `cells` / `lower_cells` by onset index. A RESTATE bar copies the bar before's chord pattern.
- What is available there: the metre table, total_bars, the seed, and the drawn roles, cells, shifts and lower_cells. No pitches and no harmony: the grid is planned later, at periodic.py:397. If the plan must read harmony (e.g. chords at arrivals or cadential bars), it must be drawn or stamped after `plan_harmonic_grid` with a second `replace` of the specs. Before that point only `cadences` and `key_journey` are known.

(2) WHICH TONES (deterministic).
- Where: `surface.surface_render.render_surface`, between the accompaniment call (line 95) and `spell_and_emit` (line 104). It could be a sixth surface family; only scarlatti declares a `surface:` block, so no other genre is touched.
- What is available there:
  - `lead`: the RH line as RawNote (onset, dur, natural midi, degree);
  - `lower`: the LH line;
  - `frame.melody_frame`: per-bar local_keys, mel_base / bass_base (the bar's chord root as a diatonic position), mel_low / mel_high;
  - `slot_at(grid, onset)`: local_key, function, numeral, root_pc, chord_pcs, raised_natural_pcs, is_dominant_prep. There is one whole-bar slot per figuration bar on this path; cadence bars follow the template;
  - `spec.figure_plan`;
  - `scoring.voice_capability(v).max_simultaneous`: 3 per harpsichord hand;
  - the instrument reach: span 10 (now 12).
- Member choice: from `arioso_voicing.chord_tone_degrees(slot, local_key)` or position arithmetic in `frame.local_keys[i]`, e.g. RH member pos = line pos − 2 or − 5; degree = (pos % 7) + 1; natural midi = `key_pos_midi(key)(pos)`.
- Members are certified against both lines, as `realize_support.certify` does. Playability and checker ERROR kinds are vetoes; the WARNING kinds (parallels, crossing) are costs.

HOW THE TONES REACH THE NOTES.
- Members are appended as 4-tuples to `raw[voice]` of their own hand. RawNote does not change.
- `spell_and_emit` mints the Notes. `render_surface` stamps the local_key (line 115). `PeriodicModel.render_model_body` extends the piece (periodic.py:455). `driver.stamp_notes` passes them to `all_notes`.
- Nothing on this path ties or trims a body note afterwards.

What MUST change on the path:
- the miner, loader, FigurePlan and draw;
- render_surface (the new step);
- surface_contract.introduced_parallels: it feeds `find_pair_parallels`, which takes one monophonic list per voice;
- spell_and_emit / spell_lines: today they spell a voice's co-onset members as consecutive melodic notes;
- the SurfaceRecipe / loader, if the step is a declared family.

The cadence stamp puts ONE pitch per voice per onset: soprano and bass only, the interior fill excised, and the periodic Form never retrieves a Bach final. So there is no final chord today; one would be a separate, gated opt-in in shared code. No ornament planner runs on the scarlatti body. The only `Note.ornament` is the cadence's trill sign on the soprano's penultimate note.

===== consumers
[
 {
  "path": "data/genres/essercizio.yaml",
  "symbol": "surface: block / plan_models",
  "line": 28,
  "role": "Declares the five surface primitives (two_voice / figure_cells / sequence_head / beat_bass / voice_led_veto) and the slice the figure plan is drawn from (scarlatti_binary, line 12). `idiom: chordal` (line 10) is a taxonomy label and produces no chords.",
  "classification": "must_change",
  "chord_impact": "Nothing in the recipe asks for chords, so every hand stays one note per onset.",
  "proposed_handling": "Opt in here: either a sixth surface family key (e.g. `chords: <primitive>`) or the chord facts carried by the figure plan alone. Only scarlatti declares `surface:`, so no other genre is touched."
 },
 {
  "path": "src/common/domain_surface.py",
  "symbol": "SurfaceRecipe / _FAMILIES",
  "line": 19,
  "role": "The five-family recipe type; each field is asserted to be a non-empty key.",
  "classification": "must_change",
  "chord_impact": "Only if the chord step is a declared family: the type has no slot for it.",
  "proposed_handling": "Add the field (and the _FAMILIES entry) if chords become a family. scarlatti.yaml is the only surface: user, so the change is byte-safe for other genres."
 },
 {
  "path": "src/surface/surface_recipe.py",
  "symbol": "surface_recipe_from_block",
  "line": 136,
  "role": "Parses the genre YAML surface: block against a CLOSED key set read from SurfaceRecipe's fields.",
  "classification": "must_change",
  "chord_impact": "A new `chords:` key is refused as undeclared until the type grows it, and then becomes mandatory for every surface: block.",
  "proposed_handling": "It follows SurfaceRecipe automatically (it reads fields()). Decide required vs optional explicitly, and add a must-reject fixture."
 },
 {
  "path": "src/composition_model/periodic.py",
  "symbol": "PeriodicModel.build_spans (figure plan draw + stamp)",
  "line": 363,
  "role": "Draws the FigurePlan (`figure_plan_for_piece`, line 371) and stamps it on every span (line 388). This happens BEFORE `plan_harmonic_grid` (line 397).",
  "classification": "must_change",
  "chord_impact": "This is the plan seam where which-notes-carry-chords must be drawn (A005: RNG only in the planner). Harmony is not yet known here.",
  "proposed_handling": "Draw the chord facts inside draw_figure_plan on a new salt. If they must read the grid (arrivals, cadential bars), stamp them after line 406 with a second replace of `figurations`, keeping the invariants check."
 },
 {
  "path": "src/composition_model/periodic.py",
  "symbol": "_departure",
  "line": 152,
  "role": "Reads the first lead pitch of the cadence stamp that follows a span: `min(notes, key=onset).pitch` among the lead voice's cadence notes.",
  "classification": "must_audit",
  "chord_impact": "Today cadence stamps carry one pitch per voice, so it is unaffected. If chord tones are ever put on a cadence stamp, a co-onset member makes `min(..., key=onset)` pick an arbitrary pitch of the chord.",
  "proposed_handling": "Leave it while cadences stay chordless. If final or cadence chords are added, read the voice's head or line pitch explicitly (theory.voice_line or a declared line note)."
 },
 {
  "path": "src/composition_model/periodic.py",
  "symbol": "PeriodicModel.render_model_body",
  "line": 416,
  "role": "Loops over the spans and calls render_surface with `placed=notes` (the piece so far) and `departure`, then extends `notes`.",
  "classification": "unaffected",
  "chord_impact": "It forwards whatever render_surface returns; members ride along. `placed` will then contain the previous span's members.",
  "proposed_handling": "No change. If the chord step reads `placed` for seam parallels, it must read `voice_lines` heads plus members explicitly, not the raw list."
 },
 {
  "path": "src/composition_model/periodic.py",
  "symbol": "generate_pair / _surface_variant / _sings_head",
  "line": 213,
  "role": "Draws the subject and makes its Kopfmotiv the head (intervals and durations) and the register targets.",
  "classification": "unaffected",
  "chord_impact": "The head is a monophonic shape; chord tones decorate the realised line, not the head.",
  "proposed_handling": "None."
 },
 {
  "path": "src/composition_model/periodic.py",
  "symbol": "plan_spine / _binary_cadence / _medial_contract / _drone_pitch",
  "line": 241,
  "role": "Binary key plan, medial and final cadences, drone (none for scarlatti).",
  "classification": "unaffected",
  "chord_impact": "These are structure-only.",
  "proposed_handling": "None."
 },
 {
  "path": "src/planner/figure_plan.py",
  "symbol": "draw_figure_plan / _lower_part / figure_plan_for_piece",
  "line": 118,
  "role": "The seeded per-bar draw of RH role, cell and shift (salt 911) and the LH cell (salt 919) from the measured table.",
  "classification": "must_change",
  "chord_impact": "This is where WHICH onsets carry chords, and how many tones of what kind, must be drawn. Today no chord fact exists.",
  "proposed_handling": "Add a chord draw per hand on a NEW salt, so roles, cells, shifts and lower_cells stay bit-identical. Indexed by bar and cell-onset; a RESTATE bar copies the previous bar's chord pattern. Only measured probabilities are used, none authored."
 },
 {
  "path": "src/planner/figure_plan_load.py",
  "symbol": "MetreFigures / _metre / parse_figure_plan",
  "line": 181,
  "role": "Validates figure_plan.yaml per metre by EXACT key sets (exact_keys) and count consistency.",
  "classification": "must_change",
  "chord_impact": "A chord table in the YAML is refused as an unknown key, and without it the planner has no rates.",
  "proposed_handling": "Add the chord block (per hand: rate by onset position or duration, size and kind counts) with exact-key validation. Re-mine with tools/research/mine_keyboard_texture.py."
 },
 {
  "path": "src/common/domain_figure_plan.py",
  "symbol": "FigurePlan",
  "line": 22,
  "role": "Per piece-bar roles, cells, shifts and lower_cells, with alignment asserts. Read by figure_cells, sequence_head and beat_bass.",
  "classification": "must_change",
  "chord_impact": "There is no field to carry a chord plan to the render.",
  "proposed_handling": "Add per-bar chord fields for RH (aligned to cells) and LH (aligned to lower_cells). Assert alignment, and assert that a restated bar's chords equal the bar before's. Only scarlatti builds a FigurePlan."
 },
 {
  "path": "src/analysis/keyboard_texture.py",
  "symbol": "module (upper line = top note of each onset)",
  "line": 4,
  "role": "The miner's reader: the RH figure is the TOP note of each onset of the upper staff. Chords are discarded.",
  "classification": "must_change",
  "chord_impact": "No chord statistics exist to draw from. It also shows that Scarlatti's RH line is the TOP of its dyads, which matters for the head convention.",
  "proposed_handling": "Mine the chord facts beside the figure (via tools/research/mine_keyboard_texture.py and analysis.keyboard_texture_table), recording member position relative to the line (below or above), interval, duration and metric position. This is the study step R10 requires before composing."
 },
 {
  "path": "src/surface/surface_render.py",
  "symbol": "render_surface",
  "line": 67,
  "role": "Dispatches register, rhythm, deployment (line 90) and accompaniment (line 95). Then the contracts (99-100), the RawVoices merge (101-103), spell_and_emit (104), assert_in_range (106), the parallel log (107) and the local_key stamp (115).",
  "classification": "must_change",
  "chord_impact": "This is the only point where both hands' realised lines, the slot and the frame coexist. Chord tones must be chosen and certified here, before spelling.",
  "proposed_handling": "Add the chord step after `lower` and before the contracts: for each planned onset, pick members from chord_tone_degrees(slot, frame.local_keys[i]) and certify them. Hard: compass, hand span via ActuatorReach.can_hold, max_simultaneous, members equal in length to their head, distinct midi, and no interleaving of hands (RH lowest above LH highest). WARNING kinds (parallels, crossing) are COSTS. Append members as co-onset 4-tuples to their own voice's raw list. Members must get their degree in frame.local_keys[i], the same key the line used; assert it equals spec.from_key, since line 115 stamps from_key on every note."
 },
 {
  "path": "src/surface/surface_contract.py",
  "symbol": "introduced_parallels",
  "line": 206,
  "role": "Builds Notes from lead and lower and calls find_pair_parallels per accompaniment voice, for logging.",
  "classification": "must_change",
  "chord_impact": "find_pair_parallels takes one MONOPHONIC list per voice (piece_checker_parallels.py:109). With co-onset members in a list, verticals_for_pair's `_walk_ticks` samples one note per attack arbitrarily, so the result is wrong.",
  "proposed_handling": "Feed it the lines only (call it before members are merged, or collapse with voice_lines). Certify members separately, pairwise against each other line, as realize_support.certify does."
 },
 {
  "path": "src/surface/surface_contract.py",
  "symbol": "assert_accompaniment_chord_tones",
  "line": 192,
  "role": "Asserts every LH tone's pc is in its slot chord, or a raised leading tone.",
  "classification": "must_audit",
  "chord_impact": "LH members pass if built from chord tones, which makes it a useful guard. RH members are not covered (it reads `lower` only).",
  "proposed_handling": "Run it over the LH members too (it iterates every tuple, so it will if they are in `lower`). Add the same chord-tone contract for RH members, since a RH chord member is never a passing tone."
 },
 {
  "path": "src/surface/surface_contract.py",
  "symbol": "assert_lead_in_band",
  "line": 180,
  "role": "Asserts every lead tuple lies in [mel_low, mel_high] (the RH instrument's sounding compass).",
  "classification": "must_audit",
  "chord_impact": "A RH member a sixth below a low line note can leave the compass (RH range 53-89).",
  "proposed_handling": "The chord step must drop a member out of compass before this. Run the contract over line and members alike."
 },
 {
  "path": "src/surface/surface_figure.py",
  "symbol": "figure_cells / _plan",
  "line": 202,
  "role": "Returns each span bar's planned RH cell; _plan (191) asserts plan coverage.",
  "classification": "must_audit",
  "chord_impact": "It reads cells only. If the chord plan is aligned to cells it must cover the same bars.",
  "proposed_handling": "Extend _plan's coverage assert to the chord fields. No rhythm change."
 },
 {
  "path": "src/surface/surface_figure.py",
  "symbol": "sequence_head",
  "line": 226,
  "role": "The RH line: fill_line over the plan's roles and shifts to the arch goals and the departure; returns RawNotes.",
  "classification": "unaffected",
  "chord_impact": "It returns the monophonic line. Chords are added after it if the chord step is a post-pass.",
  "proposed_handling": "Keep the line monophonic. Do not realise chords inside the deployment, or the line guards below would read members."
 },
 {
  "path": "src/surface/melody_fill.py",
  "symbol": "fill_line (incl. the literal third-statement guard)",
  "line": 206,
  "role": "Builds the RH line bar by bar (STATE / RESTATE / FREE / landing), with a guard against a figure said three times literally (lines 256-260). The literal_repeat ERROR otherwise fires.",
  "classification": "must_audit",
  "chord_impact": "Unaffected as long as members are added after it. The checker's literal-repeat gate reads chords intact (checker.repetition.notes_by_voice), so identical lines with identical chords are still caught by this guard. A restated bar must restate its chords so the figure reads as a restatement.",
  "proposed_handling": "No change to the line logic. The chord step reproduces a RESTATE bar's chord pattern moved by the same shift."
 },
 {
  "path": "src/surface/melody_fill.py",
  "symbol": "_stated_head / _treated / _run / _run_step / _reached_anchor / _moved_figure",
  "line": 96,
  "role": "Line pitch decisions: head intervals, pulse-note treatment, runs, the opening chord tone within a sixth (reads raw[-1].midi), restatement moves.",
  "classification": "unaffected",
  "chord_impact": "They decide one line position per onset and read only the line's own previous note.",
  "proposed_handling": "None. They keep producing the line the members hang on. The member picker needs the line's diatonic POSITION, which RawNote does not carry: recover it from (degree, midi, frame.local_keys[i]), or have fill_line expose positions."
 },
 {
  "path": "src/surface/melody_fill.py",
  "symbol": "RawNote (dataclass) / assert_asymmetric",
  "line": 41,
  "role": "Pre-spelling line note; D006 palindrome check on the line.",
  "classification": "unaffected",
  "chord_impact": "Line-only.",
  "proposed_handling": "None."
 },
 {
  "path": "src/surface/surface_beat_bass.py",
  "symbol": "beat_bass",
  "line": 272,
  "role": "Lays ONE LH line, one chord tone per planned LH onset, by the gait search. `events = sorted(lead)` (287) and mel_bar (295-298) are read for the vertical against the RH.",
  "classification": "must_audit",
  "chord_impact": "If RH members are merged into `lead` BEFORE this runs, sorted 4-tuples put the highest co-onset pitch last, so `_mel_pitch_at` sees the RH TOP. The bass's below-the-melody, consonance and parallel tests then ignore the RH's lower member (hand interleave or dissonance against the member). LH chord members are also planned on lower_cells onsets.",
  "proposed_handling": "Order the step: line, then bass, then members (RH and LH), certifying members against both lines, so this stays byte-identical. Do not merge RH members into `lead` before beat_bass. LH members are added after `_gait_bass_line` (line 304) in the bass voice, at the bass note's onset and duration."
 },
 {
  "path": "src/gait/gait_bass.py",
  "symbol": "GaitBassBeat / _gait_bass_candidates / _gait_bass_line / _swept",
  "line": 36,
  "role": "Per-pulse legal bass: chord tone below `mel_midi` (a single RH pitch), consonant, parallel-clean, seam-imperfect; preference-first line with full lookahead.",
  "classification": "must_audit",
  "chord_impact": "It models one RH pitch per pulse and one bass pitch. It cannot see RH members. It is shared with the shelved dance gait (byte-identity).",
  "proposed_handling": "Unchanged if members come after the bass. If the bass must instead read the RH's lowest sounding pitch, add a gated field like `prefer_motion` (default False keeps the dance gait identical)."
 },
 {
  "path": "src/gait/gait_span.py",
  "symbol": "_bass_beats / _melodic_anchors",
  "line": 116,
  "role": "_bass_beats builds the per-pulse beats from mel_bar / mel_events (`_mel_pitch_at`, `_mel_pitch_just_before`); _melodic_anchors (93) gives the arch goals.",
  "classification": "must_audit",
  "chord_impact": "Co-onset RH tuples in mel_bar or mel_events make 'the melody at this onset' the last-sorted (highest) pitch.",
  "proposed_handling": "Keep RH members out of the lists passed here, by ordering the step after the bass. _melodic_anchors is unaffected."
 },
 {
  "path": "src/gait/gait_melody_walk.py",
  "symbol": "_mel_pitch_at / _mel_pitch_just_before",
  "line": 142,
  "role": "The melody pitch sounding at or just before an onset, from (onset, dur, midi, degree) rows.",
  "classification": "must_audit",
  "chord_impact": "They assume one row per onset; with a chord they return whichever co-onset row sorts last.",
  "proposed_handling": "Unchanged if they only ever see the line. If not, take an explicit head."
 },
 {
  "path": "src/gait/gait_melody_walk.py",
  "symbol": "_walk_melody_pitches / _nearest_chord_tone / _CHORD_OFFSETS",
  "line": 68,
  "role": "The span's last-bar walk to the departure; nearest-chord-tone snap; chord offsets (0, 2, 4, 7).",
  "classification": "unaffected",
  "chord_impact": "These are line pitch helpers.",
  "proposed_handling": "None. _CHORD_OFFSETS / _nearest_chord_tone may serve the member picker in diatonic positions."
 },
 {
  "path": "src/surface/surface_frame.py",
  "symbol": "two_voice",
  "line": 93,
  "role": "Builds the MelodyFrame plus `ranges`, which holds ONLY the LH planning band; lead voice 0, accompaniment voice 1.",
  "classification": "must_audit",
  "chord_impact": "The chord step needs each hand's compass, span (reach) and max_simultaneous. The frame carries neither the RH range (only mel_low/high) nor any reach.",
  "proposed_handling": "Read them from `scoring` inside render_surface (`voice_capability(v).max_simultaneous`, the actuator reach via playability), or add them to SurfaceFrame. The frame's own geometry is unchanged."
 },
 {
  "path": "src/register/melody_skeleton.py",
  "symbol": "build_frame / MelodyFrame",
  "line": 80,
  "role": "Per-bar local_key (the slot at the bar's start), mel_base / bass_base (the bar's chord root as a diatonic position seated at the register targets), mel_low / mel_high.",
  "classification": "unaffected",
  "chord_impact": "It supplies what the member picker reads.",
  "proposed_handling": "None. The chord step reads local_keys[i] and mel_base[i] (root position) to place members diatonically."
 },
 {
  "path": "src/surface/surface_voicing.py",
  "symbol": "VOICER / voice_led_veto (arioso_voicing.candidate_voicings)",
  "line": 157,
  "role": "The injected voicer. beat_bass ignores it ('inert'). candidate_voicings seats a chord across three ACCOMPANIMENT VOICES.",
  "classification": "unaffected",
  "chord_impact": "It is not read on this path.",
  "proposed_handling": "Optional reuse: `arioso_voicing.chord_tone_degrees` (line 26) gives the slot's chord tones as degrees in the local key, including a genuine raised leading tone, which is exactly the member picker's degree source. candidate_voicings' cost ordering could rank LH triad seatings."
 },
 {
  "path": "src/surface/surface_types.py",
  "symbol": "RawVoices / Deploy / Accompany",
  "line": 27,
  "role": "The pre-spelling tuple contract (onset, duration, natural_midi, degree) per voice.",
  "classification": "unaffected",
  "chord_impact": "Co-onset 4-tuples in one voice's list already express a chord (the realize_support / realize_chordal precedent).",
  "proposed_handling": "No change on the double-stop route. A Note.chord field would force a 5-tuple through every RawNote unpacking (`for o, d, m, g in ...`) across src/, which is another reason against it."
 },
 {
  "path": "src/common/domain_line_plan.py",
  "symbol": "RawNote",
  "line": 32,
  "role": "The one home of the 4-tuple RawNote; PlannedWindow asserts its shape.",
  "classification": "unaffected",
  "chord_impact": "Same as surface_types.",
  "proposed_handling": "None."
 },
 {
  "path": "src/emission/emit.py",
  "symbol": "spell_and_emit",
  "line": 29,
  "role": "Sorts each voice's tuples by onset (line 40), spells every voice as ONE line through spell_lines (41-47), and mints Notes with each tuple's own degree.",
  "classification": "must_change",
  "chord_impact": "Co-onset members are spelled as successive MELODIC notes of the hand's line. spell_line's pass-1 descent exception, pass-2 ascending submediant and `_revert_augmented_seconds` all read i/i+1 adjacency. So a member can be raised or reverted by its chord neighbour or by the next line note. Example: an A-minor RH with a G# member under the line B, followed by the line's F, reads G#->F as an augmented second and reverts the member to G natural over an E-major chord. And a line F->G# separated by a member no longer gets its melodic-minor raise. It is shared by the gait, the VM and the sectional (toccata) renderers.",
  "proposed_handling": "Spell each voice's HEAD line as today and the members per slot (raise iff pc in raised_natural_pcs and the raised form is a chord pc), or as their own lines, as Device D does (`pseudo_third.py:178`). Keep all notes in the cross-voice suppression (`_sounds_natural`) so no false relation appears inside a slot. Byte-identical when a voice has no co-onset group, which covers every current genre except the toccata's chord bodies. Those survive today only because their members are never raised naturals."
 },
 {
  "path": "src/theory/grid_harmony_spelling.py",
  "symbol": "spell_line / spell_lines / _revert_augmented_seconds / _sounds_natural",
  "line": 264,
  "role": "The line-scope raise engine (L025/L007): pass 1 chord raises with a stepwise-descent exception, pass 2 ascending 6th, the aug-2nd revert fixpoint, and cross-voice natural suppression.",
  "classification": "must_change",
  "chord_impact": "Every pass assumes `midis` is a monophonic line in onset order (lines 88-113, 241-261), so chord members corrupt both their own spelling and the line's.",
  "proposed_handling": "Either the caller (spell_and_emit) separates heads from members, or spell_lines takes members as a separate input spelled by slot. Do not teach the line passes to skip co-onset entries ad hoc."
 },
 {
  "path": "src/theory/grid_harmony.py",
  "symbol": "slot_at",
  "line": 117,
  "role": "The harmonic slot at an onset.",
  "classification": "unaffected",
  "chord_impact": "It is read, not changed.",
  "proposed_handling": "The member picker reads slot_at(onset): local_key, function, numeral, root_pc, chord_pcs, raised_natural_pcs, is_dominant_prep."
 },
 {
  "path": "src/common/domain_harmony.py",
  "symbol": "HarmonicSlot",
  "line": 16,
  "role": "What is known per slot. On this path that is one whole-bar slot per figuration bar (harmonic_planner.py:25-26, no clock passed by periodic); cadence bars follow the template's bass harmonic rhythm; dominant-prep bars are re-keyed to the cadence key (harmonic_planner_dominant.py:134-139).",
  "classification": "unaffected",
  "chord_impact": "It already gives everything a member needs (chord_pcs, root_pc, raises, key, function). Sub-bar harmony does not exist, so a member on a weak pulse is a chord tone of the BAR's chord.",
  "proposed_handling": "None. Note that the prep re-key means frame.local_keys[i] can differ from spec.from_key on a span's last bar(s), so assert the member's key equals the stamped one."
 },
 {
  "path": "src/common/range_guard.py",
  "symbol": "assert_in_range (called at surface_render.py:106)",
  "line": 106,
  "role": "Per-voice compass gate on the spelled span notes.",
  "classification": "must_audit",
  "chord_impact": "Members are checked too (good). A spelled raise can push an edge member out of compass.",
  "proposed_handling": "Certify compass on the natural pitch plus a possible raise before spelling. Keep the gate as the net."
 },
 {
  "path": "src/driver_pipeline.py",
  "symbol": "cadence_notes",
  "line": 116,
  "role": "The one home of a cadence's sound; the periodic path stamps medial and final through it.",
  "classification": "unaffected",
  "chord_impact": "Template stamps sound one soprano and one bass note per onset (cadence_render_pipeline.render_cadence line 289; interior fill excised, docstring 302-306). The periodic Form never retrieves a Bach final (`final_running_subdivision` None, `final_frame_authentic` False). So there is no final chord, and nothing here puts more than one pitch in a hand.",
  "proposed_handling": "No change for body chords. A Scarlatti final chord (thick, LH octaves) would be a new opt-in in SHARED code (every genre stamps here), gated so other genres stay byte-identical, and it must re-check _departure."
 },
 {
  "path": "src/cadence/cadence_render_pipeline.py",
  "symbol": "_assemble_notes (cadential trill SIGN)",
  "line": 229,
  "role": "Mints the stamp's Notes and puts the trill SIGN on the soprano's penultimate note (lines 246-268).",
  "classification": "must_audit",
  "chord_impact": "The trill note carries no chord tone today. If one ever did, output/ornament_realise.realise_ornaments (line 58) would expand the head into 1/32 notes beside a full-length member: an unequal co-onset group that voice_lines (D008) and chord_group refuse.",
  "proposed_handling": "Keep chord tones off ornamented notes (assert it in the chord step), or teach ornament_realise to keep chord members. That is outside this slice."
 },
 {
  "path": "src/planner/ornament_devices.py",
  "symbol": "ornamented / clean",
  "line": 72,
  "role": "The toccata arioso's WRITTEN-OUT 32nd trill or turn on a CellRow line (sectional_arioso / arioso_plan).",
  "classification": "unaffected",
  "chord_impact": "It is not on the periodic/scarlatti path. Nothing plans an ornament on the scarlatti body; the only Note.ornament in a scarlatti piece is the cadence trill sign.",
  "proposed_handling": "None. If scarlatti later plans ornaments (its corpus 32nds are 'written-out ornaments', figure_plan.py docstring), the planner must not put one on a note carrying chord tones."
 },
 {
  "path": "src/common/domain_note.py",
  "symbol": "Note",
  "line": 21,
  "role": "pitch, onset, duration, voice, degree, local_key, ornament.",
  "classification": "must_audit",
  "chord_impact": "No field is needed for the tones themselves on the double-stop route. The open question is the HEAD: theory.voice_line._chord_head (line 23; now `_line_note`, line 35) takes the LOWEST co-onset member as the line. That is right for the LH (bass at the bottom) but WRONG for Scarlatti's RH, whose line is the TOP of its thirds and sixths. Every head-reading check (vertical pairs, dissonance, crossing, artefact detector) would read the RH member as the RH line.",
  "proposed_handling": "Prefer a minimal explicit marker (e.g. a defaulted `chord_member: bool = False`, byte-identical) that voice_line._chord_head (now `_line_note`) honours before falling back to the lowest. Device D and the toccata are then unchanged. This is smaller and safer than `chord: tuple[int, ...]`, which needs per-tone degrees and teaching every writer and checker. The checker/writer slices must confirm."
 },
 {
  "path": "src/common/domain_scoring.py",
  "symbol": "Scoring.voice_capability / VoiceCapability.max_simultaneous",
  "line": 142,
  "role": "Per-voice capability; harpsichord hands max_simultaneous 3 (data/instruments/harpsichord.yaml).",
  "classification": "must_audit",
  "chord_impact": "It is the gate on chord size; today only Device D's gate and the sectional Form read it.",
  "proposed_handling": "The chord step caps the total notes per hand at max_simultaneous (line + members)."
 },
 {
  "path": "src/playability/playability_reach_model.py",
  "symbol": "ActuatorReach.can_hold",
  "line": 33,
  "role": "One hand holds `pitches` iff count <= max_simultaneous, inside compass, and the spread is <= span (harpsichord span 10; now 12).",
  "classification": "must_audit",
  "chord_impact": "Span 10 REFUSES a one-hand octave (12). Octaves are 26% of Scarlatti's LH chords. keyboard_2's body states `hand_span: null`, so reach_bodies() is empty and the checker's hand_reach (driver_pipeline.py:336) never runs on scarlatti. The producer is the only guard.",
  "proposed_handling": "Certify every chord with can_hold in the producer. LH octaves need an operator ruling (e.g. keyboard_2 hand_span 12, R8's ruled span, which today lives only on keyboard_3). That also switches the checker's hand_reach on for every keyboard_2 genre, so measure it first."
 },
 {
  "path": "src/analysis/proof/corpus_check.py",
  "symbol": "_assert_voices_monophonic",
  "line": 122,
  "role": "Analysis-only (rung R6): refuses double-stopped corpus movements before check_piece.",
  "classification": "unaffected",
  "chord_impact": "It is not on the generation path. The generation line reader admits equal-duration double-stops (theory/voice_line.py:3-7).",
  "proposed_handling": "None. This is the 'wall' the brief cites, and it is not a wall for generated pieces."
 }
]

===== precedents
One mechanism exists on the generation path, and it is fully wired: the EQUAL-DURATION CO-ONSET SAME-VOICE NOTE (a "double-stop"). Extra Notes share the voice id, onset and duration of a line note. It has three producers today:

1. DEVICE D, the duetto pseudo-third (src/episode/pseudo_third.py:68 doubled_notes).
   - Gate: episode_pseudo_third.pseudo_third_admitted (line 11) requires max_simultaneous >= 2.
   - The double is a diatonic tenth above the lower-seated line. It is spelled as its OWN line through spell_lines (line 178).
   - It is bound to a real attack at that attack's duration (_bind_to_real_attacks, 124).
   - It is dropped when it leaves the compass, makes a parallel perfect (_drop_parallels, find_pair_parallels) or sits over a leap (_drop_leapt, 101).
   - It is appended AFTER the episode's suspension ties (render_finalise.py:190), so no tie splits a chord.

2. THE TOCCATA CHORD TECHNIQUE (sectional Form, toccata.md S4/S6c).
   - planner/support_plan.py member_options/chord_members (58/70; deleted 2026-10-09): triad tones only, never a seventh or a raised natural, capped at max_simultaneous.
   - realizer/realize_support.py certify (44; deleted 2026-10-09): each member at least a whole tone below the runner, inside the compass, no parallel perfect from the previous strike. Members are appended to the SUPPORT voice's RawVoices at the bass's onset and duration (lines ~95-99).
   - planner/arioso_struck.py struck_arrivals with realizer/realize_chordal.py:31-33: the bass doubled an OCTAVE BELOW at arrivals, in the same voice, gated by body_can_hold. Here the added note becomes the head.
   - composition_model/sectional.py:130-133 sends these co-onset tuples through the SAME emission.emit.spell_and_emit the scarlatti surface uses. This is the closest template for scarlatti.

How it flows downstream:
- theory/voice_line.voice_lines (57) and _chord_head (23; now `_line_note`): LOWEST member = the line; unequal co-onset durations are refused (D008).
- checker/piece_checker_timeline._split_by_voice (28): the vertical and line checks read heads, so members are deliberately invisible to them.
- piece_checker_crossing: a voice is never paired with itself.
- part_slices._top_line: the part kinds read the TOP.
- checker/piece_checker_harmony (chord_not_stated) and piece_checker_final (final sonority, from pitches): every note.
- checker/repetition.notes_by_voice: chords kept intact.
- output/chord_group.group_chords (13): the lowest note is the stem head; equal duration and distinct midi are asserted.
- output/spelling.spell_voice: the letter comes from each note's own degree and local_key; co-onset notes are skipped in _resolves_up_semitone.
- humanisation/chords.snap_chord_onsets (16): members re-joined onto the head's onset.
- playability hand_reach: only for formation bodies that state hand_span; keyboard_2 states none.
- The .note writer writes every Note, so Bob sees the members.

What does NOT sound more than one pitch per voice:
- Cello and violin: the solo line avoids double stops by design (domain_plan_figuration.py:149, realize_context.py:88).
- Cadence stamps: soprano and bass only (cadence_render_pipeline.py:302-306); retrieved Bach finals are multi-VOICE, not multi-note per voice (cadence/final_hold.py), and periodic never retrieves one.
- Arpeggios (counterpoint/arpeggiate.py and the spun figures) are linear.
- Ornaments are linear: the Note.ornament trill SIGN is expanded into successive 1/32s by output/ornament_realise.py, and the arioso's 32nds are written out by planner/ornament_devices.py.

===== risks
1. HEAD CONVENTION (the main design wall). The line readers take the LOWEST co-onset member as the voice's line (theory/voice_line.py:23-35). Scarlatti's RH line is the TOP of its dyads (the miner reads the top note, analysis/keyboard_texture.py:4), and 92% of RH chords are thirds or sixths, so a member most likely sits below the line. Every head-reading check (parallels and spacing vs the LH, dissonance treatment, crossing, the artefact detector) would then judge the member as the RH line, and the real melody goes unchecked. Putting members above the line changes the audible tune. An explicit head marker on Note (defaulted, honoured by _chord_head, now `_line_note`) fixes this without touching Device D or the toccata, but it is a cross-slice change to checker and theory.

2. SPELLING. spell_and_emit / spell_lines spell a voice's co-onset members as melodic neighbours (grid_harmony_spelling.py:88-113, 241-261). This corrupts both member and line raises in minor (the leading tone and the raised sixth). The shared tail serves the gait, the VM and the sectional renderers, so a fix must be byte-identical when no co-onset group exists. The toccata's chord bodies already hit this latently and avoid it only because their members are never raised naturals.

3. HAND SPAN. The harpsichord actuator span is 10 (harpsichord.yaml), and LH octaves are 26% of Scarlatti's LH chords. keyboard_2 states `hand_span: null`, so the checker's hand_reach never runs on scarlatti and the producer is the only playability guard. Octaves need an operator ruling (span 12). Setting hand_span on keyboard_2 also switches the hand_reach WARNING on for every keyboard_2 genre.

4. MEMBERS ARE INVISIBLE TO THE VERTICAL CHECKS (piece_checker_timeline docstring). The precedent certifies at source by VETO (Device D; toccata `certify`). Since the operator's 2026-10-07 ruling, generators may veto only ERROR kinds and playability; parallels and crossing are WARNINGs (constants_piece.py:185-193) and must be COSTS. Yet the checker never sees a member's parallel, so the producer's own cost and trace is the only record. This partly reproduces the 'hidden from the checker' objection the operator raised against render-only doubling. Notes are not hidden from Bob or from the repetition, harmony and final checks.

5. ORDERING. If RH members are merged into `lead` before beat_bass, the bass search reads only the RH top (`_mel_pitch_at` returns the last-sorted tuple) and can sit above or against a RH member. Members must come after both lines and be certified against both. Otherwise the gait bass search, shared with the shelved dances, needs a gated change.

6. PLAN INFORMATION. The figure plan is drawn before the harmonic grid exists (periodic.py:371 vs 397). A chord rate that depends on harmony or arrivals needs a post-grid stamp. A member a plan schedules may also find no admissible pitch at render. Dropping it (the precedent) must be traced (D003) and must not become a silent fallback; consider costing kinds rather than dropping.

7. KEY STAMP. render_surface stamps local_key=spec.from_key on every note (line 115), while degrees are minted in frame.local_keys[i], which a cadence's dominant-prep bar can re-key (harmonic_planner_dominant.py:134-139). Members must use the same key as their line, and an equality assert is cheap.

8. ORNAMENT INTERACTION. A chord member on a trilled note makes ornament_realise emit an unequal co-onset group, which voice_lines and chord_group refuse. Keep chords off ornamented notes. No body ornament exists on scarlatti today.

9. FINAL CHORD. A Scarlatti final chord would live in the shared cadence stamp, which needs a gated opt-in and a re-check of _departure.

10. NO MINED CHORD DATA. figure_plan.yaml and its exact-key loader have no chord facts; mining comes first (R10: study, then rules, then compose).
