# Design: the counterpoint solver's feasible set = the legal set

**Status:** Design, awaiting operator sign-off (2026-08-17). No code yet. Supersedes the
subject-rhythm-vocabulary work (mining/classifying/capping head durations, worktree
`s/dcp-archetypes`), which was treating a symptom of this fault.

**Operator ruling (2026-08-17):** *"the solver must output everything that is legal, with
durations as fractional relations. no restrictions on either voice. then we need tests to
ensure conformance."* And: the rules of `check_piece` are translated **verbatim** into
CP-SAT constraints.

**Responsibility:** the 2-voice subject+countersubject solver
(`src/subject_generator/solver.py` and the CS driver `countersubject_solve.py`) must
produce exactly the set of counterpoint-**legal** pairs — nothing legal excluded, nothing
illegal admitted — for a given harmonic frame and duration window. Taste (which legal pair
we pick) is a separate layer that never removes a legal pair from reach.

---

## 1. The fault this fixes

The solver is today **neither sound nor complete**. It is simultaneously over- and
under-constrained, and both directions are wrong for different reasons.

### 1.1 Over-constrained — it excludes legal solutions

These constraints correspond to **no** `check_piece` law; they are taste, architecture, or
performance shortcuts that carve legal pairs out of the feasible set:

- **Rhythm floors/density/caps.** `CS_MIN_NOTE_DURATION = 1/8`
  (`sg_constants_tables.py:137`, used as the CS rhythm floor at
  `countersubject_solve.py:73`) makes an all-16th CS **impossible** — the demonstrated
  fault: a running subject can be countered note-against-note, but the CS cannot even move
  at 16th speed. `_complementary_notes_per_bar` (`countersubject_scoring.py:61`) forces the
  CS *sparser* than the subject. `CS_RHYTHM_CANDIDATES_MAX`, `MAX_CS_FORT_ORDERINGS`,
  `CS_FEASIBLE_EARLY_EXIT`, the complementarity sort-used-as-gate, the closing-≥`1/4` filter
  (`countersubject_solve.py:91,93`), and the subject-side long-note-fraction gate
  (`kopfmotiv_evaluate.py:57`) all narrow the space by preference, not by law.
- **Melodic-taste bans dressed as hard constraints.** The adjacent-repeat ban `d[k]≠d[k+1]`
  and the oscillation ban `d[k]≠d[k+2]` (`solver_objective_figure.py:89,100`), the
  tonic-recurrence cap (`solver_degree_constraints.py:84`), the weak-beat step budget
  (`:60`), the contour lock (`solver_contour_span.py:27`), and the span/descent caps
  (`:45`) are all melodic preferences. None is a `check_piece` law. (The adjacent-repeat ban
  is also a mis-scoped stand-in for `literal_repeat`, which is a **whole-texture** cell
  repeated ≥3×, not a single-line same-degree adjacency.)

The engine's response to this over-constraint has been to bend the **subject** — forcing a
held note (the minim plague) into it so the deliberately-slower CS can find a consonance.
That is the whole minim saga, and it is backwards: the held notes belong wherever legality
puts them, and the CS is free to run.

### 1.2 Under-constrained — it admits illegal solutions

The CP-SAT model is **missing** eight laws the checker enforces, so the solver emits illegal
pairs that only a post-hoc realised gate (or nothing) catches:

| Missing law | fault | why it leaks |
|---|---|---|
| chord coverage | `chord_not_stated` (`piece_checker_harmony.py:59`) | solver never reads `slot.chord_pcs`; consonance is only against the other voice. **The largest gap — the source of the 20–30 errors in every composed piece.** |
| bass = root at arrivals | `unrooted_arrival` (`:96`) | solver never checks the lowest voice at structural onsets |
| register | `range` (`piece_checker_geometry.py:33`) | solver is in relative degree/pl space, no absolute MIDI |
| physical leap | `physical_leap` (`:70`) | same — `max_leap_diatonic` is a stylistic diatonic cap, not the physical ceiling |
| persistent voice crossing | `voice_crossing` (`piece_checker_crossing.py:24`) | not modelled |
| weak-beat exposed 2nd | `exposed_second` (`piece_checker_exposed_seconds.py:121`) | solver gates strong beats only |
| whole-texture repeat | `literal_repeat`, `bar_shape_repeat` (`piece_checker_repetition.py:33,83`) | not modelled |
| chromatic warrant | `unwarranted_chromatic`, `cross_relation` (`piece_checker_chromatic.py`) | solver is purely diatonic (vacuously satisfied today — see §7) |

