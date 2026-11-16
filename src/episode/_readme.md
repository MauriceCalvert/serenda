# episode

**Episodes** — the music between entries and cadences, and the largest single subsystem here.
An episode is planned as a sequence of transposed repetitions of a paired skeleton, then
realised by a constraint solver rather than by a template.

**Planning**

- `episode_planner.py` — fill every gap between entries and cadences; `episode_planner_gaps.py`
  finds those gaps and their keys, `episode_pseudo_third.py` gates Device D (the doubling needs parts that
  sound two notes), `episode_planner_build.py` builds one `EpisodeSpec`, naming
  its PLANNED pair once: the lead (the part that did not lead the entry before it) and its
  follower (the lead's companion), both the imitative Form's part rules
  (`common/imitative_parts.py`, read by `episode_planner_material.planned_pair`; the parts core's
  K10). Every later reader takes the pair from the spec (`EpisodeSpec.follower_voice`,
  `EpisodeSpec.pair_other`), oriented by the formation.
- `episode_planner_material.py` — WHICH material a gap spins, chosen by the gap's two SEAMS: the
  statement it ANSWERS and the statement it DELIVERS (fingerprints W1, corrected S2b), and which
  parts carry it (`planned_pair`). It replaces two index clocks: the skeleton source cycled by
  episode index (`_SKELETON_CYCLE`) and the lead alternating on `gap_idx % 2` — and then the
  CONSTANT that replaced the first of them, since every link carries the same walked device, so
  conditioning on the device alone gave every link the same list.
- `episode_planner_skeleton.py`, `episode_planner_zone.py` — paired-skeleton extraction and
  subject-zone / concurrent-countersubject indexing.
- `episode_planner_schedule.py`, `episode_planner_transposition.py` — the fragmentation
  schedule, duration accounting, and the per-repetition transposition around the key journey.
  The schedule module also holds `carrier_texture` (a two-voice texture, whose non-prep
  repetitions a certified carrier takes first -- the renderer's carrier gate reads it) and
  `admitted_transforms`, which withholds augment from that texture: a carried repetition advances
  one span and never sounds the augment it would be charged two for.
- `episode_planner_register.py`, `episode_planner_octaves.py`, `episode_planner_offset.py` —
  register targets, octave assignment, and the lower voice's rhythmic offset.

**Rendering**

- `episode_renderer.py` — the driver; `render_types.py` its shared frozen records. The render
  context carries the scoring (its `formation` property reads the scoring's formation, refusing a
  scoring with none) and the crossing gates' pair input (`checker.pair_scope.episode_scope`), and
  orients the planned pair from them (`is_above`, whether a member sits above the other;
  `bottom_voice`, the foundation; `pair_other`). Split in two since M3a: `cascade_episode` (the
  context, the rep loop, the free tail -> an `EpisodeCascade`) and `finalise_episode` (the emit:
  spelling, held pedals, tied suspensions, the Device D burst, the key stamp); `render_episode` is
  the two. The cascade runs at PLAN time, over the stamps and the earlier episodes
  (`planner.episode_cascades`), and the compose EMITS its product (`driver_pipeline._render_episodes`).
- `render_carrier_frame.py` — the chord carrier's REGISTER FRAME (`register_frame`, its
  `interpolated_centre` and `BAND_REACH_SEMITONES`) and its ROLE (`carrier_is_leader`: which part
  carries the arpeggio this rep), moved out of `render_certified_arpeggio.py` at M3a.
- `render_raw_lines.py` — the episode's RAW lines (`episode_raw_lines`: every rep realised to
  natural-scale MIDI from its seated frame, `rep_base_pos`, with the R016 truncation), the one home
  `render_finalise.episode_spelled_lines` spells and `pseudo_third` seeds its burst from.
- `render_grids*.py` — grid construction, extension, resampling, tiling, and the
  pitch-level / degree / register arithmetic underneath. A transposition moves a voice's
  DEGREES only: its pitch levels are relative to the opening degree, so shifting them too
  sounded every note twice the step (fixed with W6 section 3.1).
- `render_knots*.py` — knot construction, register placement, harmonic context, and the
  follower re-derivation that keeps the follower off the leader's contour. The leader's
  whole-octave placement (`_octave_shift_if_needed`) fits its line to its band but never carries
  its opening across the follower's planned one (`PlannedSeed`): the seed is the one vertical both
  lines pin hard, so no solve can route around a crossing there (duetto Dm/1030 bar 8).
- `render_repetition*.py`, `render_rep_reseat.py` — the per-repetition phase: frame, lines,
  transform back-off, seam vetoes, register-continuity reseat, storage.
- `render_entry_seam.py` — the ENTRY SEAM (fingerprints W1 S4.7c): at a last repetition whose
  scheduled span reaches the episode's end (`abuts_next_stamp`, read by time), the entry-seam law
  (`counterpoint.entry_seam_law`) judges the hand-over into the next stamp -- each voice's melody
  and the pair's parallels together, the #0008 end-side veto folded in. The certified carriers'
  seam faults (`render_certified_seams.seam_faults`: a parallel into either rep seam, an unlawful
  hand-over) RANK a candidate, the law below every other fault (`render_certified_rank.Priced.rank`),
  the carriers in their order; where none hands over lawfully the best otherwise-clean one seats ahead
  of the joint solve, as before. The joint solve's termination prefers a lawful final vertical
  (`entry_seam_boundary`, a `PairBoundary` carrying the law).
