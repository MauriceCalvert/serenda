# Laws

Consolidated 2026-06-29 (audit + cleanup). IDs are stable: code references laws by
id, so kept laws keep their numbers and retired ids are mapped in the
**Revoked / Merged** appendix rather than reused. Every law is enforced by a
falsifiable checker where one is feasible (E007); a law without a feasible checker
is a named review-gate.

## Architecture

- **A001** If-chains forbidden, use declarative rules
- **A002** Same engine for all transforms
- **A003** Rules are data (YAML)
- **A004** Repeats are performance, not composition
- **A005** RNG in planner, determinism in executor
- **A006** Domain logic independent of infrastructure (ports/adapters)
- **A007** DRY
- **A008** Functional core, imperative shell. Generation is pure and deterministic; all file, render, MIDI, and other IO lives at the edges. A pure core is what makes ≤80-SLOC modules (M008), unit tests, and A005 determinism tractable.
- **A009** Layering is enforced by import direction. Dependencies point one way: the executor (renderers, checker) must not import the planner; infrastructure must not import domain. This operationalises A006 and is checked statically.
- **A010** `src/` is library code: no module under it may carry an `if __name__ == "__main__":` guard. CLI entry points live in `tools/`, which is outside the distribution on purpose. A module that is both a library and a program is pulled in two directions — the library half must stay cheaply importable, while the CLI half wants argv parsing, printing and file writes, i.e. an imperative shell inside the functional core (A008). It also forks invocation into two incompatible styles (`python -m pkg.mod` for modules inside `src/`, `python tools/x.py` for everything else), which is what the `sys.path` bootstraps existed to paper over. The fix is never to move a library file: keep the callable in `src/` and put the argv parsing in a `tools/` script that imports it. Checked by `check_a010.py`; what counts as a guard is defined once in `mainguard.py` and shared with L016, so the two laws cannot disagree about it.

## Design

- **D002** Constraints propagate upward
- **D003** Trace must debug without source
- **D004** Separate melodic approach from harmonic formula
- **D005** Compute patterns from budget, don't predefine variants
- **D006** Motifs must be asymmetric
- **D008** Generators construct correct output; nothing downstream repairs it. The renderer receives well-formed input and emits it as-is — never adjusting, transposing, re-computing, patching, or quantising the realised surface. Pairs with D010 (guards detect, generators prevent) and A008 (functional core). Specifically forbidden (the former X/L anti-patterns): post-realisation pitch adjustment (X001); iterative fix loops (X002); global key-signature tracking at the MIDI level (X003); separate bar-fix and sequence-fix passes (X004); a repetition counter that resets to 0 each phrase (X005); planning-time MIDI octave resolution — anchors that store resolved pitches (X006); quantisation — fix upstream, never quantise down (L012).
- **D010** Guards detect, generators prevent
- **D011** Voice-agnostic generation: no soprano/bass branching in generators — a voice is its role and its pair (vocabulary.md §4), not its register name.
- **D012** Guard scoping: parallel fifths/octaves are reported as errors (logged, added to the fault list; generation continues via substitution). Leading-tone resolution, dissonance preparation, and hidden-motion rules are cadence-scoped: required at authentic cadences, downgraded to warnings elsewhere. Never apply Fux-strict rules uniformly across all phrase positions.
- **D013** Parallel motion is checked at common offsets — the moments where both voices are simultaneously sounding — not at the attack points of either voice alone. When one voice sustains while the other attacks, they share an offset that is not an attack point of the sustaining voice. Checking at attacks misses these cases.
- **D014** No loose deferral. A finished spec or design document may not park an unresolved problem in a "Known Limitation" prose section with no resolution path: every parked limitation carries an explicit escalation reference (a law, a finding, or a roadmap item). Gaps identified in the course of reaching a design decision — e.g. stating what the goal requires that the chosen approach does not address (CLAUDE.md, Designing) — are analysis, not deferral, and are permitted.
- **D015** Aborting is permitted only when the program has become unstable (assertion failure, unrecoverable state). A counterpoint error such as a parallel fifth is an error: it is logged and added to the fault list; generation continues. Aborting on a musical fault is wrong -- it prevents the full output from being generated for diagnosis. (Config-time infeasibility is different — that throws at source, see L021.)
- **D016** Only a few big knobs. Generation is steered by a small number of orthogonal knobs that each change generation *strategy* and carry a clear musical meaning. Proliferation of small weight-knobs (the former sg_tunables sprawl) is forbidden: a knob that merely nudges a cost weight is not a knob.
- **D017** Interior cadences — the only hard close is the final one (operator ruling 2026-07-10, promoting the no-interior-cadences ruling to law). Interior cadences are inserted **only where idiomatic or called for** — chiefly to mark a modulation to a new key area — never as a routine phrase-stamp. Every interior cadence must be **light: barely audible and not breaking the flow** — no heavy cadential tells (the strength-5, final-only decoration menu: cadential-trill, hemiola), the arrival elided or covered so the running surface spins on; only the FINAL cadence closes hard. A **continuous genre** (the Telemann fantaisie, the chaconne/ground, the circle-of-fifths tour) carries interior cadences only where idiomatic — typically none — modulating through passing modulations rather than punctuating; any that appear stay light and elided. This constrains, not revokes, the OD-2/OD-B interior-cadence budget (constants_form.py `CADENCE_BUDGET_BARS_PER`): the budget still caps survivors, but a genre that calls for none gets none and every survivor stays light. Enforcement (E007): the decoration taper — interior cadences never draw the strength-5 tells — is the falsifiable checker; the "only where idiomatic" judgement is a named review-gate. The former per-genre `continuous_flow` zero-count framing is superseded by axes.md §7. **Final-cadence TYPE (operator ruling 2026-07-21):** the final close may be **any distinctly audible cadence** — a PAC, but equally an IAC, a Phrygian half-close, or another genuine cadential arrival — not necessarily a PAC; **decorations around the final cadence are permitted** (as Bach uses them — the strength-5 final-only menu above). This relaxes the former FormalPlan `LastCadenceIsPAC` invariant to `LastCadenceIsAudible` (`plan_invariants.validate_cadence_invariants`, mirrored in `validation/formal_plan.als`): the piece must still close with a genuine cadence at the last bar (falsifiable — an absent or unknown-type final is rejected), but the type is free.

