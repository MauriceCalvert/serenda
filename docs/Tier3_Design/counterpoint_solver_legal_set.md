# Design: the counterpoint solver's feasible set = the subject-legal set

**Current sweep.** Stage 1 composes one line and Stage 2 certifies it in the frames it fits. Frame assignment, checkpoints and the Composer catalogue are described in [the meter-agnostic sweep design](subject_search_meterless.md).

**Satellite (2026-09-30):** every countersubject CLOSES with its subject -- its last note struck with the subject's, the final vertical the home chord or IV (V or I only where the subject's last note lies in neither),
complete with three voices, two different notes of it with two -- `countersubject_close.md`.

**Status:** Design + implementation, revised 2026-08-17 after operator review. The solver, the
DCP subject library and the sweep tooling are BUILT and on `master` (build + audition history
below); this document is the live authority for the subject-generation subsystem and supersedes
the retired `subject_generator` specs (`docs/Tier4_Specs/subject_{generator,scorer,checker,library}.md`,
`src/subject_generator/rules.md`). Supersedes the subject-rhythm-vocabulary work
(mining/classifying/capping head durations, worktree `s/dcp-archetypes`), which was treating a
symptom of this fault. *(Corrected 2026-09-15: the "State:" lines of §11 and §16 are dated handoff
records, not current state. The work they call uncommitted in `s/dcp-solver-rewire` and `s/episode-clash`
is on `master` — §11's rewiring @`4bf533b5` (2026-08-17; `subject_dcp_search` calls
`collect_pairs_via_solver`), §15 step 1 @`1f66c41a` and step 2's core @`f5e0da5d` (2026-08-19), the episode
consumer `episode/render_certified_exchange.py` @`c0c60d10` (2026-08-20) — and neither branch exists.)*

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

> **Note (2026-12-07):** §1 describes the old `subject_generator` CP-SAT solver as it stood on 2026-08-17. Its
> modules (`countersubject_solve.py`, `solver_spine.py`, `solver_*`, `cs_contributions_*`, `kopfmotiv_evaluate.py`)
> were deleted on 2026-08-19 (commit 128812bf7); current: `src/counterpoint/` (§10 onward).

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

