# Laws

## Architecture

- **A001** If-chains forbidden, use declarative rules
- **A002** Same engine for all transforms
- **A003** Rules are data (YAML)
- **A004** Repeats are performance, not composition
- **A005** RNG in planner, determinism in executor
- **A006** Domain logic independent of infrastructure (ports/adapters)
- **A007** DRY

## Design

- **D001** *(abandoned -- deleted)*
- **D002** Constraints propagate upward
- **D003** Trace must debug without source
- **D004** Separate melodic approach from harmonic formula
- **D005** Compute patterns from budget, don't predefine variants
- **D006** Motifs must be asymmetric
- **D007** *(reserved — deleted)*
- **D008** No downstream fixes
- **D009** Generators must use phrase_index
- **D010** Guards detect, generators prevent
- **D011** Voice-agnostic generation: no soprano/bass branching in generators. A voice is defined by its role and its pair, not its register name
- **D012** Guard scoping: parallel fifths/octaves are reported as errors (logged, added to the fault list; generation continues via substitution). Leading-tone resolution, dissonance preparation, and hidden-motion rules are cadence-scoped: required at authentic cadences, downgraded to warnings elsewhere. Never apply Fux-strict rules uniformly across all phrase positions.
- **D013** Parallel motion is checked at common offsets — the moments where both voices are simultaneously sounding — not at the attack points of either voice alone. When one voice sustains while the other attacks, they share an offset that is not an attack point of the sustaining voice. Checking at attacks misses these cases.
- **D014** "Known Limitation" sections are forbidden in all documents, including specs, design documents, and task briefs. Every identified limitation is either resolved before that document is considered complete, or escalated to a law or roadmap item that mandates resolution. Deferral without a binding resolution path is not permitted.
- **D015** Aborting is permitted only when the program has become unstable (assertion failure, unrecoverable state). A counterpoint error such as a parallel fifth is an error: it is logged and added to the fault list; generation continues. Aborting on a musical fault is wrong -- it prevents the full output from being generated for diagnosis.

## Language

- **L001** Try blocks forbidden
- **L002** Magic numbers forbidden, use constants
- **L003** Hard range constraints forbidden, soft hints only
- **L004** Voice crossing allowed only if intentional (e.g. invertible counterpoint)
- **L005** Duration arithmetic forbidden, use music_math
- **L006** Durations must be in VALID_DURATIONS
- **L007** Natural minor for melody under tonic and pre-dominant function. Raised 6/7 exactly where the HarmonicGrid declares a functioning dominant (amended 2026-06-11, v1_2_plan OD-1/B2; previously "cadential only"). Melodic convention inside dominant spans: chord-required raises always; the 6th raised only when ascending into the raised 7th; natural 6/7 in descent — never an augmented second.
- **L008** Tonal targets = harmonic functions, not scale selection
- **L009** Tonal targets = functions not modulations, use home_key
- **L010** Chromatic inflection is legal exactly where the HarmonicGrid declares a function whose chord requires it: cadence dominants, dominant preparation, secondary dominants (the leading tone of a tonicised degree, both modes), and fifth-resolving dominants (amended 2026-06-11, v1_2_plan OD-1/B2; previously "cadential context only"). **Figural amendment (2026-06-22, prelude_probe.md §5.2):** a chromatic tone is ALSO legal as figuration — a *brief* note (≤ FIGURAL_CHROMATIC_MAX_DURATION) that steps by a semitone to a harmonically-licit pitch in the adjacent same-voice note (a chromatic passing tone or chromatic neighbour). A sustained chromatic note is a harmonic member, not figuration, and still needs the grid warrant. A chromatic tone with neither warrant is a hard fault (unwarranted_chromatic, piece_checker). A sequence-interior minor v that resolves nowhere is not a functioning dominant and stays natural.
- **L011** While loops need guards and max_iterations
- **L012** Quantization forbidden, fix upstream
- **L013** MIDI gate time 95%
- **L014** Clone before modify, never mutate parameters
- **L015** NamedTuple/dataclass, not tuples
- **L016** Logging only, no print
- **L017** Single source of truth, inherit not repeat
- **L018** __init__.py must be empty, no re-exports
- **L019** ASCII only, no UTF8 symbols
- **L020** All arguments passed by keyword, no positional calls
- **L021** Brief fallback warning: when YAML/brief config makes something impossible, show warning (sarcastic but kind: what_failed, why, suggestion). Algorithmic fallbacks are normal runtime and do not use this.
- **L022** All dataclasses must use frozen=True. Mutable state is permitted only in local function variables, never in objects shared across call boundaries.
- **L024** *(revoked by L025)* Previously required octave resolution to be deferred to render time using prior-note proximity. Revoked: proximity-based octave selection is the root cause of a class of silent pitch bugs. Replaced by L025.

