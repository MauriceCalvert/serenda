> Historical record (G3d input study): it reads the code as it stood on 2026-10-09, before the grips landed. Its code facts are that day's; the built design is `../design.md`. Since then: a grip tone is marked by `Note.grip` (src/common/domain_note.py), and `theory.voice_line._line_note` (formerly `_chord_head`) reads a grip group's unmarked member as the line; the harpsichord hand span is 12 (operator ruling 2026-10-09, data/instruments/harpsichord.yaml); the toccata's two-part struck support (its chord members in `planner/support_plan.py` / `realizer/realize_support.py`) was deleted on 2026-10-09; and the genre `scarlatti` was renamed `essercizio` on 2026-10-11 (data/genres/essercizio.yaml). Names and paths below are corrected where a reader would follow them; the analysis is left as written.

===== summary
VERDICT: a `Note.chord` field is safe for byte-identity in this slice, because every checker and playability reader sees only `Note.pitch`. A field that every check ignores by default is invisible to the whole gate, so each rule that must judge chord tones has to opt in through one accessor. The rest stay unchanged.

How the checker works today. `check_piece` (src/checker/piece_checker.py:105) takes a flat `list[Note]` in memory. The CLI rebuilds that list from `.note` rows (tools/check_piece_cli.py:33). The checker reads each voice two ways:
- **As its LINE** (`_split_by_voice` -> theory/voice_line.voice_lines). Each co-onset, equal-duration group collapses to its LOWEST member, the "head". Unequal durations at one onset are refused as a D008 overlap.
- **As raw notes.** Only a few rules do this: final sonority, chord stated, rooted arrivals, pitch field, span boundary, hand-offs, hand reach, repeat runs, and the part kinds (which read each part by its TOP).

Every vertical rule is PAIRWISE between line notes, at common offsets (`verticals_for_pair`), on strong beats (`_strong_verticals`) or on metric grids (`grid_verticals_for_pair`). `VerticalPair` holds one Note per voice. So the assumption "one sounding pitch per voice at a time" holds in every vertical rule. The only multi-pitch thing in the checker is the 6/3 fourth relaxation, which reads the other VOICES' pitches. No spacing check exists; it was removed on 2026-07-11.

Proposed judging model, which follows the operator's rule that "a chord is one harmonic gesture, not N voices":
- **Two readings at each instant:**
  - LINES(t): each voice's line note.
  - SONORITY(t): each voice's line note plus its chord tones.
