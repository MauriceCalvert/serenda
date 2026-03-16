# TODO

Conductor reads at chat start.

## Current state

Design and specs complete. Laws-to-module mapping complete (validation/laws_to_modules.md).
All gaps from the mapping resolved. Interface contract gaps (19) identified in
validation/interface_contracts.md — all HARD and INCON gaps now resolved in the
spec files (verified 2026-03-11). MISS gaps are all recorded in domain.md invariants.

Spike rerun 2026-03-11 against all three subjects (subject09, subject17, subject19).
All pass. Code in `src/` is now consistent with the spec fixes that had been recorded
in the markdown specs but not yet propagated: Note.degree, EntrySpec.entry_bars,
EpisodeSpec.register, FormalPlan.coverage_validated, CS voice derivation from
register keys, verify_consonance using pair.skeleton directly, end_offset formula,
degree field threaded through _build_notes and apply_treatment.

subject_checker.md spec written and revised 2026-03-12. Initial draft used
pitch-class interval arithmetic (folded into [0,6]), which conflated octave with
unison and fourth with fifth. Revised to use actual MIDI pitches via fixed reference
registers (CHECKER_LEAD_REGISTER, CHECKER_CS_REGISTER), with interval_st storing
the raw MIDI semitone distance and perfect-interval detection via interval_st % 12
in {0, 7}. ParallelFault.interval_st is unambiguous: 12 = octave, 7 or 19 = fifth.
Direction determined from MIDI comparison, not degree arithmetic.

Checker executed against all three subjects across all keys and all stretto offsets
(2026-03-12). Results:

subject09 — 42 faults total.
  Statement: clean in all keys.
  Inversion: faulty in every key (2–3 faults per key, all parallel octaves, beats 4–7).
  Stretto offset=1/4: clean in all keys.
  Stretto offset=1/2: faulty in most keys (parallel octaves, beats 6–7).
  Usable combinations: statement (any key) + stretto offset=1/4 (any key).
  Inversion must be avoided entirely with this subject/CS pair.

subject17 — 13 faults total.
  Statement: clean in all keys.
  Inversion: clean in 9 of 11 keys; faulty only in Am (beat 2, parallel fifth)
    and Bm (beat 2, parallel fifth).
  Stretto offset=1/4: clean in all keys.
  Stretto offset=1/2: clean in 9 of 11 keys; faulty in D and Dm (beat 6, parallel octave).
  Stretto offset=3/4: faulty in 8 of 11 keys (beat 8, parallel fifth or octave);
    clean only in C, Bm, and... wait, C is clean, Bm is clean.
  Best subject of the three. Inversion and the two shorter stretto offsets are
  broadly usable.

subject19 — 31 faults total.
  Statement: clean in all keys.
  Inversion: clean only in E and Em; faulty in 9 of 11 keys (beat 8, parallel fifth).
  Stretto offset=1/2 (only offset available): faulty in every key except E and Em
    (2–3 faults per key, parallel octaves and fifths).
  Severely constrained: usable only as statement, or with inversion/stretto in E or Em.
  The single stretto offset in the YAML was rated 0.73 quality and is almost
  universally faulty. Subject19 needs either a new CS or a new stretto offset.

---

## Now

Subject Generator T1–T8 complete (all 106 tests pass). `subject_writer.py`
runs and produces MIDI+note output. See `docs/subject_plan.md`.

### Bugs fixed this session (2026-03-16)

1. **YAML encoding:** `brief_resolver.py` opened affect files with
   `encoding="ascii"` — changed to `utf-8`.

2. **Relaxation loop structure:** the outer loop advanced the relaxation
   step on every single Layer 5 failure instead of trying 200 random
   draws at each level. Restructured: outer loop over relaxation levels,
   inner loop over `MAX_LAYER2_RETRIES` attempts.

