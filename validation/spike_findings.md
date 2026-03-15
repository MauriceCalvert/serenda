# Spike Findings

Vertical-slice spike validation record. Two runs:

- **Run 1 (2026-03-10):** subject09 only, original spike.py. Connected
  `domain.py → music_math → entry_renderer → midi_writer`. Output:
  `output/spike.mid`. Seven findings; all recorded as spec changes.
- **Run 2 (2026-03-11):** all three subjects (subject09, subject17,
  subject19), updated spike.py. All findings from Run 1 incorporated
  into `src/` before Run 2. All three subjects: PASS.

---

## Run 2 results

| Subject | Notes rendered | Voices | Result |
|---------|---------------|--------|--------|
| subject09 | 26 (11 subj + 15 CS) | 0 + 1 | PASS |
| subject17 | 24 (10 subj + 14 CS) | 0 + 1 | PASS |
| subject19 | 26 (12 subj + 14 CS) | 0 + 1 | PASS |

No new findings in Run 2. All seven original findings are resolved.

---

## Findings (Run 1, 2026-03-10)

### F1 — Voice index assumption in entry_renderer

`other_voice = 1 - spec.lead_voice` is a 2-voice identity. Correct
derivation: `set(spec.register.keys()) - {spec.lead_voice}`.

**Spec change:** entry_renderer.md updated to derive CS voice set from
`set(spec.register.keys()) - {spec.lead_voice}`.

**Code fix (Run 2):** `entry_renderer.py` updated; `cs_voices` now
derived from register keys; asserts exactly one CS voice for the
current implementation.

**Status: RESOLVED**

---

### F2 — place_near register semantics vs L003

`place_near` treats register as a hard bound with a hard assert, but
the spec described register as a "soft hint" under L003. Clarification
required: what does "soft hint" mean at render time?

**Spec change:** entry_renderer.md clarified that `register` is a
hard constraint at render time — the assert in `place_near` is
correct. L003 governs planning-time decisions (what register to
assign), not render-time enforcement (whether to clip or assert).
The soft-vs-hard ambiguity was in the spec, not in the code.

**Code fix:** None required; the existing assert is correct.

**Status: RESOLVED (spec clarification only)**

---

### F3 — Inversion requires degrees, not MIDI pitches

`apply_treatment` for inversion used MIDI arithmetic
(`anchor + (anchor - pitch)`). The spec requires diatonic degree
arithmetic: `((2 × anchor_degree − degree − 1) % 7) + 1`. The `Note`
dataclass carried no degree field, so the degree was discarded before
`apply_treatment` was called.

**Spec change:** domain.md: `Note` now carries a `degree: int` field
(1-based diatonic degree in the local key), populated at
note-construction time. entry_renderer.md: inversion uses
`note.degree`, not MIDI arithmetic.

**Code fix (Run 2):** `domain.py` updated with `Note.degree`.
`entry_renderer._build_notes` takes a `degrees` parameter and
attaches each degree to its Note. `_apply_inversion` uses
`note.degree` for the reflected degree and retains MIDI reflection
as a spike-level approximation (full L025-compliant implementation
deferred to the L025 cascade).

**Status: RESOLVED (degree field wired; full L025 compliance deferred)**

---

### F4 — CS end_offset clipping is silent

No invariant required `sum(cs_durations) <= entry_window`. A CS
longer than the entry window would be silently truncated.

**Spec change:** domain.md: new invariant
`sum(cs_durations) <= ceil(sum(subject_durations) / bar_length) * bar_length`.
planner.md: `validate_pair` asserts this before the plan is built.

**Code fix:** None required in the spike (the assert lives in
`validate_pair`, which the spike bypasses). Will be enforced when
the planner stub is implemented.

**Status: RESOLVED (spec + planner; not exercised by spike)**

---

### F5 — verify_consonance duplicated the skeleton

`verify_consonance` recomputed strong-beat onset logic independently
rather than iterating `pair.skeleton`. The two sources could diverge.

**Spec change:** entry_renderer.md: `verify_consonance` iterates
`pair.skeleton` directly. The skeleton is the authoritative source;
independent recomputation is forbidden.

**Code fix (Run 2):** `entry_renderer.verify_consonance` now takes
`list[Note]` for both voices (not raw pitch arrays), builds onset maps
from the notes, and checks only the offsets in `pair.skeleton`.

**Status: RESOLVED**

---

### F6 — prior_notes precondition implicit

`render_entry` received `prior_notes` for octave anchoring but the
precondition was undocumented. Callers outside `renderer.py` could
pass a stale or absent dict without knowing the contract.

**Spec change:** entry_renderer.md: precondition section added.
Missing keys mean the voice has not yet produced notes; register-centre
fallback applies. For bar 1 an empty dict is correct. For any
subsequent entry the caller must pass the last Note of each voice.

**Code fix:** None required.

**Status: RESOLVED (documentation only)**

---

### F7 — FormalPlan coverage validation not exercised

The spike bypasses the planner. The invariant that every bar from 1 to
`total_bars` is covered by exactly one section was never tested
end-to-end.

**Spec change:** domain.md and planner.md: `FormalPlan` now carries
`coverage_validated: bool`; `renderer.render` asserts it is True before
proceeding. This makes the contract visible and enforceable.

**Code fix (Run 2):** `domain.py` updated with
`FormalPlan.coverage_validated: bool`. Value is `False` for manually
constructed plans (as in the spike); `True` only after
`Planner._validate_coverage` runs. The spike does not assert it (it
bypasses the renderer), so no runtime change in Run 2.

**Status: RESOLVED (spec + field added; end-to-end enforcement deferred
to stub-codebase test suite)**

---

## What connected cleanly in Run 1

- `domain.py` dataclasses: no friction loading from YAML or
  constructing by hand.
- YAML subject format: Fraction strings parse correctly via
  `Fraction(s)` for all three subjects.
- `degrees_to_midi`: correct pitches for all subject and CS notes in
  C major.
- `verify_consonance`: passed for all skeleton beats across all three
  subjects.
- `midi_writer`: wrote valid type-1 MIDI files; mido dependency present
  and functional.
- Subject/CS split into two voices at correct registers is audible.

---

## Residual non-conformances (not spike findings)

These are known spec deviations in the current `src/` that do not
affect spike correctness but must be resolved before the full
implementation:

- **`degrees_to_midi` / L025:** proximity-based octave selection is
  forbidden by L025. The function is retained in `entry_renderer.py`
  as a transitional placeholder. The L025 cascade (explicit octaves in
  specs, `degree_and_octave_to_midi` at all call sites) must be
  completed before any render path is fully implemented. Tracked in
  `workflow/todo.md`.
- **`_apply_inversion` MIDI arithmetic:** the production path must use
  `degree_and_octave_to_midi` with the inverted degree and a stored
  explicit octave (L025). The current MIDI reflection is sufficient for
  the spike but not for production.
