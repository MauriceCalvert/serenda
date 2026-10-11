# realizer

The **recipe-driven realizer** — the faithful executor for `transform(material)`. A mined
figure recipe plus a resolved plan go in; notes come out. Dispatch is a table, not an if-chain,
and every mined distribution is resolved to a concrete value by position rather than sampled
freely.

**Driver and context**

- `span_render_loop.py` — the spun-path Forms' shared body loop (`device_schedule` and
  `prelude_arch`): every figuration span in bar order through `realize_span`, threading the one seam
  carry (the pedal seam LOG's) and asserting that no span renders a voice its planned texture seats T (a
  D.solo's non-runner, S1.0 C7): since S1.4 B1 a solo emits its runner alone, never render-and-drop. Each
  spun span's plan trace lines (`SpunEmit.lines`) are written flat (`tracer.trace_decision`, the arch's
  `L2s` lines) and kept on its `SpanTally(voices, lines)`, which the trace tree's realise leaf prints
  (figure_memory.md S7.5; the companion thread and its seed were deleted at the parts core's M1).
- The sectional Form's span realizers (`docs/Tier3_Design/toccata.md` S6d), pure functions of the plan stamped on
  the span:
  - the SWEEP, one line across the keyboard in both hands in turn, landing a semitone from the next section's first
    bass: `realize_sweep.py` (the hands and the emit), `sweep_line.py` (every note's position: a sequence of runs
    from anchor to anchor, each anchor planned so no run restates another), `sweep_contour.py` (the four waypoints and the line's band);
  - a running line over a STRUCK SUPPORT (one strike per harmony slot, single notes or chords held to the next):
    `realize_support.py` (the chord technique's member certification and the emit), `support_runner.py` (the
    runner, slot by slot), `support_paths.py` (its per-slot rules: candidates, window, false relation, paths);
  - their shared steps: `line_steps.py` (positions, the slot's raised scale, the scale ladder without an augmented
    second, the chord's tones), `step_paths.py` (`step_path` / `step_paths`), `step_turns.py` (the unequal turns).
- `realize_span.py` — the driver for one figuration span (a spun span returns the delegate's `SpunEmit`,
  a pedal span its notes with no lines); `realize_table.py` — the figure
  primitive dispatch table; `realize_emit.py` — the per-span emit tail.
- `realize_context.py` — the resolution context and its position-parameterised selector.
- `realize_plan.py` — the resolved plan carried alongside, and the one statement of a span's phrase
  index and V001 Locus (`phrase_indices`, `span_locus`) that the texture planner and the render share.
- `realize_contract.py` — the pre-emit construction contract: what must hold before a note is
  written.
- `realize_pack.py` — the bar-budget run-packing loop.
- `seam_carry.py` — the ONE seam carry (prelude_voices.md §10 S1.5b R0): every span's close per voice
  index, handed to the next span (`span_close`); a pedal span logs its seam against a pedal close
  (`seam_faults`, `seam_parallels`). It replaced `realize_seam.py`'s role-keyed `SpanCarry` and
  `spun_carry.py`'s `SpunCarry`. A spun span reads no carry since the parts core's M1: its seam context is
  each part's own previous PLANNED notes (`SpunWindow.prev_runner` / `prev_second`, figure_memory.md S4.2), so
  `spun_prior` and `window_close` were deleted.

**Recipes and distributions**

- `realize_recipe.py`, `realize_recipe_load.py` — the enriched mined figure recipe and its
  loading/merging.
- `realize_dist.py`, `realize_resolve.py` — the mined-distribution kernel and its
  resolution to concrete values.

**Figure primitives**

- `realize_broken_chord.py` (arpeggio), `realize_scale.py`, `realize_osc_axis.py` (the diatonic
  oscillate family), `realize_hold.py` (the holder / frame line), `realize_ladder.py` (the
  chord-tone ladder with explicit diatonic positions, never proximity).
- The sub-bar chord window (the harmonic grain everything is seated against) is
  `register/chord_window.py` since S1.0 C10 -- the VM's pedal gather and the line plan's fills both
  walk it, and the spun seats are `register/support_seat.py`. Where a window opens inside a statement of
  the spun figure, the statement's tail is re-fitted onto the new chord strand by strand (`spun_refit.py`),
  and the moving peer's first onset there is a line onset onto that chord (`spun_peer_change.py`) -- the
  prelude break plan's B3 refit. `spun_bar.py` composes them into a bar's figure, opening on the offset its
  caller names (`entry_opening`: the rotation's rule, or a planned figure entry's member,
  `praeludium_figure_entry.md`); `bar_fig_notes` is the bar's sounding figure and `bar_raw_figure` its raw figure
  the entry programme compares. Since the parts core's M1 their one caller is fill 1 of the line plan, at plan
  time (`planner.spun_runner_geometry`, `planner.spun_runner_entry`), and the runner plan records each window's
  member, shift and statement anchors (`RunnerPlan`, figure_memory.md S3.5).

**The spun render** (figure_memory.md S6, the parts core's M1). Every spun note is PLANNED: fill 1 (the
runner) and fill 2 (the principal) write the line plan (`common.domain_line_plan`, `GaitVariant.line_plan`), and
the render EMITS it. The modules below are pure executor-layer note geometry the planner calls at plan time
(A009's allowed direction: the realizer imports no planner module); the render calls none of them.

- `spun_gesture.py` — `render_spun_span`: each sounding seat's planned windows for the span's bars, read from
  the door, spelled jointly (`spell_and_emit`) and range-guarded; it refuses a door-less span (L031) and
  returns `SpunEmit(notes, lines)`. `realize_spun_delegate.py` is the VM's one edge onto it: a family -> `L2s`
  label table whose key set is asserted equal to `SPUN_FIGURE_FAMILIES`.
- `spun_plan_trace.py` — the one formatter of the plan's trace lines (S7.5): a runner window's plan (its opening
  member and shift, each starting statement's anchor, or `tail`, and a phrase breath's marks: `breath:<mode>`,
  `breath:land <tier>`), each departure (`line {at} v{part} G {g} -> L {l} cures {member}`) and each uncured member.
- `spun_window.py` — one chord window's geometry: the span frame, the window's seats and lane, its runner
  figure, and the `SpunWindow` its second voice is handed.
- `spun_request.py` — the second-voice contract: `SpunWindow` (one per window, built by fill 2) and `SpunOnset`
  (one per onset over it), with `WindowSeat`, `WindowChord` and `PeerWindow`; `window_root_pin` /
  `owes_root`, shared with the imitative path; and `unstated_quality`, the window's quality tones its figure does
  not sound -- the one home of the quality want the peer, the held support and the suspension start from.
- The families as PER-ONSET functions (onsets, the onset context, candidates, order, start, advance), which
  `planner.spun_line_families` hands the line kernel: the held support (`spun_support.py`), the leaping bass
  (`spun_leapbass.py`), the moving peer (`spun_peer.py`, its candidates and order in `spun_peer_rank.py`, bound
  per window by `spun_dialogue.py`). Two families are FIXED layers, each one window step over its per-onset
  parts: the suspension (`spun_suspension.spin_bar_suspension`, its lean pitch-dependent) and the parallel
  shadow (`spun_parallel.spin_bar_parallel`, the locked sixth seated by the window's seam shift).
  `spun_vertical.py` holds the vertical judgement they share and each family's D013 veto, seeded with the
  window's two planned tails. The shadow's seat geometry (its window's seam shift, the per-note seat into compass and
  onto its side) is `spun_parallel_seat.py`. Since stage M1w the peer's order is the planner's SOLVED line
  (`planner.spun_line_peer`). The leaping bass is BWV 850's every-beat strike (`leap_onsets` / `leap_ordered`) on
  6/8 praeludium. LIVE since design C on every other: the bass under a drawn Bach bar -- `spun_leapbass.drawn_onsets`
  / `drawn_onset` / `drawn_move` read off `SpunWindow.bass` (an empty unit: Bach's bass holds), its order
  `planner.spun_line_bass`'s solved line.
- `spun_approach_grid.py` — over a phrase breath's approach, no second-voice onset finer than the approach rhythm
  (stage M1w): read by the peer's onsets (`spun_dialogue._window_onsets`), and by the drawn bass's.
- `spun_peer_grid.py` — the moving peer on its figure's grid: no onset finer than the figure, no off-beat note
  tied over the next beat or (off the subdivision, outside a figure-speed run) the next subdivision (stage M1w,
  design_c3.md S17: Bob's W3).
- The PHRASE BREATH, fill 2's part (stage BR.1; the BR design's S5): `SpunWindow.breath` carries fill 1's
  `BreathTouch`, and ONE role table reads it for every family as its CALLING family -- `spun_breath_segments.py`
  (the principal's segments per tier, side and family; the carried rhythm's onsets; the carry switch),
  `spun_breath.py` (`role_table`: the window's onsets under the breath and each one's role, hold / carry / landing,
  with the fixed points L may not move; `breath_onset`, a role onset's context), `spun_breath_filter.py` (the
  candidate filters per role, an empty filter an L030 refusal; the leading tone's admission) and
  `spun_breath_veto.py` (G's breath veto, the checker's own metric-class predicate read). The adapters read it
  through `planner.phrase_breath_line`; the suspension (`spun_suspension_breath.py`: no lean at a breath onset) and
  the co-runner (A3b: `spun_corun.py`, its derivation's literal build, whose rhythm and contour the solve reads --
  since A3b.2 the co-run is a solved adapter, its breath rows BR's like every adapter's; `spun_seat_member.py`, the
  fixed families' one member selection at a hold or landing),
  the shadow (`spun_parallel_breath.py`: a hold's or landing's member at its own seat, never its locked sixth; no
  carry) read it inside their own window steps.

**The companion / line-engine socket**

- `realize_roles.py` — the line-role model: which voice a line writes, its vertical sense, whom
  it vetoes against.
- `realize_companion.py`, `realize_companion_ctx.py`, `realize_companion_table.py` — the
  holder voice and its dispatch across drone / follower / walk / tacet.
- `realize_follower.py` — the echo follower (bound as the `follower` companion name);
  `realize_carrier.py` — the companion's threaded memory (`CarrierToken`), which `realize_span`
  seeds and advances bar to bar. The carrier-swap dialogue driver `realize_dialogue.py` was
  test-only and was deleted at the parts core's K3.
- `realize_walk.py` — the walking-bass companion; `realize_degree.py` — the shared degree
  helper.
- `realize_parallel_filter.py` — the companion's one hard candidate filter: widen or throw.

The sectional Form's struck support and chordal body (docs/Tier3_Design/toccata.md S6e-S6h):

- `realize_chordal.py` — The CHORDAL BODY span realizer (docs/Tier3_Design/toccata.md S6h.3): one key area's share of
  the body's plan.
- `realize_support_inner.py` — The STRUCK SUPPORT with INNER PARTS (docs/Tier3_Design/toccata.md S6e, S6e.4): the bass
  struck once per harmony slot, the inner parts as the plan wrote them (`planner.support_inner`), and the runner above
  them (`realizer.support_beats`).
- `support_beats.py` — The RUNNER over a support with INNER PARTS (docs/Tier3_Design/toccata.md S6e.2, S6e.4 items
  5-8, S6f): the line half of `realizer.realize_support` where the support's members are voices.
- `support_beats_search.py` — The EXECUTOR of the runner over a support with inner parts
  (docs/Tier3_Design/plan_execute.md S4.1, S7.2; toccata.md S6e.4 item 6, S6f): head by head, the cheapest candidate
  segment passing the hard checks is committed (`realizer.support_beats`).
- `support_cost.py` — What a support texture COSTS (docs/Tier3_Design/toccata.md S6f): the parallels the checker's own
  predicates find between its parts -- D013, metric parallels, beat octaves, raw predicates read by kind, each a cost
  of one (`checker.fault_cost.is_hard_kind`) -- ...
- `support_walk_skips.py` — The walking support part's CONSONANT SKIP (toccata_implement.md S4h): a walk of `n` notes
  over a struck support's slot moves by STEP, and may once SKIP A THIRD between two tones of its chord.

## Outputs

The realised notes of a span — the concrete surface a mined recipe describes.