3. **Three-resolution conflation (root cause of generation failures):**
   the code used harmonic-rhythm slots for three independent resolutions:
   harmonic (chord-change frequency), metrical (strong-beat positions),
   and melodic (note density). With `harmonic_rhythm=bar`, this produced
   1 whole note per bar. Stretto structurally impossible.
   Fix: added `rhythm_density` field to `ResolvedBrief` (propagated from
   affect YAML); `DENSITY_BASE_DURATION` constant; note counts now
   computed from density, not from harmonic slots. Layer 2 iterates
   metrical strong beats (from metre). Layer 4 maps sparse anchors onto
   the dense note grid.

4. **Layer 5 Check A consonance predicate:** used `_is_consonant_at_all_distances`
   which tested each degree against the tonic — rejected all V chord tones
   at distance 7. Changed to `_has_consonant_pair` (same predicate as Layer 2):
   checks whether the degree forms a safe interval with any chord tone.

5. **Relaxation step 0 no-op:** when `harmonic_rhythm` was already `bar`,
   step 0 coarsened `bar`→`bar`, wasting 200 attempts. Now falls through
   to step 1.

6. **Leap crossing inside Layer 5:** `detect_answer_type` raised
   `ValueError` on leap crossings inside `verify_stretto_and_inversion`,
   before the `_has_leap_crossing` guard in `generate()`. Added
   `_has_leap_crossing` pre-check in Layer 5 (L001-compliant, no try block).

### Architectural problem identified: anchor-then-fill is wrong

The generator now runs and produces output, but all subjects exhibit
pervasive neighbour-tone oscillation. Root cause: the five-layer model
generates isolated strong-beat degrees (Layer 2), a rhythm grid (Layer 3),
then connects the dots with stepwise passing tones (Layer 4). With
`rhythm_density=dense` (16 notes/bar) and 2 anchors/bar, Layer 4 fills
7 gaps between each anchor pair using only steps — producing A-B-A-B-A-B-A
oscillation whenever the anchors are close.

The fundamental issue: baroque melody is built from **figures** (cells),
not from anchors connected by passing tones. The Kopfmotiv is a melodic
cell; the Fortspinnung develops it (transposes, sequences, inverts
fragments). Strong-beat degrees are emergent from the figures, not the
other way round.

Additionally:
- `interval_vocabulary` (step_bias, ascending_bias, max_leap_semitones)
  is never read by any layer.
- `contour` (arch, ascending, descending) is never read.
- No motivic continuity between Kopfmotiv and Fortspinnung.
- `rhythm_density=dense` in Freude affect is wrong for inventions
  (should be `moderate` = quavers, not semiquavers).

**Canonical fix:** replace Layers 2+4 with a figure-placement layer.
1. Kopfmotiv generated as a complete melodic figure using
   `interval_vocabulary` and `contour` — not as isolated chord-tone
   anchors. Consonance at strong beats verified after generation.
2. Fortspinnung generated by placing and varying the Kopfmotiv cell
   (transposition, inversion, truncation) against the harmonic skeleton.
3. Kadenz uses directed cadential approach pattern.
4. Layer 4 (`fill_weak_beats`) and `select_strong_beat_degrees`
   disappear — figures ARE the notes.
5. `kopfmotiv_from_template` (stretto=required path) is the starting
   point for the new Kopfmotiv generator.

This requires: rewrite of §21 layer model in architecture doc, new spec
for figure-placement logic, update of subject_generator.md Layers 2 and 4,
and data fix for Freude affect (`rhythm_density: moderate`).

**Next step:** write the revised §21 and the figure-placement spec before
any code changes.

**Also still pending (deferred from pre-global-planner phase):**
- G8 in `episode_planner.md`: `imitation_offset_for` threshold wrong; fix
  condition and test assertions before episode renderer is implemented.
- F2 in `episode_renderer.md` step 3: index `spec.octaves[voice]` by
  fragment position `j`, not bar loop variable `i`.
- F3 in `cadence_renderer.md`: document that template durations are
  fraction-of-bar; multiply by `bar_length` at render time.