- **L025** Octave must be explicit. Every MIDI pitch is computed from an explicit (degree, octave, key, raise_degree_7) tuple via `music_math.degree_and_octave_to_midi`. No function may infer a MIDI octave from proximity, register bounds, prior pitch, or any contextual guess. The caller owns the octave; the function returns one deterministic result or asserts. `place_near` and all semantic equivalents are forbidden. A pitch is either exactly correct or wrong; there is no such thing as the nearest correct pitch.

## Scope

- **S001** Performance practice out of scope; score notation only

## Variation

- **V001** Generators vary via phrase_index, bar_idx, segment offsets
- **V002** Tremolo max 6 notes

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
  This hierarchy governs all constraint-resolution code (substitution, fallback, cost weighting). It must be configurable data, not embedded if-chains (A001).

- **R015** Passing dissonances must be approached by step and left by step. A dissonance that is leapt to or leapt away from is a fault. This applies to all passing tones, neighbour tones, and suspensions. Suspensions resolve downward by step. No exception. This law applies to dissonant passing tones, neighbour tones, and suspensions only. Consonant leaps in subject, CS, and fragment degrees are governed by R014. Pedal exemption (amended 2026-06-11, v1_3_plan item 10): over a pedal point — a single pitch sounding continuously, held or re-struck without interruption, for at least one full bar — dissonance is assessed among the voices ABOVE the pedal; intervals against the pedal itself are exempt. The voices above the pedal still answer for their own melodic conduct. Severity follows D012's tiers: R015 violations are errors inside cadence bars and warnings elsewhere (piece_checker PieceFault.severity; the criterion-2 gate counts errors only).

- **R016** Time-window contract: every renderer must truncate any note whose onset + duration would extend beyond the section's end boundary. Truncation is `duration = end_offset - onset`. A note whose onset falls on or after `end_offset` is dropped entirely. This invariant is asserted before returning from any renderer function.

## Anti-patterns

- **X001** Anti: post-realization pitch adjustment
- **X002** Anti: iterative fix loops
- **X003** Anti: global signature tracking at MIDI level
- **X004** Anti: separate bar-fix and sequence-fix passes
- **X005** Anti: rep counter starting at 0 each phrase
- **X006** Anti: planning-time MIDI octave resolution. Anchors that store resolved MIDI pitches force octave choices without knowledge of the preceding note, producing anchors the renderer cannot context-match and that generate bad figuration.

## Modularity

- **M001** Bundle 3+ optional params that travel together through 2+ call layers into a frozen dataclass
- **M002** Function signatures max 10 params; bundle related groups into a context dataclass when exceeded
- **M003** Pass the source object, not its extracted fields, when the callee has access to both
- **M004** Frozen dataclasses with >15 fields must decompose into named sub-objects
- **M005** When the same extraction pattern appears at 3+ call sites, promote to a method on the source object
- **M006** Filenames must be unique across the entire project. No two source files may share the same name regardless of directory. Use descriptive suffixes (entry_renderer.py, entry_planner.py) not generic names (renderer.py).
- **M007** YAML data files must not exceed 50 lines. If a file grows beyond this, split it into a subdirectory with one file per logical group.
