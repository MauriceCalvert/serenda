# Design: the counterpoint solver's feasible set = the subject-legal set

**Status:** Design, revised 2026-08-17 after operator review. No code yet. Supersedes the
subject-rhythm-vocabulary work (mining/classifying/capping head durations, worktree
`s/dcp-archetypes`), which was treating a symptom of this fault.

**Operator rulings (2026-08-17):**

- *"The solver must output everything that is legal, with durations as fractional relations.
  no restrictions on either voice. then we need tests to ensure conformance."* Legality is the
  only gate; taste (which legal pair we pick) is a separate layer.
- **The subject standard is STRICTER than `check_piece`'s whole-piece gate.** `check_piece`'s
  error/warning tiers were calibrated on whole pieces (250 real Bach pieces, full keyboard
  textures). A subject is not a whole piece. Bach never crosses voices in a subject, never puts
  an unprepared dissonance in a subject, and an invertible countersubject cannot cross (or the
  inversion fails). So `voice_crossing`, `unprepared_dissonance` and `exposed_second` are HARD
  for a subject **even though the whole-piece checker only warns on them**. Legality here is the
  *subject counterpoint standard* (§4) — not a verbatim copy of `check_piece`'s severity
  partition. `check_piece` supplies the realised-pitch *detectors* (how each pattern is defined);
  the subject solver decides which are hard.
- **`chord_not_stated` and `unrooted_arrival` are NON-ISSUES for a bare subject.** They read the
  planned chord grid and belong to whole-piece / figure-engine realisation, not to two-voice
  subject counterpoint, which *implies* its harmony from two lines and is not held to sound every
  chord tone or plant every root. Out of scope for this solver.
- **The solver is an OFFLINE library-fill.** It runs *once*, inside the DCP subject search, to
  build the **subject library**. Composing DRAWS a subject from the library and never runs the
  solver. So per-seed determinism is not required of the solver, and CP-SAT runs over **N
  threads** for speed.
- **Fresh package, copy-and-adapt; no import from `src/subject_generator`** — the old SG is being
  phased out, and a new dependency into a doomed package is forbidden.
- **Answer-vs-CS and invertibility are solver constraints — one mechanism.** The CS is constrained
  clean against the ANSWER as well as the subject, and **invertibility (double counterpoint at the
  8ve/10th/12th) is a selectable constraint MODE** in the solver, not a post-hoc DCP filter — both
  are the same "co-legality under a transform of the arrangement" (§5). Running the modes
  stratifies the library by invertibility; the triple-invertible prize is a *solve*, not a search.
  CS2 (the third voice's CS) stays out of scope under the strictly-2-voice rule, but the model is
  factored `0..V-1` so it folds in later.

**Responsibility:** the 2-voice subject+countersubject solver must produce exactly the set of
counterpoint-**clean** subject pairs — nothing clean excluded, nothing unclean admitted — for a
given harmonic frame and a corpus-grounded duration window, including invertibility as a
selectable constraint mode. The DCP layer ranks the invertibility-stratified library and adds
stretto.

---

## 1. The fault this fixes

The solver is today **neither sound nor complete**. It is simultaneously over- and
under-constrained, and both directions are wrong for different reasons.

### 1.1 Over-constrained — it excludes clean solutions

These constraints correspond to **no** law a clean subject must obey; they are taste,
architecture, or performance shortcuts that carve clean pairs out of the feasible set:

- **Rhythm floors/density/caps.** `CS_MIN_NOTE_DURATION = 1/8`
  (`src/theory/sg_constants_tables.py:137`, used as the CS rhythm floor at
  `countersubject_solve.py:73`) makes an all-16th CS **impossible** — the demonstrated fault: a
  running subject can be countered note-against-note, but the CS cannot even move at 16th speed.
  `_complementary_notes_per_bar` (`countersubject_scoring.py:61`) forces the CS *sparser* than the
  subject. `CS_RHYTHM_CANDIDATES_MAX` (`countersubject_solve.py:91`), `MAX_CS_FORT_ORDERINGS`,
  `CS_FEASIBLE_EARLY_EXIT`, the complementarity sort-used-as-gate, the closing-≥`1/4` filter
  (`countersubject_solve.py:93`), and the subject-side long-note-fraction gate
  (`kopfmotiv_evaluate.py:57`) all narrow the space by preference, not by law. A hard-coded
  musical constant like `CS_MIN_NOTE_DURATION` is exactly the forbidden template: it encodes a
  rhythm decision as a number rather than deriving it from the corpus (§3 does derive it).
- **Melodic-taste bans dressed as hard constraints.** The oscillation ban `d[k]≠d[k+2]`
  (`solver_objective_figure.py:89`) and the adjacent-repeat ban `d[k]≠d[k+1]`
  (`solver_objective_figure.py:100`), the tonic-recurrence cap (`solver_degree_constraints.py:84`),
  the weak-beat step budget (`:60`), the contour lock (`solver_contour_span.py:27`), and the
  span/descent caps (`:45`) are all melodic preferences. None is a subject-legality law.

The engine's response to this over-constraint has been to bend the **subject** — forcing a held
note (the minim plague) into it so the deliberately-slower CS can find a consonance. That is the
whole minim saga, and it is backwards: the held notes belong wherever legality puts them, and the
CS is free to run.

### 1.2 Under-modelled — it admits unclean solutions, and approximates the two it checks

The CP-SAT model is **missing** the contrapuntal-cleanliness laws a subject must obey, so the
solver emits unclean pairs that only a post-hoc realised gate (or nothing) catches:

| Under-modelled law | fault | why it leaks |
|---|---|---|
| register | `range` (`piece_checker_geometry.py:33`) | solver is in relative degree/pl space, no absolute MIDI |
| physical leap | `physical_leap` (`:70`) | `max_leap_diatonic` is a stylistic diatonic cap, not the physical ceiling |
| voice crossing | `voice_crossing` (`piece_checker_crossing.py:24`) | not modelled — and for a subject it must be hard, not a warning |
| weak-beat exposed 2nd | `exposed_second` (`piece_checker_exposed_seconds.py:121`) | solver gates strong beats only |
| whole-line repeat | `literal_repeat`, `bar_shape_repeat` (`piece_checker_repetition.py:33,83`) | not modelled; near-vacuous at ≤3-bar scope (§4) |

And the two laws it *does* model — `parallel_perfect` and `unprepared_dissonance` — are
**degree-class (mod-7), strong-beat-sampled approximations** (`solver_seam_parallel.py:22`,
`cs_contributions_suspension.py:153`), blind to sustain-masked and realised-octave verticals. The
real law is only enforced *post-solve* by `_cs_realised_clean` / `statement_pair_faults` calling
`check_piece` (`countersubject_realised_gate.py:63`, `generate.py:73`), which **reject** rather
than guide — so the solver still wastes its search on unclean regions and the accepted subset is
not the clean set.

**Out of scope by ruling:** `chord_not_stated` (chord coverage) and `unrooted_arrival` (rooted
arrivals) — the two laws that read `slot.chord_pcs`/`slot.root_pc` — are **not** subject laws. A
two-voice subject implies its harmony; it is not required to sound every chord tone or plant every
root. They are whole-piece / figure-engine realisation concerns and are deliberately not modelled
here (operator ruling 2026-08-17).

**Consequence:** the feasible set is neither ⊆ clean (crossing/dissonance/leak) nor ⊇ clean (the
§1.1 carve-outs exclude). Making it *equal* the subject-legal set requires deleting every §1.1
carve-out **and** adding every §1.2 law as a real, realised constraint.

---

## 2. The principle

> **Feasible set = subject-legal set.** Legality — the subject counterpoint standard — is the
> only gate. Taste is a separate layer.

Three commitments follow:

1. **One rulebook — the SUBJECT rulebook.** Every CP-SAT hard constraint admits *exactly* the
   clean-subject set: no stricter (or it excludes clean pairs), no looser (or it admits unclean
   ones). It is deliberately **stricter than `check_piece`'s whole-piece gate** on the
   contrapuntal warnings (crossing, unprepared dissonance, exposed 2nd), because those tiers were
   calibrated on full textures and a subject is not a full texture. The solver borrows
   `check_piece`'s realised-pitch **detectors** (`find_pair_parallels`, the dissonance-treatment
   predicate, the crossing/exposed/range/leap predicates) as the single source of truth for *how*
   each pattern is defined, then constrains the solver to admit none of them.
2. **Durations are corpus-grounded fractional relations.** The rhythm vocabulary is parametric and
   scale-free in form but its two parameters are corpus facts, not authored (§3); neither voice
   carries a floor, cap, or density rule.