- **Rules that read LINES only (must NOT see chord tones):** D013 `parallel_perfect`, W4 `beat_octaves`, `metric_parallels`, `literal_repeat`, `bar_shape_repeat`, the leap test of `masked_resolution`, and every R015 treatment test.
- **Rules that read the SONORITY (must learn chord tones):** `range`, `final_sonority`, `unwarranted_chromatic`, `unresolved_struck_second`, `unprepared_dissonance`, `exposed_second`, `exposed_second_over_sustain`, the maskers of `masked_resolution`, `cross_relation`, `chord_not_stated`, `unrooted_arrival`, `voice_crossing` (as a hand ENVELOPE: upper hand's lowest pitch below lower hand's highest), `voice_unison`/one-key-twice, and hand reach.
- **A chord tone has no conduct of its own.** Its approach and departure are its gesture's, meaning its line note's. A dissonance involving a chord tone is legal when any of these holds:
  - (a) it is consonant in chord context; chord tones join `other_pitches` for the 6/3 rule;
  - (b) the other member is a LINE note that treats it (R015's either-voice lenience);
  - (c) both pitches are tones of the slot's planned chord (`chord_pcs`, e.g. the seventh of V7). This needs the grid passed to R015; `check_piece` already holds it.
- **A struck 2nd involving a chord tone counts as resolved** when the same hand's next attack holds a pitch within a step of it. This is the chord moving as voices, as `support_plan.chord_members` (deleted 2026-10-09) paired members "low to low".

Playability is a real hole, not just a reading. keyboard_2 (data/formations/keyboard_2.yaml:15) states `hand_span: null`, so `reach_bodies` returns nothing and no hand check runs on a two-hand piece. A per-hand check is needed: line note plus chord tones held by the voice's own actuator, via `ActuatorReach.can_hold` (count <= `max_simultaneous` 3, the hand's span, the hand's own range).

harpsichord.yaml gave each hand `span: 10` (lines 33, 46), which refuses the octave (now `span: 12`, ruling 2026-10-09). Measured on scarlatti.db (69 sonatas, read-only):
- LH chord spans: 30.8% are exactly 12 and 32.8% exceed 10; p90 12, p99 14.
- RH chord spans: 11.6% are exactly 12; p90 12. Spans up to 40 occur because a DCML actuator is a staff, not a hand.
- R8's ruled 12 (`ruled_hand_span`) is the precedent. The span value needs an operator ruling.

Laws:
- D013 is stated between voices, so reading parallels between lines only fits it and the operator's rule.
- No law in laws.md refuses a doubled leading tone or octaves created by doubling.
- The doubled leading tone is a generator COST by precedent: `weave_walk_against.doubled_leading` (Bob), `planner/chordal_cost.py` (S6l.13), and `support_plan`, whose chord members are never a seventh or a raised natural since Bob Dm/1002. Chord tones should follow the same pattern: a cost, never a veto (Out of the rut).
- L003 and the `range` ERROR require chord tones inside the compass. For a keyboard voice that is the body's UNION compass, so a hand's own range is enforced only by `can_hold`.
- L025 / finding 0179: the checker never reads `Note.degree` (the CLI fills it with 1), so it needs pitches only. The speller does need a degree per chord tone, so `chord: tuple[int, ...]` of MIDI alone is not enough for spelling. A (pitch, degree) record per tone, sharing the line note's `local_key`, would serve both.

===== precedents
One precedent is ALREADY LIVE, so the "wall" is not absolute inside the engine. A voice may carry an equal-duration double-stop, written as extra Notes with the same voice, onset and duration (theory/voice_line.py:1-35, `_line_note` at line 35, then `_chord_head` at line 23, which asserts equal durations).

How it flows today:
- **Readers.** The checker and `theory.artefact_detect` read the LOWEST member as the head, the "real line". The extra members are deliberately invisible to `_split_by_voice` and so to every line and vertical rule: parallels, R015, struck second, exposed seconds, masked resolution, chromatic warrant, cross relation, crossing, unison, range, literal_repeat.
- **Rules that read raw notes and so do see the members:**
  - `final_sonority`, which reads every pitch. #0399 calibrated it that way because per-voice lines "discarded 159 double-stopped endings".
  - `check_chord_stated`, `check_rooted_arrivals` and `check_pitch_field`.
  - `check_repeat_runs`, which reads chords intact; BWV 1008/1 bars 59-62 passes only that way.
  - The part kinds, which read each part by its TOP (`part_slices._top_line`).
  - Hand-offs, span boundary, and `reach_faults` / `_one_key_twice`.
- **Writers and performance.** The engraver groups the members as a chord with the same lowest head (`output.chord_group`). Humanisation re-snaps the members' onsets (`humanisation.chords.snap_chord_onsets`). The corpus harness refuses double-stopped movements outright (`analysis/proof/corpus_check.py` `_assert_voices_monophonic` line 122, `simultaneity_refusal`).

Producers of that representation, each CERTIFYING its members at source because the checker cannot see them:
1. **Duetto Device D**, `episode/pseudo_third.py`: the lower line doubled a diatonic tenth above. A double must coincide with a real attack at that attack's duration, stay inside the leader's compass, form no parallel perfect against any real voice (via `find_pair_parallels`), and double only a head reached and left by step. It runs at most 3 beats (Kirnberger II.6).
2. **Toccata struck support** (deleted 2026-10-09), `planner/support_plan.py` with `realizer/realize_support.py`: chord members ride in the BASS's voice, so the head is the bass. They are triad tones only, never the seventh and never a raised natural (Bob Dm/1002: an unresolved seventh, "a doubled leading note", a false relation). They are certified a whole tone or more below the runner, inside the compass, with no parallel perfect from the previous strike's member. Members that fail are dropped and traced.

Other precedents:
- **Struck chords as N VOICES** on `keyboard_3` (`planner/chordal_search.py`, `planner/arioso_struck.py`, `planner/sequence_plan.py` (deleted 2026-10-09)), certified by `body_can_hold` at plan time. This is the sub-voice model the operator refused for hands.
- **`Note.ornament`**: a planner-owned sign. Writers engrave it, the `.note` and `.mid` writers ignore it, and no checker rule reads it. It is the model for "a field the checker ignores by default".
- **The woven C2 stamp-chord fidelity** (`checker/woven_stamp_chord_fidelity.py`): report-only, not gating. It holds "the leading tone sounds in at most one part" at a cadence's V, the only doubled-leading-tone reading in `src/checker`.

===== risks
1. **Two chord representations.** The live co-onset convention (head = lowest member) and a new `Note.chord` field would break L017. Either the duetto and toccata producers migrate to the field, or every sonority reader must expand both.
   - The `.note` round trip turns field chord tones back into co-onset rows. `tools/check_piece_cli.load_note_csv` then reads the LOWEST member as the line.
   - For a Scarlatti right hand, whose melody is the TOP of a third or sixth, that misreads the line. The CLI would disagree with the compose-time check on the same piece.
   - The field avoids the problem only if the head is explicit everywhere, the `.note` included.

2. **Polyphony inside one hand is not covered.** In scarlatti.db:
   - 38.3% of RH co-onset groups and 12.1% of LH groups have UNEQUAL releases;
   - on 8.3% of RH onsets (2.6% LH) a note is still sounding at the hand's next onset.

   A same-duration chord field cannot express a held note under a moving line, and `voice_line._line_note` (then `_chord_head`) asserts against it. This caveat assumes DCML MIDI releases are notated values.

3. **Dissonance is routine in Scarlatti's chords.** In scarlatti.db:
   - a chord member is dissonant against the other hand on 12.4% of downbeat joint chord onsets (8.5% where the outer pair is consonant);
   - an inner 2nd or 7th sits within one hand in 9.3% of LH chords and 3.9% of RH chords;
   - inner 2nds alone (acciaccature) are 6.0% of LH chords and 1.4% of RH.

   Extending `unresolved_struck_second` (an ERROR) or R015 to chord tones without a planned-chord warrant would refuse Scarlatti's own dominant sevenths and acciaccature. R015 does not read the grid today.

4. **Parallels through doublings.** Across 2528 consecutive equal-size chord pairs, parallel perfects involving a chord member occur 218 times (8.6%), against 31 (1.2%) between the outer pair. Letting D013, W4 or `metric_parallels` see chord tones would multiply warnings about 7x on writing Scarlatti does routinely. Keep them on lines only. If Bob names doubling octaves, price them as a generator cost; never veto.

5. **Hand reach.** keyboard_2 states no `hand_span`, so no reach check runs at all. harpsichord.yaml's span of 10 (now 12) refuses the octave, which is 30.8% of LH chord spans. A new per-hand check needs an operator-ruled span (R8's 12 is the precedent), or it refuses a third of Scarlatti's left-hand chords.