> **Update 2026-08-21 — DCP subject gate aligned to the piece standard.** The post-solve pair
> gate (`subject_dcp_statement_gate.statement_pair_faults`) and the invertibility certifier
> (`counterpoint.certify._derived_faults`) no longer keep only `parallel_perfect` +
> `unprepared_dissonance`: they now reject the whole two-voice PIECE error standard —
> `common.constants_piece.PAIR_GATE_HARD_KINDS` (`PIECE_ERROR_KINDS` minus the harmonic-plan /
> span / spelling kinds a bare pair cannot own, **plus** the unconditional `unprepared_dissonance`
> invertibility needs at any transposition). This stops a subject with an `exposed_second_over_
> sustain` (a struck 2nd over a sustain — the ear's "ghastly" clash) being certified a grail. The
> four hand-kept gate copies (here, `certify`, `certify_slice._SEAT_HARD_KINDS`) are merged into
> that one shared constant; `certify_slice`'s stricter `_HARD_KINDS` subject-class set is unchanged.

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
counterpoint is clean at one window and not at another, because thresholds like the ≤`1/16`
figuration weight (`PIECE_VERTICAL_MIN_DURATION`; `1/8` until §16.3) are absolute. Scale is *not* free of character;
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
| `beat_octaves` | H | (W4, `law_beat_octaves`, added 2026-09-23) no two CONSECUTIVE beat cells (`CellGeometry.beat`, the `theory.metre_beats` beat model the checker walks) both an octave-class vertical with either voice's realised midi differing between them -- similar, contrary and oblique alike, whatever cells lie between; a held or re-struck octave is exempt. Compares realised midi at the two beats, as `find_pair_beat_octaves` does, never the adjacent-cell `moved` flags. A WARNING in `check_piece`, hard in the subject (the stricter subject standard, `laws.py`); NOT in `SUBJECT_CLASS_HARD_KINDS` or `PAIR_GATE_HARD_KINDS`, which gate seats and statements that price the class. Home arrangement only, as `parallel_perfect`: the octave mode maps the class to itself; the tenth/twelfth modes' derived beat octaves are unmodelled. Registered in `build_legal_model` and per new pair in `solve_layered`; it reaches only the invertible frames the sweep solves -- a constructed line countersubject (`cs_build_*`) never meets it, and the committed libraries were swept without it. |
| `unprepared_dissonance` | H | every strong-beat vertical class ∉ {0,3,4,7,8,9} is treated (suspension resolving down a step BEFORE the next strong beat -- W7, 2026-09-23, `law_dissonance._resolves_in_time` / accented passing / appoggiatura down-step) or absent, with the `≥1/16`-weight (`1/8` until §16.3) and pedal/arpeggiated-tritone exemptions verbatim. **Hard everywhere in the subject** — not cadence-scoped: the whole-piece cadence-only-error tiering does not apply, a subject is clean throughout. |
| `exposed_second` | H | no literal weak-beat vertical 2nd where a voice is leap-isolated. |
| `voice_crossing` | H | the lower-index voice not below the higher (a subject's invertible CS never crosses; the whole-piece "warning" tiering does not apply). |
| `range` | H | every realised note within its voice register (concert MIDI). Requires register in the model. *(Superseded 2026-09-17, §20: a subject pair is register-free, so the solve's domain is register-neutral -- one derived range for every voice, only the voices' order decided -- and `range` is no subject law.)* |
| `literal_repeat` | C | needs an identical ≥2-pitch `(pitch,duration)` cell tripled with an 8-event floor; near-vacuous at ≤3-bar scope — satisfied by construction / melodic-variety selection. |
| `bar_shape_repeat` | C | needs a contour unchanged for >2 bars; vacuous at ≤3-bar scope. |
| `span_boundary` (R016) | C | the solve is per-window by construction; no note crosses the end. |
| `unwarranted_chromatic` | C | the only chromatic the minor model spells is the melodic leading tone / raised submediant (§5, `law_leading_tone`); secondary-dominant / mixture chromaticism is deferred (§7). The melodic raise is decided by the LINE, so it can fall in a non-dominant slot `check_piece` would call unwarranted — but that kind is not in `PAIR_GATE_HARD_KINDS`, so it is not a gate; the library carries a consistent melodic leading tone and the compose path re-spells to its own harmony. |
| `cross_relation` | H (stage E) | actively forbidden by `law_leading_tone` clause C: within one cell no two voices sound degree 7 in different spellings (the false relation). A per-line spelling that would collide is made infeasible, so an emitted pair never carries one. **The gates prove it for every product (#0463):** `counterpoint.false_relation.simultaneous_false_relations` refuses any letter two voices sound at once in two spellings -- degree 6 as well as 7, the constructed line countersubject included -- in `statement_pair_faults` and `certify.answer_profile` -- the exposition, where the stored spellings sound; not in `certify._derived_faults`, whose restatements the piece spells from its grid. Only the SAME-MOMENT clash: Bach spells a letter two ways within a bar in 35% of minor expositions, but together in 2 of 54. |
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
  `slot.root_pc` would mis-spell every non-tonic slot). In a **minor key** the cell table offers
  degree 6 and degree 7 in **both spellings** (natural and raised) for every slot, and a hard
  spelling law — `law_leading_tone` (stage E) — picks one from **melodic context** on `pos` deltas:
  a degree 7 is the raised leading tone unless left by a descending step; a degree 6 stepping up
  into a raised 7 is raised too (melodic minor); within one cell no two voices sound degree 7 in
  different spellings. This **supersedes the old V-slot unconditional raise** (`slot.raised_natural_pcs`):
  the raise is now decided by the LINE, not the harmonic warrant, so the same gesture is spelled the
  same wherever it falls (the report's mixed bar-1-natural / bar-2-raised prizes gone by construction).
  It is load-bearing: a vertical involving the leading tone realises a *different interval class*
  than the natural-minor degree implies, so `parallel_perfect` and the dissonance classes are tested
  on the sounding (raised) pitch. The rule is the compose-side `spell_line` convention, reified —
  its pure form is `theory.leading_tone.leading_tone_alterations` (the reference the conformance
  suite measures the solver against, and the spelling the subject demo sounds). A **major key**
  (degree 7 is already the leading tone) carries no alteration and is untouched.
- **Register.** `pl` gives the octave; absolute MIDI = anchor + realised diatonic position,
  threaded from the actuator (`range` compass) — plumbing (§7), not an open question. It is
  what makes `range` and voice-order (crossing) expressible. *(Superseded 2026-09-17, §20: no instrument
  enters the solve; the domain is register-neutral (`counterpoint.solve_register`) and only the voices' order is
  decided.)*
- **No chord coverage.** With `chord_not_stated`/`unrooted_arrival` out of scope, the harmonic
  frame enters *only* to spell the realised pc (key + warrant per slot); it is **not** a coverage
  constraint. This drops the heaviest element-constraint burden and removes the 2-voice
  coverability / empty-feasible-set hazard entirely.
- **The lines: subject, countersubject, and the answer.** The model carries the subject `S` and
  its countersubject `CS1` as the two free voices, plus the **answer** `A` — the subject under the
  answer transform (tonal/real, `counterpoint.answer`, copied per §8) — as a derived line. `CS1` must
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
  3rds/6ths at the 10th, the 6th at the 12th; *since 2026-09-30 also parallel perfect 4ths at the
  8ve, which invert to parallel 5ths, §20.2*) plus the inverted lines still passing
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
- **Chromatic subjects — the melodic leading tone is IN scope.** The minor leading tone and the
  melodic-minor raised 6/7 are diatonic-functional and are modelled (§5): both spellings are offered
  and `law_leading_tone` (stage E) picks one from melodic direction, superseding the old
  `slot.raised_natural_pcs` warrant. Secondary dominants / prepared mixture (the `pitch_is_licit`
  warrant beyond the frame) remain a later extension, explicitly out of scope.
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
- **`range` context.** This needs the concert-MIDI register and actuator compass
  threaded into the solve (today only at realisation) — an input-plumbing task inside the build.
  *(Superseded 2026-09-17, §20: no instrument enters subject generation; the domain is register-neutral.)*

## 8. Code location — a fresh package `src/counterpoint/`

A paradigm change, not a tweak: today's core is a single abstract diatonic line
(`solver_spine.py`); the new one is two voices on a fixed realised grid, warrant-aware. They do
not coexist incrementally, so the new solver is a **fresh package**.

- **Copy-and-adapt; NO import from `src/subject_generator`** (operator ruling): the old SG is being
  phased out, and a new import into a doomed package is forbidden. Reuse **only the shared domain
  that lives outside SG** — the theory tables (`MAJOR/MINOR_SEMITONES` at `src/theory`, `KEY_PC` at
  `src/common/constants`), the `check_piece` realised **detectors** (`src/checker`), the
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
  built now (implement the ruling, not its generalisation). *(Since built: `solve_layered`, the 3-voice CS2
  sweep, §11.12 and §20.)*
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
2. **Complete the subject-hard set.** Add `range`, `voice_crossing`,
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
  realised pitch anchored on the **key tonic**; in minor it offers both spellings of degree 6/7 and
  `law_leading_tone` picks one by melodic rule (the minor leading tone is reachable and spelled by
  the line — conformance checks pin this, including a degree-7 set-equality window). Durations are
  decision variables; neither voice carries a floor/cap/density rule.
- **The subject-hard laws (§4)** as realised-grid constraints: `parallel_perfect` (cell-to-cell
  comparison reproduces the detector's sustain-aware common-offset walk exactly — a sustaining
  voice self-exempts via Δ=0), `unprepared_dissonance` (treatment via the resolution recurrences,
  hard everywhere), `exposed_second`, `voice_crossing` (persistent-run threshold matched to the
  detector); `range` is enforced by the `midi` variable domain *(2026-09-17, §20: the domain is now
  register-neutral, and `range` no subject law)*. *(2026-09-23, W4: `beat_octaves` joins the set —
  `law_beat_octaves`, §4's row; its law modules are listed in `src/counterpoint/_readme.md`.)*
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
  `subject_dcp_search.collect_pairs` needs the register plumbing (§7: actuator compass
  threaded from `Scoring` into the frame) and touches the doomed `subject_generator`. The solver
  takes `voice_ranges` as an explicit frame input (register is an input, not a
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
  `(53,89)`, CS = left hand `(29,65)` *(SUPERSEDED 2026-09-17, §20: the hands gave every countersubject a floor
  to slide to and the triple's two upper voices one centre; the domain is register-neutral and no instrument
  enters the sweep)* (`driver_scoring.keyboard_scoring`,
  read `scoring.assignments[v].sounding_low/high`; the *unioned* `voice_compass()`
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
CONTRACT (like the skeleton), not a melodic-taste law. *(RETIRED 2026-09-16, §11.14: the composed subject opens
on the brief's degree itself, so `SolveFrame.opening_degree` and `law_opening` are deleted.)*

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

> **RETIRED 2026-09-16** (§11.14) — `counterpoint/select.py` and every `subject_interest` field are DELETED with
> the joint path. The pitch-levels-not-degrees lesson stands: product A's head classifier reads pitch levels.

`enumerate` returns the LEAST-varied legal solutions first (it fixes variables low), so the raw
legal set surfaces static, dull-but-legal subjects (a repeated degree). Taste is a separate layer
(§2 commitment 3): `counterpoint/select.py` **ADAPTS (does not copy)** the old
`objective_kopfmotiv_score._score_melodic_quality`. The load-bearing lesson: score the head's shape
on **PITCH LEVELS** (the unwrapped cumulative contour), NOT degrees — degrees wrap
(`((d-1+iv)%7)+1`), folding a seventh onto a second and reading a falling fifth as rising, so they
cannot answer a shape question. Components (equal-weight mean): interval variety, contour-change
ratio, characteristic-leap norm, contour alignment. `rank_results` ranked by capability first, then
this head-memorability, then CS life, then stretto (superseded 2026-09-15: intricacy rung first, then
head classes alternated at the Bach class shares, then note counts at the survivors' own shares;
memorability no longer ranks, §11.13; superseded again 2026-09-29, operator rulings R5 and Q2: SUBJECT
QUALITY first -- fault-free subjects before faulted, one boolean over the listener-fault ledger -- then
head classes at the library's Bach prior, then note counts, then SWEEP ORDER; the rung and capability
choose only each subject's countersubject and never order subjects, §11.13 and
`subject_quality_first.md` P8);
`_dedup_key` dedups by the SUBJECT (the head), not the full pair.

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
`head_shapes(n, max_step, span_limit)` enumerating pitch-level SHAPES. *(Since 2026-09-16, §11.14, only the `Head`
DTO and `HEAD_MAX_NOTES` remain: product A draws corpus head shapes and enumerates none.)* (Session 2's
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

> **RETIRED 2026-09-16** (§11.14) — items 1–4 describe the joint head-first fill; `head_rhythms`, `head_pool`,
> the band-normalised score and `law_head` are DELETED.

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

> **RETIRED 2026-09-16** (§11.14) — the head-first fill below is the historical record of the joint path. Its
> modules (`head_rhythms`, `select`, `head_pool`, `law_head`, `SolveFrame.head`) and the bridge's head loop are
> DELETED; the truthful-zones and recorded-skeleton fixes survive.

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

> **RETIRED 2026-09-03** — `objective_melodic.py` and `objective_duet.py` are DELETED,
> superseded everywhere by the per-attack objective (§11.12). This section is the historical
> record of the first (per-cell) build; the module names below no longer exist.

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

> **PARTLY RETIRED 2026-09-16** (§11.14) — `solve_drawn` and `head_pool`'s direction alternation are DELETED with
> the joint path. The countersubject rhythm draw survives: `rhythm_draw.draw_durations` now names its mix at every
> call, and only the countersubject fills (`solve_complex`, `solve_layered`) draw.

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

## 11.12 The per-attack objective — now THE objective (Stage I, EAR-APPROVED + closed 2026-09-03)

The §11.10 objective fired its melodic rewards PER CELL and priced/rewarded every voice the same,
which the study report (§5 item 7, findings #10/#22) measured as two residual faults: run
continuity paid only between ADJACENT cells (so a direction sustained across a held note earned
nothing — only a 16th-run monoculture accrued it), and the countersubject, rewarded for steps and
priced for repeats exactly like the subject, came out a second soprano (94% stepwise) not a bass.

The PER-ATTACK objective fixes both, and after the A/B (below) is now the SOLE objective:

- **`counterpoint/objective_attack.py`** — per-voice melodic terms fired per ATTACK/MOVE, PROFILED
  by voice. Continuity is rebuilt with a carry (`last_up`/`ever`): the reward fires when a move
  continues the direction of the most recent PRIOR move, so it spans a held note. The subject
  (voice 0) keeps the soprano profile (STEP 40 / LEAP 10 / RE-ART −25); the countersubject
  (voice ≥ 1) takes a BASS profile — STEP 25 / LEAP 25 (equal) / RE-ART 0 (repeats un-priced),
  grounded in corpus bass motion 35% step / 44% leap / 20% repeat. `attack_melodic_terms` is the
  public per-voice half; `add_attack_objective` sums it with the 2-voice S+CS1 duet.
- **`counterpoint/objective_attack_duet.py`** — CONTRARY 30 and SUSPENSION 40 as before, but
  IMPERFECT (15, doubled on strong) rewarded only where a voice ATTACKS into the third, so a
  SUSTAINED third no longer out-earns contrary motion (#22). DOVETAIL is DROPPED (fork 4, operator
  ruling 2026-09-03): under the pinned production rhythm the attack pattern is fixed, so the
  dovetail booleans are constants — they add the same amount to every solution and cannot move the
  argmax, so removing them is behaviour-neutral on the production path.

**The A/B, and the close-out (2026-09-03).** The gate was the ear: the sweep ran `--objective cell`
vs `attack` on the 2-voice subject solve, the operator auditioned the raw-`.mid` demos, and
**approved attack**. Per the additive ruling ("a new mechanism sits beside the old behind a switch
UNTIL the ear approves; THEN the old path is deleted in its own commit") the close-out then:

- flipped the 2-voice solve to attack and **deleted** the `--objective`/`SG_OBJECTIVE_MODE` switch
  (`objective.add_objective` now delegates unconditionally to `add_attack_objective`);
- **migrated the two other cell consumers** to attack — `solve_layered` (the 3-voice CS2 sweep,
  §8) now sums `attack_melodic_terms` + `duet_attack_terms` over its new pairs, and
  `objective_realised` (the episode-exchange realised scorer, §15/§16) now ports the per-attack,
  voice-profiled weights (subject prices repeats, bass does not; imperfect per onset; no dovetail);
- **deleted** `objective_melodic.py` and `objective_duet.py`.

  ⚠ **Un-audited migration (ear-check owed).** The A/B covered only the 2-voice subject solve. The
  3-voice layered library and every episode-exchange piece now rank under the attack objective
  WITHOUT their own A/B — a texture change the operator authorised at close-out (2026-09-03,
  "migrate everything"), to be ear-checked on a real audition. The bass profile is well-motivated
  for both (CS2 is bass-drawn; the episode CS is the lower line), but the ear has not yet ruled.
  The ear ruled for the library countersubject on 2026-10-04 (no melody, no rhythm): it now takes its own profile
  (`W_CS_STEP` / `W_CS_LEAP`, a peak inside, a range past a third; `docs/Tier3_Design/countersubject/design_cs_character.md`).

- **Tests** — `objective_attack_test.py` is now THE objective grid test (`solve_best` solves the
  legal set, the SUBJECT moves and never walls, the front out-moves the DFS corner, the cut
  separates pairs); `objective_realised_test.py` adds the bass-profile and imperfect-third
  fixtures. The bass profile's un-priced repeat and the per-attack continuity remain ear-gated
  TENDENCIES on the grid (validated by the render, not a unit invariant); the checker is the floor
  (attack subjects are legal by construction — the feasible set is unchanged), never the gate.

## 11.13 Gesture-first SUBJECT + the COMPLEX product B (SG Sessions 1–2, 2026-09-03)

The rut synthesis (`docs/Tier3_Design/sg_engaging_subjects_solution.md`) split the one joint solve
into **two products**: a SUBJECT (product A) composed gesture-first (construct, don't solve) and a
COMPLEX (product B) = a subject FROZEN + its countersubject solved against it. Legality is unchanged
— product A is checked by its own single-line gate (`counterpoint.gesture_legal`), the pair by the
same subject-hard legal set as the joint fill.

- **Product A (Session 1, LANDED)** — `counterpoint/gesture_*` compose a head (a class drawn by the
  corpus-prior quota, `gesture_class`) developed by spin operators into a broadened close
  (`gesture_compose`), realised and CHECKED legal, never solved. `Subject` DTO in `common.domain`.
  *(2026-09-30, `subject_quality_first.md` P5/P6: the LIBRARY's product-A subjects now come from their own
  composer, `counterpoint.subject_library_compose` -- Bach's voice-faithful heads, a drawn operation chain, a close
  onto his endings; `gesture_compose` is the closed canons' on-demand composer only. Either subject is still
  checked by `gesture_legal`, the library's without `arrives`.)*

- **The SOLO rung (Session 2)** — `INTRICACY_SOLO` is the loosest ladder rung (below `ordinary`). A
  solo brief is served ON DEMAND, no committed library (operator ruling 2026-09-03):
  `DcpSubjectSource.generate_subject(brief)` composes one product-A subject per seed;
  `.generate()` short-circuits a solo brief to a subject-only pair (`pair_from_subject`,
  `cs1_transform="solo"`) so the canon family draws a fresh gesture subject with `--intricacy solo`
  and no sweep. Byte-identical off (default `ordinary` reads the manifest exactly as before).

- **Product B / the COMPLEX (Session 2)** — `counterpoint.solve_complex.solve_frozen_subject` is the
  2-voice sibling of `solve_layered`'s frozen CS2 fill: the composed subject is FROZEN to voice 0
  (`law_freeze`) and only CS1 is solved, per invertibility mode, so the subject is **never bent for
  its countersubject** (the rut's second cause, §1/synthesis 2.2). It reuses `build_legal_model`
  (identical legal set → comparable profiles) with the new additive `leading_tone_voices` param
  restricting the minor leading-tone raise to the free CS voice (the frozen subject keeps its
  composed spelling). `library.fill_library(subject=…)` routes to it; the bridge composes a batch
  per unit and freezes each (`subject_dcp_complex.collect_complex_pairs`, split from the bridge 2026-09-15), behind the `SG_SUBJECT_PRODUCT` env
  (`joint` default / `complex`), exposed as `tools/dcp/dcp_subject_search.py --product complex` (the switch and the flag
  retired 2026-09-16, §11.14: every sweep composes). The
  invertibility profile, answer-clean verdict and stretto/mirror-stretto (GRAIL) stamps come from
  the UNCHANGED `pair_export` / certify / stretto machinery — so `subject_capabilities` needs no new
  module; the ladder (§12) reads the complex rows exactly as the joint ones.

- **Measured (product B, 1-bar 4/4 major).** 36 composed subjects → **636 clean complex pairs**
  (~18 CS/subject), **60 % rich** (10th ∧ 12th), **99 % answer-clean** (higher than the joint path's
  ~71 %, because tonic-opening subjects take REAL answers — no head mutation to conflict with the
  transported CS; non-tonic openings are Session 3, fork 5). A 2-seed sweep through the full
  curation produced 2 self-stretto, 6 mirror-stretto and **2 GRAIL** subjects — the grail is
  reachable; its per-unit count scales with seeds (`--per-mode-limit`, inert on this product, retired 2026-09-16).

- **Ear gate + open.** Product-B inventions compose error-clean (`compose --genre invention --seed
  1000` on the swept complex manifest: 37 bars, 0 errors). Still ear-gated: the operator ranks
  product-B vs the committed-library invention; the old joint subject path and enumerated head pool
  retire only after that (fork 7, Session 4). Per-genre currency and frame are Session 3.

- **Library repair, step 1 (2026-09-15).** Every committed frame was still the joint path, because
  the sweep path never ran: from `55af8e76` (2026-09-05) `_collect_complex_pairs` called
  `compose_batch` without its required `rhythm` source, so `--product complex` crashed on every unit,
  and no test drove it (now `subject_dcp_bridge_test`). Repaired with it: product A's close lands on a
  chord tone of the frame's FINAL slot (drawn uniformly; the bridge passes the final numeral's triad,
  the canon solo path passes the tonic alone), where it had landed on the tonic unconditionally;
  `fill_library(subject=…)` takes the composed `Subject`, and `pair_export` asserts voice 0 comes
  back unaltered, then stamps the subject's TRUTHFUL zones (so the answer and answer-clean verdict read
  the real head, the head a row's `kopfmotiv_notes` records), its `gesture` and its sounding; the
  manifest header stamps `subject_source` (`subject_dcp_provenance`), copied into `provenance.json`;
  the sweep brief's `archetype` is `mixed` (it was an "inert" `scalar` the complex path read); units
  stride their compose seeds by the batch size; and `rank_results` ranks by rung, then alternates head
  classes at the corpus shares (operator ruling 2026-09-15; superseded 2026-09-29 by the quality-first
  order, next item). The re-sweep and the blind ranking are step 2.

- **The library order, SUBJECT QUALITY FIRST (2026-09-29, operator rulings R5 and Q2; supersedes the
  rung-first order above; `docs/Tier3_Design/subject_quality_first.md` P8).** The operator listened to
  the top prizes and heard every one faulty ("the subject only has 2 notes", "4 hammers", "a 3-note
  scale sequenced by thirds"): intricacy first had put static, re-struck material at the top.
  `rank_results = quality_order(_one_row_per_subject(results), prior=library_prior())`, for every
  sweep frame (2v invertible, 2v line, 3v layered):
  1. ONE ROW PER SUBJECT, capability's only job: an invertible or 3v frame keeps each subject's most
     capable countersubject by `_capability_key` (the renamed `_rank_key`: rung, grail joint quality,
     mean richness, twelfth, tenth, breadth, CS life, stretto, richness, unit); a line frame keeps its
     first-drawn one. Since M3c.1 (2026-10-02) that choice is re-priced for the metric class: the fewest-arrival
     countersubject of the same unit, rung, prize status and distances, no less lively, the old choice on ties
     (`subject_dcp_result_rank._repriced`; `data/counterpoint/subjects/_readme.md` item 1). Since M3c.2 the
     invertible fill also SOLVES each countersubject lexicographically on the class (`counterpoint.solve_class`:
     plain solve first and kept where member-free; else the class minimised, then preference under it), the
     library sweep only (`solve_frozen_subject(price_class=True)`); the feasible set is unchanged.
  2. QUALITY, outermost, one boolean: rows whose subject line has no listener-named fault
     (`subject_generator.subject_faults`: `restruck`, `within_a_third`, `one_pitch_half`,
     `sequenced_thrice`) before every faulted row. No count, no weight.
  3. HEAD CLASS inside each stratum, alternated at `counterpoint.subject_heads_library.library_prior()`
     (Bach's shares over his voice-faithful imitative and one-part heads).
  4. NOTE COUNT inside a (stratum, class) group, at the group's own shares.
  5. SWEEP ORDER (seed, mode, opening degree, ordinal). Capability never orders subjects.
  It is an order, never a screen: every row stays listed and the prize span is always full, so every
  grail stays drawable; the rung stays a stamp and a genre query (`_meets_intricacy`, the duetto's
  grail). Each row stores its `faults`; the header stamps `order: quality_first`, `fault_ledger`,
  `fault_free_subjects`, `fault_free_by_class`, `listed_by_class`. `rank_countersubjects` (the `.mid`
  import) is unchanged. The committed frames predate it and await the re-sweep.

## 11.14 The joint subject path retired (SG Session 4, 2026-09-16)

The ear gate §11.13 left open passed on 2026-09-15: a blind ranking of prize demos put the complex 1-bar frame at
13 of 20 winners against the joint frame's 0, and the complex frame was promoted (`sg_engaging_subjects_solution.md`
§5, §8 fork 7). Session 4 deleted the joint head-first S+CS solve in its own commit. Every sweep unit now composes its
subjects and freezes each against its countersubjects (`subject_dcp_complex`); the bridge has no product switch.

- **Deleted modules:** `head_pool`, `head_gesture`, `head_rhythms`, `law_head`, `law_opening`, `select`, with their
  tests; `solve_pref.solve_drawn`; `rhythm_km_templates.km_template_catalogue`; the `kopfmotiv_min_pool` tunable.
  With that accessor gone the rest of the km catalogue had no reader and was retired after it (#0419):
  `theory.rhythm_km_templates`, `theory.rhythm_km_ratio`, `data/rhetoric/km_rhythm_templates.yaml`, their test and
  the `km_max_notes_offset` tunable. The generator-lattice assert that lived in `rhythm_km_ratio` moved to
  `theory.sg_constants_tables`.
- **Frame and laws:** `SolveFrame.head` and `SolveFrame.opening_degree` are gone, and `build_legal_model` adds only
  the subject-hard laws, the invertibility mode and the leading-tone raise. Only the joint solve set either field: a
  frozen line already carries its opening and its head. `law_rhythm.add_attack_pattern` pins a voice's whole span.
- **Fills:** `library.fill_library` requires the composed `Subject`. `rhythm_draw.draw_durations` has no default
  mix: a draw names it, and only the countersubject fills draw.
- **Sweep and manifest:** `--product`, `--head-source`, `--per-mode-limit` and their `SG_SUBJECT_PRODUCT` /
  `SG_HEAD_SOURCE` switches are gone. `subject_interest` is no longer computed, written to a row or indexed in
  `_readme.csv` (the committed CSVs were regenerated, and a committed row that still carries the key is ignored), and
  the corpus geometry tool no longer measures it (`subject_geometry.yaml` regenerated; its only change is the
  removed `head_interest_score`). A manifest stamped `product: joint` is refused wherever it is read, and `promote_manifest` now validates the
  stamp before it writes anything (it had written the manifest first).
- **Not changed:** the legal set, its conformance suites and `solve_best`; `solve_complex`, `solve_layered`,
  `law_freeze`, `certify`, `pair_export`, `answer`; every compose path. The four frames the joint solve built stay
  as committed data that no code can rebuild as it was.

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
   `4-4_1bar_bar_2v`, 0 mismatches.

2. **Octave dropped from the prize.** MODE_TRIPLE (8ve ∧ 10th ∧ 12th) ANDs the octave in,
   which clamps the two-voice span to an octave AND bans the strong-beat perfect 5th — both
   impoverish the counterpoint for nothing a fugal composer uses. The tenth and twelfth are
   the valuable, voice-generating invertibilities. **The prize is `{tenth ∧ twelfth} ∧ (≥1
   stretto)`.** Octave is a measured capability, never a requirement; a pair that also
   inverts at the octave is not disqualified. `is_prize` (subject_dcp_search) is now
   `9 ∈ certified ∧ 11 ∈ certified ∧ stretto`. *(Since 2026-08-21 `is_prize` is the GRAIL: it also requires a
   mirror stretto, and the ladder below gained a `grail` rung above `tour_de_force` and a `solo` rung below
   `ordinary`, `common.constants_figuration.INTRICACY_LEVELS`.)*

3. **Stretto is a separate GATE.** Temporal self-overlap and vertical invertibility are
   independent; stretto is not derivable from the profile. `≥1 viable stretto` is a hard
   filter in the prize query (it already gated `is_prize`; it is not a mere rank signal).

4. **Intricacy ladder (opt-in).** `ResolvedBrief.intricacy` (genre YAML `intricacy:` /
   `--intricacy`, default `ordinary`) is an ORDERED rung over the profile so the composer
   draws by intended intricacy: `ordinary` any legal subject / `rich` `{tenth ∧ twelfth}` /
   `tour_de_force` the prize. `DcpSubjectSource._select_row` filters the seed-indexed draw to
   the rung — the prize is thus a **query over the committed rows**, needing no re-sweep.

**Measured yield on the committed `4-4_1bar_bar_2v` frame (353 subjects), the stop-and-report
gate.** The tenth∧twelfth CAPABILITY is healthy — **335 (95%)** are `{10, 12}`, and **22**
are `{10 ∧ 12} ∧ ¬octave` (recovered by dropping the octave clamp from the requirement). But
the PRIZE is **stretto-bound**: only 20 (5.7%) carry a viable stretto, so the prize is
`{10∧12}∧stretto` = **20** (old triple∧stretto = 19; dropping octave adds one). So the
re-frame is vindicated at the *capability* level but does **not** enlarge the tour-de-force
pool — **stretto, not octave, is the scarce axis**. Widening it is stretto-as-a-solver-mode,
a separate follow-on explicitly out of scope here.

**Line frames (2026-09-15).** A genre with `invertible: false` is to draw a frame whose countersubject is
chosen for its line. There the octave IS required, as a gate on the realised pair (`DcpCertification.admits`),
because the imitative exposition sounds the countersubject above the answer. The first attempt, a plain-mode
solve, was measured to plunge: every candidate about 85% one-way over about 13.5 steps, where Bach's
counter-lines turn more often than they continue. The per-attack objective's continuity reward had been bounded
only by the modes' span clamps. The line countersubject is CONSTRUCTED instead (`counterpoint.cs_build_*`, landed
2026-09-16, not solved): `sg_engaging_subjects_solution.md` §4.6 and §4.7.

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

> **LANDED 2026-08-21 (L030, no degrade-and-continue).** The **#0312 organum fallback is DELETED**,
> not merely retired-in-plan. `render_repetition_solve._organum_win` / `_remember_organum`,
> `render_follower._organum_follower`, the `render_repetition_lines` leader hard-blocks-off relaxation,
> and the `render_free_tail_voices` free-tail organum are gone; the whole `hard_constraints=False` relax
> mode is removed from the solver (`solver_path`, `counterpoint_solver`, `solver_constraints_transition`).
> When no rhythm transform admits a clean joint solve the rep is now **REJECTED (thrown)** at source
> (now `render_refusal.reject_infeasible_rep`, the L021 assert idiom) — the no-candidate case is the surfaced infeasibility
> the S18/S19 design below anticipated, now the ONLY outcome. A degrade-and-continue is forbidden by law;
> the residual defect is the counterpoint-blind register re-seat (now `episode_planner_octaves._compute_octaves`,
> #0054), fixed at draw / seat in a separate build. The narrative below is kept as the measurement log.

Operator ruling 2026-08-19: findings **#0312** (organum fallback renders locked/parallel rhythm)
and **#0313** (an episode weak-beat minor-2nd passes `check_piece` but the ear rejects it) are
**one root cause** and are **folded into D3** — not fixed in isolation. Both are marked
`superseded`; this section is the carrier and their fix is a D3 acceptance criterion (below).

**The shared root cause.** The compose-hot-path **episode** realiser (`src/episode/`) develops a
FRAGMENT of the drawn subject and seats it as bare two-voice texture by RE-SOLVING the follower
against the leader per rep — the **episode solver** (`episode.episode_solver`, a soft-cost DP over
`solver_pair`/`solver_path`). *(Correction 2026-08-19: an earlier draft called this "the mod-7
degree-class model"; that is the OFFLINE subject solver of §1.2, a different engine. The episode
solver's hard vetoes — parallels, strong-beat dissonance — fire on the TRUE realised vertical
(`solver_pair.py`); its real limitation is that it is **strong-beat-scoped** and its veto set is
INCOMPLETE — no weak-beat clash / escape-tone / proximity rule — so a weak-beat échappée passes.)*
The exact, complete, realised-grid legality model (`src/counterpoint/` + `counterpoint.certify`) is
**offline** — it fills the subject library and never touches the episode hot path. The paradigm
this document replaces is not "a buggy mod-7 solver" but **per-rep re-solving** itself: §13 shows
you cannot simply add the missing veto (it shrinks the feasible set and raises the #0312 organum
rate), so the fix is to DEPLOY pre-certified material instead of re-solving. Both findings are the
re-solve path's two failure faces:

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
  `PIECE_VERTICAL_MIN_DURATION` figuration boundary — a 1/8 note is not exempted (`1/8 < 1/16` is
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
same seam the pair gate uses (`theory.harmony_realise.realise_statement_voices`) and judge with the same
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
the taste objective already built for the offline solver (its realised port `objective_realised`,
now the per-attack objective §11.12), and the top is seated. This is the §2 principle — *feasible = legal, taste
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

## 16. The RHYTHM/FIGURATION axis — diminish the exchanged lines so the trade FLOWS (2026-08-19)

**State.** §15 steps 1–2 are wired (worktree `s/episode-clash`, uncommitted, off master 97764c7b):
`certify_slice` + `episode_exchange.certified_exchanges` construct-and-select the arrangement
(plain / exchange@8/10/12), re-certify each slice, rank by `objective_realised`, and the episode
hook seats the best clean, seam-safe exchange (~12×, @12). Counterpoint-clean and seam-safe. But
it seats the fragment's **raw structural rhythm**, and the operator's ear rejects it (bars 8/20):
at a trade rep the subject is in the bass and the soprano is the countersubject — a ~2-note slice
(e.g. `D4, E4`) over a half-bar, leaving a rest or a held tail against a *flowing* 16th surround.
Two rejected patches: leaving the rest ("strange rest"); extending the last note to fill ("a hack
which breaks the rhythm", off-grid). Using the full zone instead of the per-rep fragment planted a
`literal_repeat` (HARD). **Root cause:** the exchange does not participate in the episode's
rhythmic DEVELOPMENT — it drops a bare skeleton into a figured surface. The baseline sounds fine
because the joint-solve gives the follower a *developed* (figured) line; the certified exchange has
no such development.

**The fix (operator-confirmed 2026-08-19, direction over "fire only at statement points").** The
corpus decides it: §14 measured voice-exchange as the invention's *dense, transposed Fortspinnung
fabric* — restricting to statement points "would reproduce almost none of the real invention
texture", and #0313's repro is itself a development bar, so statement-only leaves the legacy solver
(and #0312/#0313) on the dense reps. So the exchange must FLOW: **diminish the exchanged lines to a
drawn surface rhythm and re-certify** — the deferred RHYTHM axis of §15(B), extended (as the
operator confirmed) with the PITCH generation a denser rhythm requires.

**Why a rhythm draw alone is insufficient (the axis, stated honestly).** A surface rhythm is
*durations*; the slice is sparse in *pitches* (2 notes over a half-bar; a flowing 16th surface is
~8 onsets). A denser rhythm on 2 pitches can only repeat them (walls-of-repeats, the §11.9 failure)
or stretch them (the rejected off-grid hold). Flowing requires INTERMEDIATE pitches — diminution.

**(A) The primitive — `counterpoint.diminish`, stepwise diminution of a realised line.** Given a
structural line (the fragment's `degrees / durations / pitch_levels`, per §14 a head/cell/tail) and
a target SPAN (the rep's placement span, ≥ the fragment budget — so the tail rest is *filled*, not
left), produce a figured line that PRESERVES each structural pitch at its structural onset (the
motif's skeleton stays on the beat) and fills between/after with **stepwise passing/neighbour
motion** toward the next structural anchor (a neighbour turn on the terminal note). It works in
**pitch-level space** — realise drives pitch off the `pitch_levels` contour (`harmony_realise`), so
one diatonic step is `Δpl = ±1`; an all-stepwise fill is therefore **#0313-safe by construction**:
`exposed_slice._unresolved` spares "a step to the very next note" (passing/neighbour treatment), so
a figured second always resolves. Durations per structural segment are DRAWN from the corpus
note-value mix restricted to the window (`duration_window`: subject line ← soprano mix, CS line ←
the slower bass mix, so the two voices do not share a speed and dovetail) — filling `1/4`/`1/2`
segments into runs while leaving segments already at the `1/16` grid unit untouched.
**Superseded for the library countersubjects (2026-10-04, `docs/Tier3_Design/countersubject/design_cs_character.md`):** on a crotchet beat CS1 and CS2 draw their rhythm by ANSWERING the subject beat by beat from J. S. Bach's mined countersubject figures (`counterpoint.rhythm_answer`, the line frames' `cs_build_rhythm.draw_rhythm`, never the subject's own beat pattern nor, for CS2, CS1's), and the countersubject's pitch profile steps over leaps and rewards a peak inside the line and a range wider than a third (`objective_attack.W_CS_*`); the compose-time episode scorer keeps the bass pair. The operator, by ear: the old countersubject played solo had "no melody, no rhythm".

**Determinism — stable-hash, NOT `random.Random` (A005/S001).** `rhythm_draw.draw_durations` takes
an RNG because it is the *offline* library fill (A005 "RNG in the planner"). This is the EXECUTOR
(the renderer); render-time RNG is sanctioned only for humanisation (S001). So the draw is driven
by the stable-hash idiom already used for render-path figure selection
(`figure_select_geometry._unit_interval`, "Not RNG (A005)"), promoted to `common` and shared
(`common.hashdraw.unit_interval`). The
token is built from the fragment's own seed-varying coordinates (degrees/pitch-levels/rep onset),
so the figuration is byte-reproducible per seed and varies across seeds (the spec varies) — a
selection over a stable-hash-sampled candidate set, never an RNG through the engraved music.

**(B) The loop — construct-and-select, rhythm/figuration the new outer axis.** For each exchange
rep: generate a small candidate set of figured `(subject, cs)` variants (a minimal tail-filled
variant plus stable-hash-sampled diminutions), run the whole product through the existing
`certified_exchanges` (arrangement × `certify_slice`), and rank ALL clean candidates by the same
`objective_realised` (the per-attack, voice-profiled scale §11.12: subject 40/10/−25, bass
25/25/0, run 40; contrary 30 / suspension 40 / imperfect 15, no dovetail) — the ear-tuned scale
that *rewards flowing profiled runs, contrary motion and the sounded third and prices the subject's
repeats*, so it selects the flowing exchange without a new knob. Seat the global best; keep both
seam gates (`_clears_seams`; since 2026-10-07 `render_certified_seams.seam_faults`, which prices the seams in
the candidate's rank instead of gating them). Empty ⇒ fall through to the existing cascade (additive; §15 step 3's
organum retirement is a later step, not this one).

**What this does NOT settle (flagged).** (1) The slice's local spelling frame stays the §15(A)/§10
deferral — one key, as `certify` does. (2) The diminution gesture set is deliberately minimal
(stepwise passing/neighbour + tail neighbour); arpeggiated/third-leap diminution and a corpus mine
of *which* figures Bach spins are a follow-on — the objective + the ear judge the minimal set
first. (3) Quality is the operator's EAR on composed candidates, not a checker score; the objective
only ranks the legal set.

**Prediction (predict-before-run).** On `--genre invention --home-key C --seed 1000 --subject
prize_C_0_33`: at each exchange rep (was ~12× @12) the two voices now sound as *running figured
lines* — the subject skeleton on the beat with 16th passing fill, the CS a slower (8th-ish)
complementary line filling its former rest — spanning the whole rep with no rest and no off-grid
hold. certify_slice keeps it clean (stepwise ⇒ no exposed second, parallels/dissonance re-checked
per candidate); the seam gates keep boundaries parallel-free. Expect the 4 `chord_not_stated` at
exchange bars to persist (a §1 non-issue for two voices) and NO new parallels/dissonances/exposed
seconds/repeats. If the compose SURPRISES (an organum ERROR, a new HARD fault, a rest survives),
that is a full stop — re-analyse, do not tweak.

### 16.1 The compose SURPRISED twice — the diminution surfaces two EXCHANGE-DEPLOYMENT faults (HARD STOP, 2026-08-19)

The confirming compose (BLAS-capped) deploys 24 clean flowing exchanges (up from ~12), 0 organum,
0 exposed-second / unprepared-dissonance / internal parallel — the diminution mechanism works in
isolation. But two HARD faults appeared, and a born-in-compass excursion bound (running_walk,
`_EXCURSION`) did NOT remove them (a second surprise). Reading the realised notes root-causes both
to the EXCHANGE DEPLOYMENT, not the fill — surfaced, not caused, by the diminution, and a
slice-isolated `certify_slice` structurally cannot see either:

1. **Register blow-out on leader-voice-0 exchanges → seam `physical_leap`.** `episode_exchange`
   always lifts the CS a genuine Nth ABOVE the subject (`exchange_shift`'s `octaves_up`). When the
   leader is voice 0 (subject on TOP), the lifted CS is placed into the LOWER voice slot (`_place`
   `lower_* = cs`), so the "bass" lands in the 5th–6th octave — bar 29's bass runs **D5 … D6 … C6
   … G5**. The seam into bar 30's real-register bass (C3) then leaps **31 semitones** (>24 ceiling);
   same shape bars 5→6 (E5→C3, 28). The raw-fragment exchange MASKED this — tiny `pls` sat near the
   (already absurd) lifted anchor and the seam stayed ≤24 — so it never faulted. The diminution's
   reach + the higher deployment count exposed a **latent register-inversion bug in the committed
   exchange**: a voice exchange with the subject on top must NOT realise its low voice at D6. The
   relative `_EXCURSION` bound is the wrong lever; the fault is ABSOLUTE register after the lift.
2. **Cross-rep `literal_repeat` in densely-fragmented bars.** Bar 26 seats **4 exchange sub-reps**
   (leader voice 1), each one beat, each the SAME transposed fragment — the bass reads
   `F3 G3 F3 E3` three times over. `certify_slice` certifies each slice in isolation and cannot see
   the repeat ACROSS reps; the raised deployment density stacked four identical fragments where the
   old path fell through to the joint-solve for some. This is the §14 "dense Fortspinnung rep" case
   the operator flagged as an alternative deployment site.

**Consequence.** Integration-owned register/repetition concerns (§15A), but NOT simple seat-time
gates: (1) is a bug in the exchange's octave placement (keep BOTH voices in their playable compass;
never put the low voice above the high one), and (2) needs cross-rep de-duplication or a
deployment-density limit. Both touch the COMMITTED exchange, so the fork is an operator-direction
point: fix the exchange register+dedup first then flow it, vs seat-time compass/leap/repeat gating
with joint-solve fallthrough, vs fire the exchange only at clearer statement points (the operator's
original alternative, which sidesteps both).

### 16.2 Fix the exchange first — seat in OWN registers, certify THERE, dedup (operator-chosen 2026-08-19)

Operator chose *fix the exchange first*. Both root causes closed at source:

1. **Seat each line in its OWN register (kills the D6 bass).** `_seat` (was `_place`) drops the
   abstract lift entirely: the subject is seated in the leader voice and the CS in the follower
   voice, EACH at its own `opening_octave[voice]` — the exact contract `render_repetition_store.
   _finalise_repetition` uses for the joint solve. The exchange IS the seat (the subject sounds in
   the swapped-leader voice, the CS in the other), and invertibility is what keeps that clean at
   either voice's register — so no genuine-Nth lift, no low-voice-above-high, no D6.
   [2026-09-30: two limits of this seat, measured. (1) `opening_octave[voice]` is the octave the
   planner chose for the voice's OWN line's opening degree, so from `exchange_at` on, where each
   voice plays the other line, it anchors that line up to a seventh from its band (duetto Dm/1009
   bars 15-16, an octave over the band); the joint solve stopped using it for that reason (#0426).
   The repair is built and measured, and withheld for its reach -- `fingerprints_w6_episodes.md`
   §3.3. (2) The seat certifies the ONE-KEY spelling (the S15 deferral), so a ceiling degree a slot
   raises passed at 89 and sounded 90 -- the #0504 failure, repaired there for the arpeggio. The
   exchange's acceptance now also requires every note to SOUND inside its compass as the grid will
   spell it (`episode.render_certified_context.clears_compass`, L003): duetto C/1018, Dm/1009 and
   Gm/1009 had shipped an F#6 over the harpsichord's F6. The compass is the one the seat already
   certifies against, each part's ACTUATOR (a harpsichord hand: `left_hand` 29-65, "the hard
   playability limit"), which is narrower than the body compass the piece checker judges (F1-F6).
   So the gate also refused duetto Dm/1002 bar 17, a left-hand F#4 (66) the checker never flags;
   the transform loop that realises that rep instead seats the same F#4, because the joint solve's
   compass bound is the natural pitch too. That residue is outside this gate: a hand-compass
   breach by a raise, in the joint solve and unjudged by the checker.]
   [2026-09-30, later: the EXPOSITION had the same hole. Its register (`exordium_span.seat_exposition`) is
   decided before the harmonic grid exists (#0462: the planner chooses the exposition's chords from exactly
   the pitches it sounds), so the exchange's grid gate cannot be copied there. But the answer and its
   transported countersubject carry the answer key's accidentals as their OWN alteration (#0436), and every
   octave sweep of the seat read the natural line: a countersubject whose F sat on F6 sounded F#6 over the
   answer (inventions C/1008, Am/1001 on the subject-quality library). Each sweep now judges the line as it
   SOUNDS -- `degrees_to_midi_or_none(..., alterations=...)` in `exordium_octave` and `_seat_line`, the
   event's alteration threaded as a required argument -- the same in the planner's sounding read and the
   render, so #0462 holds. Residue, recorded: a raise the GRID adds inside the exposition (a secondary
   dominant, not the answer's key) is still unseen by the seat. Must-reject:
   `tests/exordium_seat_sounding_test.py`.]
2. **Certify AT THE SEATED REGISTER (`certify_slice.seat_faults` + `episode_exchange.rank_seated`).**
   The abstract-anchor cert judged only register-invariant classes; the seat cert judges the
   concrete MIDI, adding the register-DEPENDENT kinds `range` / `physical_leap` / `literal_repeat`
   to the hard set (`_SEAT_HARD_KINDS`) and deciding exposed-second at the true register (a 2nd is
   not a 9th). `rank_seated` certifies each figured-variant pairing at its seat and ranks it
   fewest W4 beat octaves first, then by the realised objective (2026-09-23,
   `fingerprints_w4_octaves.md` §4.2: the class is a warning that prices a seat and never vetoes
   one; it is counted on the pair that will be SEATED — the interval lift when one seats — at the
   rep's own beat phase). This is the §15(A) integration gate, now built.
3. **Cross-rep dedup (kills the stacked `literal_repeat`).** `_RepetitionOutput.exchange_sig`
   carries the seated pair's (degrees/pitch-levels/durations) signature; the rep loop threads it
   so the next exchange rep refuses a seat IDENTICAL to the previous one (a joint-solve rep resets
   it to None). A densely-fragmented bar can no longer stack 3 identical sub-reps; the duplicate
   falls through to the joint solve.

The abstract-anchor path (`candidate_arrangements` / `certified_exchanges` / `ranked_over_variants`
/ `_exchanged`) is retained as the class-invertibility check but is no longer on the compose seat
path.

**Confirming compose** (`--seed 1000 --subject prize_C_0_33`, BLAS-capped): **22 exchanges deploy,
0 organum, and the final piece carries NO `physical_leap`, `literal_repeat`, `parallel_perfect`,
`unprepared_dissonance`, or `exposed_second`.** The 13 errors are all `chord_not_stated` /
`unrooted_arrival` — the §1 non-issues for two-voice counterpoint (bar 21 / bar 35 pre-existing).
Both §16.1 HARD faults are gone at source; the flow (§16) stands on a correct exchange. Ear
(operator) is the remaining gate.

### 16.3 Dovetail the figuration + lower the dissonance weight floor (operator ruling 2026-08-19)

**The ear caught what the checker can't.** On the §16.2 render the operator heard a few dissonances
`check_piece` did not flag. Root-caused: `check_piece`'s dissonance tier is (a) STRONG-BEAT only
and (b) exempts any vertical whose shorter note is below `PIECE_VERTICAL_MIN_DURATION`
(figuration). §16's flow figured BOTH voices independently, so their passing 16ths COLLIDE on weak
beats (e.g. bar 23 B3/C4 m2, a 1/16) and on figuration-exempt strong beats (bar 14/26 M7 with a
1/16) — a two-voice clash the SINGLE-voice-figuration exemption was never meant to permit, the same
blind-spot family as #0313. The baseline joint-solve avoids it by PRICING weak-beat dissonance while
solving; the diminution had no such steering. Two fixes, operator-directed:

1. **Dovetail (`counterpoint.diminish.dovetail_candidates`, `support_line`).** The two lines are no
   longer figured independently. Each candidate pair has ONE voice CARRYING a running diminution
   and the OTHER SUPPORTING its structural line, held (`support_line`: same pitches/onsets, last
   note sustained to span). The support adds NO fast onset, so the two never both attack a 16th at
   once — every passing tone sounds over a held note, and the weak-beat collisions cannot form. The
   carrier role alternates (subject runs / cs runs) across the candidate set; the seat certification
   + objective pick. `render_certified_exchange` builds these pairs; `rank_seated` now takes pairs.
2. **Weight floor 1/8 → 1/16 (`PIECE_VERTICAL_MIN_DURATION`).** The DISSONANCE tolerance drops a
   step: a clashing 1/16 is now WEIGHTY and FLAGGED (only a 1/32 is brushed off as ornament). This
   is ONE concept — the checker's dissonance/exposed-second sensitivity, the offline solver's weight
   gate (`melodic_types.weight_cells`) and the realizer's chord-tone snap (`spun_cell`) all read the
   constant, so it moves consistently everywhere and the §6 conformance (feasible = legal) stays
   green (verified: soundness / completeness / roundtrip pass at 1/16). Broad by nature — every
   genre's checker is now stricter about 1/16 clashes (E008: judged fresh), and the solver treats a
   1/16 as a harmonic member. Tests re-pinned both directions (a 1/16 clash now flags; a 1/32 is
   spared) in `piece_checker_test`, `exposed_slice_test`.

**Scope note.** A first pass split this into a dissonance-only constant, leaving the solver on 1/8 —
the §6 soundness/roundtrip conformance FAILED (the solver emitted 1/16 clashes the stricter checker
rejected), proving the floor is one shared concept. Reverted to the single global constant.

### 16.4 A leap-resolution must be the NEAREST pitch — the proximity rule (operator ruling 2026-08-19)

**The ear caught bar 16; the checker did not.** At a joint-solve (non-exchange) development bar,
upper C4 attacks a minor 2nd over a sustained lower B3 and LEAPS away an octave to C5. `check_piece`
missed it (strong-beat dissonance tier skips the weak beat; the weak-beat `exposed_second` forgave a
step-approach). A first fix made `exposed_second` resolution-strict (spare iff LEFT by step) — but
the operator's deeper analysis showed WHY it's bad, and it's not a notation rule: **perceptually,
resolution goes to the NEAREST pitch (Bregman stream segregation), across voice labels.** C4→B3 is a
semitone in the OTHER voice; C4→C5 is an octave in the "correct" voice. The ear takes the semitone,
so the notated échappée-up is HEARD as a cross-voice resolution DOWN into the bass — a phantom
resolution. An octave leap off an unaccented dissonance, with a much smaller interval sitting in
another voice, is the known trap: legal by the écappée rule, broken by the rule's own rationale
(pedagogy caps the écappée exit at a third precisely to keep the correct resolution the nearest
motion).

**The rule (operator ruling).** *A dissonance resolved by leap must be the NEAREST pitch to itself in
the texture at that instant — no other voice may sound closer to (or equal-distance from) it than
its own resolution does.* Violation is an **error**. The resolution-strict `exposed_second` variant
was REVERTED (too crude: it conflated held/ended notes with the real fault and captured none of the
proximity principle) — `exposed_second`/`law_exposed` are back to the original leap-isolated #0062.

**Two complementary global-error checks land it, both piece-level (NOT subject-hard, so the offline
solver / §6 conformance are untouched):**

1. `masked_resolution` (`piece_checker_proximity`). The proximity rule verbatim: a note dissonant
   against another voice, whose contiguous successor is a LEAP (> a step), is an error when any
   other voice's simultaneous pitch is ≤ that leap distance. This catches bar 16's BASS
   leap-resolutions (A3→E3 and C4→A3, each with D4 nearer) + bars 5, 17.
2. `exposed_second_over_sustain` (#0313), PROMOTED from a D3-slice-only gate to a global error
   (operator ruling: keep global). This catches the AUDIBLE bar-16 clash the proximity rule does
   NOT: in the score the upper C4 is an EIGHTH (the harpsichord's ring makes it sound like a held
   crotchet) ABANDONED into an eighth rest over the sustained B3 — a 2nd over a sustain that never
   resolves by step. Not a leap-resolution, so §1 of this rule cannot see it; the #0313 detector
   does (bar 16 C4/B3, + D4/C4, bars 5, 17). The §13 "deliberately NOT wired into check_piece"
   caveat is retired by ruling. The detector MOVED to `checker.piece_checker_exposed_sustain` (from
   `counterpoint.exposed_slice`) so `check_piece` can call it without a checker→counterpoint cycle;
   `certify_slice` now imports it from the checker.

Measured on the seed-1000 invention: 5 `masked_resolution` + 5 `exposed_second_over_sustain` errors
(bars 5 / 16×2 each / 17), incl. **bar 16 C4/B3** — the audible clash, now gated. No CP-SAT
constraint was added (these are piece-level errors, not subject laws); the offline solver is a noted
follow-up if a subject can carry one.

**Scope: fix upstream (NEXT).** The checks are the DEFINITION; the violation must not be GENERATED —
they gate but do not remove the clash (the compose still seats bar 16). bar 16 is a joint-solve
(non-exchange) rep — the episode's per-rep follower solve (`episode.episode_solver`, soft-cost DP;
its hard vetoes read the TRUE realised vertical but are strong-beat-scoped, so a weak-beat
échappée/abandoned-2nd passes; it is NOT the mod-7 offline solver, a §13 doc conflation now
corrected). D3 replaced that re-solve with deploy-pre-certified-material only for the EXCHANGE reps;
the non-exchange reps still re-solve. Removing bar 16 at source is the §15 step-3 completion: bring
the certified/dovetailed development to the non-exchange reps so no rep seats either violation.

## 17. S15 step 3 attempted — the certified dovetail CANNOT replace the joint solve (measured, HARD STOP 2026-08-20)

The §15 step-3 build (route every non-prep rep of an exchange episode through
`render_certified_exchange`, surface the no-candidate case as the §15(3) subject-selection
signal instead of the joint solve, and add `masked_resolution` to the seat gate so the
certified development avoids both §16.4 faults at source) was wired and the confirming compose
run. It **SURPRISED**: the subject-selection signal fired immediately (`--seed 1000 --subject
prize_C_0_33`, episode bar 5 rep 3). Instrumenting the no-seat path (temporary diagnostic, since
reverted) and measuring the whole piece root-causes it — and **refutes the step-3 premise**.

**Measured on seed-1000 (≈38 non-prep episode reps).**

- The certified dovetail seats **only ≈12 reps** — 5 plain (bars 4/7/19/28/32; the routing DOES
  work there — the machinery is voice-agnostic as designed) and 7 exchange (5/8/11/20/23/29/33).
- **26 reps cannot be certified.** By dominant fault across the no-seat reps: **`unprepared_dissonance`
  in 20 of 26**, then a `masked_resolution` / `exposed_second` / `exposed_second_over_sustain`
  cluster in the other 6 (bars 5/16/17/29). `seam_rej = 0` and `dedup_rej = 0` everywhere — it is
  the certify gate rejecting, not the seams or the cross-rep dedup.
- The joint solve develops those 26 reps **cleanly for 23 of them**, seating a clash at only 3
  (bars 5/16/17 — the §16.4 faults). Those 3 are hard for BOTH methods.

**Root cause.** The dovetail (§16.3) makes the trade flow by HOLDING one voice (`support_line`)
while the other runs a stepwise diminution. Holding freezes a fragment's structural pitches at
fixed onsets; where the fragment's counterpoint carried a dissonance that the ORIGINAL rhythm
resolved by keeping BOTH voices moving (a passing tone), the held version leaves it as an
**unprepared, unresolved strong-beat dissonance** (e.g. bar 13's `[3,4,3]` over `[2,3,4]` — E,F,E
against D,E,F — is a chain of seconds once one voice stops moving; only mutual figuration made the
original clean). The both-voices-moving joint solve avoids this by PRICING weak/strong-beat
dissonance while it solves — the very steering §16.3's diminution has no equivalent of. So "hold
one voice" is incompatible with the majority of this subject's fragments, and the dovetail can
only develop the minority whose held alignment happens to be consonant.

**The refuted premise.** §15 B / §13-acceptance assumed a prize subject's fragment×rung×arrangement
space "makes a clean, musical exchange available at every bar", so the joint solve is a bad
approximation to RETIRE. Measured, the opposite holds: the joint solve is the WORKHORSE (23/26 of
the reps the dovetail can't touch, clean), and the certified dovetail is the narrow specialist.
Retiring the joint solve fails 26/38 reps. And the 3 genuinely-clashing reps (bars 5/16/17) are
NOT cleanly developable by the certified path either (they fail the dovetail with the same
masked/exposed cluster) — so routing them to certified does NOT fix them; it only turns a seated
clash into a hard refusal. The narrow §16.4 clash is real, but its §15-step-3 remedy (wholesale
replacement) does not work with the current certified machinery.

**Consequence — the fork (needs an operator ruling; step 3 held, tree reverted to §16.4).** The
three §16.4 clashes at bars 5/16/17 are, on this evidence, a property of the drawn subject's
fragments at those transpositions (hard for both the joint solve and the certified dovetail), not
merely a joint-solve approximation artefact. Directions, none yet taken:

1. **Enrich the certified development to a both-voices-moving mode** (the §16 flagged follow-on:
   arpeggiated/third-leap diminution + a corpus mine of Bach's figures, PLUS complementary
   interlocking rhythm with passing-dissonance treatment). Lets certified develop the reps the
   dovetail can't — but is a substantial build that risks re-deriving the joint solve's soft-cost
   pricing as construct-and-select, and still must clear bars 5/16/17.
2. **Keep the joint solve as the workhorse; surface only the true no-clean-seat reps as the §15(3)
   subject-selection signal.** Do NOT retire the joint solve. Where BOTH methods fail (bars
   5/16/17), that IS "the drawn subject is not two-voice-developable here" — filter/redraw at
   draw time (§12 intricacy ladder must guarantee developability). Cost: `prize_C_0_33` is then
   a non-developable subject and the repro must move to a subject that certifies everywhere.
3. **Treat the §16.4 clashes as detection-only for now** (they already gate as global errors) and
   leave step 3 as the certified-EXCHANGE deployment it is today, deferring the upstream fix until
   (1) or (2) is chosen. The bars-5/16/17 clashes persist in the audition.

Recommendation: **(2)** — it matches the measured reality (the joint solve is not the villain; a
handful of fragments are undevelopable) and the §15(3) design intent, at the cost of the repro
subject. (1) is the eventual richer engine but should be scoped deliberately, not entered from
here.

## 18. §17's root cause was WRONG — the blocker is POSITION-BLIND certification, not "holding" (measured 2026-08-20)

Operator chose direction §17(1) — build the both-voices-moving certified development. Instrumenting
the actual no-seat pairs to design it **refuted §17's root-cause attribution** ("holding one voice
turns passing dissonances into unprepared strong-beat dissonances"). Two direct measurements on
seed-1000 kill that story and re-aim the fix:

1. **"Both voices moving" produces the IDENTICAL fault.** For bar 13 rep 0 (`[3,4,3]` over `[2,3,4]`,
   a pure `unprepared_dissonance` no-seat), a both-diminished pairing (both lines figured, neither
   held) carries the SAME single fault the dovetail does: `C5 against B2 on a strong beat, neither
   voice prepared` — at ONSET 0, the fragment's opening vertical. The "support" voice was not even
   static (it moved B2→C3→D3). So holding is not the cause; the OPENING structural vertical is, and
   moving both voices does not touch it. §17's premise for direction (1) is therefore off.

2. **The certified output is the SAME clean music the joint solve seats — the certifier just can't
   see it.** At bar 13 the certified dovetail's best pair realises to the EXACT notes the joint solve
   seats there (`C5 B2 / D5 / C3 / C5 D3 …`), and `check_piece` on the whole piece passes bar 13 (no
   error — R015 spares the C5 opening because it is step-approached/left by its real neighbours). But
   `certify_slice` judges the fragment IN ISOLATION, where the opening note has no predecessor, so the
   same vertical reads as an unprepared dissonance. **The blocker is position-blind certification, not
   the development.** The subject material, developed, is fine; the gate is too strict at fragment
   boundaries.

**Measured split under a synthetic seam-context proxy** (prepend the previous rep's closing vertical,
append the forward boundary; count pairs clean under context): of 24 no-seat reps, **9 clear
entirely** (pure boundary artefacts — bars 10.1 / 14.4 / 14.7 / 22.1 / 25.2 / 25.3 / 26.5 / 26.6 /
26.7), **~11 still show `unprepared_dissonance`** (the proxy is imperfect — one closing vertical is
not the real neighbour notes that actually prepare the opening), and **4 remain the masked/exposed
cluster** (bars 5 / 16 / 17 / 29 — genuine, they get no better under context). So the true fix is
**position-FAITHFUL certification** — certify each fragment at its real placement against its real
neighbours (the previous rep's tail, already accumulated in `results`, for preparation; the forward
boundary for resolution), i.e. judge the fragment the way `check_piece` will in the finished piece.
That is a fix to the CERTIFIER, not a new gesture engine — much smaller than §17(1) framed.

**The residual that no certifier fix reaches.** Bars 5/16/17 stay genuinely undevelopable for BOTH
the joint solve (it seats the clash) and the certified path (all pairs fail masked/exposed, worse
under context). For `prize_C_0_33` these ~3 reps are simply not cleanly two-voice-developable at
their transpositions — the real §15(3) subject-selection signal. **No path delivers a fully-clean
audition for this subject**: position-faithful certification unlocks the certified path for the
developable reps but cannot clean bars 5/16/17; only changing the subject or accepting the clashes
does. The certified path is also fundamentally constrained to the LITERAL subject/CS pitches, whereas
the joint solve has pitch freedom — so a certified development capable of everything converges toward
the joint solve, which is why (given it is clean at ~35/38 reps) the narrow question is really just
those 3 reps.

**Consequence — refined fork (operator ruling needed; tree at §16.4).**

- **(A) Position-faithful certification + subject-selection signal for the residual.** Fix
  `certify_slice`/`seat_faults` to judge the fragment against its real neighbours; route non-prep
  reps to certified where it now certifies; surface bars 5/16/17 as the §15(3) signal ⇒ move the
  repro to a subject that certifies everywhere (prize_C_0_33 is rejected). Bounded; the correct
  mechanism on the evidence.
- **(B) Keep the joint solve; narrow-handle only the 3 clash reps.** It is clean at ~35/38 reps;
  the certified path would only reproduce it elsewhere. Treat bars 5/16/17 as the subject-selection
  signal (redraw) or detection-only. Smallest; concedes the certified-development ambition.
- **(C) Accept detection-only for now** (§17(3)) and defer, keeping the clashes in the audition.

### 18b. The certification fix + the cross-rep context check, built (2026-08-20)

The §18 diagnosis was corrected once more by measurement and both fixes built (operator chose §18(A),
then, on the cross-rep faults surfaced below, directed fixing them):

1. **The seat gate was the wrong STANDARD, not position-blind.** `check_piece` DOES flag bar 13's
   opening C5/B2 even in full context — but as a WARNING: `unprepared_dissonance` is an ERROR only in
   a CADENCE span, a warning elsewhere (`piece_checker_spans._assign_severities`), and `exposed_second`
   is a warning that "never gates" (#0062). `certify_slice._HARD_KINDS` (the strict SUBJECT gate) treated
   both as hard, so the episode seat over-rejected reps the finished piece accepts. Fix: the episode
   `seat_faults` gate is now derived from `PIECE_ERROR_KINDS` minus the kinds a two-voice slice cannot
   own (`chord_not_stated` / `unrooted_arrival` / `span_boundary` / `unwarranted_chromatic`) — the piece's
   own error standard. `slice_faults` keeps the strict subject standard. This unblocked step 3: on
   seed-1000 the certified path now seats every rep EXCEPT the 6 genuine masked/exposed clash reps.
2. **The isolated seat is blind to CROSS-REP faults.** A certified seat clean in isolation still (a)
   forms a `masked_resolution` where its last note leaps across the rep SEAM undercut by a nearer voice
   (bars 7/19/32), and (b) loops a `literal_repeat` when the SUPPORT voice repeats its structural cell
   across a dense NON-modulating bar (bar 13: the bass `[B2,C3,D3]` 4×, while the varying carrier keeps
   the whole-rep dedup from firing). Fix (`render_certified_exchange`, S18b): the selection now threads
   the accumulating episode notes (`result_notes`) and rejects any candidate that INCREASES the cross-rep
   masked_resolution + literal_repeat count against the reps already placed plus the forward-seam target.
   It reorders the same candidate set, so it picks a carrier-role / diminution variant that breaks the
   loop rather than degrading the seat.

### 19. The certified development does NOT reduce the §16.4 clashes — the D3 premise is refuted (measured 2026-08-20)

With both fixes in, the certified development seats 38–55 reps per subject (heavily exercised) and its
seated reps are clean by the piece standard. Yet the piece is NOT cleaner. Swept over the 14 prize_C
subjects at seed 1000 (certified where it can; a hard rep falls through to the joint solve): final
ear-rejected clash count (masked_resolution + exposed_second_over_sustain + literal_repeat) —

    prize_C_0_236: 1   |  _135/_301: 3  |  _15: 4  |  _216: 3  |  _246: 4  |  _177: 7
    prize_C_0_232: 8   |  _255: 7      |  _120: 10 |  _280: 11 |  _33: 11  |  _101/_298: 5 (bypass certified)

**No subject reaches 0.** The minimum is `prize_C_0_236` at 1. And for the repro `prize_C_0_33` the
hybrid is 11 vs the §16.4 baseline's 10 — the extension reduced NOTHING and cost one. The reason is now
clear and general: the certified path fails EXACTLY the reps the joint solve fails (the hard fragments
whose structural counterpoint carries a masked/exposed clash no diminution can remove — the certified
path is constrained to the LITERAL subject/CS pitches, so where those clash it cannot escape, and the
joint solve's pitch freedom is what let it clean the OTHER reps in the first place). So:

- **Direction §18(A) is infeasible**: "a subject that certifies everywhere" does not exist in the library
  — nearly every subject has ≥1 genuinely-hard rep. The hard SIGNAL makes almost every compose fail.
- **The certified development, as built, does not remove the §16.4 clashes** (bar 16 et al.). It relocates
  clean reps to different-but-clean reps and leaves the hard reps exactly as clashed. The D3 premise
  (§13: "develop from certified material ⇒ the clash cannot be seated") is refuted: the clash is a
  property of the drawn subject at that transposition, not of the re-solve approximation.

What the build DID deliver, correctly: the seat gate aligned to the piece standard (§18b.1); the cross-rep
seam/loop guard (§18b.2); and the measurement that settles the direction. The remaining choice is the
operator's — the clash count is a floor, not the ear, so the open question is whether the certified
development's dovetailed TEXTURE is worth keeping on its sound even though it does not reduce clashes:

- **(i) Keep the HYBRID and judge by EAR.** Ship the certified development where it seats (most reps) +
  joint-solve fallthrough for the hard reps; audition the best subject (`prize_C_0_236`, 1 clash) and let
  the ear decide if the flowing dovetail beats the joint solve's texture. If yes, D3 earns its place on
  SOUND, not clash-count; the residual clash is detection-only.
- **(ii) Relax §16.4.** The masked_resolution / exposed_second_over_sustain ERRORS may be too strict for a
  transient two-voice episode (the operator's own instinct on the literal_repeat gate). Demote them (as
  unprepared_dissonance already is off-cadence) and the "clashes" become warnings the ear tolerates.
- **(iii) Abandon the certified episode development.** It reduces no clashes; revert to the joint solve
  (§16.4) and treat the hard reps as detection-only. Smallest, honest.
- **(iv) Enrich the development with pitch freedom** so it can move the structural anchors off a clash —
  but that IS the joint solve; not worth reinventing.

**Resolution — operator ruling (i), EAR-approved 2026-08-20.** Audition of `prize_C_0_236` (seed 1000):
49 certified-development seats, one residual `masked_resolution` (bar 16 beat 4.75, a hard rep on
joint-solve fallthrough). Operator: *"it sounds fine, i hear nothing untoward in bar 16."* So D3 is
kept on its SOUND — the flowing dovetail development is the accepted texture — as the additive HYBRID
(certified where it seats + joint-solve fallthrough for the hard reps), NOT the pure §15(3) signal
(which no subject survives). The build that landed: the seat gate aligned to the piece's error
standard (§18b.1); the cross-rep seam/loop guard (§18b.2); the routing widened to every non-prep rep
of an exchange episode. Two things this does NOT do, recorded honestly: it does not REDUCE the §16.4
clashes (the hard reps still fall through, §19) — so the original "remove bar 16" goal is met only for
subjects whose hard-rep residual is inaudible, as `prize_C_0_236`'s is; and the bar-16 residual being
inaudible is a datum that `masked_resolution` may over-flag some ear-acceptable instances (a possible
future refinement of the §16.4 gate, not taken here — it is the operator's ruling to revisit).

**Superseded 2026-08-23 — option (ii) TAKEN (masked/exposed cadence-scoped at the piece level).** The
"future refinement" and the deferred (ii) above are now the ruling. Evidence completed under finding
0314 (UPDATEs 19–21): the checker run VERBATIM over Bach's gold-standard strict-2-voice corpus
(Goldberg a-2, Art of Fugue canons, Clavierübung-III duetti) gives `masked_resolution` ~4.7/movement
in 63% of movements and `exposed_second_over_sustain` ~0.4/movement — so both are idiomatic Bach away
from cadences, and the 2026-08-19 "global error, keep global" was the uniform application of a
Fux-strict rule that **D012** always forbade. The operator (its E010 tier decision is his) ruled
2026-08-23: `masked_resolution` and `exposed_second_over_sustain` are removed from `PIECE_ERROR_KINDS`
and tiered by `piece_checker_spans._assign_severities` exactly like `unprepared_dissonance` — an error
inside an authentic-cadence span, a warning elsewhere. They STAY hard UNCONDITIONALLY at the
context-free two-voice subject/seat gates (`TWO_VOICE_HARD_ERROR_KINDS` /
`PAIR_GATE_HARD_KINDS`, via `TWO_VOICE_CADENCE_SCOPED_HARD_KINDS`), which is what keeps the DCP
subject-pair gate and the episode seat gate byte-identical — an exposed 2nd over a sustain is still
never crowned a grail (§ the 2026-08-21 alignment). This is a piece-AUDITION severity change only; the
generator's seat/cross-rep decisions read these kinds by KIND, not severity, so composition output is
unchanged. Laws.md **E010** updated to list them as cadence-scoped. The narrow free-tail masked
exemption (`_check_masked_resolutions(free_tail_spans=)`, finding 0314) stands alongside this and
composes with it (free-tail removes the fault; cadence-scope tiers what remains).

**The fall-through and restatement -- tried and reverted (2026-10-06).** Asked whether to abolish the hybrid's
joint-solve fall-through ("fallbacks are illegal"), he kept it: abolishing it outright refuses 20 of 21 measured duetti
(C and Am seeds 1000-1009 and D/37 hold 144 fall-through reps: 42 the dominant-prep pedal, which no carrier is offered
by design; ~45 refused by a parallel into a rep seam, ~43 by seat faults, ~14 unspellable), and the plan-time
forecast tried once halved duetto yield (`episode_planner_build.py`). He chose to fix the fault it let through --
duetto Am/1005 bars 12-13 sound one half-bar four times running on the joint solve (`literal_repeat`, two E010
errors) -- by the carriers' own rule: the back-off declines a transform pair whose finalised rep restates the previous
rep. Built and composed once: **8 of the 21 refused** (L030). The dominant pedal's second rep holds the same note under
the same figure in 5 of them (C/1002, C/1004, C/1008, Am/1009, D/37 -- a `.note` census had missed it: there the
pedal is one long note); and where the rule was aimed (Am/1005 bar 12, Am/1008 bar 36, C/1003 bar 6) the back-off's
second pair restated too, so the rep was refused rather than varied. **The wall:** over a static skeleton and harmony
every transform pair sounds the same notes; a different rep needs different MATERIAL, a plan change -- the abolition
design he did not take. **Reverted on his ruling ("Revert; record the wall"):** Am/1005 keeps its two errors and is
not fit for audition. Do not re-propose a render-time restatement veto on this path.


---

## 20. No instrument in subject generation; a countersubject's span is Bach's (2026-09-17)

**The symptom.** `4-4_1bar_bar_3v` `prize_C_1003_05`'s CS2 was degrees `[5, 1, 5, 7, 1, 6]` at pitch levels
`[0, 3, 0, -5, -11, -13]`: G3 C4 G3 B2 | C2 A1, a major-seventh drop to within four semitones of the floor, spanning
16 diatonic steps while CS1 sat at E3-F3 and the subject on C5. It was the rule, not the exception: of that frame's
288 CS2 lines 183 spanned more than 13 steps and 45 exactly 16 (median 14; 2-bar frame median 15), 59% moved one way,
60% held a leap of a seventh or wider. The 2-voice frames' countersubjects reached 16 too (1-bar median 7, 2-bar 8).

**The root, traced (four causes, one chain).**

1. **The solve's pitch domain was a harpsichord's hands.** `subject_dcp_bridge._solver_ranges` read
   `keyboard_scoring("harpsichord", voice_count)`: the bottom voice the left hand (29-65), every voice above it the
   right hand (53-89). A subject pair is register-free by design -- rows store no MIDI and every consumer seats each
   line itself -- so the hands decided nothing a row keeps, except that they gave a countersubject a FLOOR.
2. **The triple's frozen voices were seated crossed.** `law_freeze.seat_line` centred each frozen line on its own
   range, and S and CS1 shared the right hand's centre: CS1 sounded above S on 58.9% of the 1-bar triple frame's 16ths
   (204 of 288 rows with CS1's mean above S's), and CS2 was solved under whichever frozen line was lower in each cell.
   The certifier then judged the triple at its per-clef seat (`theory.stack_seat`), a different arrangement.
3. **Nothing held a countersubject's span.** The 3-voice solve passes `clamp_span=False` (a stack's outer pair may
   exceed an octave), and nothing replaced the 2-voice interval clamp. The `line_span_soft_target` 13 and
   `line_span_excess_penalty` 25 tunables were read by no solver; `line_span_safety_ceiling` 16 was a post-hoc
   gate no Bach countersubject approaches. And the dead price could never have held a line: under the bass profile a
   step or leap earns 25 and every same-direction continuation 40 (`objective_attack`), so one more step down paid
   65 against a price of 25.
4. **So the objective slid to the floor.** With no register or span cost, a descending run collected continuation
   rewards down to the left hand's floor -- the seventh drop into A1 is that floor, reached.

The 2-voice solves shared causes 1, 3 and 4: the subject frozen near the right-hand centre, CS1 anywhere in the left
hand, bounded only by the octave/tenth/twelfth interval clamp (plain mode: not at all). The constructed line
countersubject (`cs_build_*`) read no instrument but had no span bound either (2-bar line frame: median 8, 11 rows at
16); its only brake was the mine's continue/turn shares.

**The corpus fact (measured before designing; `tools/research/mine_countersubject_span.py` ->
`data/mined/_corpus/countersubject_span.yaml`).** Expositions of the inventions (BWV 772-786), sinfonias (787-801)
and WTC fugues (846-893), entries located by imitation (the head's four inter-onset intervals and move signs, a whole
number of beats from the leader's entry), window 2 = the answer's length from its entry (CS1 = the leader), window 3
= the third entry's (CS1 = the answerer, CS2 = the leader): 69 window-2 and 51 window-3 countersubject lines.

| | n | q50 | q90 | max |
|---|---|---|---|---|
| countersubject lines, subject <= 1 bar | 30 | 4 | 6 | 7 |
| countersubject lines, 1 < subject <= 2 bars | 77 | 6 | 10 | 15 |
| countersubject lines, 2 < subject <= 4 bars | 64 | 6 | 9 | 14 |

The fugues never exceed 10; the wide lines are keyboard basses (BWV 783 13, 795 15, 788 14; 801's 14 is a corpus
artefact, a bass note stored on the soprano's actuator, kept and documented in the mine's readme). A countersubject's
span follows its density: the sparse tercile of the 1-bar class (3-5 notes) spans 1-5 (median 2), the middling (6-8
notes) 2-6 (median 4.5), the busy (8-18 notes) 2-7 (median 4). Spacing: the widest distance between adjacent voices
in any window is 33 semitones (BWV 776), per-window maxima q50 18, q90 27.

**The design.**

1. **No instrument; a register-neutral domain (`counterpoint.solve_register`).** Every voice of a sweep solve shares
   ONE range; only the voices' ORDER is a decision. The range is derived from what a register-free stack needs, so no
   law is pre-empted by it: an octave of seating slack plus the subject composer's ambitus cap for the top line; an
   octave plus a countersubject's width for each frozen line under it (its nearest uncrossed placement); two octaves
   plus a width for the free bottom line (the nearest placement and the octave below, because the literal-interval
   laws can refuse the nearest where the next is clean). A width is the widest a line of the class's span ceiling can
   sound (12 per octave plus 1, 3, 4, 6, 8, 9 or 11 for the remainder, minor's raised sixth and seventh included).
   Domains: 2 voices 29-97 (1 bar) and 22-104 (2 bars); 3 voices 17-110 and 3-124. The free bottom line's reach (37 and
   51 semitones) holds every spacing Bach wrote (33), so no distance law is needed, and none is added. The position scan
   (`counterpoint_spelling.POS_SCAN_*`) now covers MIDI 0-127 in every key; the old -40..40 sounded nothing above
   MIDI 81 in C, which had silently made 8 layerable 1-bar C rows infeasible to layer. `tests/sweep_no_instrument_test`
   walks the sweep's static import closure (lazy imports included) and refuses any instrument module; the 3-voice
   layering now reads `LIBRARY_ROOT` from the leaf `subject_dcp_frame`, not the compose-side source whose draw gates
   load instrument data.
2. **The ordering seat (`law_freeze`).** The top frozen line seats at its highest whole-octave placement inside the
   domain; a frozen line under it at its highest placement that never sounds above the line over it, cell by cell, so
   the triple's CS2 is solved in the order the certifier's home arrangement names. The seats are chosen BEFORE the
   grid, and each solve's grid gives every voice only the range its seat needs (`solve_register.stack_ranges`): a
   frozen line its own compass, the free line its two placements under the line above at the width of the span bound
   it drew. *(Amended the same day, after the re-sweep's cross-check below: the first build let the frozen CS1's
   octave be a model decision over the whole shared domain.)*
3. **The countersubject span law (`counterpoint.span_draw`, `counterpoint.law_span`).** Every maker of a
   countersubject draws the span its line must keep: the solved CS1 (`solve_complex`), the solved CS2
   (`solve_layered`), the constructed line countersubject (`cs_build_compose`, and so `inversion_counter`). The bound
   is the span of a Bach countersubject drawn from the line's length class, among the lines whose note count shares
   the tercile of the line's own drawn rhythm. The sweep gates (`subject_dcp_search._statement_clean` on CS1,
   `subject_dcp_triple_gate._cs2_statement_clean` on CS2) refuse a countersubject wider than the class ceiling, the
   widest line of the class -- the same data. The three `line_span_*` tunables, their knob invariant and its test are
   deleted. *(Since 2026-09-29 the same two gates also refuse a countersubject that re-strikes more than R1's cap
   when `restrike_max` is set -- the library sweep; §20.1.)*

**Why a draw, not a priced target or a fixed bound.** A maximised objective drives a line to whatever bound it is
given -- the measured evidence is the old CS2 piling toward the floor, where the constructed countersubject, which
optimises nothing, spread like Bach (1-bar line frame median 5). A fixed hard bound would pile every line at it; a
priced soft target would pile lines at the target, and only if its price beat the per-move rewards the drift is made
of. The rhythm had the same disease and the same cure (S11.11; `nvoice_cs2_source.md` §8b.2): draw the parameter from
the corpus and pin it -- D018, a musical decision drawn from a distribution, never a fixed number. The draw is conditioned on density because Bach's spans are: an unconditioned draw would hand
30% of the solver's 7-8-note 1-bar lines a bound of 1-2 steps, which Bach writes only for 3-5-note lines -- drones.

**What this does not address (recorded, not silent).** The subject's own compass stays its composer's law
(`gesture_legal`, ambitus 19 semitones: library subjects span at most 11 steps, as Bach's do); the pair gate no longer
checks it, a check that could never bind. No leap law is added: the seventh drop was a floor, reached, and the re-swept
library's largest leaps are measured against Bach's (q90 of a line's largest leap about 6.5 steps, a leap of a seventh
or wider in 15-19% of windows) before any is proposed. The objective's run-continuity reward is unchanged; under a
drawn span it runs a line inside Bach's compass instead of down the keyboard. The certifier still judges a triple at
its per-clef seat (`theory.stack_seat`) rather than the solved spacing; the solve now keeps the same ORDER, which the
old seat did not. The corpus's cross-actuator note storage (BWV 788, 789, 792, 801) is a corpus-build defect.

**Predictions for the re-sweep (the confirming run).** Subjects are composed from the unit seed alone, so every frame
composes the same subjects; only their countersubjects change.

- 1-bar 2-voice CS1 spans: from median 7 (max 16) to median 4-5, max 7; no row above 7.
- 2-bar 2-voice CS1 spans: from median 8 (max 16) to median 6-7, max 15, rows above 10 rare (under 10%).
- Line frames: 1-bar constructed CS median 5 to about 4, max 7; 2-bar median 8 to about 6, max 15.
- 3-voice CS2 spans: from median 14 (1 bar) / 15 (2 bars) to about 4-5 / 6-7; lines with a leap of a seventh or wider
  from 60% / 72% to under 25%; one-way lines from 59% to under 15%.
- Pairs collected fall (narrow draws are infeasible more often); prize and listed counts are not predicted -- a prize
  is its CS's tenth-and-twelfth invertibility with a stretto the unchanged subject already carries.
- The sinfonia's draw gate (a line no wider than the trio's narrowest instrument, 23 semitones) now admits nearly every
  3-voice row (from 100 of 288), so its "no subject admits the itinerary" refusals (10 of 40 seeds) fall.

**Status (2026-09-17).** Built, with rejecting fixtures (`tests/counterpoint/span_law_test.py`,
`tests/counterpoint/solve_register_test.py`, `tests/sweep_no_instrument_test.py`); 452 tests over the touched
modules pass. An 8-unit slice of the 1-bar invertible sweep confirmed the first prediction: countersubject spans
{2: 4, 4: 41, 5: 9, 6: 18, 7: 8} (median 4, maximum 7; the committed frame's median 7, maximum 16), 1,832 pairs, 80
invertible at the tenth and twelfth. **The full re-sweep is the operator's to run** (ruling 2026-09-17: "no full
sweep, i'll run it later"); the order and commands are in `data/counterpoint/subjects/_readme.md` under *Re-sweep
after 2026-09-17*, and the committed frames stay the pre-§20 sweeps until then. The compose baseline for the
before/after comparison (keys C, G, Am, Dm, seeds 1000-1009, on master `76961d91` with the pre-§20 frames): canon 40
of 40 composed and error-clean; duetto 7 refused, 29 of 33 clean; invention (1-bar subject) 40 composed, 29 clean;
invention (2-bar) 2 refused, 30 of 38 clean; sinfonia 13 refused (10 "no subject in the frame's pool admits the
itinerary", 3 "no compass seat"), 27 of 27 clean. The after-set and blind Bob wait on the re-swept frames.

**The compose-time change, confirmed against that baseline before the re-sweep.** One compose path runs a
countersubject maker: the inversion entry's free counter-line (`inversion_counter`, the constructed countersubject),
which now draws its span. Re-composing the same 200 seeds on this code with the pre-§20 frames: canon and sinfonia
note-identical; duetto and invention changed only in pieces with inversion entries, each first change at the entry or
in the episode planned against it (the planner reads the counter-line; the prediction that only the invention would
change was wrong, the duetto shares the entry planner). Refusals and errors: duetto, canon and sinfonia unchanged;
invention 1-bar 1 refused (was 0), 28 of 39 clean, 13 errors; 2-bar 3 refused (was 2), 29 of 37 clean, 10 errors.
Both new refusals are the known emit-crossing invariant (a sixteenth crossed on beat 3 of an episode's last bar),
which already fires on master (invention Dm 2-bar, seed 1000): filed as #0472, with #0471 for the corpus defect the
mine exposed.

**The re-sweep, cross-checked (2026-09-17; the operator re-swept and promoted all six frames on `c58d250b` /
`e10a1607`).** Five frames confirmed the predictions; one did not.

| frame | countersubject span, old -> new (median / max) | other |
|---|---|---|
| `4-4_1bar_bar_2v` | 7 / 16 -> 4 / 7 | leap of a 7th or wider 10% -> 1%; one-way 11% -> 2%; 75,896 -> 92,409 pairs; 33 prizes both |
| `4-4_1bar_bar_2v_line` | 5 / 14 -> 4 / 7 | 16 -> 13 prizes |
| `4-4_2bar_bar_2v` | 8 / 16 -> 6 / 12 | 61,829 -> 67,306 pairs; 3 rows over 10 |
| `4-4_2bar_bar_2v_line` | 8 / 16 -> 6 / 14 | |
| `4-4_1bar_bar_3v` (CS2) | 14 / 16 -> 4 / 7 | 7th-or-wider leaps 60% -> 1%; one-way 59% -> 9%; 288 -> 369 admitted, 18 -> 21 prizes |
| `4-4_2bar_bar_3v` | -- | **72 -> 4 admitted triples (3,985 -> 67 candidates): not predicted** |

No row of any frame exceeds its class ceiling. Two readings beyond the predictions: a subject's listed rows change
with its countersubjects (144 of the 1-bar invertible frame's 500 listed subjects kept; a line frame, listing each
subject's first survivor, kept nearly all), so "the same subjects" held for the composed pool, not for the listed
span; and the 2-bar countersubjects now leap less than Bach's (a 7th or wider in 6-7% of lines against his 21% for
subjects of 1-2 bars; 1 bar: 1% against 3%). The span law does not forbid a leap; the solver spends a drawn compass
on steps. Recorded, not acted on.

**The 2-bar triple's collapse was solve effort, not feasibility.** Twelve re-swept 2-bar survivors, 8 CS2 draws each,
at the production budget (`solve_pref.max_solver`: 2.0 deterministic time, one worker): 1 of 96 draws solved, 95
UNKNOWN. Every draw was feasible given ten times the budget (96 of 96). Neither the span law (lifted: 96 of 96) nor the
octave freedom of the frozen CS1 (limited to its two highest uncrossed placements: 1 of 96) was the cause; the width
of the grid's pitch domain was: 96 of 96 over a shared 60-semitone range, 47 over 82, 10 over 100, 1 over the derived
121. Every voice carries a per-cell (position, pitch) table as wide as its range, and the deterministic budget pays
for propagating them. The 1-bar triple (93 semitones, half the cells) had lost 22 of 96 draws the same way. Hence the
amended seat above: each voice's range is only what its seat needs. On the same survivors and budget: 2 bars 96 of 96
solved, 1 bar 96 of 96 (93 optimal); an 8-unit 2-bar 2-voice slice collected 1,081 pairs where the shared domain
collected 916 (same 56 invertible subjects), a 1-bar one 1,833 against 1,832. **Every frame is re-swept again under
the amendment** (the 2-voice solve changed too): `tools\dcp\dcp_resweep_all.cmd`.

**The final library, cross-checked (all six frames re-swept and promoted on `764aad69`).** Every prediction met, the
2-bar triple recovered, and no row of any frame over its class ceiling.

| frame | countersubject span (median / max) | leap of a 7th or wider | one-way | admitted |
|---|---|---|---|---|
| `4-4_1bar_bar_2v` CS1 | 7 / 16 -> **4 / 7** | 10% -> 1% | 11% -> 2% | 500 (33 prizes), 92,722 pairs |
| `4-4_1bar_bar_2v_line` CS | 5 / 14 -> **4 / 7** | 8% -> 0% | 5% -> 2% | 500 (13 prizes) |
| `4-4_2bar_bar_2v` CS1 | 8 / 16 -> **6 / 12** | 14% -> 6% | 0% | 500, 81,108 pairs |
| `4-4_2bar_bar_2v_line` CS | 8 / 16 -> **6 / 14** | 18% -> 7% | 0% | 500 |
| `4-4_1bar_bar_3v` CS2 | 14 / 16 -> **4 / 7** | 60% -> 2% | 59% -> 7% | 288 -> **391** (18 -> 26 prizes) |
| `4-4_2bar_bar_3v` CS2 | 15 / 16 -> **6 / 13** | 72% -> 13% | 21% -> 0% | 72 -> **199** (3,991 candidates) |

Against Bach (`countersubject_span.yaml`): his countersubject over a 1-bar subject is median 4, max 7 -- the library
now reads 4 and 7; over 1-2 bars he is median 6, q90 10, max 15 -- the library 6, 9-10, 12-14. The one gap stands:
2-bar countersubjects leap a seventh or wider in 5-13% of lines against his 21%.

**Composes (the same 200 seeds as the baseline: keys C, G, Am, Dm, seeds 1000-1009).**

| genre | refused, before -> after | error-clean | errors |
|---|---|---|---|
| canon | 0 -> 0 | 40 -> 40 | 0 -> 0 |
| duetto | 7 -> **2** | 29 -> 26 | 4 -> 48 |
| invention (1-bar) | 0 -> 2 | 29 -> 26 | 13 -> 47 |
| invention (2-bar) | 2 -> 4 | 30 -> 23 | 10 -> 46 |
| sinfonia | 13 -> **0** | 27 -> 33 | 0 -> 14 |

The refusal prediction held: the sinfonia's draw gate (a line no wider than the trio's narrowest instrument) now
admits every 3-voice row, so its 10 "no subject in the frame's pool admits the itinerary" and 3 compass-seat refusals
are gone, and the duetto's fell from 7 to 2. The error rise was NOT predicted and is one kind: **122 of the new errors
are `range`, in 16 pieces, and 15 of those fail on nothing else** -- an episode's figuration realised above the
voice's compass and above the register frame's own planned apex. Traced (invention G/1002, same subject and the same
entry-octave plan before and after; only the drawn countersubject changed, and with it the closing episode's figure):
the defect is in the episode's figure seat, not in the library, and the class is older than the re-sweep (6 such
errors on the previous library). Filed as **#0481**; fixing it leaves this library ahead of the old one on clean
pieces. The remaining error kinds move little (unwarranted_chromatic 15 -> 24, span_boundary 4 -> 8, literal_repeat
2 -> 1).

**Still owed:** blind Bob on sinfonia and invention pairs from the error-clean set, and the operator's ear.

### 20.1 The countersubject re-strike cap (`law_restrike`, operator ruling R1 2026-09-29)

**The ruling.** *"No more than ONE repeated note (adjacent re-struck identical MIDI pitch) in each of the subject, CS1
and CS2 -- in the LIBRARY SWEEP only."* The operator named the fault on committed prizes ("4 hammers",
prize_C_42_09 / prize_Am_42_57), and a countersubject that stammers under a subject that no longer does only moves
the fault into the other voice (prize_C_82_00's CS re-strikes three times). `docs/Tier3_Design/subject_quality_first.md`
P7 is the design.

**An operator-ruled bound, and a stated exception to §2 commitment 3.** Commitment 3 keeps preference out of the
feasible set. R1 is not a preference: it is a ruled BOUND on what a library countersubject may be (D018; the record
sits at `common.constants.LIBRARY_LINE_RESTRIKE_MAX = 1`). So, exactly as the span law above, it is a hard
constraint on the SOLVED countersubject voices only -- CS1 in `solve_complex.solve_frozen_subject`, CS2 in
`solve_layered.solve_layered` -- and it is NEVER registered in `laws.build_legal_model`, which would cap the frozen
subject and every conformance suite. A line with more re-strikes than the cap is not in the library's feasible set;
the solve takes its next-best moving note instead of being refused after the fact.

**What it counts.** `counterpoint.law_restrike.add_restrike_cap(gm, md, v, cap)` reifies, for every cell c >= 1,
r_c <=> `gm.attack[v][c]` AND NOT `md.moved[v][c]` (objective_attack's two clauses, in the law's own variables: the
objective reifies none for a countersubject voice) and posts sum(r) <= cap; a `None` cap adds no variable and no
constraint. `md.moved` is a change of `gm.midi`, the REALISED concert MIDI with the minor leading-tone raise bound
into it (`law_leading_tone`), so a re-strike is exactly an attack sounding the MIDI pitch of the note before it: a
same-letter chromatic step (G then G-sharp at one staff position) moves and is not one. The exported line's count,
`counterpoint.line_restrikes.restrikes(pitch_levels, alteration)` (equal level AND equal alteration), is the same
count; a fixture pins the agreement (`tests/counterpoint/law_restrike_test.py`).

**The two other makers and the gates.** The constructed line countersubject carries the same bound:
`cs_build_state.LineState(restrike_max)` refuses a `place()` once the placed positions re-strike more than the cap
(recounted with `restrikes` at every placement, so `undo` needs no bookkeeping). The sweep gates re-read it as a
falsifier: `subject_dcp_search._statement_clean` refuses a CS1, and `subject_dcp_triple_gate._cs2_statement_clean` a
CS2, whose `restrikes` exceed the cap; neither reads the subject line.

**Scope, threaded and never defaulted (L031).** `restrike_max: int | None` is a REQUIRED keyword on every hop. The
library sweep binds `LIBRARY_LINE_RESTRIKE_MAX` in `subject_dcp_run`'s `partial(search_one)` and
`subject_dcp_layered`'s `partial(layer_one)`, and `tools/dcp/dcp_rerank_manifest.py` re-gates committed rows under it.
`None` -- R1's "library sweep only" -- on the import path (`subject_dcp_bridge.frozen_subject_pairs`, both its
`fill_library` and `constructed_pairs` calls; `subject_dcp_import.solve_imported`;
`subject_dcp_import_layer.layer_import`) and in the compose-time `inversion_counter`. The subject's own cap is its
composer's; the library composer that meets it by construction is designed and not yet built (P5/P6), so until then
a library subject over the cap is not refused -- the listener-fault ledger's `restruck` fault sends it behind every
fault-free subject in the library order (§11.13). *(2026-09-30: the library composer is built,
`counterpoint.subject_library_compose`: every operation enters off the incoming note and holds no zero interval, so the
only re-strike a library subject can carry is its head's own, and a draft over the cap is refused as a falsifier.
Its confirming census, 4,800 calls per frame length, composed 0 subjects over the cap; every repeat lay in the
head.)*

**Measured (2026-09-29, scratch; 24 subjects of the committed 1-bar invertible frame, 12 major and 12 minor, x 5
modes x 4 paired draws).** Infeasible draws 15 of 480 (3.12%) uncapped against 16 of 480 (3.33%) capped: +0.21
points, below the +0.6-0.7 predicted, because the prediction assumed every draw the cap binds is lost and 2 of the 3
binding draws re-solved to a one-re-strike line. CS1 lines over the cap 3 of 465 uncapped, 0 of 464 capped. Every
subject keeps a survivor; mean solve time flat (0.375 s -> 0.363 s). Only 3 binding draws: the sampled sweep before
the re-sweep re-reads the number on a larger population.

**Status.** Built with rejecting fixtures (`law_restrike_test`, `tests/subject_generator/restrike_scope_test.py`,
the `cs_build_test` cap cases). The committed frames predate it: a read-only re-rank of `4-4_1bar_bar_2v` loses 15
rows to the cap alone (22 in all; 7 to gates that predate this change), `4-4_1bar_bar_2v_line` 26, all to the cap.
They are replaced by the re-sweep. Not yet recorded: no manifest stamp names the effective cap a sweep ran with
(L031's corollary, D003: a guard that can be disabled reports its setting); it is owed with the library composer's
provenance stamp keys (P6). *(Recorded 2026-09-30, `subject_quality_first.md` addendum A10: the sweep binds the cap
ONCE, `subject_dcp_run`, and hands the same value to its gates and to the stamp, `subject_source.restrike_max` (a
bare int, the stamp's one count; `subject_dcp_provenance.sweep_subject_source(brief=, restrike_max=)` takes it
REQUIRED). The 3-voice layering reads the committed 2-voice frame's stamp and refuses a frame recording no
`restrike_max` or another value (`assert_swept_at`), naming the 2-voice re-sweep: its CS1 lines were not made and
gated under this cap.)*

### 20.2 The octave mode forbids parallel perfect fourths (2026-09-30)

**The gap.** The octave invertibility mode forbade crossing, an interval past the octave and a perfect fifth on a
strong beat (§5), but not PARALLEL perfect fourths -- and two consecutive fourths in similar motion invert at the
octave to parallel fifths. The certifier, which judges the realised inversion, hears them, so a pair the octave mode
solved could fail its own octave certification. The gap predates the subject-quality change; the library's new
subjects exposed it: `tests/counterpoint/solve_complex_test.py::check_octave_mode_pairs_certify_at_the_octave`
failed on them. Measured: the certifier heard parallel fifths at the inversion in 2 of 94 octave solves on the old
subjects and 1 of 74 on the library's. The constructed line countersubject's envelope (`cs_build_envelope`) already
forbade parallel fourths; the solver did not.

**The law.** `counterpoint.invertibility`'s octave mode adds `_forbid_parallel_family(family=(5,), tag="p4")`, the
tenth mode's own parallel-thirds/sixths construction over the perfect-fourth class: no two consecutive verticals of
the pair both a perfect fourth with both voices moving in the same direction. An oblique or contrary fourth stays
legal: the law is the parallel, not the fourth. The triple mode applies the octave mode, so it inherits the law. It
is an invertibility law like the others (a pair that breaks it does not invert at the octave), not a preference and
not an operator-ruled bound; the plain, tenth and twelfth modes are unchanged.

**Reach.** Only an offline solve under the octave or triple mode reads it: the DCP sweep's octave and triple CS1
solves (`subject_dcp_complex` -> `library.fill_library`), the layered CS2 sweep's octave-distance pairs
(`solve_layered`, per pair), and the operator's `.mid` import, which runs the same solves
(`subject_dcp_bridge.frozen_subject_pairs`, `subject_dcp_import_layer`). Compose time never reaches an invertibility
mode. The committed frames predate it and are re-swept with the subject-quality change anyway; an imported row keeps
the pair it was solved with until it is re-imported. Must-reject:
`tests/counterpoint/invertibility_test.py` -- plain mode admits the pinned parallel fourths (so the refusal is the
octave law's), the octave mode refuses them, and the octave mode admits the same fourth left obliquely.

### 20.3 Shadowing priced (`law_shadow`, lane C 2026-10-03)

**The fault, as the listener named it.** Every fugue4 piece Bob read on 2026-10-03 was refused for a countersubject
landing on the subject's own note: "the countersubject hits the subject's 4th and 8th notes at the octave or unison";
"every full entry of the subject with countersubject 2 lands on a hollow octave". Four other routes failed that night
(the countersubject pair held apart, the octave class forbidden on every pair, forbidden on struck beats, the
countersubjects seated an octave clear: lane C's `output/nvoice_parts/t2/design_companions_frame.md` S1-S12, an
output-tree record outside the checkout): forbidding the octave class
empties the grail rung, seating it away breaks the lines.

**The price.** A SHADOW is a cell where either voice of a subject/countersubject pair attacks while the pair sounds the
octave class (`law_shadow.shadow_terms`; read on a library row by `pair_shadows`). It is PRICED, never forbidden --
octave invertibility needs the octave class -- by extending M3c.2's lexicographic solve
(`solve_class.solve_lexicographic`): the plain solve; the metric class minimised; then shadows minimised under that
bound; then the preference objective under both. A stage that finds nothing keeps the plain incumbent, so the worst
outcome is today's countersubject. The library 2-voice sweep prices S x CS1; the layered sweep prices S x CS2
(`price_shadow`); an imported subject's fill prices neither. Frames stamp `shadow_price: lexicographic`.

**Minor keeps its capacity.** The full price cut the minor grail rung by half (2-voice 34 -> 18, 3-line 25 -> 9) and no
minor fugue4 composed. A MINOR library draw therefore also keeps its class-only countersubject (CS2) beside the priced
one (`solve_priced(keep_class_only=...)`): the frame's capability-first per-subject choice keeps any grail the price
would cost, and the repricing (`subject_dcp_result_rank._repriced`) prefers the fewer shadows among equally capable
peers. Major keeps the full price only.

**Measured** (the 1-bar 2-voice frame re-swept at 16 workers, the 1-bar 3-line frame re-layered on it): J. S. Bach's
inventions and sinfonias (BWV 772-801, 4/4, every pair, active bars) shadow 1.09 times per bar, none in 38% of bars;
the frames before shadowed 1.69 (S x CS1) and 1.49 (S x CS2); after, 0.76 (none in 59%) and 0.29 (none in 82%). Grail
rows: 2-voice 53 major / 28 minor (was 63 / 34), 3-line 34 / 18 (was 47 / 25). fugue4 C 1-3 and Dm 3-5 compose
error-free; Bob's blind reads of C 1 and Dm 3 name no shadowing (their faults are the weave's).

Must-reject: `tests/counterpoint/law_shadow_test.py` -- the reader counts an attack on the octave class and nothing
else; on the same rhythm draws in major the priced solve never shadows more and shadows less in total; in minor every
unpriced candidate survives. `tests/counterpoint/law_metric_class_test.py` keeps the class's byte-identity claim for
countersubjects free of class members, shadows and off-chord beats.

### 20.4 Harmony first: off-chord beats priced and ranked first (`law_off_chord`, operator 2026-12-15)

**The fault, as the listener named it** (publish 025, Invention in F, bar 2): the bar should be dominant harmony and
sounds an implied 6/4, the C-A dyad "pounded out for three beats", with an unmotivated leap to a dissonant G. The
frozen row (CCOCNDXG, `4-4_1bar_bar_3v`, skeleton `I`) held the subject's tonic under countersubjects on degree 6 on
every beat: sixths the duet objective rewards, IV6/4 against the planned I. Nothing in the solve or the library's
choices read the skeleton's chord.

**The price.** An OFF-CHORD BEAT is a beat on which a countersubject sounds, struck there or held into it, a pitch
class outside the slot's chord; a note held, not struck, across a chord change that was a tone of the chord it came
from is a suspension and is excused for that beat. A first cut counted struck notes only, and the re-solve then held
the same 6 across beats 2 and 3 from a weak sixteenth. The price is lexicographic after the shadow
(`solve_class.LIBRARY_FAMILIES`; layered on S x CS2), never a veto.

**The choice (his word: "harmony first").** Among one subject's solved countersubjects the library keeps the fewest
off-chord beats FIRST, capability (the rung, grail quality, 12th/10th) only among those
(`subject_dcp_result_rank`, read off stored lines by `subject_dcp_off_chord`); the receipt's kept combinations and
the audition (the combination the composer plays) lead with the same count. A grail therefore yields to a harmonic
ordinary countersubject: CCOCNDXG's only grail sounded 2 off-chord beats while 7 of its 10 rivals sounded none.

**Applied so far:** CCOCNDXG alone, re-solved by `tools/dcp/dcp_resolve_subject.py` into CD25WB6L (CS1 E-F-E, B,
E-F-E, C: every beat a C-major tone; inverts at 8 and 10, rung ordinary). The rest of the library was solved and
chosen before this rule: a full re-sweep is owed.

Must-reject: `tests/counterpoint/law_off_chord_test.py` (publish 025's line, the held 6, a suspension held past its
beat; the priced solve sounds fewer on the same draws), `tests/subject_generator/subject_dcp_off_chord_test.py`, and
`tests/subject_dcp_search_test.py::check_harmony_leads_the_countersubject_choice`.
