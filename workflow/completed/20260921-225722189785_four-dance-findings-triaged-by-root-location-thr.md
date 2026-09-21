## 2026-09-21 (22:57) — Four dance findings triaged by ROOT location: three shelved, one superseded

Triage of #0389, #0398, #0403 and #0479 against the operator's 2026-09-21 shelving of the
dances, split by where each ROOT is rather than where the symptom was heard. No dance was
composed for any purpose.

VERIFIED FIRST, not assumed: `periodic` appears in `legal_forms` in
`data/taxonomy/legality.yaml` for exactly four occasions -- sarabande (149), minuet (150),
bourree (151), hornpipe (152). The other five `periodic` matches (27, 32, 34, 35, 36) are
inside the retired-occasion COMMENT block. All four live ones are shelved.

The entry trace that decides three of the four: `src/gait/` is entered from outside at five
sites and only ONE is a body path -- `composition_model/periodic.py:52` -> `render_gait`,
whose only production caller is `periodic.py:353`. The four `surface/*` importers take the
leaf helpers (`_strong_beat_offsets`, `_nearest_chord_tone`, `_walk_melody_pitches`) only.

#0389 wontfix -- root `gait.gait_bass._gait_bass_candidates`, private to `src/gait/`.
#0398 wontfix -- root the `seam_mel_midi` branch of the same function plus
`gait_span._bass_beats`; its `blocked_by: [389]` is discharged, and its fix sketch's shared
route (reordering `driver_pipeline._render_cadences`) was deliberately NOT taken.
#0403 wontfix -- and its "shared partition engine" objection turned out to rest on a STALE
DOCSTRING. `theory.rhythm_shape._derive_zone_note_counts` names four non-subject callers;
`enumerate_rhythm_patterns` has exactly one production caller module today, `gait.gait_rhythm`
(lines 65 and 86). `ground_bass_walk.py` was deleted 2026-08-07 (eef62753) and
`rhythm_budget.py` 2026-08-14 (ea2e17f3), both AFTER `rhythm_shape.py` was last touched on
2026-08-01 (d035c460). Nothing under `src/subject_generator/` imports the engine at all. So
both of #0403's roots are dance-only and the "relaxing it perturbs subsystems this finding
never named" cost does not exist.

#0403's corpus half was RE-MEASURED rather than quoted
(`output/f0403_shelve/measure_dance_bar_spine.py`, 114 barred two-actuator movements over
nine corpus dance genres, 1 excluded for a metre change; melody = the actuator of higher
median pitch; deliberately WITHOUT step 1's section collapse, so the figure is an UPPER
BOUND). 3/4: 2119 bars, 348 distinct attack patterns, commonest 330 = 15.6%, top five 36.3%.
4/4: 1106 bars, 392 distinct, commonest 10.2%. Predictions were written first (5-20%,
falsifier at 40%+); the falsifier did not fire. P3 reproduces -- Bach's dance bar has NO
spine. Recorded honestly: that refutes the FIX SHAPE, not the remaining premise (the engine
still shows 6 distinct 3/4 shapes over 696 bars, top five 96.1%). The shelving plus the
reachability trace is what closes it.

#0479 superseded, and it is the genuine MIXED case. The literal is not periodic-only: the
same `inversion_distances=[7] * (voice_count - 1)` sits in `device_schedule_model.py:124`,
`prelude_arch.py:272` and `solo_line.py:77`, all selected by LIVE genres, all commented
"inert", and all in fact read by `formal_planner.plan:380` into
`cadence_planner.suspension_for`. But the choice is degenerate: every genre in `data/genres/`
that states the knob opens it with 7 (invention, duetto and the plain canons [7]; sinfonia
[7,7]; canon_engine and the accompanied canons [7,9]), the planner reads index [0], so
`suspension_for`'s `else "4-3"` arm is unreachable repo-wide and the table collapses to "7-6"
above tension 0.4. The literal selects exactly what a real subject knob selects. Two further
narrowings found: the table is consulted only when the drawn clausula declares no
`suspension_figure`, and only when `draw.suspension_ok and gesture.suspension`.

FIXED (live code, no behavioural change, nothing to audition): `suspension_for`'s docstring
now states the real supplier and the dead arm, and `docs/Tier4_Specs/cadence_planner.md` lost
the stale sentence "read from the `SubjectPair` passed to `plan_cadences`" -- it is read from
`brief.inversion_distances[0]`.

CARRIED, not filed (no finding created; the operator approves every one):
- `CADENCE_TELL_SUSPENSION_4_3 = "suspension-4-3"` is appended by `_tells_for` for ANY drawn
  suspension including "7-6" and "9-8", so with the 4-3 arm dead the tell names an interval
  the music never sounds, in every genre. Changing it is a rendered-artefact string change.
- `periodic.py:122`'s literal still lacks the `# lawcheck: L029` justification its three
  sibling Forms carry; left alone so as not to pull a dance-only module's other sites in.
- `src/composition_model/prelude_arch.py` fails lawcheck M009 pre-existing (module named for
  the genre `prelude`), so it was NOT edited and its "inert" comment is uncorrected.
- #0416 and #0417 are open dance-heard findings but both scope to
  `planner.cadence_planner_octaves` -- SHARED, so they are LIVE and must NOT be closed by the
  shelving.

Gates: lawcheck on `src/planner/cadence_planner.py` exit 0; `workflow/tools/validate.py` exit
0 after `cleanup.py` archived the four; targeted pytest
`tests/formal_planner_test.py tests/cadence_final_draw_test.py` 39 passed, exit 0.
