# checker

The checker gives the score its findings. It classifies each as an error or warning, records the bars and parts involved, and supplies the severity used by playback, publication and generator pricing. Use a rejection fixture to demonstrate that a detector can see the event it claims to detect.

**The piece checker**

- `piece_checker.py` — the driver; `piece_checker_groups.py` the check groups, each with the fault kinds it can
  emit (`check_piece(kinds=...)` runs only the groups that can emit a kind the caller reads, as the weave's
  candidate gate does, and returns only those kinds; a group that emits an undeclared kind is refused);
  `piece_checker_faults.py` its domain records (fault, span,
  vertical pair); `piece_checker_timeline.py` the voice-timeline primitives;
  `piece_checker_applicator.py` the simultaneous-pair applicator.
- `pair_scope.py` — the checker's REQUIRED, named pair input (nvoice_parts.md S8.2): which voice
  pairs the crossing and unison checks visit and which is the upper, the word a report names a
  voice by -- never a range: every caller bounds every voice it checks (the checker reaches no
  instrument, nvoice_parts.md S10.6 item 159). The final gate passes the scoring's formation
  (`formation_scope`: every pair of one body, oriented by the body's order, the parts' labels);
  every scoring-free caller passes `PAIR_DEFAULT` (one body, index order, the rank words), bounding
  its voices by its own compass, unbounded, or the default binding's body compass through
  `driver_capability.default_voice_ranges`; the episode crossing gates call the two detectors
  on `episode_scope` (the formation's same-body pairs, rank words, no range, no bounds, built once
  per episode). No silent `voice_bodies=None`. It also names the
  DISTINCT-body pairs (`distinct_pairs`) and, on a formation's scope only, the formation's two veto bounds the part
  kinds read.