And the two laws it *does* model — `parallel_perfect` (idx11/12) and `unprepared_dissonance`
(idx2) — are **degree-class (mod-7), strong-beat-sampled approximations**
(`solver_seam_parallel.py:22`, `cs_contributions_suspension.py:153`), blind to
sustain-masked and realised-octave verticals. The real law is only enforced *post-solve* by
`_cs_realised_clean` / `statement_pair_faults` calling `check_piece`
(`countersubject_realised_gate.py:63`, `generate.py:73`), which **reject** rather than guide
— so the solver still wastes its search on illegal regions and the accepted subset is not
the legal set.

**Consequence:** the feasible set is neither ⊆ legal (chord/root/etc. leak) nor ⊇ legal (the
carve-outs exclude). Making it *equal* the legal set requires deleting every §1.1 carve-out
**and** adding every §1.2 law as a real constraint.

---

## 2. The principle

> **Feasible set = legal set.** Legality is the only gate. Taste is a separate layer.

Three commitments follow:

1. **One rulebook.** Every CP-SAT hard constraint is a verbatim translation of a
   `check_piece` law and admits *exactly* what the checker permits — no stricter (or it
   excludes legal pairs), no looser (or it admits illegal ones). `check_piece` is the
   authority; the solver conforms to it, never the reverse.
2. **Durations are fractional relations.** The rhythm vocabulary is parametric and
   scale-free (§3); neither voice carries a floor, cap, or density rule.
3. **Selection is not constraint.** Everything in §1.1 that is a genuine musical preference
   (figure, contour, ascending/stepwise/leap bias, complementarity, tonic economy, interest)
   moves to a **scoring layer** that ranks the legal feasible set. The seed picks among the
   top by the existing gate-and-pick discipline (`subject_gate_and_pick.md`). A preference
   may reorder legal pairs; it may never remove one.

---

## 3. Duration model — fractional relations

The legal duration set is a pure function of two parameters:

```
legal_durations(longest, ratiospan):
    shortest = longest * ratiospan          # the grid unit = the shortest note
    return [k * shortest for k in 1 .. (longest / shortest)]
```

- `longest` — the longest legal note.
- `ratiospan` — the shortest note as a fraction of the longest.

For our subjects `(longest=1/4, ratiospan=1/4)` → shortest `1/16`, grid `1/16`, legal
`{1/16, 1/8, 3/16, 1/4}`. The dotted quaver `3/16` falls out naturally as 3× the grid; the
dotted semiquaver `3/32` is **off-grid** (it needs 1/32 resolution, finer than the shortest)
and is therefore absent — *at this window*. It would be legal at `(1/8, 1/4)` → `{1/32,
1/16, 3/32, 1/8}`. The exclusion is grid-relative, never intrinsic.

**Both voices draw from the same set with no further restriction.** Rhythm is a relation:
the two voices share a **combined onset lattice** (the union of their onsets on the grid),
and every counterpoint law is evaluated at the verticals this lattice produces. The same
counterpoint at 16th- or 8th-speed is one solution family; scale is not character.

This replaces `enumerate_rhythm_patterns` / `enumerate_km_rhythm_patterns` /
`CS_MIN_NOTE_DURATION` / `_complementary_notes_per_bar` / the ordering caps as the *legality*
source. (Rhythm enumeration may survive as a *selection* input — a way to prefer a
complementary CS — but not as a gate.)

---

## 4. The law translation

Each `check_piece` law becomes one of: a CP-SAT hard constraint (H), satisfied by
construction (C), or delegated to selection because it is not a law (S). The solver must
reason about **realised pitch class and register on the combined onset lattice** — the
central architectural change (§5), because most of these laws are about the *sounding*
vertical, not the abstract degree.