3. **Selection is not constraint.** Everything in §1.1 that is a genuine musical preference
   (figure, contour, ascending/stepwise/leap bias, complementarity, tonic economy, interest)
   moves to a **scoring layer** that ranks the legal library. A preference may reorder legal
   pairs; it may never remove one.

---

## 3. Duration model — corpus-grounded fractional relations

The legal duration set is a pure function of two parameters plus the metre:

```
legal_durations(longest, ratiospan):
    shortest = longest * ratiospan          # the grid unit = the shortest note
    return [k * shortest for k in 1 .. (longest / shortest)]
```

- `longest` — the longest legal note.
- `ratiospan` — the shortest note as a fraction of the longest.

**The two parameters are corpus facts, not made-up numbers.** Over 43,793 mined subject themes
(`canonical.db tTheme`, `subject_gate_and_pick.md` §8) the note-value mix is **46% 1/16, 31% 1/8,
8.7% 1/4, 2.1% 1/2**, with nothing shorter than 1/16 and minims rare and positional. So
`(longest=1/4, ratiospan=1/4)` → shortest `1/16`, grid `1/16`, legal `{1/16, 1/8, 3/16, 1/4}` is
the corpus window: it covers ~86% of subject note values, excludes the off-grid dotted semiquaver
`3/32` (needs 1/32 resolution, finer than the shortest) and the 1/32 Bach never writes in a
subject. This is what replaces `CS_MIN_NOTE_DURATION`'s authored floor — the grid *falls out of*
the corpus, it is not asserted.

If the 8% of subjects that **open on a minim** (12% fugue-family) are wanted, `longest` is
**drawn** — mostly `1/4`, occasionally `1/2` — per D018 (draw from a distribution, never a fixed
number), which admits the sustained-opening-then-run subject without admitting a plodding one.
Otherwise a fixed `longest=1/4` is a deliberate, corpus-informed exclusion of the minim opening.

**Metre is an explicit input.** The vertical laws are metre-anchored (strong beat, weak beat, half
a bar), so the legal set is defined per `(longest, ratiospan, metre)` — the same degree/contour
counterpoint is clean at one window and not at another, because thresholds like the ≤`1/8`
figuration weight (`PIECE_VERTICAL_MIN_DURATION`) are absolute. Scale is *not* free of character;
the window is part of the frame.

**Both voices draw from the same set with no further restriction.** Rhythm is a relation: the two
voices share a **combined onset lattice** on the grid, realised on a fixed cell grid (§5), and
every counterpoint law is evaluated at the verticals this lattice produces. This replaces
`enumerate_rhythm_patterns` / `enumerate_km_rhythm_patterns` / `CS_MIN_NOTE_DURATION` /
`_complementary_notes_per_bar` / the ordering caps as the *legality* source. (Rhythm enumeration
may survive as a *selection* input — a way to prefer a complementary CS — but not as a gate.)

---

## 4. The law translation

Each subject law becomes one of: a CP-SAT hard constraint (H), satisfied by construction (C), or
delegated to selection because it is not a law (S). The solver reasons about **realised pitch
class and register on a fixed cell grid** (§5), because these laws are about the *sounding*
vertical, not the abstract degree.

| Law | Kind | Translation |
|---|---|---|
| `parallel_perfect` | H | on the fixed grid, no two consecutive common-offset verticals both a perfect class {0,7} reached in similar motion — realised pcs + sustain, matching `find_pair_parallels`, not the mod-7 approximation. |
| `unprepared_dissonance` | H | every strong-beat vertical class ∉ {0,3,4,7,8,9} is treated (suspension / accented passing / appoggiatura down-step) or absent, with the `≥1/8`-weight and pedal/arpeggiated-tritone exemptions verbatim. **Hard everywhere in the subject** — not cadence-scoped: the whole-piece cadence-only-error tiering does not apply, a subject is clean throughout. |
| `exposed_second` | H | no literal weak-beat vertical 2nd where a voice is leap-isolated. |
| `voice_crossing` | H | the lower-index voice not below the higher (a subject's invertible CS never crosses; the whole-piece "warning" tiering does not apply). |
| `range` | H | every realised note within its voice register (concert MIDI). Requires register in the model. |
| `physical_leap` | H | consecutive melodic move ≤ the actuator's physical `max_leap` (semitones, not diatonic). |
| `literal_repeat` | C | needs an identical ≥2-pitch `(pitch,duration)` cell tripled with an 8-event floor; near-vacuous at ≤3-bar scope — satisfied by construction / melodic-variety selection. |
| `bar_shape_repeat` | C | needs a contour unchanged for >2 bars; vacuous at ≤3-bar scope. |
| `span_boundary` (R016) | C | the solve is per-window by construction; no note crosses the end. |
| `unwarranted_chromatic`, `cross_relation` | C | the model is **warrant-aware diatonic** (§5): the warranted leading tone is licit; secondary-dominant / mixture chromaticism is deferred (§7), so these are vacuously satisfied. |
| `chord_not_stated`, `unrooted_arrival` | — | **out of scope** — whole-piece / figure-engine laws that read the chord grid; a two-voice subject implies its harmony (operator ruling 2026-08-17). |

Everything **not** in this table that the current solver enforces (§1.1) is **S** — it moves to
selection. Note `crossed_minor_second` is **not** a `check_piece` law (it lives in the pair gate,
`generate_statement_gate.py:96`); it becomes a selection preference or is dropped.

---

## 5. The architecture: realised pitch on a fixed cell grid

Today the solver models **one line** in diatonic degree/pl space (`solver_spine.py:41`), and the
second voice enters only as `fixed_voices`. That cannot express the §4 laws that depend on the
*sounding* vertical (parallels with sustain, range, crossing). The redesign models **both voices
together on a fixed grid** — because durations are decision variables, "the union of the two
voices' onsets" is not a directly-encodable structure (which verticals exist would itself be a
variable); the encodable form is a fixed finest grid over which every law is a per-cell / per-
transition reified constraint.

- **Fixed cell grid.** The grid unit is the shortest legal duration (`1/16` for the `(1/4,1/4)`
  window; `1/32` for `(1/8,1/4)`). A ≤3-bar 4/4 subject is ≤48 cells. Per voice per cell:
  `attack[v,c]` (Bool — a note starts here), `deg[v,c]` (1..7 — the degree *sounding*, attacked or
  sustained), `pl[v,c]` (register / octave), `pc[v,c]` (0..11 — realised pitch class). On
  `¬attack[v,c]`, `deg`/`pl`/`pc` equal the previous cell (sustain). Inter-attack gaps are
  constrained to the legal cell-counts `{1,2,3,4}` (the §3 durations in grid units). ≈4 vars ×
  ≤48 cells × 2 voices, plus reification booleans.
- **Realised pitch class — anchored on the KEY tonic, warrant-aware.**
  `pc[v,c] = (KEY_PC[the cell's slot local_key] + semitone(deg, mode)) mod 12` — an element
  constraint over `MAJOR/MINOR_SEMITONES` anchored on the **key tonic pc**, *not* the chord root
  (the engine's own `diatonic_pos_to_midi` bases pc on `KEY_PC[local_key]`; basing it on
  `slot.root_pc` would mis-spell every non-tonic slot). For a **dominant-function slot in a minor
  key**, degree 7 takes the **warranted raise** (`slot.raised_natural_pcs`: +1 semitone → the
  leading tone). This is load-bearing: a vertical involving the leading tone realises a *different
  interval class* than the natural-minor degree implies, so `parallel_perfect` and the dissonance
  classes must be tested on the warranted pc — and minor subjects can reach their leading tone at
  all. "Diatonic" here means **warrant-aware**, never natural-minor-only. (The leading-tone raise
  lives downstream at realisation today, `spun_cell.py:198`; it must move into the model so the
  realised verticals are computed on the sounding pitches.)
- **Register.** `pl` gives the octave; absolute MIDI = anchor + realised diatonic position,
  threaded from the actuator (`range`, `max_leap`) — plumbing (§7), not an open question. It is
  what makes `range`, `physical_leap` and voice-order (crossing) expressible.
- **No chord coverage.** With `chord_not_stated`/`unrooted_arrival` out of scope, the harmonic
  frame enters *only* to spell the realised pc (key + warrant per slot); it is **not** a coverage
  constraint. This drops the heaviest element-constraint burden and removes the 2-voice
  coverability / empty-feasible-set hazard entirely.