- The PART kinds (the parts core's K9d, `docs/Tier3_Design/nvoice_parts.md` S5.3-S5.4): `piece_checker_parts.py`
  (the wrapper: `part_fusion` and `part_collision`, WARNINGS, over every distinct-body pair) on the ruler core
  `part_slices.py` (the parts census's time base in src: each voice read by its TOP, chords intact, and one slice
  table cut at every voice's attack and every bar line), `part_fusion_ruler.py` (the census's fused bar, run LONGER
  than the formation's `fusion_max_bars`), `part_collision_attacks.py` (the pair's joint attacks, paired one-to-one,
  and the cadence-arrival exemption's two rules) and `part_collision_ruler.py` (unison runs and held unisons past
  `collision_max_beats`). The core takes bar lines and a beat per bar and returns structured hits, so
  `tools/research/nvoice_part_kinds_calibration.py` runs it on the census clock; the definitions are
  `data/formations/_pair_relations.yaml` (`common/pair_relations_load.py`).
- Rules: `piece_checker_parallels.py` (parallel perfects at common offsets),
  `piece_checker_beat_octaves.py` (W4: an octave/unison on two consecutive BEATS with a
  voice moving between them, which the common-offset walk cannot see -- the `beat_octaves`
  WARNING, ruled 2026-09-18. One predicate for the checker walk, for the seats that price
  the class (`find_pair_beat_octaves`) and for T3's census (`motion_name`,
  `analysis.harmony.beat_verticals`); beats are `theory.metre_beats`'s. The same module holds
  the METRIC CLASS: similar perfects or contrary octaves on two consecutive beats or beat
  subdivisions, both pitch classes moved. `metric_members` is the class's ONE home, a public
  record per member (`MetricMember` in `piece_checker_faults.py`: t1, t2, the grid, the four
  notes, and `reported` when D013 or W4 already names the arrival); `find_pair_metric_parallels`
  is the whole class as faults, and the `metric_parallels` WARNING reports only the members
  `parallel_perfect` and `beat_octaves` do not, `docs/Tier4_Specs/metric_parallels.md`),
  `piece_checker_dissonance.py` (unprepared strong-beat dissonance),
  `piece_checker_struck_second.py` (a 2nd struck in two voices at once that neither resolves by step -- an ERROR,
  hard at the weave's gate; Bach 0 in the inventions and sinfonias),
  `piece_checker_parallel_seconds.py` (two voices moving together a second or seventh apart into another -- a
  WARNING, a cost; Bach median 0 per 100 notes in the four-voice WTC fugues, toccata.md S6cc),
  `piece_checker_exposed_seconds.py`, `piece_checker_crossing.py` (persistent voice crossing),
  `piece_checker_chromatic.py` (chromatic warrant and cross-relations),
  `piece_checker_geometry.py` (range and physical leaps),
  `piece_checker_sonority.py` (G3d, `docs/Tier3_Design/scarlatti_grips/design.md` S4.3: the SONORITY predicates --
  `sounding` (a line note and the members struck with it, `theory.voice_line.voice_members`), `hands_cross`,
  `shared_key`, `steps_on_any`, and since review R every per-vertical rule: `struck_second` (`SECOND_CLASSES`),
  `raised_natural` (the cross relation's raise, with the line's ascent), `leap_isolated`, `exposed_second` (the
  whole weak-beat test at one vertical) -- one home for the checker's sonority kinds (range, chromatic warrant,
  struck second, crossing and unison on the hand envelope, cross relation, exposed second) and the grip search,
  which calls the same functions; the line kinds keep reading the line alone),
  `piece_checker_hand_reach.py` (`hand_reach`, filed at the compose gate: a hand-spanned body's two hands, and per
  PART on a keyboard body stating no hand_span, `playability.playability_part_reach`),
  `piece_checker_spans.py` (span boundaries and severity assignment),
  `piece_checker_repetition.py` (the literal-repeat hard fault),
  `piece_checker_repeat_runs.py` (#0491: the REPEAT-RUN law of an unaccompanied BOWED
  line -- a pitch sounds three or more times running only on an OPEN STRING (6 of 6 in
  BWV 1007/1008/1009, against 0 of 2283 onsets on a stopped pitch), never more than
  three (0 of 2283), and a run of two is a SEAM event (11 of 13). The first two are the
  `dead_repeat` ERROR, the third the `unseated_repeat` WARNING. Scoped to a piece of ONE
  voice whose body declares open strings (`bowed_solo`; re-measured on the violin family
  F3: 0 dead repeats): continuo repeats a bass note freely and nothing has measured that,
  so every other texture is SILENT here, not exempted. It reads the NOTES with every chord
  intact, so a chord breaks a run -- BWV 1008/1 bars 59-62, four chords over a stopped A2,
  passes),
  `piece_checker_final.py` (#0399: the piece's LAST sonority -- every pitch sounding across
  the latest onset must be a unison/octave, third or fifth above the lowest of them.
  No rule judged the last chord, so a sarabande ended on a bare fourth with 0 errors and
  0 warnings. An E010 error by operator ruling 2026-09-21, calibrated at a 6.4% refusal
  rate over 312 canonical movements. A FRAGMENT gate -- one judging a mid-piece span whose
  last note is not a close -- must drop the kind: an ALLOW-list gate does so by never
  admitting it (absent from TWO_VOICE_HARD_ERROR_KINDS / PAIR_GATE_HARD_KINDS), a DENY-list
  gate by naming PIECE_ENDING_SCOPED_KINDS, which is that rule's one executable home).

**Repetition, and the `.note` reader**

- `repetition.py`, `repetition_scan.py` — the repetition gate: warn before an audition when a
  piece collapses into a literal loop. An identical note-set recurring three or more times is
  an error, not a texture; pedals are exempt.
- `source_similarity.py` — the `source_copy` ERROR (`docs/Tier3_Design/chaconne/_readme.md` §8.6, §8.10): a
  composed top line may not sound a run of its genre's study source. Holds the one token (interval, inter-onset time
  in quarters) and run hash the fingerprint tool shares, the fingerprint loader, and `similarity_faults`, which the
  final gate appends beside the hand-reach faults (`driver_similarity` finds the fingerprint a slice names).