- Stub codebase (every function body `raise NotImplementedError`) and
  structural test suite — deferred until global planner design is settled,
  since the planner may add new modules.

Two test stubs must be included in the first test file written:

**test_init_empty (L018):** Assert that `src/__init__.py` contains no
importable names. Implementation: `import src; assert dir(src) == []` or
equivalent — check that `__all__` is absent and no names are exported.

**test_filenames_unique (M006):** Assert that no two `.py` files under
`src/` share the same basename. Implementation: glob `src/**/*.py`,
collect `Path(p).name` for each, assert `len(names) == len(set(names))`.

---

## Roadmap

**Subject authoring tool:** Write a standalone script in `tools/` that
loads a subject YAML, runs check_pair across CANONICAL_KEYS, and prints
the validity table to the console (treatment, key, stretto_offset →
clean / FAULT with beat and interval). Run this whenever a subject is
written or modified. The table must not be stored in the YAML — the
degree sequences are the single source of truth (L017); the validity
map is derived.

**Subject generator:** When a subject generator is implemented, it must
integrate subject_checker before accepting any generated subject into the
library. A subject whose EntryValidityMap shows faults for all viable
(treatment, key) combinations for any treatment the skeleton planner
requires must be rejected at generation time, not at planning time.

**Subject09 CS revision:** Inversion is faulty in every key with the
current CS. If inversion entries are required, the CS must be rewritten.
Stretto offset=1/4 is safe; offset=1/2 should be removed from the YAML
or downgraded to quality 0 to prevent the skeleton planner from
scheduling it.

**Subject19 CS/stretto revision:** The single stretto offset (1/2) is
faulty in 9 of 11 keys. Either find a clean offset (none exists at 1/4
or 3/4 — to be verified), or write a new CS that does not produce
parallel fifths at beat 8 of the inversion. Until resolved, subject19
should only be used as statement, or restricted to E/Em for inversion
and stretto.

**PedalSpec (renderer.py):** `PedalSpec` does not yet exist in `domain.py`
or `FormalPlan`. The dispatch path in `renderer.py` raises
`NotImplementedError`. Implement when pedal-point passages are added to the
planner: add `PedalSpec` to `domain.py`, add it to `FormalPlan`, write
`pedal_renderer.md`, and wire the dispatch.

**Counterpoint checker:** The `Fault` type (defined in `tracer.py`) and
`tracer.trace_faults` anticipate a module that checks the rendered note
list for counterpoint violations (parallel fifths, cross-relations, etc.)
and returns a `list[Fault]`. Until this module is specced and implemented,
`trace_faults([])` is called after `validate_render`. Spec this module
before the first musical evaluation phase. Note: subject_checker catches
within-entry parallel faults at registration time; the counterpoint checker
handles cross-section boundary faults that registration-time checking
cannot see.

---

## Completed

- subject_checker.md spec written and revised; checker executed against all
  three subjects across all keys and all stretto offsets (2026-03-12).
  See Current state above for full results.
- Spike rerun 2026-03-11: all three subjects pass. src/ updated to match specs.
- Laws-to-module mapping (validation item 2)
- All 9 gaps from mapping resolved:
  M007: counterpoint_rules.yaml split into 7 files
  R014: relaxation_order.yaml written
  L005: music_math.md spec written
  L006: VALID_DURATIONS + assert_valid_duration + is_valid_duration added to music_math.py
  D003: log_setup.md spec written (log_setup.py) + tracer.md spec written (tracer.py)
  A006: note_writer.md and musicxml_writer.md specs written; output_port.md updated
  L018: test_init_empty stub recorded in todo.md (implement in first test file)
  M006: test_filenames_unique stub recorded in todo.md (implement in first test file)
  D007: tombstone added to laws.md
- All 11 HARD and INCON interface contract gaps resolved in spec files (2026-03-11)
- All 8 MISS gaps recorded in domain.md invariants