6. **Range.** Range is checked against the keyboard body's UNION compass (`Scoring.voice_compass`). A chord tone outside its own hand's range is caught only by a per-actuator `can_hold`, not by the `range` ERROR.

7. **Byte-identity and hashing.** A defaulted `chord=()` keeps `Note` hashable; Notes serve as dict and set keys in `metric_members`. Every opt-in must read the field through one accessor, so the 20+ other `check_piece` callers (weave gates, certify, entry planner, episode seats, `corpus_check`) stay identical.
   - Generator-side callers of the checker predicates (`surface_contract.introduced_parallels`, `surface_companion`, `arioso_accompaniment`, `pseudo_third`) must never splice chord tones into a voice list as extra Notes.
   - `_walk_ticks` assumes one monophonic onset-sorted voice and would mis-pair silently.

8. **Doc drift if built.** The playability.py docstring ("the engine writes one monophonic line per voice today"; since rewritten) and the checker `_readme.md` / `voice_line.py` head notes would all go stale.

9. **New fault kinds.** A per-hand reach kind, or an intra-hand second, must be tiered in `constants_piece` (the partition assert fires at import). Playability must be generator-HARD regardless of the checker's tier, as `fault_cost.py`'s docstring rules.

===== consumers
[
 {
  "path": "src/checker/piece_checker.py",
  "symbol": "check_piece",
  "line": 105,
  "role": "Orchestrator: splits notes into per-voice LINES (by_voice heads) and passes either by_voice or raw notes to each rule",
  "classification": "must_change",
  "chord_impact": "It is the one place that decides what each rule reads. Today raw notes and by_voice both drop a Note.chord field silently.",
  "proposed_handling": "Build the two readings once: LINES (by_voice, unchanged) and a SONORITY accessor (line pitch + chord tones per note). Pass the sonority only to the vertical rules listed in the summary and keep the voice-leading rules on lines. With chord=() everywhere both readings coincide, so other genres stay byte-identical."
 },
 {
  "path": "src/checker/piece_checker_timeline.py",
  "symbol": "_split_by_voice",
  "line": 28,
  "role": "Each voice as its LINE: co-onset chords collapsed to their head (via theory.voice_line), overlaps refused",
  "classification": "must_audit",
  "chord_impact": "With the field the line is the Note itself, which is correct. If chord tones ever arrive as co-onset Notes (the .note round trip, or a producer expanding them), the head is the LOWEST member: the wrong line for a RH whose melody tops a third or sixth.",
  "proposed_handling": "Keep it the line reader. Add a sibling helper here that yields each sounding note's full pitch set at an instant. Decide one chord representation (the field, migrating Device D and the toccata support) so the head is never inferred from register."
 },
 {
  "path": "src/theory/voice_line.py",
  "symbol": "_line_note (then _chord_head) / voice_lines",
  "line": 35,
  "role": "Shared line reading (L017) for the checker and artefact_detect; lowest member = head; asserts equal durations",
  "classification": "must_audit",
  "chord_impact": "The lowest-is-head convention contradicts a top-melody RH dyad. The equal-duration assert refuses Scarlatti's in-hand polyphony (38% of RH co-onset groups have unequal releases).",
  "proposed_handling": "Leave the code as is for the field design (a Note with chord tones is one element). Do not let the field design rely on co-onset Notes anywhere. Record in the design that a held-under-moving texture in one hand is outside both representations."
 },
 {
  "path": "src/checker/piece_checker_applicator.py",
  "symbol": "verticals_for_pair / for_simultaneous_pairs / VerticalPair",
  "line": 26,
  "role": "The single locus of sustain-aware common-offset sampling between two voices; VerticalPair carries one Note per voice",
  "classification": "must_audit",
  "chord_impact": "na/nb carry the whole Note, so rules reading .pitch see lines only: the right default for parallels, crossing and unison as written.",
  "proposed_handling": "Unchanged code. Rules that must see chord tones read them off na/nb through the one accessor, never by re-sampling. Keep the monophonic precondition of _walk_ticks: chord tones never become list elements."
 },
 {
  "path": "src/checker/piece_checker_geometry.py",
  "symbol": "_check_ranges",
  "line": 21,
  "role": "`range` ERROR: each line note inside the voice's compass",
  "classification": "must_change",
  "chord_impact": "A chord tone outside the compass passes an ERROR gate (L003 hard at realisation). Co-onset upper members are already unchecked today; the duetto and toccata certify compass at source to cover that.",
  "proposed_handling": "Iterate every chord tone against PairScope.range_of(voice). Note that for keyboard voices this is the body's UNION compass (Scoring.voice_compass), so a hand's own range is enforced by the per-hand can_hold check."
 },
 {
  "path": "src/checker/piece_checker_repetition.py",
  "symbol": "_check_literal_repeats",
  "line": 32,
  "role": "`literal_repeat` ERROR: a per-voice (pitch, duration) cell repeated 3+ times (find_loops in hard mode) over by_voice lines",
  "classification": "must_audit",
  "chord_impact": "Reading the line only can never hide a loop the line makes. Its only possible error is flagging a line that repeats literally under changing chord tones, which is still a literal melodic loop.",
  "proposed_handling": "Keep it on the line (conservative). Confirm with the producer that chord tones change only with harmony. Do not fold chord tones into the cell, which would only make the gate more lenient."
 },
 {
  "path": "src/checker/repetition.py",
  "symbol": "find_loops / notes_by_voice",
  "line": 111,
  "role": "Loop scanner; the .note pre-audition gate groups co-onset notes 'chords intact' and orders them (onset, -pitch) as consecutive events",
  "classification": "must_audit",
  "chord_impact": "Two readings exist: check_piece passes line heads, while the .note path passes chord rows as consecutive events. After the field, a .note-read piece and the in-memory piece can disagree on a loop.",
  "proposed_handling": "Align on one reading once the representation is chosen: the line, with chord tones as an attribute. If .note rows keep chord tones, mark them so the reader can rebuild the field."
 },
 {
  "path": "src/checker/piece_checker_repetition.py",
  "symbol": "_check_repetition_invariant",
  "line": 58,
  "role": "`bar_shape_repeat` warning: the lead voice's contour over bars",
  "classification": "unaffected",
  "chord_impact": "It reads the lead LINE's contour. Chord tones are not melody.",
  "proposed_handling": "None; the lead is still picked by line mean pitch."
 },
 {
  "path": "src/checker/piece_checker_parallels.py",
  "symbol": "_check_parallel_perfects / find_pair_parallels / is_parallel_perfect_pair",
  "line": 123,
  "role": "D013 `parallel_perfect` (warning) at common offsets; the at-source authority generators call",
  "classification": "unaffected",
  "chord_impact": "Deliberately NOT taught. A chord is one gesture, and D013 is defined between voices. Measured in scarlatti.db: member-involved parallel perfects 218 of 2528 consecutive chord pairs vs 31 outer-pair, so reading chord tones would flood warnings with Scarlatti's own doublings.",
  "proposed_handling": "Leave it on lines. Document the decision in the checker readme. If Bob names audible doubling octaves, add a generator-side cost in the chord planner, never a checker veto."
 },
 {
  "path": "src/checker/piece_checker_beat_octaves.py",
  "symbol": "_check_beat_octaves / _check_metric_parallels / find_pair_beat_octaves / metric_members",
  "line": 146,
  "role": "W4 `beat_octaves` and the `metric_parallels` class (warnings) on the beat and subdivision grids",
  "classification": "unaffected",
  "chord_impact": "Same reasoning as D013. A held LH octave (line + chord tone) is not a voice pair. metric_members keys dicts on (Note, Note); a tuple-default field keeps Notes hashable.",
  "proposed_handling": "Leave them on lines. Keep the field hashable (tuple, frozen)."
 },
 {
  "path": "src/checker/piece_checker_dissonance.py",
  "symbol": "_check_pair_dissonance / _strong_verticals / _justified_index",
  "line": 56,
  "role": "R015 `unprepared_dissonance` (cadence-scoped) on every strong beat between two LINE notes, with treatment tests on the line",
  "classification": "must_change",
  "chord_impact": "A chord tone dissonant against the other hand on a downbeat is never judged, which matters at cadences where it is an ERROR. Measured: chord-member dissonance against the other hand on 12.4% of Scarlatti's downbeat chord onsets, so a naive extension would refuse his V7s.",
  "proposed_handling": "At each strong beat take the full sonority. Line-vs-line stays as today. For any pair involving a chord tone, the dissonance is licit if any of: it is consonant via chord_context_consonant with chord tones in other_pitches; the OTHER member is a line note that _justified_index clears; or both pitch classes are in the slot's chord_pcs (pass harmonic_grid to R015; check_piece holds it). Otherwise it is a fault. The pedal exemption covers a pedal hand's chord tones too."
 },
 {
  "path": "src/checker/piece_checker_consonance.py",
  "symbol": "chord_context_consonant",
  "line": 23,
  "role": "The 6/3 fourth relaxation: a fourth is consonant when another voice sounds a third below",
  "classification": "must_audit",
  "chord_impact": "Its callers pass only other VOICES' line pitches, so a chord tone that would make a fourth a 6/3 consonance is ignored, giving false dissonances.",
  "proposed_handling": "Code unchanged. Callers (R015, masked_resolution) add every sounding chord tone, including the same hand's, to other_pitches. With no chord tones it is identical to today."
 },
 {
  "path": "src/checker/piece_checker_exposed_seconds.py",
  "symbol": "_check_exposed_pair / _voice_leap_isolated",
  "line": 89,
  "role": "`exposed_second` warning: a literal weak-beat 2nd between two lines where one is leap-isolated",
  "classification": "must_change",
  "chord_impact": "A chord tone a literal 2nd from the other hand's line or chord tone on a weak beat (close hands) is never seen.",
  "proposed_handling": "Pair every sonority member across hands. A chord tone's isolation is its line note's (one gesture). Intra-hand 2nds are the producer's contract (see unresolved_struck_second)."
 },
 {
  "path": "src/checker/piece_checker_exposed_sustain.py",
  "symbol": "exposed_second_over_sustain / _unresolved",
  "line": 61,
  "role": "Cadence-scoped kind: a voice attacks a literal 2nd against a sustained partner and does not step on",
  "classification": "must_change",
  "chord_impact": "A chord tone attacking a 2nd under or over the other hand's held note, or a line attacking against a held chord tone, is never judged. It is an ERROR at authentic cadences, where Scarlatti's chords concentrate.",
  "proposed_handling": "Include sonority members on both sides. For an attacking chord tone, count it resolved if the same hand's next contiguous attack holds a pitch within a step (the chord moving as voices)."
 },
 {
  "path": "src/checker/piece_checker_struck_second.py",
  "symbol": "unresolved_struck_second / _pair_faults / _steps_on",
  "line": 30,
  "role": "ERROR (hard at the weave gate): two voices strike a literal 2nd together and neither steps on",
  "classification": "must_change",
  "chord_impact": "(1) A chord tone a 2nd from the other hand's note is never judged, so an untreated clash passes an ERROR gate. (2) A 2nd INSIDE a hand (acciaccatura) is invisible: 6.0% of Scarlatti's LH chords and 1.4% of RH have one, so making the intra-hand case an error refuses Scarlatti.",
  "proposed_handling": "Cross-hand: pair every sonority member; a chord tone 'steps on' when its hand's next attack holds a pitch within a step. Intra-hand 2nds: refused by the chord producer's construction contract (assert) until an acciaccatura rule is designed and ruled. Do not add them to this ERROR kind."
 },
 {
  "path": "src/checker/piece_checker_proximity.py",
  "symbol": "_check_masked_resolutions / _nearest_masker",
  "line": 97,
  "role": "`masked_resolution` (cadence-scoped): a dissonant line note resolving by leap while another voice lies nearer",
  "classification": "must_change",
  "chord_impact": "The masker and dissonance candidates are other voices' LINE notes only. The other hand's chord tones, which are often the nearest pitch, neither mask nor make the note dissonant, so the rule misfires both ways.",
  "proposed_handling": "The leaping note and its leap stay on the line. The `sounding` list gains the other voices' chord tones as masker and dissonance candidates. The same hand's chord tones end with the gesture: audit them, but exclude them by default."
 },
 {
  "path": "src/checker/piece_checker_chromatic.py",
  "symbol": "_check_chromatic_warrant",
  "line": 102,
  "role": "`unwarranted_chromatic` ERROR: each line note outside the slot scale needs a harmonic or figural warrant",
  "classification": "must_change",
  "chord_impact": "A chord tone with an unwarranted chromatic pitch passes an ERROR gate unseen.",
  "proposed_handling": "Check every chord tone with pitch_is_licit(pitch, slot) at its onset's slot, harmonic warrant only. A chord tone has no stepwise neighbour, so the figural warrant and the ascent into_slot do not apply. The retrieved-gesture clause is as today."
 },
 {
  "path": "src/checker/piece_checker_chromatic.py",
  "symbol": "_check_cross_relations",
  "line": 48,
  "role": "`cross_relation` warning: a raised diatonic in one voice against its natural in another voice inside one slot",
  "classification": "must_change",
  "chord_impact": "A chord tone's raise against the other hand's natural, or the reverse, is unreported. Within one hand (chord tone G# while its own line plays G) nothing reads it either.",
  "proposed_handling": "Feed chord tones as both raised and natural candidates across voices. Decide, and measure on scarlatti.db, whether a within-hand cross relation is a fault before adding it."
 },
 {
  "path": "src/checker/piece_checker_harmony.py",
  "symbol": "check_chord_stated / _sounding / _monophonic",
  "line": 128,
  "role": "`chord_not_stated` warning: the slot's root (and dim/aug fifth) must sound; a one-voice slot is exempt",
  "classification": "must_change",
  "chord_impact": "A root stated only by a chord tone reads as absent (false warning). A slot where one hand alone sounds full chords is exempted as 'monophonic', though a chord does state harmony.",
  "proposed_handling": "Count chord-tone pitch classes in the heard set. In _monophonic, exempt only when one voice sounds AND it carries no chord tones in the slot."
 },
 {
  "path": "src/checker/piece_checker_harmony.py",
  "symbol": "check_rooted_arrivals",
  "line": 199,
  "role": "`unrooted_arrival` warning: the lowest sounding note at the start and at cadences carries the slot root",
  "classification": "must_change",
  "chord_impact": "If a LH chord tone lies below the LH line note (e.g. an octave whose line is the upper note), the real bass is invisible and rooting is misjudged. A one-hand chord at an arrival is exempted as monophonic.",
  "proposed_handling": "Take the lowest pitch over the sonority. Treat a single voice carrying chord tones as a chord for the two-voice test. The producer should also state whether a chord tone may lie below its line note."
 },
 {
  "path": "src/checker/piece_checker_crossing.py",
  "symbol": "voice_crossing_faults / _persistent_relation_faults",
  "line": 118,
  "role": "L004 `voice_crossing` warning (a generator COST, keyboards only) between shared-body voices: upper line below lower line",
  "classification": "must_change",
  "chord_impact": "Hands interlocking through chord tones (a RH chord tone below a LH line or chord tone) is invisible. Hand identity, the point of L004 on a keyboard, is lost unseen. Scarlatti interlocks at 129 of 4346 joint chord onsets (3%).",
  "proposed_handling": "Relation on the hand ENVELOPE: min(upper sonority) < max(lower sonority). It stays a warning and a generator cost. With chord=() it is identical to today's line test."
 },
 {
  "path": "src/checker/piece_checker_crossing.py",
  "symbol": "voice_unison_faults",
  "line": 145,
  "role": "`voice_unison` warning: two shared-body voices on the same pitch",
  "classification": "must_change",
  "chord_impact": "A RH chord tone equal to a LH pitch is one key struck by two hands, unplayable on one manual, and goes unseen. The docstring's 'a chord is never a unison fault' holds within one voice only.",
  "proposed_handling": "Relation: the two sonorities share a pitch. Make one key in two hands HARD at the generator (playability, per fault_cost's docstring); the checker reports it."
 },
 {
  "path": "src/checker/piece_checker_final.py",
  "symbol": "check_final_sonority / _final_pitches",
  "line": 68,
  "role": "`final_sonority` ERROR: every pitch sounding across the last onset is unison/octave, third or fifth above the lowest",
  "classification": "must_change",
  "chord_impact": "A final RH or LH chord tone a 4th or 6th above the bass, or a chord tone that is itself the bass, is not read, so a faulty last chord passes an ERROR gate. The rule was calibrated on ALL sounding pitches (double-stops included).",
  "proposed_handling": "Add chord tones to the sounding map, keyed by pitch and naming their voice."
 },
 {
  "path": "src/checker/piece_checker_pitch_field.py",
  "symbol": "check_pitch_field",
  "line": 30,
  "role": "`monotone_pitch_field` warning: fewer than 10 pitch classes in a movement of 32 bars or more",
  "classification": "must_audit",
  "chord_impact": "Chord tones are sounding pitches. Leaving them out can only over-report monotony, never hide it.",
  "proposed_handling": "Include chord-tone pitch classes in the set (one line)."
 },
 {
  "path": "src/checker/piece_checker_repeat_runs.py",
  "symbol": "check_repeat_runs / bowed_solo",
  "line": 103,
  "role": "`dead_repeat` ERROR / `unseated_repeat` on an unaccompanied bowed line; reads chords intact",
  "classification": "unaffected",
  "chord_impact": "Silent for any piece that is not a one-voice body with open strings, so every keyboard is out of scope. It is the precedent for reading a chord as one sonority that breaks a run.",
  "proposed_handling": "None for scarlatti. If a bowed producer ever moves to the field, expand chord tones here so a chord still breaks a run."
 },
 {
  "path": "src/checker/piece_checker_spans.py",
  "symbol": "_check_span_boundaries",
  "line": 24,
  "role": "`span_boundary` ERROR: a note lies wholly inside one span",
  "classification": "unaffected",
  "chord_impact": "Chord tones share their line note's onset and duration by construction.",
  "proposed_handling": "None. Assert in the Note or producer contract that chord tones carry no timing of their own."
 },
 {
  "path": "src/checker/piece_checker_spans.py",
  "symbol": "_assign_severities (+ common/constants_piece.py PIECE_FAULT_KINDS/ERROR/WARNING/CADENCE_SCOPED)",
  "line": 73,
  "role": "D012 tiering; constants_piece asserts the three tiers partition the vocabulary at import",
  "classification": "must_audit",
  "chord_impact": "Any new kind (a per-hand reach kind, an intra-hand 2nd) trips the import assert, or gets no severity, unless it is registered in both places.",
  "proposed_handling": "Register any new kind in PIECE_FAULT_KINDS and exactly one tier, and decide whether the two-voice allow-lists (TWO_VOICE_HARD_ERROR_KINDS, PAIR_GATE_HARD_KINDS, WEAVE_HARD_KINDS) admit it."
 },
 {
  "path": "src/checker/part_slices.py",
  "symbol": "_top_line / slice_table (via piece_checker_parts.part_faults)",
  "line": 66,
  "role": "`part_fusion` / `part_collision` warnings on DISTINCT-body pairs, reading each part by its TOP with co-onset chords intact",
  "classification": "must_audit",
  "chord_impact": "Silent on keyboard_2 (one body). On a distinct-body formation carrying the field, a chord's top chord tone would be invisible and the TOP reading wrong.",
  "proposed_handling": "None for scarlatti. If the field spreads, _top_line expands chord tones into `struck` so the top and low reading is unchanged."
 },
 {
  "path": "src/checker/piece_checker_handoffs.py",
  "symbol": "handoff_faults / leads_by_bar",
  "line": 89,
  "role": "`unmarked_handoff` / `part_never_leads` warnings from onsets per part",
  "classification": "unaffected",
  "chord_impact": "Chord tones share their onsets. With the field the onset count is one per gesture, which is more correct than co-onset Notes.",
  "proposed_handling": "None."
 },
 {
  "path": "src/checker/piece_checker_hand_reach.py",
  "symbol": "hand_reach_faults",
  "line": 21,
  "role": "`hand_reach` warning on the final surface (called in driver_pipeline beside check_piece)",
  "classification": "must_change",
  "chord_impact": "It reads n.pitch only, so chord tones never enter the held set. On keyboard_2 it is empty anyway (no hand_span), so a two-hand chord piece gets no reach report at all.",
  "proposed_handling": "Expand chord tones into the held pitches. Add a per-voice-hand reading for formations whose part is one hand (keyboard_2): each voice's sonority held by its own actuator."
 },
 {
  "path": "src/playability/playability_hand_reach.py",
  "symbol": "reach_faults / _one_key_twice / reach_bodies",
  "line": 62,
  "role": "The one hand-reach reading (weave veto, final_seat, checker); bodies only where the formation states hand_span",
  "classification": "must_change",
  "chord_impact": "(1) Builds pitches from n.pitch, so chord tones are unseen. (2) reach_bodies skips keyboard_2 (hand_span null), so nothing checks that one hand can span its chord or hold 3 notes. (3) _one_key_twice misses a chord tone shared with the other hand.",
  "proposed_handling": "Expand chord tones in `pitches` and in _one_key_twice. Add a per-hand check using the voice's own actuator (ActuatorReach.can_hold: count, span, hand range). Make it generator-HARD (fault_cost docstring: playability is hard), reported by the checker."
 },
 {
  "path": "src/playability/playability_reach_model.py",
  "symbol": "ActuatorReach.can_hold",
  "line": 33,
  "role": "Can one actuator hold these pitches: max_simultaneous, range, span",
  "classification": "must_audit",
  "chord_impact": "The code is right for a hand chord, but the data was not: harpsichord span 10 (now 12) refused the octave. In scarlatti.db 30.8% of LH chord spans are exactly 12 and 32.8% exceed 10; p90 12 in both hands, LH p99 14.",
  "proposed_handling": "No code change. The span the per-hand check uses must be ruled: R8's 12 (ruled_hand_span) is the precedent, while harpsichord.yaml says its general 10 'is not changed for them'. That is an operator ruling."
 },
 {
  "path": "data/instruments/harpsichord.yaml",
  "symbol": "right_hand/left_hand reach.span, max_simultaneous",
  "line": 33,
  "role": "Hand data: span 10 (lines 33, 46; now 12), max_simultaneous 3 (lines 30, 43), RH range 53-89, LH range 29-65",
  "classification": "must_audit",
  "chord_impact": "A per-hand check on this data refuses a third of Scarlatti's LH chords (octaves). max_simultaneous 3 covers 94% of LH and 98% of RH chord sizes.",
  "proposed_handling": "Rule the span (12 or a measured value) before wiring the per-hand check. Keep max_simultaneous 3 or rule otherwise; 4-note chords are 3.3% LH and 1.4% RH."
 },
 {
  "path": "data/formations/keyboard_2.yaml",
  "symbol": "bodies.keyboard.hand_span",
  "line": 15,
  "role": "hand_span: null, so the two-hand keyboard has no reach body",
  "classification": "must_audit",
  "chord_impact": "This null is what disables every reach check for a one-part-per-hand keyboard. formation_rules allow hand_span only for 3+ parts, so the fix is a per-part-hand reading, not a hand_span.",
  "proposed_handling": "Keep it null (its meaning is several parts per hand). Base the per-hand check on the part's bound actuator, not on hand_span."
 },
 {
  "path": "src/playability/playability_body_reach.py",
  "symbol": "body_can_hold",
  "line": 64,
  "role": "Brute-force assignment of pitches to actuators",
  "classification": "unaffected",
  "chord_impact": "Takes a pitch tuple, so it holds chords already. Correctness depends on callers passing expanded pitches.",
  "proposed_handling": "None. Callers expand chord tones."
 },
 {
  "path": "src/playability/playability.py",
  "symbol": "module docstring (vertical veto)",
  "line": 1,
  "role": "Facade; states 'the engine writes one monophonic line per voice today, so nothing triggers it yet'",
  "classification": "must_audit",
  "chord_impact": "This is already stale (Device D and toccata chords exist) and becomes false with hand chords: doc drift.",
  "proposed_handling": "Update in the same commit as the chord field."
 },
 {
  "path": "src/playability/breath.py",
  "symbol": "apply_breaths",
  "line": 39,
  "role": "Opens rests on breathing (wind) lines",
  "classification": "unaffected",
  "chord_impact": "Keyboards are returned byte-identical. Shortening a line note would shorten its chord tones with it, since they share its duration.",
  "proposed_handling": "None."
 },
 {
  "path": "src/checker/fault_cost.py",
  "symbol": "hard / cost / is_hard_kind",
  "line": 26,
  "role": "The one veto-or-cost authority for generators: checker ERRORs hard, everything else a cost; playability hard by ruling",
  "classification": "must_audit",
  "chord_impact": "A chord producer must read hard and cost from here. The per-hand reach and one-key rules are physical and must be hard at the generator whatever their checker tier.",
  "proposed_handling": "The chord planner tests can_hold and one-key-twice directly (as the docstring says generators do with body_can_hold) and prices every warning kind involving chord tones as a cost."
 },
 {
  "path": "tools/check_piece_cli.py",
  "symbol": "load_note_csv",
  "line": 33,
  "role": "Rebuilds Notes from .note rows (degree=1) and runs check_piece",
  "classification": "must_change",
  "chord_impact": "Chord tones written as extra rows come back as co-onset Notes, so voice_lines takes the LOWEST as the line. For a top-melody RH dyad the CLI checks a different line than the compose-time gate.",
  "proposed_handling": "The .note must mark chord-tone rows (or the writer must keep the line identifiable), and load_note_csv rebuilds Note.chord from them. Otherwise the CLI and the gate disagree."
 },
 {
  "path": "src/checker/note_stream_reader.py",
  "symbol": "read_voices",
  "line": 64,
  "role": "Reads .note into per-track rows for canon metrics",
  "classification": "unaffected",
  "chord_impact": "Not on the scarlatti path. Chord rows would appear as extra rows per track, ordered (onset, -midi).",
  "proposed_handling": "None unless the canon metrics read a chord-bearing piece."
 },
 {
  "path": "src/checker/breath_report.py",
  "symbol": "surface_of / measure_breath",
  "line": 59,
  "role": "Report-only breath stretches from onsets and coverage",
  "classification": "unaffected",
  "chord_impact": "Chord tones share onsets and durations.",
  "proposed_handling": "None."
 },
 {
  "path": "src/checker/entry_attest.py",
  "symbol": "attest_entries",
  "line": 187,
  "role": "Report-only: planned entry onsets present in their voice",
  "classification": "unaffected",
  "chord_impact": "It reads onsets only.",
  "proposed_handling": "None."
 },
 {
  "path": "src/surface/surface_contract.py",
  "symbol": "introduced_parallels (and surface_companion/arioso_accompaniment callers of find_pair_parallels/is_parallel_perfect_pair)",
  "line": 51,
  "role": "Generator-side calls into the checker's D013 authority on per-voice Note lists",
  "classification": "must_audit",
  "chord_impact": "If the scarlatti surface splices chord tones into a voice's list as extra Notes, the walk's monophonic precondition breaks silently and the vertical pairing goes wrong.",
  "proposed_handling": "Chord tones stay an attribute of the line Note in these lists. Price parallels involving chord tones, if ever wanted, as a separate cost."
 },
 {
  "path": "src/analysis/proof/corpus_check.py",
  "symbol": "_assert_voices_monophonic / simultaneity_refusal",
  "line": 122,
  "role": "The analysis harness refuses double-stopped corpus movements before check_piece",
  "classification": "unaffected",
  "chord_impact": "It is the corpus path, not composition. The field could later let equal-duration simultaneities be expressed, but that is outside this design.",
  "proposed_handling": "None now."
 },
 {
  "path": "src/checker/woven_*.py, cadence_reading.py, device_attest*.py, subject_statement_scan.py, cadence_spec_fidelity.py",
  "symbol": "plan-fidelity and device attestation families",
  "line": 1,
  "role": "Report-mode fidelity for weave and duetto plans",
  "classification": "unaffected",
  "chord_impact": "Scarlatti is not woven and declares no device schedule. Their notes carry chord=().",
  "proposed_handling": "None. They remain byte-identical with an empty default."
 }
]