## Process & Verification

- **E001** Full end-to-end design before code. Interfaces, data flow, and contracts are designed and frozen up front. Generative *heuristics* (the musical knobs of D016) are tuned by ear inside those fixed interfaces — you cannot pre-spec "nice"; you can pre-spec the pipes it flows through.
- **E002** All interfaces are defined before implementation. An interface change is a deliberate, documented event: the design document is updated in the same commit as the change.
- **E003** Tests and their acceptance criteria are specced before the code they test. Technical acceptance is exact (bytes, faults, determinism, structural invariants); musical acceptance criteria are necessarily proxies (no parallel fifths, arch present, cadence lands, in-idiom interval range) — the operator's ear remains the final gate.
- **E004** Every unit of generation ships at least four tests: positive and negative technical, positive and negative musical. The negative-musical test must reject a musically-bad fixture (a drone, a directionless walk, a palindrome) — operationalising "bad music" into a checkable property.
- **E005** Coverage is branch coverage plus mutation, not line coverage. A test must fail when the code it covers is deliberately broken (cf. the one-byte-mutation guard). Aim high; a green suite that survives mutation proves nothing.
- **E006** WCGW + mitigation analysis precedes writing, scaled to blast radius: a full pre-mortem for a module or interface; a one-line risk note for a trivial helper. Ritual box-ticking is not the goal — surfacing real failure modes is.
- **E007** Laws are enforced by falsifiable checkers. Where a cheap checker is feasible (structural/lint laws), it is wired into pre-commit; a checker that has never rejected a fixture proves nothing, so every checker ships with a fixture it rejects (the former "validators must be falsifiable" rule, promoted). A law with no feasible automated checker is a named review-gate, not an unchecked hope.
- **E008** No comparison with past output; acceptance is fresh (operator ruling 2026-07-13). A change is never accepted or rejected by comparing its output to a previous version's: no byte-identity checks, no golden files, no "byte-unchanged" guards, no diffing a render against an earlier one. **What was great yesterday can be poor today**, and a change that moves an old output is not thereby wrong. Each render is judged in isolation, on its own merits, by the operator's ear (the sole quality oracle) after Bob's technical read. This does **not** touch A005 within-run determinism (same seed → identical bytes *this* render) — that is reproducibility, not comparison-with-past. Codifies the permanently-removed byte-identity/golden guard (never re-added). A named review-gate.
- **E009** Test at the gate, not as you go (operator ruling 2026-07-13). Test runs happen **before an audition or before a commit** — never incrementally between edits while building. Tests are still *written* alongside the code they cover (E003/E004); the suite is *run* only at the audition/commit boundary, and only targeted tests are ever run (never the full suite mid-flight). The one exception is a proof obligation a design names as a precondition for a specific render (e.g. a seat-safety fixture that must pass before the first render) — it runs before that render, which is itself a gate. A named review-gate.

