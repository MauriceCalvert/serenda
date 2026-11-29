# canon

The **strict canon**: voice 2 IS voice 1 shifted by a fixed distance and a fixed interval,
for the whole piece. Everywhere else in the engine both voices are composed; here only the
DUX is, and the comes is minted from it by the lock — which is why a canon cannot be a knob
on the imitative Form, whose answer is freely developed (finding #0136).

**The lock**

- `canon_lock.py` — loads and GATES the genre YAML `canon:` block (the type itself is
  `common/domain_canon.py`, so the brief can carry it). Two co-design conditions, refused
  loudly rather than relaxed (L021): the interval must be a whole number of octaves, and the
  distance must equal the harmonic ground's period.
- `canon_band.py` — the dux's register band, exactly |interval| wide, so the derived voice can
  never cross its model (L004 by construction). `notional_band` is the octave-invariant band a
  rehearsal reasons in before the scoring is known.

**The line**

- `canon_cells.py` — the generated subject re-barred into per-bar (duration, degree) cells,
  rotated one place per canonic cycle so the two voices interleave.
- `canon_seat.py` — the diatonic seats a dux note may take: the motive's target sequenced onto
  the slot's chord, and its narrow neighbourhood.
- `canon_gate.py` — the at-source counterpoint gate, read off the piece checker's own
  authorities (D010: guards detect, generators prevent).
- `canon_line.py` — writes the dux left to right and mints the comes in the same breath, then
  appends the free two-voice cadential coda that lands the canon home.
- `canon_spans.py` — the ground tiled in whole cycles, a final V->I coda span, its grid, and its
  invariant subset (no cadence stamp; whole cycles for the body, then the coda).
- `canon_draw.py` — feasibility at the DRAW: rehearse the whole canon per drawn subject, keep
  the first that admits one, refuse loudly after the budget.

**The invariant**

- `canon_invariant.py` — the falsifiable statement: the comes is a BIJECTION onto the dux
  shifted by the lock. `render_body` asserts it on every compose, and
  `tests/canon_invariant_test.py` ships the fixtures it must reject (a comes off by a
  semitone, by a beat, by a duration, one dropped, one added).

---

# canon_engine — the general engine (additive sibling)

The general, data-driven derivation engine (`docs/Tier3_Design/canon_engine.md`,
`docs/Tier4_Specs/canon_engine_specs.md`), staged and ear-gated; the shipped canon above stays the
measurement baseline until it wins the ear at every stage. A canon is generator lines (composed), image
voices (each an affine `TransportMap` of a generator), free and cantus voices — the engine branches on
no type name. Modules (Stages 0-4 built, plus Stage 3 non-octave intervals + inversion, 2026-09-03):

- **Spec / map / mint** — `common/domain_canon.py` (the frozen `CanonSpec`/`TransportMap` types),
  `canon_spec.py` + `canon_spec_{v1,parse,time,refuse}.py` (the v2 loader, load refusals L021),
  `canon_map.py` (the map algebra + crossing class), `canon_image.py` (image minting via the L025
  `diatonic_pos_to_midi` path), `canon_invariant.py` (the general derivation invariant).
- **The span schedule** — `canon_schedule.py` (the per-span KEY stations of the harmonic journey)
  and `canon_span_plan.py` (`span_schedule`: the MATERIAL spans that subdivide them, each drawing a
  cell family — the engine's one RNG use, A005). Deferred at Stage 2 and built 2026-09-04: without
  it the continuation is a memoryless walk over a constraint field periodic in the canon distance,
  so the dux enters a limit cycle and repeats itself verbatim (design §11.7/§11.8).
  `canon_phrase_plan.py` is the PHRASED schedule a preset's `phrasing:` block selects (design
  §11.14; parse `canon_spec_phrasing.py`, type `common/domain_canon_phrasing.py`): each key station
  tiled into phrases, the whole subject restated at each later arrival, a cadence bar closing every
  phrase but the last, and a register target per span by formal role. `material_schedule` chooses
  between the two.
- **The solver** — `canon_generator.py` (the growing dux), `canon_vocab.py` (subject- and
  countersubject-slice cells + their family) with `canon_vocab_seq.py` (SEQUENCED cells: a head
  restated a fixed diatonic step down, two or three times — Fortspinnung as vocabulary, so the idea
  can RETURN transposed instead of disappearing), `canon_order.py`/`canon_cost.py`/`canon_window.py`/
  `canon_parallel.py`, `canon_candidate.py` (the solve context + the anchor-corrected cell-image
  fast path — its contour anchor flips sign under inversion), `canon_span_lines.py` (one span's
  DOMAIN: cells and link notes, or a role span's fixed domain -- the subject whole, a head cell, or
  a cell and a held cadence arrival -- inside the arch around the span's target; the subject and
  head roles are ENTRIES the plan places on a local-key degree rather than a step from the last
  note, and a local degree is counted from the station tonic's home degree), `canon_span_domain.py` (that
  domain ordered by true cost), `canon_solver.py` (forward-checking DFS over the
  spans), `canon_admit.py` (draw-time feasibility).
- **Register** — `canon_compass.py`, TWO decisions from the brief so the draw and the render agree:
  `notional_compass` (the hard GATE compass — on a keyboard the INSTRUMENT's own, read off the very
  `Scoring` the render gates through; on a consort of single-line players,
  `FormationBinding.single_line_stems`, each voice's instrument) and
  `seat_centres` (the register PLAN — the upper image voice on the keyboard's tessitura anchor, every
  other transported from it by its own MAP, an inverted map's mirror about the axis included; a consort
  keeps its band centre). Making both decisions with one authored octave seated every keyboard canon as
  if it were the octave canon, which caged the third's solve until it never completed (design §6, R-4,
  #0354). Open there: `weave_place.seat_octave_for` still probes an inverted image by level, not by map
  (#0355).
- **The inferred harmonic grid** — `canon_grid_infer.py` (`infer_grid`: the harmony the strict pair
  IMPLIES, read off it per beat into the one `HarmonicGrid` the free bass, the checker and the close
  all read — R-5, replacing the declared `ground:` the piece contradicted). It stays in the HOME KEY:
  a planned journey's applied dominants were built on it, measured to declare nothing on a pair that
  sounds the whole key, and dropped by ruling 2026-09-05 (`canon_breathing_solution.md`, "Scope
  ruling"). The chord reading itself is `theory/harmony_infer.py`, shared with the measurement
  harness so a run and a plan read chords with one function (L017).
- **The solve's cost, and what makes it affordable** — `canon_cost.py` (`candidate_cost`, and
  `candidate_bound`: the same cost less its clash term, hence a LOWER bound on it),
  `canon_span_order.py` (`ordered_candidates`: the span's candidates yielded in the full sort's
  exact order but EVALUATED lazily, so a node that takes its first clean candidate never mints the
  whole domain) and `canon_image_cache.py` (one mint per line/offset/voice/local-keys per solve,
  re-onset per node — keyed on the LINE, because a link-padded cell's pad is its span's own room and
  so its name does not determine its durations). `canon_gate.soft_counts` reads its fixed notes
  through a `VerticalWindow` — indexed once per span, bisected per candidate note — and both counts
  share that one narrowing; it was the solve's hot loop before that.
- **Saying so while it runs** — `canon_progress.py` (`progress`: a line to the tracer AND to the
  logger). The trace is serialised when a compose ENDS, so a draw grinding through forty exhausted
  budgets used to write nothing at all and a slow solve was indistinguishable from a deadlock. The
  draw now reports every attempt, its rejection reason, and the cap / vocabulary / spans / budget it
  is working under (L031's D003 corollary).
- **Measurement** — `canon_metrics.py` (repetition and harmonic content) and
  `canon_metrics_rhythm.py` (BREATHING: long values, rests, staggered attacks, dissonant dyads),
  printed by `tools/canon_measure.py` beside their corpus bands.
- **Selection at the draw** — `canon_select.py`. The draw was sound in what it GUARANTEED and blind
  in what it SELECTED: it filtered a drawn subject for breathing, admitted it, and took the first
  that solved, with nothing anywhere asking whether a subject makes a GOOD canon at its preset's
  (delay, interval, inversion). It now RANKS the admitted candidates against corpus bands
  (`data/mined/_corpus/canon_register.yaml`, `tools/research/mine_canon_register.py`) and solves them in that
  order — still returning the first that SOLVES, so no gate is relaxed and no candidate is dropped;
  only the order changes. Two terms, and the asymmetry is the measurement's own: a subject's median
  must LEAVE its opening (Bach does so in 14 of his 15 shaped canon subjects; the composed draw
  parks 48% of its subjects at median == opening), and a DIRECT image pair's realised gap must land
  within 2 semitones of the interval its maps name (Bach's residue over eleven canons). An INVERTED
  image is not judged on a gap at all — `gap = axis - 2 * median(leader)`, so a pitch sets the
  register and his eight inverted canons scatter across 27 semitones; the mine records
  `target: none` and selecting toward one would be aiming at a number he does not observe.
  A third term ranks a PHRASED canon only: the subject's median inter-onset interval inside the
  mined `leader_pace` band (1/16-1/8), since a phrased dux is built from its subject's cells and
  moves at their pace (design §11.14).
- **The engine + free bass** — `canon_engine.py` (the orchestrator: the draw, the RANKING, and the
  ONE deterministic solve the plan stores; `image_seats` is the single seat definition its solve
  context, `canon_admit`'s screen and the ranking all read), `canon_bass_plan.py`/`canon_bass.py`
  (the accompanied canon's composed free bass, R-5 — it harmonises the inferred grid and is SPELLED
  against it, which is the only channel by which its accidentals can sound), and the `canon_engine`
  Form in `composition_model/canon_engine_model.py`. The bass's SOLVE is shared: `canon_free_line.py`
  (one free line against fixed lines on a rhythm grid its caller supplies -- the canon's `mixed_grid`, or
  the partite's walking lines in `src/accompany/`) over `canon_free_neighbours.py` (each fixed line
  resampled onto that grid as a `FrozenNeighbour`, a chromatic pitch at its frame's nearest position).

The Canon genre declares the standard ground canon and the octave- and contrary-motion
accompanied variants in `data/genres/canon.yaml`. Both accompanied variants draw a composed
product-A subject (`intricacy: solo`) from the canon rhythm mine (`subject_rhythm_source: canon`),
so the material can hold a minim and breathe. Their presets request four lag cycles, an
eight-bar body, before formal length allocation. The free bass reads the grid inferred from
the strict pair. See the scope ruling in `canon_breathing_solution.md` for the original auditions.