| Law | Kind | Translation |
|---|---|---|
| `chord_not_stated` | H | for each slot, every pc in `slot.chord_pcs` appears in ≥1 note sounding within the slot (across both voices). A coverage constraint over realised pcs. |
| `unrooted_arrival` | H | at each structural onset (start / key arrival / cadence), the lowest sounding pc = `slot.root_pc`. |
| `parallel_perfect` | H | on the **combined lattice**, no two consecutive common-offset verticals are both a perfect class {0,7} reached in similar motion — realised pcs + sustain, matching `find_pair_parallels`, not the mod-7 approximation. |
| `unprepared_dissonance` | H | every strong-beat vertical class ∉ {0,3,4,7,8,9} is treated (suspension / accented passing / appoggiatura down-step), with the `≥1/8` and pedal/arpeggiated-tritone exemptions verbatim. |
| `exposed_second` | H | no literal weak-beat vertical 2nd where a voice is leap-isolated. |
| `voice_crossing` | H | the lower-index voice not below the higher for ≥ half a bar (outside exempt spans). |
| `range` | H | every realised note within its voice register (concert MIDI). Requires register in the model. |
| `physical_leap` | H | consecutive melodic move ≤ the actuator's physical `max_leap` (semitones, not diatonic). |
| `literal_repeat` | H | no identical `(pitch,duration)` cell (≥2 pitches) ≥3× running. |
| `bar_shape_repeat` | H | lead-voice interval contour not unchanged (under transposition) for >2 bars. |
| `span_boundary` (R016) | C | the solve is per-span by construction; no note crosses a span end. |
| `unwarranted_chromatic`, `cross_relation` | C | a diatonic model produces no chromatics → vacuously legal (§7 for the chromatic-subject extension). |

Everything **not** in this table that the current solver enforces (§1.1) is **S** — it moves
to selection. Note `crossed_minor_second` is **not** a `check_piece` law (it lives in the
pair gate, `generate_statement_gate.py:96`); it becomes a selection preference or is dropped,
per operator ruling, not a hard constraint.

---

## 5. The architectural change: realised pitch on the combined lattice

Today the solver models **one line** in diatonic degree/pl space (`solver_spine.py:41`), and
the second voice enters only as `fixed_voices`. That representation cannot express the laws
in §4 that depend on the *sounding* vertical (parallels with sustain, chord coverage, root,
range, crossing). The redesign models **both voices together**:

- **Onset lattice.** Given each voice's durations (drawn from §3), the combined lattice is
  the union of onsets. Every law is evaluated at the verticals this lattice defines, with a
  note *sounding* from its onset until its next onset (sustain), so masked verticals are
  visible — matching the checker.
- **Realised pitch.** Each note carries degree + pl as now, but the model additionally
  derives its **pitch class** (`(root_pc + semitone(degree, mode)) mod 12`, an element
  constraint over `MAJOR/MINOR_SEMITONES`) and its **register** (octave from pl), so vertical
  interval class, chord membership, root, range, and crossing are all expressible.
- **Harmonic frame in the model.** `slot.chord_pcs` and `slot.root_pc` enter as data the
  coverage/root constraints read — the solver stops being harmony-blind.

This is the bulk of the build and the main risk (§8): the abstract single-line model is fast
*because* it is abstract.

---

## 6. Conformance tests (falsifiable, both directions)

The suite is the acceptance gate and the anti-regression contract. `check_*` names per
`pytest.ini`.

**Soundness — every output is legal.** Over a sample sweep of `(longest, ratiospan)`, both
modes, and a set of harmonic skeletons, solve and assert `check_piece` reports **zero**
faults of the modelled kinds on every emitted pair. Falsifier: a hand-seeded model missing
one constraint must produce a pair the checker faults (proving the test catches unsoundness).

**Completeness — no legal pair excluded.** For each known-legal fixture, pin its rhythm +
degrees into the model and assert the solve is **feasible**:

- **all-16ths subject × all-16ths CS** (note-against-note) — the canonical fixture; its
  impossibility today is the whole point.
- a running subject + a held CS; a held subject + a running CS (rhythm is free either way).
- real mined Bach pairs (`subject_mining.mine_pair`) — every clean 2-voice exposition the
  corpus offers must be feasible.

**Illegality — every illegal pair refused.** Pin fixtures that violate one law each and
assert **infeasible**: parallel fifths in similar motion; an unprepared strong-beat 2nd; a
slot whose chord pc never sounds; a structural arrival on an inverted chord; a persistent
voice crossing; an out-of-range note. Each is the falsifier for its constraint.