## Language

- **L001** Try blocks are forbidden unless **justified** (operator ruling 2026-08-02; the law previously read "Try blocks forbidden", full stop). Fix at source, assert preconditions, and let unrecoverable state propagate (D015). A justification names why no non-try route exists — typically because the underlying API signals only by raising: `graphlib` reports a dependency cycle exclusively via `CycleError`, so catching it is how that library is *designed* to be read. Convenience, defensive padding and quieting a failure are **not** justifications, and a `try` that degrades output rather than throwing is L021's forbidden fallback and stays forbidden. Enforcement splits per E007: the checker rejects an **unjustified** try block, and a justified one carries `# lawcheck: L001 <reason>` as a trailing comment on its own `try:` line, so the justification is written where it is reviewed and greppable. Whether the justification HOLDS is a **named review-gate** — no checker can judge it, and pretending otherwise would launder a judgement into a fact.
- **L002** Magic numbers forbidden; use named constants at minimal scope by reach (operator ruling 2026-06-24): a constant used across modules or carrying normative force lives in `common/constants.py`; a constant used by a single module is module-private; a constant used by a single function is local to it. Never inline a magic number; never duplicate a constant across files.
- **L003** Compass is a soft hint at planning time — generators do not hard-reject pitches on compass — but a **hard physical bound at realisation**: an out-of-compass pitch is excluded outright (R014 Tier 1, born-in-compass). No proximity / "nearest pitch" inference at any layer (see L025).
- **L004** Voice crossing allowed only if intentional (e.g. invertible counterpoint)
- **L005** Duration arithmetic forbidden, use music_math
- **L006** Durations must be in VALID_DURATIONS
- **L007** Natural minor for melody under tonic and pre-dominant function. Raised 6/7 exactly where the HarmonicGrid declares a functioning dominant (amended 2026-06-11, v1_2_plan OD-1/B2; previously "cadential only"). Melodic convention inside dominant spans: chord-required raises always; the 6th raised only when ascending into the raised 7th; natural 6/7 in descent — never an augmented second.
- **L008** Tonal targets = harmonic functions, not scale selection
- **L009** Tonal targets = functions not modulations, use home_key
- **L010** Chromatic inflection is legal exactly where the HarmonicGrid declares a function whose chord requires it: cadence dominants, dominant preparation, secondary dominants (the leading tone of a tonicised degree, both modes), and fifth-resolving dominants (amended 2026-06-11, v1_2_plan OD-1/B2; previously "cadential context only"). **Figural amendment (2026-06-22, prelude_probe.md §5.2):** a chromatic tone is ALSO legal as figuration — a *brief* note (≤ FIGURAL_CHROMATIC_MAX_DURATION) that steps by a semitone to a harmonically-licit pitch in the adjacent same-voice note (a chromatic passing tone or chromatic neighbour). A sustained chromatic note is a harmonic member, not figuration, and still needs the grid warrant. A chromatic tone with neither warrant is a hard fault (unwarranted_chromatic, piece_checker). A sequence-interior minor v that resolves nowhere is not a functioning dominant and stays natural.
- **L011** While loops need guards and max_iterations
- **L013** MIDI gate time 95%
- **L014** Clone before modify, never mutate parameters
- **L015** NamedTuple/dataclass, not tuples
- **L016** Logging only, no print
- **L017** Single source of truth, inherit not repeat
- **L018** `__init__.py` must be empty (no re-exports), EXCEPT a package may expose its A003 registry / dispatch table from `__init__.py` (e.g. `composition_model` MODELS + `get_model`). No other re-exports.
- **L019** ASCII only, no UTF8 symbols
- **L020** All arguments passed by keyword, no positional calls
- **L021** No silent or degrading fallback. When brief/YAML config makes something infeasible, **throw at source** with a message naming what failed, why, and the fix (sarcastic-but-kind is fine). A degrading fallback path — silently producing worse output to avoid failure — is forbidden; fix feasibility at source. This does **not** forbid the R014 voice-leading relaxation hierarchy, which is the sanctioned, logged resolution of voice-leading conflicts during generation, not a quality fallback. (Absorbs the former "brief fallback warning"; the new no-fallback law.)
- **L022** All dataclasses must use frozen=True. Mutable state is permitted only in local function variables, never in objects shared across call boundaries.
- **L025** Octave must be explicit. Every MIDI pitch is computed from an explicit (degree, octave, key, raise_degree_7) tuple via `music_math.degree_and_octave_to_midi`. No function may infer a MIDI octave from proximity, register bounds, prior pitch, or any contextual guess. The caller owns the octave; the function returns one deterministic result or asserts. `place_near` and all semantic equivalents are forbidden. A pitch is either exactly correct or wrong; there is no such thing as the nearest correct pitch.
- **L026** Accidental spelling (operator ruling 2026-07-08). The engine's INTERNAL default spelling is sharp (`D#`, never `Eb`) — one canonical choice keeps internal reasoning unambiguous. ENGRAVED output is enharmonic, decided by musical context (`D♯` for a raised degree, `E♭` for a lowered one; flat keys spell with flats — `output/spelling.py`). Human-facing output and documents use the Unicode accidentals ♯ (U+266F), ♭ (U+266D), ♮ (U+266E); code stays ASCII (L019) and produces a glyph from its code point (U+266F) via a unicode escape, never the literal ♯ in source. The ASCII-in-code half is checked by L019/lawcheck; the enharmonic-output half is a named review-gate (E007). See definitions.md §9.
- **L027** No courtesy accidentals (operator ruling 2026-07-10). Engraved output carries NO cautionary/courtesy accidentals: a note prints an accidental only where the pitch genuinely requires one (a required glyph), never a parenthesised cautionary. `LayoutConfig.courtesy_on` defaults False and the production path never turns it on; the courtesy sub-pass (`output/courtesy.py`) survives only as the reject fixture the checker must catch. Enforced by `output/layout_check_rules.check_no_courtesy` (rejects any `LayoutTag.courtesy`).
- **L028** No arithmetic across disjoint musical units (operator ruling 2026-08-05, R1 of `planner_authority.md`). The five units are *number of notes · time · metre · tempo · note density*, and a musical quantity of one unit may not be derived from another. Three FAMILIES of construction are forbidden outright: a multiplicative or modular combination of two different units; a modulus on a bar or slot index, or by a literal period, used to select a musical value; and a musical quantity scaled by, or interpolated over, a fraction of a total. Coordinate conversions between two quantities of the SAME unit (`onset // bar_length`, `bar_length / min_duration`) and dimensionless conversion factors (`TICKS_PER_QUARTER`, `Fraction(n, d) * 4`) are not combinations and are legal, as are pitch-class and diatonic-degree wraps, which are identities rather than clocks. The one sanctioned unit crossing is R2's own: the planner converts its planned note density into a note count at exactly one site, which declares itself. Enforced by `workflow/tools/lawcheck/check_l028.py` (nine rules over the three families) against the unit registry `data/lawcheck/r1_units.yaml`; a legitimate site declares itself with a `# lawcheck: L028 <reason>` comment on **any line of the offending expression**, the L001 convention widened to a multi-line expression. Whether the registry classifies a name CORRECTLY is a named review-gate — no checker can judge it (E007).

