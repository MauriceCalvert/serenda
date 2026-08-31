## 2026-08-31 (12:00) — Excise the physical per-instrument leap ceiling (max_leap)

Operator ruling 2026-08-31: the PHYSICAL per-instrument leap ceiling ("max_leap") was a
mistake; excise the whole concept. Done on s/excise-max-leap.

REMOVED entire:
- actuators[].max_leap in every data/instruments/*.yaml; ActuatorReach.max_leap;
  Instrument.physical_max_leap; VoiceCapability.max_leap; the schema requirement + loader read.
- The checker's physical_leap fault (piece_checker_geometry._check_physical_leaps,
  check_piece voice_max_leap param) and the kind from PIECE_FAULT/ERROR/TWO_VOICE_HARD/
  PAIR_GATE_HARD sets.
- The counterpoint solver law (law_geometry.add_physical_leap; module deleted;
  SolveFrame.voice_max_leap; solve_layered._bound_free_leap).
- playability_leap_veto.py (leap_veto, effective_leap_ceiling) — whole module.
- The reseat/octave machinery keyed solely to the leap ceiling: render_rep_reseat.py,
  driver_cadence_reseat.py, entry_planner_octaves.seam_octave_shift, imitative
  ._reseat_entry_to_predecessor, spun_gesture._bar_opens_on_root, and the leap filters in
  spun_support/spun_peer; the exordium seam-leap clamp (seam_max_leap, #0150).
- max_leap threading through the weave (gate/complex/register/realise).

REDUCED, survives:
- consort_admits is now span/compass-only (leap half removed).
- exordium_safe_octave keeps its compass filter; spun realizers keep candidate selection.
- register_ledger entry reach now equals the continuation reach (was sourced from max_leap;
  operator ruling — it is emitted-not-gated, report-only).
- STYLISTIC IntervalVocabulary.max_leap_semitones is UNTOUCHED (a separate concept).
- cadence_retrieval's _MAX_GESTURE_INTERNAL_LEAP (unsingable retrieved-final gate) KEPT,
  rationale re-based off the deleted fault (flagged for operator).

VERIFY:
- Targeted clusters (piece_checker, counterpoint/, subject_*, register_ladder, ritornello,
  spun contract, voice_capability, instrumentation_playability, episode_capability): green
  after test surgery (deleted physical_leap tests + the leap-bounding tests; conformance
  soundness sample widened 200->1000 since the feasible set grew).
- invention C/1000: composes, ZERO physical_leap; the 1 pre-existing range error (bass E1)
  is identical on the base tip (e3d004f9) — no new fault; one-note delta (711->712) is the
  expected effect of dropping the leap filter.
- sinfonia seed 7 (#0345 repro): was 3+ physical_leap -> now 0 errors, E010-clean.
- sinfonia seeds 1/1000 carry only unwarranted_chromatic; seed 42 fails developability (L030
  refuse) — all pre-existing, separate #0345 concerns, no physical_leap anywhere.

DOCS: laws.md unchanged (no numbered leap law existed — it rode L003's prose). grammar.md
Instrument BNF updated; Tier2/3/4 doc sweep in progress. composition_guide.html is generated
(needs regen). Closed finding #0345 as retired-by-excision (span/compass half survives).