The soundness test makes the "one rulebook" claim checkable: if a solver output ever faults
`check_piece`, the translation diverged.

---

## 7. Resolved decisions (operator, 2026-08-17)

- **"Everything legal" — solution enumeration.** CP-SAT (OR-Tools) natively returns either
  one optimal solution or *all* feasible solutions (bounded when the set is large). Since the
  feasible set = the legal set, "output everything legal" is enumeration mode; no bespoke
  sampler is needed. The solver exposes both: **single-optimal** for a fast compose,
  **enumerate/bounded** for the DCP-style exhaustive search and for the §6 completeness
  proof. The selection layer ranks whatever is returned.
- **Chromatic subjects — deferred.** The model is diatonic now, so the chromatic laws
  (`unwarranted_chromatic`, `cross_relation`) are satisfied by construction. Secondary
  dominants / prepared mixture are a **later extension** (chromatic pitch in the model + the
  `_pitch_is_licit` warrant), explicitly out of this build's scope.
- **Invertibility — post-hoc, the DCP layer.** Invertible double counterpoint stays the DCP
  layer's certification (`subject_dcp_*`), NOT a CP-SAT constraint. This solver produces
  legal 2-voice counterpoint; the DCP layer selects the invertible subset as it does today.
- **Performance risk — accepted.** The realised-pitch, both-voices, harmony-aware model is
  heavier than today's abstract single line. Risk accepted; solve-time is measured during the
  build, not a blocker.
- **`range`/`physical_leap` context.** These need the concert-MIDI register and actuator
  `max_leap` threaded into the solve (today only at realisation) — an input-plumbing task
  inside the build, not an open question.

## 8. Code location — a fresh package `src/counterpoint/`

A paradigm change, not a tweak: today's core is a single abstract diatonic line
(`solver_spine.py`); the new one is two voices on the combined onset lattice in realised
pitch, harmony-aware. They do not coexist incrementally, so the new solver is a **fresh
package**, not an in-place edit of `subject_generator/solver*.py`.

- **Reuse, not duplicate.** It imports the shared theory/domain — harmony/scale tables
  (`MAJOR/MINOR_SEMITONES`, `KEY_PC`), the `check_piece` authority, `ResolvedBrief`, the
  slot/chord types — no forking.
- **The old path keeps composing** until the new solver passes its full §6 conformance suite;
  that suite is the swap gate.
- **One migration step at the end.** Rewire the pair-production call site
  (`subject_generator/generate.py`) to the new solver, then retire the old CP-SAT core
  (`solver.py`, `solver_*`, `cs_contributions_*`, `countersubject_solve.py`). The surrounding
  machinery — brief resolution, harmonic skeleton, kopfmotiv/gesture selection, DCP
  certification — stays and calls in.
- **M009/M008.** `counterpoint` names a technique, not a genre (M009-clean); the package is
  split into ≤80-SLOC modules from the start (M008).

---

## 9. Implementation order

**Operator ruling 2026-08-17: build the whole feasible=legal solver in ONE pass** (not
phased), against the §6 conformance suite from the first commit. The phased split below is
retained only as a description of the two separable halves, not the plan.

The two halves are separable and the first is what the demonstrated fault needs:

1. **Rhythm liberation + realised parallels/dissonance.** Parametric `(longest, ratiospan)`
   duration set (§3), both voices free, delete every §1.1 rhythm carve-out, and lift
   `parallel_perfect` + `unprepared_dissonance` from the mod-7 approximation to the realised
   law on the combined lattice (§5, partial — these two laws). Conformance: the all-16ths
   fixture passes; running subjects get a CS. This alone kills the running-CS impossibility
   and the minim plague.
2. **Complete the law set.** Add `chord_not_stated`, `unrooted_arrival`, `range`,
   `physical_leap`, `voice_crossing`, `exposed_second`, and the repeat laws (§4), and move
   every remaining §1.1 melodic-taste constraint into the selection layer. Full conformance.

Both phases hold the invariant that the feasible set only ever grows toward the legal set
(deletions) or shrinks toward it (added laws) — never past it.