- `render_seam_clash.py` — the SEAM CLASH (plan_execute.md S7.4.1 (B)/(D)): a struck 2nd across
  either of the episode's seams that neither voice treats, an ERROR kind and so HARD. The first
  repetition settles a clash the stamp before left open (the entry grid leaves it so,
  `planner.entry_planner_seam.decided_faults`); a repetition abutting the next stamp strikes none
  its opening leaves untreated -- read by the checker's own `unresolved_struck_second` on the
  candidate with the episode's sounding neighbours (`seam_neighbours`, a seam input). The certified
  carriers refuse such a candidate (`render_certified_rank.priced_faults`), the joint solve's win
  is not seated clean (`render_repetition._clean_joint`), and `planner.episode_cascades` asserts it
  of the finalised episode (`seam_clashes`), so a path that misses it names itself.
- `render_free_tail*.py`, `render_seams.py`, `render_solve.py`, `render_finalise.py` — the
  directed free tail, seam and dominant-pedal handling, window escalation, and emission.
- `render_refusal.py` — why a rep or a free tail was REJECTED (L030), as data on the refusal:
  each path tried, in order, with the gates that refused a certified carrier's candidates, or a
  solve's pinned knots and where its search emptied (#0377). A transform attempt names its
  POSITION in the back-off (`scheduled` / `back-off`), so the two are readable apart when the
  planner already scheduled `original` and both pairs are the same pair.

**Figures and rhythm**

- `figure_select*.py` — diminution-figure selection: ranking and weighted draw, geometry,
  YAML-backed melodic and bass tables, over-long-gap tiling, anti-planing mirror.
- `rhythm_transform*.py` — transform a base rhythm into a varied grid per repetition
  (original / diminish / augment, with subdivision helpers), loaded from YAML.

**The solver**

- `episode_solver.py` — the facade over a diatonic second-order pathfinder.
- `solver_path.py` (single voice), `solver_pair.py` (the two-voice joint solve). The pair solve
  PRICES a crossed or unison vertical between one player's two hands (`shared_crossing_cost`; L004
  as amended 2026-10-07: a cost, keyboards only, never a veto) and counts it on the path
  (`SolverResult.priced`); a crossed SEED, which has no path to steer to, is priced on every path.
  The single-line solve prices its caller's `forbidden_degrees` (`forbidden_degree_cost`) the same
  way.
- `solver_pair_distinct.py` — the pair solve on a DISTINCT-BODY pair (stage M4): each vertical oriented by its
  own sounding pitches, and the COLLISION the solve PRICES (a joint unison after a joint unison, a unison held past
  the formation's bound; `part_collision_cost`, counted on the path as `SolverResult.priced`; `parks_on` for the
  dominant-pedal rep). A cost, never a veto (operator ruling 2026-10-07): the soft-knot windows
  (`render_solve._solve_with_window_escalation`) and the transform back-off keep searching while a result is priced
  and return the fewest at exhaustion. The episode REPORTS fusion and collision (`render_finalise.
  episode_texture_faults`, traced by the cascade); `check_piece` judges them.
- `render_certified_rank.py` — the certified carriers' RANK (operator ruling 2026-10-07): a candidate is refused only
  on an ERROR kind (compass, the cross-rep literal_repeat / masked_resolution, the repeat dedup); its warning faults
  (`priced_faults`: the rep seams, `render_certified_seams`; chord_not_stated, `render_certified_chord.unstated_slots`;
  unison; part faults) rank it. A clean candidate seats as before; otherwise the carriers' fewest-fault candidate
  (`Priced`, `better`) seats only where the joint solve would refuse the piece, ranked against the joint solve's
  own priced win by the same count (`render_repetition._render_repetition`).
- `solver_pinning.py` — where a voice's skeleton pins a re-strike (two adjacent hard knots on one
  pitch level): the one place the anti-stasis vetoes (HC1 / leader repeat, and the R015 step-down
  after a repeat) yield, since the voice has no alternative candidate there (#0377).
- `solver_constraints*.py` — hard vetoes and the composite transition cost, including oriented
  vertical-dissonance handling.
- `solver_costs*.py` — the named soft-cost terms, melodic and pairwise. Note there are two
  melodic-cost paths: a new cost term must be added to both. `solver_costs_beat.py` holds the W4
  beat-octave price (`beat_octave_term`): an octave/unison on consecutive beats with a voice
  moving, charged by the joint pair solve only, the previous beat read back along the DP's
  backpointers. It replaces the retired hard veto HC7 (`solver_constraints_hard.py`).
- `solver_types*.py` — the solver's domain data, tuneable config and grid primitives, including
  the DP state aliases `State` and `PairState`.
- `voice_leading.py` — the low-level predicates renderer and solver share.

## Outputs

Rendered episode notes for every gap in the plan, plus the trace of transform choices,
transpositions and solver escalations behind them.