- `repetition_pedal.py` — P1 (D019, violin_prelude.md S11.8): in an unaccompanied BOWED line, a
  literal run that re-strikes an open string on one fixed onset of every beat, over a chain of
  at least `_MIN_LOOP_BARS` whole bars, and holds fewer than two whole bars itself, is Bach's
  bariolage (BWV 1006/1 bars 16-28, 1007/1 bars 31-33), not a loop. Judged per run inside
  `repetition._voice_loops`, before the union; the piece checker scopes it to `bowed_solo`.
- `note_stream_reader.py` — reads a `.note` file (corpus samples or engine output) into
  per-voice rows; the canon metrics, `tools/canon_measure.py` and `tools/research/breath_census.py` read
  through it.

**The breath report** (report mode: no fault kind, never gating; `docs/Tier4_Specs/breath_report.md`)

- `breath_report.py` — how long the motion runs unbroken, in seconds at the brief's tempo (the
  one clock, `theory.tempo_seconds`): every stretch between interruptions from the start to the
  last attack, each past 30 s listed with its excess and past 65 s flagged, and every planned
  phrase breath no interruption marks named missed; its one `.trace` line. `check_piece` holds no
  tempo, so the driver calls it beside the gate; `tools/research/breath_census.py` runs it over a Q1 root.
- `breath_report_stops.py` — the interruptions: a runner rest of a quaver or more (the plan's
  runner per bar, else the busiest voice), a general hold of a felt beat where the motion stops.
- `breath_report_arrival.py` — the third: an articulated arrival (a key-free surface clausula
  whose top or bass lands long and a felt beat, or both land long).
- *Retired 2026-09-15:* the plagiarism gate (`interval_ngram.py`, `figuration_whitelist.py`,
  `tools/plagiarism_scan.py`). It had no caller and could not run (operator ruling).

**Plan fidelity** (`docs/Tier3_Design/fortspinnung/plan_fidelity_spec.md`; REPORT mode until the operator rules R1-R23:
every breach is traced as an `L2a Fidelity BREACH` line, report-only measures as `L2a Fidelity REPORT`, nothing asserts)

- `subject_statement_scan.py` -- identity from PITCH (E0): `pitch_matches_label`, `diatonic_position` and
  `statement_at`, the one matcher every check reads a line with.
- `woven_fidelity_types.py` -- `FidelityInput` (plan, played pair, final notes, the woven realisation record, the
  edits, the recomputed cadence notes), `FidelityBreach`, `classify` (a recorded deviation's status decides the
  breach), `report`.
- `woven_fidelity.py` -- the facade: the checker families over a chosen scope. The two families that reuse the
  engine's own functions live in `weave/` (`weave_fidelity_spelling`, H2; `weave_fidelity_register`, P1-P4) and the
  plan-time contract in `planner/`; `driver_woven_attest` runs them all on the final surface.
- The families: `woven_entry_fidelity.py` (E1-E5) and `woven_line_fidelity.py` (E16) on `woven_line_read.py` (one
  line on one part, the breathing rule); `woven_device_fidelity.py` (E6, E9, E13) and
  `woven_device_fidelity_stretto.py` (E7, E8, E10); `woven_cadence_fidelity.py` (C1, C3),
  `woven_stamp_chord_fidelity.py` (C2) and `cadence_spec_fidelity.py` (C5) on `cadence_reading.py`;
  `woven_rest_fidelity.py` (R1-R3); `woven_stage_fidelity.py` (S1-S3, S5); `woven_harmony_fidelity.py` (H1, H4, the
  H3 and H5 reports).

## Outputs

A list of faults with spans and severities — the acceptance verdict on a composed piece, and
the warning surface before an audition. Every kind a rule emits is listed in
`common.constants_piece.PIECE_FAULT_KINDS` and in exactly one D012 tier (error, warning,
cadence-scoped); the module asserts that partition at import, so a new rule registers its kind in
both places in the same commit.