## Scope

- **S001** Generators produce score notation only. Performance shaping — humanisation and render-mix — is render-time, after the engraving boundary, and is the **sole sanctioned home for render-time RNG** (the A005 exception, operator ruling 2026-06-22). The engraved score (`.note`) stays byte-reproducible per seed; performance shaping sits past it.

## Variation

- **V001** Generators vary via phrase_index, bar_idx, and segment offsets (subsumes the former D009 "must use phrase_index"). Variation is parameterised by position, never carried in hidden mutable state.

## Constraint Relaxation

- **R014** When voice-leading constraints conflict, relax in this priority order (highest = never relax; lowest = relax first):
  1. Hard invariants: range and duration — never relaxed
  2. Voice crossing — never relaxed (except intentional invertible counterpoint, L004)
  3. Parallel perfect intervals — last resort; accept only when all softer constraints have been tried
  4. Cross-relations — relax before accepting parallels
  5. Cross-bar repetition — relax before cross-relations
  6. Ugly melodic intervals (augmented, diminished leaps) — relax before cross-bar repetition
  6.5. Hidden fifth or octave (same-direction motion into a perfect interval) — relax before ugly melodic intervals; more severe than a consecutive leap but less severe than an open parallel
  7. Consecutive same-direction leaps — relax before hidden fifths
  8. Step recovery after leap — first to relax
  This hierarchy governs all constraint-resolution code (substitution, fallback, cost weighting). It must be configurable data, not embedded if-chains (A001). Relaxing within this hierarchy is sanctioned and logged — it is not a forbidden "fallback" (L021).