- **The lines: subject, countersubject, and the answer.** The model carries the subject `S` and
  its countersubject `CS1` as the two free voices, plus the **answer** `A` — the subject under the
  answer transform (tonal/real, `answer_generator`, copied per §8) — as a derived line. `CS1` must
  be clean against **both** `S` (the recombination pair the solver is named for) and `A` (where
  `CS1` actually sounds first, in the exposition — operator ruling 2026-08-17: **answer-vs-CS is a
  solver constraint**, #0056). The co-legality generalises to the whole legal-set principle:
  **every pair of lines that sound together in any statement is clean**. Voices are indexed
  `0..V-1`, not hard-wired to two, so the third line (`CS2`) folds into the same machinery when a
  ≥3-voice genre needs it (§8) — without its constraints being built now.
- **Co-legality under a transform — one mechanism, several arrangements.** Answer-vs-CS and
  invertibility are the same construct: require the §4 laws to hold not only on the home
  arrangement (`S`+`CS1`) but on a *deterministic re-arrangement* of the lines. The
  transform-and-recheck machinery is written **once** and applied to: the **answer** (`CS1` vs `S`
  under the answer transform — always on); and the **inversions** — `CS1` swapped above `S` at the
  octave / 10th / 12th — each a **selectable constraint mode**. Invertibility-at-N reduces to
  forbidding the intervals that invert to a dissonance (the perfect 5th at the 8ve, parallel
  3rds/6ths at the 10th, the 6th at the 12th) plus the inverted lines still passing
  `range`/non-crossing — all per-vertical constraints on the same variables, and
  transposition-invariant (key-free). Running the modes — plain / 8ve / 10th / 12th / **triple**
  (all three at once) — **diversifies the fill** (a triple solve yields octave-clamped pairs, a
  plain solve wide-span ones); the legal set is parameterised by the mode and "feasible = legal"
  holds per mode. **But a pair's invertibility is no longer read off the mode it was solved under**
  (§12, 2026-08-19): it is a property of the realised pitches, MEASURED once as an independent
  profile `{octave, tenth, twelfth}` and the PRIZE is a **query** over that profile —
  `{tenth ∧ twelfth} ∧ (≥1 stretto)`, the octave dropped from the requirement — not a triple solve.

This is the paradigm change from the single abstract diatonic line, and why the new solver is a
fresh package (§8). Parallels, once on the fixed grid, are cheap and byte-exact in the gapless
case (compare each attack cell to the previous cell; a sustaining voice self-exempts via `Δ=0`).

---

## 6. Conformance tests (falsifiable, both directions)

The suite is the acceptance gate and the anti-regression contract. `check_*` names per
`pytest.ini`. Legality is defined by the **subject-hard patterns** (§4), tested via
`check_piece`'s realised detectors — not by `check_piece`'s error/warning tiers.

**Soundness — every output is clean.** Over a sample sweep of `(longest, ratiospan, metre)`, both
modes, and a set of harmonic skeletons, solve and assert the realised detectors report **zero** of
the subject-hard patterns on every emitted pair: no realised parallel perfect, no untreated
strong-beat dissonance, no persistent crossing, no leap-isolated exposed 2nd, no out-of-range
note, no over-leap. Falsifier: a hand-seeded model missing one constraint must produce a pair a
detector faults.

**Completeness — no clean pair excluded.** For each known-clean fixture, pin its rhythm + degrees
and assert the solve is **feasible**:

- **all-16ths subject × all-16ths CS** (note-against-note) — the canonical fixture; its
  impossibility today is the whole point.
- a running subject + a held CS; a held subject + a running CS (rhythm is free either way).
- real Bach subject+CS pairs from the corpus — every clean 2-voice exposition the corpus offers
  must be feasible (they are clean, so they survive every H constraint).

**Illegality — every unclean pair refused.** Pin fixtures that violate one law each and assert
**infeasible**: parallel fifths in similar motion; an unprepared strong-beat 2nd; a persistent
voice crossing; a leap-isolated exposed 2nd; an out-of-range note; an over-ceiling leap.

**Set-equality (the differential test).** Over a *tiny* bounded window, brute-force enumerate every
`(subject, CS)` pair on the duration lattice, run the realised detectors on each, and assert the
CP-SAT feasible set **equals** the clean subset exactly. Pinned-fixture feasibility alone proves
non-over-rejection, never equality; this is the test that makes "feasible = legal" checkable.

---

## 7. Resolved decisions (operator, 2026-08-17)

- **Library-fill, not the compose path.** The solver runs **once**, inside the DCP subject search,
  to fill the **subject library** with clean pairs, stratified by invertibility mode (§5). The DCP
  layer ranks that library and adds stretto; composing **draws** a subject from it by seed. The
  solver is never on the compose hot path.
- **Determinism shelved; N threads.** Because the solver is offline library generation, per-seed
  reproducibility is not required — CP-SAT runs `num_workers > 1` (faster), in enumerate / diversity
  mode to fill the library. "Output everything legal" is realised as **filling the library with a
  diverse, bounded sample of the legal set**; the acceptance measure is **coverage of the
  prize subset** — `{tenth ∧ twelfth} ∧ (≥1 stretto)`, §12 — not literal exhaustion (a diverse
  two-voice free-rhythm legal set is large even at ≤3 bars). Swap-gate metric: invertible /
  prize survivors per unit budget **≥ the current directed search** on the same frame (a coverage
  bar, not a golden file — E008-safe).
- **Chromatic subjects — the WARRANTED leading tone is IN scope.** The minor-key dominant's leading
  tone and harmonic/melodic-minor degree 7 are diatonic-functional, carried by
  `slot.raised_natural_pcs`, and are modelled (§5). Secondary dominants / prepared mixture (the
  `_pitch_is_licit` warrant beyond the frame) remain a later extension, explicitly out of scope.
- **Invertibility — measured as a PROFILE, the prize is a QUERY (superseded 2026-08-19, §12).**
  The modes (§5) survive as solve CONSTRAINTS for when a fill deliberately wants to force a
  capability, but the library's organising unit is no longer the mode. Each pair's invertibility is
  MEASURED once, on the realised pitches, as an independent profile `{octave, tenth, twelfth}`
  (`counterpoint.certify`, stamped on the pair by `pair_export` — the single source of truth), and
  the DCP layer READS that profile off the pair rather than re-certifying it. The **prize** is a
  query over the profile — `{tenth ∧ twelfth} ∧ (≥1 stretto)`, octave dropped from the requirement
  — and the composer draws by an **intricacy ladder** over it (ordinary / rich / tour_de_force).
  Stretto (the subject against its own shifted copy) is a separate transform and stays in the DCP
  layer for now — the same *kind* of vertical constraint, foldable in later.
- **`range`/`physical_leap` context.** These need the concert-MIDI register and actuator `max_leap`
  threaded into the solve (today only at realisation) — an input-plumbing task inside the build.

## 8. Code location — a fresh package `src/counterpoint/`

A paradigm change, not a tweak: today's core is a single abstract diatonic line
(`solver_spine.py`); the new one is two voices on a fixed realised grid, warrant-aware. They do
not coexist incrementally, so the new solver is a **fresh package**.

- **Copy-and-adapt; NO import from `src/subject_generator`** (operator ruling): the old SG is being
  phased out, and a new import into a doomed package is forbidden. Reuse **only the shared domain
  that lives outside SG** — the theory tables (`MAJOR/MINOR_SEMITONES` at `src/theory`, `KEY_PC` at
  `src/common/keysignature`), the `check_piece` realised **detectors** (`src/checker`), the
  slot/grid types (`src/common/domain_harmony`), `ResolvedBrief` (`src/brief`). Anything the new
  solver needs from the SG's *internals* — the CP-SAT scaffolding idioms, kopfmotiv/gesture head
  selection, the DCP cascade — is **copied** into `src/counterpoint/` and adapted, never imported.
- **Consumer = the DCP subject search.** The new solver replaces the pair-production core the DCP
  search drives (`collect_pairs` / the candidate cascade); the library it fills is what compose
  reads. Because invertibility is now solved (§7), the DCP layer no longer hunts the invertible
  needle — it **ranks** the invertibility-stratified library and adds stretto. The old CP-SAT core
  (`solver.py`, `solver_*`, `cs_contributions_*`, `countersubject_*`) retires once the new solver
  passes §6.
- **Answer-vs-CS — in the solver (operator ruling 2026-08-17).** The CS accompanies the ANSWER as
  well as the subject (#0056); a CS clean only against the subject can clang against the answer. So
  the answer `A` (subject under the answer transform) is a **derived line in the legal set**, and
  `CS1` is hard-constrained clean against both `S` and `A` (§5) — not left to the DCP layer.
  Invertibility (the interval-inversions at the 8ve/10th/12th) is likewise **in** the solver, as
  selectable modes (§5, §7) — the same transform mechanism, not a post-hoc filter.
- **CS2 — out of scope now, folds in later.** `CS2` is the **third voice's** countersubject,
  produced only for `voice_count >= 3` (`generate_candidate_assembly.py:67`, #0076); under the
  standing strictly-2-voice rule it never fires. It is out of scope for this build — same basis as
  `chord_not_stated`. But the model indexes voices `0..V-1` (§5), and the answer-vs-CS rule already
  generalises to "every pair that sounds together is clean", so when a ≥3-voice genre lands `CS2`
  is a third line constrained against `S`/`A` and `CS1` by the same machinery — added then, not
  built now (implement the ruling, not its generalisation).
- **M009/M008.** `counterpoint` names a technique, not a genre (M009-clean); the package is split
  into ≤80-SLOC modules from the start (M008).

---

## 9. Implementation order

**Operator ruling 2026-08-17: build the whole feasible=legal solver in ONE pass**, against the §6
conformance suite from the first commit. The phased split below is retained only as a description
of the two separable halves, not the plan.

1. **Rhythm liberation + realised parallels/dissonance.** Corpus-grounded `(longest, ratiospan,
   metre)` duration set (§3), both voices free, delete every §1.1 rhythm carve-out, and lift
   `parallel_perfect` + `unprepared_dissonance` from the mod-7 approximation to the realised law on
   the fixed grid (§5). Conformance: the all-16ths fixture passes; running subjects get a CS. This
   alone kills the running-CS impossibility and the minim plague.
2. **Complete the subject-hard set.** Add `range`, `physical_leap`, `voice_crossing`,
   `exposed_second` (§4), and move every remaining §1.1 melodic-taste constraint into the selection
   layer. Full conformance.
3. **Co-legality under a transform.** Write the transform-and-recheck machinery once (§5): the
   **answer** co-legality always on, and **invertibility** as selectable modes (8ve/10th/12th and
   triple). The library comes out stratified by invertibility, and the DCP prizes are produced by
   construction rather than searched for.

All phases hold the invariant that the feasible set only ever grows toward the subject-legal set
(deletions) or shrinks toward it (added laws / a tighter mode) — never past it.

---

## 10. Build status (2026-08-17)

The fresh package `src/counterpoint/` is built and green against the §6 conformance suite
(`tests/counterpoint/`, 16 checks). Every module is copy-and-adapt with **no import from
`src/subject_generator`**, ≤80 SLOC (M008), assert-based (L001-clean).

**Landed and verified:**

- **The fixed-cell-grid two-voice model (§5).** `model_grid` builds per voice per cell
  `attack`/`pos`/`midi`, sustain propagation, and the corpus-grounded gap cap. `spelling` does
  warrant-aware realised pitch anchored on the **key tonic**, raising `slot.raised_natural_pcs`
  (the minor leading tone is reachable — a conformance check pins this). Durations are decision
  variables; neither voice carries a floor/cap/density rule.
- **The subject-hard laws (§4)** as realised-grid constraints: `parallel_perfect` (cell-to-cell
  comparison reproduces the detector's sustain-aware common-offset walk exactly — a sustaining
  voice self-exempts via Δ=0), `unprepared_dissonance` (treatment via the resolution recurrences,
  hard everywhere), `exposed_second`, `voice_crossing` (persistent-run threshold matched to the
  detector), `physical_leap`; `range` is enforced by the `midi` variable domain.
- **Co-legality — invertibility modes (§5/§7).** plain / octave / tenth / twelfth / **triple** as
  selectable hard-constraint modes; the library comes out stratified. `library.fill_library`
  records each pair under the strongest mode that yields it.
- **Extraction + export (§5/§8).** `extract` reads the grid back to realised material;
  `pair_export.to_generated_pair` maps it onto `GeneratedSubjectPair` (with the copied answer
  transform); a round-trip test proves the exported degrees/pitch_levels/alteration reproduce the
  solver's certified pitches.
- **Conformance (§6):** soundness (real `check_piece` reports zero subject-hard patterns over a
  sweep × all modes), completeness (the all-16ths note-against-note fixture is feasible — the
  headline win; running/held either way; a pinned clean pair admitted), illegality (five one-law
  fixtures refused), **set-equality** (differential brute-force vs CP-SAT on a tiny window equals
  exactly), and **falsifiers** (each vertical law is load-bearing).

**Deferred, with reasons (NOT silent gaps):**

- **Answer co-legality (§5/§8).** `CS1` is constrained clean against the subject `S`; it is **not
  yet** constrained against the answer `A`. The answer is computed for output but not
  co-constrained. Reason: the answer is a *diatonic* transposition (semitone-step-changing), so it
  needs its own melodic layer AND an answer harmonic frame (the answer sounds over dominant-region
  harmony), a real sub-design needing operator direction on the answer's slot/key context. The
  invertibility co-legality (a constant transposition) IS built; the answer co-legality reuses the
  same transform-and-recheck seam once its harmonic frame is settled.
- **Pedal and arpeggiated-tritone dissonance exemptions (§4 "verbatim").** Not modelled → the
  dissonance/exposed laws are STRICTER than the detector on those two exotic textures (a bar-long
  bass pedal under a dissonance; an outlined-diminished tritone leapt into and out of). SOUND
  (never admits an unclean pair); slightly over-constrained there. The set-equality test is scoped
  to a window where neither can fire. Modelling them exactly (run-length recurrences) is a bounded
  follow-up.
- **DCP-search rewiring (§8).** DONE in session 2 — see §11 (the deferred note below is superseded).
  The new production core is `library.fill_library`; wiring it to replace
  `subject_dcp_search.collect_pairs` needs the register plumbing (§7: actuator compass/`max_leap`
  threaded from `Scoring` into the frame) and touches the doomed `subject_generator`. The solver
  takes `voice_ranges`/`voice_max_leap` as explicit frame inputs (register is an input, not a
  template), leaving the "read them from `Scoring`" glue to the integration step.

---

## 11. DCP rewiring + head-first selection (2026-08-17, session 2 — HANDOFF)

**State:** in worktree `serenda-wt/dcp-solver-rewire` (branch `s/dcp-solver-rewire`),
**UNCOMMITTED**, off master which already carries the §10 solver + the DCP progress meter. NOT
tested to green since the last edits (operator: *don't run tests until ready to audition — the
audition is the gate*). The next session resumes here.

### 11.1 The DCP now draws from the solver

`subject_dcp_search.collect_pairs` no longer runs the kopfmotiv/continuation cascade; it calls
`subject_dcp_bridge.collect_pairs_via_solver`, which:

- builds the register from the keyboard `Scoring`'s **per-hand actuators** — subject = right hand
  `(53,89)`, CS = left hand `(29,65)`, physical `max_leap` 24 (`driver_scoring.keyboard_scoring`,
  read `scoring.assignments[v].sounding_low/high/physical_max_leap`; the *unioned* `voice_compass()`
  is NOT used — it gives both voices the same wide band);
- resolves the Roman-numeral skeleton to `HarmonicSlot`s. The solver's spelling reads ONLY
  `local_key` + `raised_natural_pcs`, so the slot builder only needs those: local_key = the (fixed,
  canonical) key, and the warrant fires on the dominant alone (`alterations_from_chord(
  dominant_triad_pcs(key), key)` → the raised leading tone in minor). The diatonic skeleton
  vocabulary is small: `I/i, ii, III/iii, IV/iv, V, vi/VI`;
- runs `fill_library` across the invertibility modes → `GeneratedSubjectPair`s.

Downstream is unchanged: `evaluate_pair` still certifies (`certify_pair_dcp` realises the actual
inversion and re-checks with `check_piece`) and computes stretto, and `rank_results` ranks. End to
end on 1-bar frames it produces triple-invertible pairs (certified @8/10/12) at ~4.5 s/unit.

**Opening-degree contract (new frame parameter).** The demo writer asserts
`subject_degrees[0] == brief.opening_degree`, so the solver must open the subject on that degree.
`SolveFrame.opening_degree` (default None = free) plus `law_opening.add_opening_degree` restricts
the subject's first diatonic position; the bridge passes `brief.opening_degree`. It is a fugal
CONTRACT (like the skeleton), not a melodic-taste law.

### 11.2 KEY is immaterial — removed from the frame (operator ruling 2026-08-17)

The counterpoint is **transposition-invariant**. The only *musical* input is **MODE** (major/minor
picks the scale pattern and, on a dominant slot, the warranted leading tone). Key entered the
solver in exactly one non-musical place — realising abstract degrees into absolute MIDI, which the
register/compass law and the render need — and it was never a search axis (the DCP fixes it to
canonical `C` / `Cm`). So `home_key` is **removed** from `SolveFrame`; the mode/key now lives only
on each slot's `local_key` (the spelling context the warrant reads), and `frame.key` is a property
= `slots[0].local_key`, used solely as the output/render label. **Do not reintroduce key as a solve
or search parameter.**

### 11.3 The selection layer — adapt the SG kopfmotiv scorer, score the HEAD on PITCH LEVELS

`enumerate` returns the LEAST-varied legal solutions first (it fixes variables low), so the raw
legal set surfaces static, dull-but-legal subjects (a repeated degree). Taste is a separate layer
(§2 commitment 3): `counterpoint/select.py` **ADAPTS (does not copy)** the old
`objective_kopfmotiv_score._score_melodic_quality`. The load-bearing lesson: score the head's shape
on **PITCH LEVELS** (the unwrapped cumulative contour), NOT degrees — degrees wrap
(`((d-1+iv)%7)+1`), folding a seventh onto a second and reading a falling fifth as rising, so they
cannot answer a shape question. Components (equal-weight mean): interval variety, contour-change
ratio, characteristic-leap norm, contour alignment. `rank_results` ranks by capability first, then
this head-memorability, then CS life, then stretto; `_dedup_key` dedups by the SUBJECT (the head),
not the full pair.

### 11.4 The HEAD is an abstract handful of NOTES, not a bar (operator ruling 2026-08-17)

- **Measure the head in NOTES, never bars.** A bar is a metre artefact: 1/3 of a 4/4 ≠ 1/3 of a
  6/8. The head (kopfmotiv) is a *catchy opening handful of notes* — a small COUNT (~3–6).
- **Remain in the abstract as long as possible.** The head is carried as diatonic degrees + a
  pitch-level SHAPE + relative durations drawn from the corpus window `{1/16,1/8,3/16,1/4}`. No
  metre, no key. Its total duration is EMERGENT, never a bar-fraction target. Metre is applied LAST
  — only where the counterpoint laws are genuinely metre-anchored (strong-beat dissonance, slot
  boundaries) and at realisation. The **tail** likewise adjusts to fill the subject's whole-note
  budget; the subject length is a duration in whole notes, not a bar count.
- **No leap gate at generation.** A characteristic leap is a memorability SIGNAL (it lives in the
  score, `_max_leap_norm`), NOT a hard generation requirement. Generation stays broad; the score
  sorts. (This retires the old `KM_MIN_CHARACTERISTIC_LEAPS` hard floor.)

`counterpoint/head.py` implements this: `Head(degrees, pitch_levels, durations)` and
`head_shapes(n, max_step, span_limit)` enumerating pitch-level SHAPES. (Session 2's
`generate_heads` also crossed shapes with the full window-rhythm product — the §11.5-measured
explosion; session 3 replaced that with the km-template-bound pool, §11.8.)

### 11.5 Measured findings (the generate → dedup → sort numbers)

Enumerated abstract heads, `max_step=5`, `span_limit=7`, start degree 1, window
`{1/16,1/8,3/16,1/4}`:

| notes | shapes | × rhythms | = full heads |
|---|---|---|---|
| 3 | 109 | 64 | 6,976 |
| 4 | 987 | 256 | 252,672 |
| 5 | 8,507 | 1,024 | 8.7 M |
| 6 | 70,939 | 4,096 | **290 M** |

- **Full shape×rhythm enumeration EXPLODES** (290 M at 6 notes). The old SG never did this — it drew
  head rhythm from a small curated set of **km templates**, not all `4ⁿ`. Bound the rhythm to a
  handful of real head rhythms (abstract but finite).
- **"Dedup" has no clean meaning on exact shapes** — all 80,542 are distinct (removes 0). Collapsing
  by degree sequence gives 19,600 but discards shape (the wrap lie). Conclusion: the reduction the
  operator wants is almost certainly **score-and-keep-a-pool** (the SG's `KOPFMOTIV_MIN_POOL ≈ 20`),
  NOT exact-duplicate removal.
- **The memorability score is LENGTH-BIASED.** Normalising by `(n−1)` lets a 3-note head max out
  variety/change/leap, so the sorted top is ALL 3-note shapes (`[1,3,4]` etc., tied at 0.88). Needs
  a length-aware fix, or the catchy 5–6-note heads never surface.

### 11.6 Open decisions / next steps — RESOLVED in session 3 (see §11.8)

1. **Bound head rhythm to km-templates** (finite, abstract) instead of the `4ⁿ` product. — DONE:
   `counterpoint/head_rhythms.py` draws from the curated catalogue
   (`theory.rhythm_km_templates.km_template_catalogue`, corpus-mined for `running`), admitted on
   durations alone (window-legal, note count in the head band). The free product is deleted.
2. **Re-frame "dedup" as score-and-keep-a-pool**, not exact-dedup. — DONE:
   `counterpoint/head_pool.py` scores every shape and keeps the top `KOPFMOTIV_MIN_POOL`,
   round-robin STRATIFIED across note counts (one length cannot monopolise the pool), rhythms
   cycling through the catalogue so the pool spreads over the mined rhythms.
3. **Fix the length bias** in the memorability score so 5–6-note heads can win. — DONE: the two
   RICHNESS components (interval variety, contour changes) are normalised by the head-band
   CEILING (`HEAD_MAX_NOTES`), not the head's own length — length is rewarded only insofar as it
   buys real shape; a dull long scale still loses to a shapely short head. No authored bonus.
4. **Continuation:** pin each top head as the subject opening, grow the TAIL to fill the whole-note
   budget, solve the CS, certify, render → audition. — DONE up to the render: `SolveFrame.head` +
   `law_head` pin the head's onsets/durations/contour; the tail and CS stay free and the solver
   grows them; the bridge loops the pool per invertibility mode (§11.8).
5. **Debug on 1-bar subjects** for now (operator), i.e. a small whole-note budget; generalise after.
   — the pool is span-filtered per frame (oversize heads logged and dropped, never silently).

### 11.7 Working constraints honoured this session

- **Don't run tests until ready to audition** — the audition is the gate (E009 / operator).
- **1-bar subjects while debugging.**
- **Remain in the abstract as long as possible** — notes/degrees/whole-note fractions, metre last.
- **Adapt, don't copy** the SG techniques; **no import from `src/counterpoint` into
  `subject_generator`'s doomed internals** — the bridge lives on the consumer side and imports
  `counterpoint`, which is the allowed direction.

## 11.8 Head-first library fill built (2026-08-17, session 3)

The §11.6 list is implemented; the DCP library is now filled HEAD-FIRST:

- **`counterpoint/head.py`** keeps the abstract `Head` + the shape enumeration
  (`head_shapes`, domain bounds `HEAD_MAX_STEP`/`HEAD_SPAN_LIMIT` from the §11.5 run) and the
  band `HEAD_MIN_NOTES=3..HEAD_MAX_NOTES=6` (operator ruling §11.4). The `4ⁿ` rhythm product is
  deleted.
- **`counterpoint/head_rhythms.py`** — the km-template catalogue is the only rhythm source
  (`theory.rhythm_km_templates.km_template_catalogue`), admitted per §11.6(1). With the default
  `(1/4, 1/4)` window this yields 3-, 4- and 5-note rhythms (the catalogue's `3/8`/`1/2`-bearing
  patterns fall outside the window's legal set).
- **`counterpoint/select.py`** — band-normalised richness (§11.6(3)); falsifiers in
  `select_test` pin both directions (a rich 5-note head beats the saturating 3-note shape; a
  5-note scale run still loses to a shapely 3-note head).
- **`counterpoint/head_pool.py`** — gate-and-pick for heads (§11.6(2)). The score ties in
  wide bands, and a lexicographic tie-break filled the whole pool with `(0, -5, …)`
  falling-sixth openers (measured); membership within a tied band is therefore a uniform
  DRAW on the sweep unit's seed — gate-and-pick's own move — so each unit pins a different
  memorable pool (sanctioned: the fill is offline, per-seed determinism shelved, §7).
- **`SolveFrame.head` + `counterpoint/law_head.py`** — the head-first contract: the head's
  onsets/durations become the subject's opening attack pattern (the note after the head starts
  exactly at the head's end), its pitch-level shape becomes diatonic-position differences;
  register, tail, and CS stay free. Guarded: a frame refuses a head that overflows its window
  or contradicts `opening_degree`.
- **`subject_dcp_bridge`** — `collect_pairs_via_solver` builds the pool once per unit,
  span-filters it (dropped heads logged, never silent), and runs `fill_library` per pinned
  head; `PER_MODE_LIMIT` is now the TOTAL per-mode budget across the pool (each head gets
  `max(1, limit // pool)` solutions per mode), so sweep cost stays at the §11.1 order.
- **Zones are truthful** — a head-pinned pair's `zones.kopfmotiv_end` is the pinned head's note
  count (`pair_export`), and `subject_dcp_search._head_interest` scores exactly that zone.

**Measured on the first 1-bar confirming run** (2 units, 397 pairs, 261 invertible, 233
all-three, 16 prizes, ~40 s/unit) and fixed in the same session:

- **The free TAIL droned.** Every survivor opened with its pinned head then sat on one
  repeated pitch (`…4,4,4,4`), and the CS opened the same way — `fill_library` walked
  `enumerate_all_solutions`, whose DFS surfaces the least-varied corner of the legal set
  first (the §11.3 phenomenon, confined to the un-pinned region). Fixed by the §7
  **diversity mode** it was always allowed to be: `solve.sample_pairs` hints every voice at
  a random stepwise-biased melodic-walk anchor (advisory hints — no law added or removed;
  the anchor distribution is the corpus fact that melodies move mostly by step) and takes
  the feasible solution CP-SAT repairs it to, one solve per draw, deterministic per unit
  seed. `fill_library(rng=…)` selects it; the conformance suites keep the exact enumerate
  walk.
- **The lean catalogue lied about the skeleton.** `harmonic_skeleton:` was the writer's
  per-bar heuristic annotation (`['V']` for a 1-bar subject solved over `[I, V]`). The
  skeleton the unit actually solved over is now threaded through
  `collect_pairs → DcpSubjectResult.skeleton → CatalogueEntry.harmonic_skeleton` and
  recorded verbatim.

**Confirming re-run** (same frame): 400 pairs, 325 invertible, 269 all-three, 41 stretto,
**32 prizes**, ~4 min total. The CS lines move; the true skeleton is recorded. RESIDUAL,
measured and understood: subject TAILS still carry repeated degree-4 runs — where a draw's
anchor is vertically infeasible, CP-SAT's repair falls back to the variable's DOMAIN
MINIMUM, which is the subject compass floor (F3 = degree 4 in C; the same corner the first
run's drones sat in). This is the deliberately deferred tail-quality refinement (§11.3),
now with a precise mechanism; the candidate fixes are a tail-interest SELECTION axis
(rank, don't constrain) or a co-anchored sample (hint the two walks in consonant relation)
— an operator-direction point, not another sampling tweak.

NOT yet done: rhythm as a scored selection axis (deliberately deferred, §11.3); the answer
co-legality (§10 deferred list, unchanged); the audition verdict (the gate).

## 11.9 AUDITION FAILED (2026-08-17) — the diagnosis

Operator verdict on the head-first demos: *"results are close to random notes and many walls
of repeated notes. useless."* Both failure modes reproduce and are understood:

- **Random notes.** The diversity sample draws from the legal set at random anchors. But the
  legal set of two-voice counterpoint on a free grid is astronomically large and almost all
  of it is MUSICAL NOISE — any consonant random walk breaks no law. Legality defines the
  SET; music lives in the DISTRIBUTION over it, and nothing in the build shapes that
  distribution: the solves are feasibility-only, and the selection layer scores only the
  HEAD — which is pinned anyway. So the tail and the CS are unscored samples of legal noise.
- **Walls of repeated notes.** Where an anchor is infeasible, CP-SAT repair falls to the
  variable's domain minimum (the compass floor); with nothing pulling elsewhere, repeated
  floor notes are as "good" as anything.

**The load-bearing error:** treating "taste is a separate layer" as "the solve needs no
objective". The old SG's lines were listenable precisely because every solve MAXIMISED an
objective (stepwise bias, direction continuity #0088, contrary motion, suspension rewards
#0037/#0092, dissonance pricing #0036) — terms that RANK the feasible set without removing
anything from it. §2 commitment 3 ("a preference may reorder legal pairs; it may never
remove one") permits exactly this: an objective reorders, never removes; feasible = legal
still holds and the §6 conformance suite is untouched. Post-hoc selection alone cannot
substitute: the density of musical lines in the legal set is ~zero, so no affordable sample
contains one to select (measured today — that IS the failed run).

**Proposed repair (needs operator direction before build):** give the new solver its
objective layer — the proven melodic/contrapuntal preference terms, adapted to the fixed
grid (per-voice: stepwise/continuity/shape; inter-voice: contrary motion, dovetail,
suspension reward, re-articulation price) — so each (head, mode) solve returns the BEST
legal tail+CS rather than an arbitrary one; the library keeps a few near-optima per head.
Hard constraints stay exactly the subject-legal set.

## 11.10 The objective layer built (2026-08-17, operator-directed: "learning from the old SG")

- **`counterpoint/objective_melodic.py`** — per-voice terms, weights copied from the old
  SG's ear-tuned scale (`theory.sg_constants`): STEP reward 40 (`STEPWISE_WEIGHT`), LEAP
  reward 10 (`LEAP_BONUS`), RUN continuity 40 (#0088 `continuity_weight`; on the grid it
  fires on adjacent-cell moves — the 16th runs the corpus window is built around), and the
  **RE-ARTICULATION price 25** — the old solver HARD-banned adjacent repeats as taste
  (§1.1); the legality model rightly admits them, so the preference layer prices them.
  This absent term is what produced the "walls of repeated notes".
- **`counterpoint/objective_duet.py`** — inter-voice terms: CONTRARY motion 30
  (`CONTRARY_MOTION_BONUS`), DOVETAIL 15 (operator ruling 2026-07-20,
  `countersubject_rhythm_life`), SUSPENSION 40 (`cs_weights.yaml`
  `suspension_individual_bonus`; the dissonance law licenses the shape, the reward makes
  it sought). The strong-beat-dissonance price is not carried — it is a HARD law here.
- **`counterpoint/objective.py`** — `add_objective(gm, vt, md)` attaches the maximised sum.
- **`solve.solve_best(frame, limit)`** — one maximised solve per pair under a
  deterministic-time budget (2.0 units, the old CS-solve scale; the incumbent at timeout
  is still legal and preference-shaped), successive solutions forced distinct by a no-good
  cut over the attack pattern + sounding midis. Replaces `sample_pairs` (audition-refuted,
  deleted); `fill_library` and the bridge now fill via `solve_best`. The conformance
  suites keep the exact feasibility walks — the feasible set is untouched, so "feasible =
  legal" and the whole §6 suite hold verbatim.
- **Tests** — `objective_test.py`: the ranked front moves and never re-articulates on a
  free frame (the audition failure as a fixture), out-moves the DFS drone corner, and the
  cuts yield distinct pairs. `export_roundtrip`'s fill test budget dropped to 3/mode (its
  claim is stratification, not depth; a fill step is now an optimisation solve — at the
  old 25/mode it ground for minutes, measured).
- **Smoke measurement** — the free-frame ranked front is mirror-contrary scalar
  counterpoint (voices in strict contrary arches); with heads pinned the tails connect
  from the head's end. ~1.5 s per optimisation solve on a 1-bar frame.

## 11.11 Second audition ("much better, but…") — rhythm draws + direction balance (2026-08-18)

Operator verdict on the objective-layer demos: *"much better but heads are all similarly
descending and tails are all scalar runs with no rhythmic variety."* Measured and diagnosed:

- **Rhythm monoculture (confirmed: 14 distinct subject rhythm lines in 34 demos, all
  16th-dominated).** Structural: the per-cell movement rewards monetise "attack
  everywhere", and rhythm had no other owner — the free-rhythm objective front is
  all-16th runs by construction. The old SG never let the solver choose rhythm; §3
  sanctions rhythm as a *selection input*. FIX: `rhythm_draw.draw_durations` draws each
  tail/CS duration from the measured corpus note-value mix
  (`CORPUS_NOTE_VALUE_SHARE`, D018) restricted to the window; `law_rhythm` pins the
  drawn pattern per fill draw; `solve_drawn` (now the production fill) solves ONE
  maximised pitch assignment per draw. Legality untouched — rhythm stays a free model
  variable; the draw selects which legal rhythm each library entry carries. `solve_best`
  (free-rhythm front) is retained as the objective's diagnostic probe and test surface.
- **Descending-head skew (measured: the full run was 22 rising / 11 falling, but the
  prize-heavy audition set was 8/12 falling, steepest among prizes).** The memorability
  score is direction-symmetric; the INVERTIBILITY CORRIDOR is not: with the CS capped
  within the octave below and crossing banned, a RISING pinned head drags the CS upward
  in similar motion through the banned parallel-3rd/6th families (tenth mode), while a
  falling head relaxes the corridor — so all-three-certified survivors skew descending.
  Partly music-true (octave-invertible counterpoint genuinely dislikes wide rises), but
  the pool must at least OFFER balance: `head_pool` now alternates net-ascending /
  net-descending picks per note count. (Also verified: every demo opens on C4 because
  the DEMO WRITER re-realises at `opening_octave=4` — solver register does not reach the
  demo, a non-issue.)

## 12. Invertibility re-framed: a capability PROFILE, not a linear prize (2026-08-19)

Operator ruling: re-frame invertibility from a linear "triple" prize to a capability
**profile**, and redefine the prize. A recording/selection re-frame, **not** a solver
rebuild — the solve core, the transform-and-recheck seam, and the realised re-check all
already existed; this relabels and re-queries.

**The settled design.**

1. **One measurement, at the source.** Invertibility at interval N is a property of the
   realised S+CS verticals, transposition-invariant. It is measured ONCE, on the solved
   pair's concrete pitches, by `counterpoint.certify.invertibility_profile` (the realised
   inversion re-checked with `check_piece` per 7/9/11 in the pair's canonical key), and
   STAMPED on `GeneratedSubjectPair.invertible_at` / `inversion_shifts` by `pair_export`.
   The DCP layer READS that profile (`DcpCertification.from_pair`) rather than re-certifying
   it; the old solve-mode scalar (`LibraryEntry.invertibility`, strongest-wins on the linear
   `INVERTIBILITY_MODES` rank) was vestigial — discarded by the bridge, never consumed — and
   is retired. *Unify to one source* (operator, 2026-08-19). Verified: the moved measurement
   reproduces the committed `invertible_at`/`inversion_shifts` on all 353 rows of
   `4-4_1bar_bar`, 0 mismatches.

2. **Octave dropped from the prize.** MODE_TRIPLE (8ve ∧ 10th ∧ 12th) ANDs the octave in,
   which clamps the two-voice span to an octave AND bans the strong-beat perfect 5th — both
   impoverish the counterpoint for nothing a fugal composer uses. The tenth and twelfth are
   the valuable, voice-generating invertibilities. **The prize is `{tenth ∧ twelfth} ∧ (≥1
   stretto)`.** Octave is a measured capability, never a requirement; a pair that also
   inverts at the octave is not disqualified. `is_prize` (subject_dcp_search) is now
   `9 ∈ certified ∧ 11 ∈ certified ∧ stretto`.

3. **Stretto is a separate GATE.** Temporal self-overlap and vertical invertibility are
   independent; stretto is not derivable from the profile. `≥1 viable stretto` is a hard
   filter in the prize query (it already gated `is_prize`; it is not a mere rank signal).

4. **Intricacy ladder (opt-in).** `ResolvedBrief.intricacy` (genre YAML `intricacy:` /
   `--intricacy`, default `ordinary`) is an ORDERED rung over the profile so the composer
   draws by intended intricacy: `ordinary` any legal subject / `rich` `{tenth ∧ twelfth}` /
   `tour_de_force` the prize. `DcpSubjectSource._select_row` filters the seed-indexed draw to
   the rung — the prize is thus a **query over the committed rows**, needing no re-sweep.

**Measured yield on the committed `4-4_1bar_bar` frame (353 subjects), the stop-and-report
gate.** The tenth∧twelfth CAPABILITY is healthy — **335 (95%)** are `{10, 12}`, and **22**
are `{10 ∧ 12} ∧ ¬octave` (recovered by dropping the octave clamp from the requirement). But
the PRIZE is **stretto-bound**: only 20 (5.7%) carry a viable stretto, so the prize is
`{10∧12}∧stretto` = **20** (old triple∧stretto = 19; dropping octave adds one). So the
re-frame is vindicated at the *capability* level but does **not** enlarge the tour-de-force
pool — **stretto, not octave, is the scarce axis**. Widening it is stretto-as-a-solver-mode,
a separate follow-on explicitly out of scope here.

**Out of scope (unchanged):** answer co-legality (§10 deferred list); stretto-as-a-solver-mode;
new solver constraints; CS2 / ≥3-voice.

**The STATE-FIRST gap this leaves.** The profile/query/ladder make the library *selectable* by
intricacy; they do not make a movement *perform* the intricacy. Deploying the certified voice
exchange (consume `inversion_shifts`) and the certified stretto in EPISODES is the next
workstream (D3) — the profile is its necessary input, not its substitute. And the cert is
whole-pair: an episode voice-exchanges a FRAGMENT under a rhythm transform, so whole-pair
invertibility does not entail fragment invertibility — D3 must re-certify the slice or restrict
to whole statements.

## 13. The episode realiser is the LEGACY approximate solver — #0312/#0313 fold into D3 (2026-08-19)

Operator ruling 2026-08-19: findings **#0312** (organum fallback renders locked/parallel rhythm)
and **#0313** (an episode weak-beat minor-2nd passes `check_piece` but the ear rejects it) are
**one root cause** and are **folded into D3** — not fixed in isolation. Both are marked
`superseded`; this section is the carrier and their fix is a D3 acceptance criterion (below).

**The shared root cause.** The compose-hot-path **episode** realiser (`src/episode/`) develops a
FRAGMENT of the drawn subject and seats it as bare two-voice texture with the **legacy
approximate counterpoint solver** — the mod-7 degree-class, strong-beat-sampled model this whole
document exists to replace (§1.2). The exact, complete, realised-grid legality model
(`src/counterpoint/` + `counterpoint.certify`) is **offline** — it fills the subject library and
never touches the episode hot path. So the episode development of a clean drawn subject is
realised by the loose solver, and both findings are its two failure faces:

- **#0312** — when no rhythmic transform admits an (approximately) clean joint solve, the follower
  falls to a leader-shadowing **organum** line (`render_follower.py`, `hard_constraints=False`),
  which is guaranteed feasible but musically degraded (locked/parallel rhythm, repeated unisons).
  This is a *deliberate loud degradation*: `_organum_win` logs a first-class ERROR because ruling
  2026-07-19 (finding **#0172**) forbids CLEANING the fallback — the infeasibility is fixed at
  source, never dressed up. So "make the fallback prettier" is inadmissible by standing ruling.
- **#0313** — when the joint solve DOES seat the follower, the approximation cannot see a
  sustain-masked weak-beat vertical, so an ear-bad exposed second slips through. Repro
  (`--genre invention --home-key C --seed 1000 --subject prize_C_0_33`), at a development bar
  (volatile ordinal — bar 16 on the current tip): upper **C4** (an 1/8) over lower **B3** (a 1/4,
  sustained) = a held minor 2nd on **beat 2**. The upper is *stepped in* (D4→C4) then *leaps out*
  an octave (C4→C5); the lower is stepped in and sustains.

  **The filed #0313 mechanism was wrong** and is corrected here: it is NOT the
  `PIECE_VERTICAL_MIN_DURATION` figuration boundary — a 1/8 note is not exempted (`1/8 < 1/8` is
  false). `check_piece` misses it because **beat 2 is a weak beat** (the strong-beat dissonance
  tier never assesses it) AND the weak-beat exposed-second tier
  (`piece_checker_exposed_seconds._voice_leap_isolated`) forgives a voice that is *approached by
  step*, so a **step-in / leap-out escape tone sustaining a second over a held note** — an
  unresolved échappée clash, exposed in bare two voices — reads as "prepared" and passes silently.

**Why neither tactical fix is admissible in isolation (the coupling).** Adding a hard constraint
to the episode solver to forbid #0313's exposed second can only SHRINK its feasible set, so it
**monotonically increases** the #0312 organum rate — the two findings pull against each other.
And it invests in the solver §8 slates for retirement. Cleaning the organum fallback is separately
forbidden (#0172). Detection-only (tightening the checker) makes #0313 visible but does not remove
the clash — a floor, not the goal. The only fix that resolves BOTH at source is D3.

**The D3 fix.** Develop episodes from CERTIFIED material — whole statements, or fragments
re-certified against the realised-grid legality (§12) — so an episode only ever seats a
two-voice-developable fragment. Then the organum fallback is unreachable (#0312) and the exposed
weak-beat second cannot be seated (#0313), both at source.

**D3 acceptance criteria carrying #0312/#0313.** D3 is done for these only when, on the invention
path over a swept set of drawn subjects/seeds:

1. **No organum fallback fires** (`render_repetition_solve` logs no D015 ERROR) — because every
   developed fragment is pre-certified two-voice-developable, not because the fallback was
   softened.
2. **No exposed held weak-beat second** survives in the realised two-voice episode texture. Make
   this falsifiable by a D3 acceptance detector that extends the exposed-second predicate to the
   **step-in / leap-out-over-sustain** class (a voice approached by step but LEFT BY LEAP while the
   other voice sustains the second) — shipped with must-reject fixtures (E008-safe). This detector
   is a D3 gate, deliberately **NOT** wired into `check_piece`'s whole-piece warning tier, where it
   would over-fire on real Bach's fuller-texture échappées; it encodes the stricter two-voice
   standard §4 already established for subjects, now extended to episodes.

## 14. D3 grounding — how the two-part inventions deploy voice-exchange (measured 2026-08-19)

Corpus measurement to settle the whole-statement-vs-fragment fork before building D3. Slice: the
15 two-part inventions (BWV 772–786, genre='invention' in `canonical.db`, all 2-actuator). Method:
the harness's own `analysis.piece.piece_recurrence` (its `exchanged` relation IS voice-exchange —
the two streams swap material — with the transposition), read through `analysis.io.canonical_reader`;
plus second-voice entry gaps; cross-read against the 2026-08-04 inventions full mine.

**Verdict: fragment-level. The invention deploys voice-exchange as a short (~1-bar) TRANSPOSED
fragment woven through the episodes, not as whole-statement blocks.** Three findings:

1. **A core, frequent device — measured as a lower bound.** `exchanged` fires in 8/15 inventions.
   The detector is bar-anchored + semitone-exact (only octave-folded), so it is BLIND to the
   diatonically-transposed and barline-straddling / time-offset exchanges that dominate inventions
   — 4 pieces read 0 for that reason, not from absence. So every count here understates the real
   rate. The full mine corroborates: *invertible counterpoint* is one of its named generic
   contracts, and three inventions (BWV 780, 777, 782) open with a "simultaneous invertible duet".
2. **The unit is ~1 bar — a fragment.** Diagonal run-lengths of the detected exchanges are
   overwhelmingly length-1 (BWV777: all 9; BWV776/780: mostly 1, a few 2–3), the one long run being
   BWV773's 5-bar canon (expected — it is a canon). Second-voice entry gaps are ≤~2 bars, often ≤1.
   The mine's "1-bar sequence rungs" (its ~1.39-bar circle fact) says the same: bar-size fragments.
3. **Transposed, rarely a literal octave swap.** The detected exchange shift-pairs are dominated by
   non-octave spreads (7/17/19/24 …); pure `(±12,±12)` octave swaps are the minority, and the same
   fragment recurs exchanged at many pitch levels across the piece (e.g. BWV777 bars 3↔23↔45). This
   independently corroborates §12's decision to drop the octave from the prize — octave is not the
   operative interval.

**Consequence for the build.** Because the exchanged fragment is *transposed*, the whole-pair
invertibility cert (measured once at the pair's canonical key/register, §12) does NOT vouch for a
transposed sub-slice's realised verticals. So D3 must certify the realised **slice at its actual
transposition**, not read invertibility off the whole-pair profile. That is the fragment-level
check (§15). It also means "restrict to whole statements" would reproduce almost none of the real
invention texture — the fork is decided in favour of the fragment check, on the corpus.

**Caveat (not a silent gap).** This is a lower-bound census plus corroboration (the mine; the
structural read of BWV772's constant fragment recombination at transposed levels), NOT a precise
count — the detector cannot see diatonic/offset exchange. A precise census would need a
diatonic-aware sliding-window exchange detector; that build was deliberately NOT done, since the
fork is already decided and an unvalidated new detector would be its own risk.

## 15. D3 design — the fragment-level certifier + construct-and-select episodes (2026-08-19)

**Goal.** In an episode, deploy a certified voice-exchange of a subject fragment: seat the two
voices so a ~1-bar fragment of the subject sounds with the voices SWAPPED (upper material now
lower and vice versa) at a chosen transposition, counterpoint-clean in bare two-voice texture. Per
§14 this is the invention's developmental fabric — a short transposed fragment, exchanged, spun
through the episodes — so it is the operative D3 build, and it is what removes #0312/#0313 at
source (§13).

**What the goal requires that the existing machinery does NOT give.** The whole-pair invertibility
profile (§12) certifies the FULL subject+CS at the pair's canonical key/register; it cannot answer
*"does THIS ~1-bar slice, exchanged at this interval, transposed to this sequence rung, realise
clean?"* — and §14 showed the deployment is exactly transposed sub-slices. And the compose-hot-path
episode realiser answers it only with the legacy mod-7 approximation, which is why it fails two
ways (#0312/#0313). So D3 adds one capability and changes one strategy.

**(A) The capability — `certify_slice`, an exact realised fragment check.** Given two concrete
realised lines over a window (the fragment as it will SOUND: per voice `degrees / durations /
pitch_levels / octave-anchor`) plus the slice's local harmonic frame, realise them through the
same seam the pair gate uses (`theory.harmony.realise_statement_voices`) and judge with the same
authority (`checker.piece_checker.check_piece`), keeping the hard kinds (`parallel_perfect`,
`unprepared_dissonance`) plus the two-voice-strict `exposed_second` INCLUDING the #0313
step-in/leap-out-over-sustain class (§13). Clean iff no such fault. This is
`counterpoint.certify._derived_faults` GENERALISED — from "the whole CS shifted over the whole
subject at the canonical anchor" to "an arbitrary (line0, line1) window at an arbitrary
transposition/register". It is a deterministic verification over concrete pitches — cheap, no
CP-SAT, no RNG — so it belongs on the compose hot path where the offline whole-pair solver never
could. Lives in `src/counterpoint/` (a technique, M009-clean); the episode side consumes it.

**(B) The strategy — construct-and-select, replacing solve-then-organum.** For each episode window
the planner ENUMERATES a bounded, corpus-grounded candidate vocabulary — *fragment* (a slice of
subject/CS: head / cell / tail) × *transposition* (a ~1-bar diatonic sequence rung landing on the
planned harmony) × *arrangement* (plain, or voices exchanged at a certified interval read off the
drawn pair's `inversion_shifts`, §12) × *rhythm* (drawn per §3/D018, a selection axis, never
solved). Each candidate is realised and run through `certify_slice`; the clean ones are RANKED by
the taste objective already built for the offline solver (`counterpoint.objective_melodic` /
`objective_duet`), and the top is seated. This is the §2 principle — *feasible = legal, taste
selects* — lifted to episode construction. No organum: a prize subject's fragment×rung×arrangement
space makes a clean, musical exchange available at every bar.

**What (A)+(B) still do NOT settle — flagged, not hidden:**

1. **The slice's spelling frame.** A fragment transposed to a non-tonic degree needs its local_key
   / warrant to spell the realised pitches (the leading-tone raise, etc.) — the SAME problem §10's
   deferred *answer co-legality* faces (the answer sounds over dominant-region harmony). `certify`
   today spells at the canonical key only; `certify_slice` must take the slice's local harmonic
   frame from the episode's harmonic plan.
2. **Candidate-source grounding.** The fragment slices, the rung set, and the arrangement set are a
   bounded corpus vocabulary, not free enumeration. §14 fixes the shape (~1-bar fragments, ~1-bar
   diatonic rungs, transposed); the exact rung distribution and *which* slices Bach exchanges is a
   further mine — either the diatonic-aware detector §14 deferred, or the existing mine's device /
   sequence tiers (`data/mined/inventions/`).
3. **The no-clean-candidate case.** If truly no candidate certifies at a bar, that is a
   SUBJECT-SELECTION signal (the drawn subject is not episode-developable there), surfaced as an
   explained refusal or a draw-time filter — NOT the organum fallback, which #0312 retires. This
   closes the loop to the intricacy ladder (§12): a `rich`/`tour_de_force` draw must guarantee a
   developable episode fabric, which is a property to MEASURE on the library, not assume.
4. **Scope.** On the invention path this REPLACES the approximate episode joint-solve
   (`render_repetition_solve` + the mod-7 solver), which is why #0312/#0313 fold here. It reuses
   the exact realised authority and the taste objective already built — the paradigm is
   transferred, not reinvented. Other genres that lean on `render_repetition_solve` are out of
   scope until they are separately grounded.

**Build order (each step falsifiable before the next).**

1. `certify_slice` + the #0313 strict `exposed_second`, with conformance fixtures BOTH directions:
   must REJECT a planted parallel-perfect / unprepared dissonance / step-in-leap-out-over-sustain
   second; must ACCEPT a known-clean exchange slice extracted from a real invention. This is the
   core and lands independently of any episode wiring.
2. The candidate vocabulary + the construct-and-select loop in the episode planner, ranking by the
   objective. Conformance: on a prize subject every episode bar seats a certified-clean exchange.
3. Retire the organum fallback on the invention path; the no-candidate case becomes the surfaced
   subject-selection signal (item 3).
4. Compose + Bob→Chaz + ear (D4); iterate the objective by ear. The §13 acceptance criteria
   (no organum ERROR; no exposed weak-beat second) are the gate.