- **R015** Passing dissonances must be approached by step and left by step. A dissonance that is leapt to or leapt away from is a fault. This applies to all passing tones, neighbour tones, and suspensions. Suspensions resolve downward by step. No exception. This law applies to dissonant passing tones, neighbour tones, and suspensions only. Consonant leaps in subject, CS, and fragment degrees are governed by R014. Pedal exemption (amended 2026-06-11, v1_3_plan item 10): over a pedal point — a single pitch sounding continuously, held or re-struck without interruption, for at least one full bar — dissonance is assessed among the voices ABOVE the pedal; intervals against the pedal itself are exempt. The voices above the pedal still answer for their own melodic conduct. Severity follows D012's tiers: R015 violations are errors inside cadence bars and warnings elsewhere (piece_checker PieceFault.severity; the criterion-2 gate counts errors only).
- **R016** Time-window contract: every renderer must truncate any note whose onset + duration would extend beyond the span's end boundary. Truncation is `duration = end_offset - onset`. A note whose onset falls on or after `end_offset` is dropped entirely. This invariant is asserted before returning from any renderer function.

## Modularity

- **M001** Parameter & dataclass discipline (consolidates the former M001–M005):
  (a) bundle 3+ optional params that travel together through 2+ call layers into a frozen dataclass;
  (b) function signatures take at most 10 params — bundle related groups into a context dataclass when exceeded;
  (c) pass the source object, not its extracted fields, when the callee has access to both;
  (d) frozen dataclasses with >15 fields decompose into named sub-objects;
  (e) when the same extraction pattern appears at 3+ call sites, promote it to a method on the source object.
- **M006** Source filenames created after 2026-06-29 must be unique across the entire project (not retroactive; existing duplicates are grandfathered). Use descriptive suffixes (entry_renderer.py, entry_planner.py), not generic names (renderer.py). `__init__.py` is exempt.
- **M007** YAML data files should stay navigable: split a file into a subdirectory (one file per logical group) when it grows past ~200 lines or when it mixes unrelated groups. (Relaxed 2026-06-29 from the former hard 50-line cap.)
- **M008** Module and function size. A module created after 2026-06-29 must not exceed **80 SLOC**, and no function may exceed **30 SLOC** — no exceptions. SLOC = logical statements, excluding blank lines, comments, docstrings, and import lines. **Not retroactive**: existing modules are exempt until rewritten as new modules. **Test code is exempt entirely** (operator ruling 2026-08-06): a module whose first path segment is `tests`, or whose filename ends `_test.py`, is not size-checked at either cap. Size forces cohesion in code that must be read and changed as a whole; a test module is a flat list of independent fixtures, so cutting it at a statement count moves fixtures away from the thing they test and buys nothing. Only M008 steps back — **every other law still governs test code**. Size is a forcing function for cohesion, but it does not replace the anti-duplication/anti-coupling laws (A007, A009) — a small module with forked logic still violates them.

## Revoked / Merged / Superseded

Retired ids are recorded here (not reused) so code comments that still cite them resolve:

- **D001** — abandoned, deleted.
- **D007** — reserved, deleted.
- **D009** — merged into **V001** (generators vary via phrase_index/bar_idx/segment).
- **L012** (quantisation forbidden) — merged into **D008** (fix upstream, never quantise down).
- **L024** — revoked by **L025** (proximity-based octave selection was the root cause of a class of silent pitch bugs; replaced by explicit octave).
- **M002, M003, M004, M005** — merged into **M001** (parameter & dataclass discipline).
- **S-** none.
- **V002** (tremolo max 6 notes) — deleted 2026-06-29: tremolo is not generated and the law was never enforced.
- **X001, X002, X003, X004, X005, X006** — merged into **D008** (generators construct correct output; nothing downstream repairs it).
