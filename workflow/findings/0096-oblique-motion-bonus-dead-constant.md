---
id: 96
slug: oblique-motion-bonus-dead-constant
severity: low
scope: subject_generator/sg_constants
rules: [D014]
blocked_by: []
disposition: implemented
---

# OBLIQUE_MOTION_BONUS is a dead constant; rules.md still claims it is wired

## Repro

`src/subject_generator/sg_constants.py:341` defines

    OBLIQUE_MOTION_BONUS:     int = tunable_int("oblique_motion_bonus")

loading the `oblique_motion_bonus` tunable from `data/rules/sg_tunables.yaml`.
But nothing consumes it: it is never imported nor assigned to any field of
`ObjectiveWeights` or `CounterpointWeights` (`solver_seam.py`), and there is no
`_ObliqueMotionObj` contributor in `solver.py`'s `_CONTRIBUTORS` list. The
former `ObjectiveWeights.oblique_motion_bonus` field was removed in v1.7 Wave-1
(see finding #0093); the constant and its tunable were left behind.

Grep evidence (whole `src/`):

    src/subject_generator/sg_constants.py:341:OBLIQUE_MOTION_BONUS: ... oblique_motion_bonus
    src/subject_generator/rules.md:199:| Oblique motion | OBLIQUE_MOTION_BONUS (20) | (wired in weights, used during CS) |

`src/subject_generator/rules.md:199` actively asserts the opposite of the truth
("wired in weights, used during CS"): there is no oblique-motion objective term
in the model at all. That row is doc drift over dead code.

## Fix sketch (not done here)

Either remove the dead `OBLIQUE_MOTION_BONUS` constant + its `oblique_motion_bonus`
tunable entry and the `rules.md` row (fix at source — the constant carries no
behaviour), or, if oblique-motion pricing is genuinely wanted, re-introduce a
`_ObliqueMotionObj` contributor and a `CounterpointWeights.oblique_motion_bonus`
field and wire it. The former is the canonical choice unless an oblique-motion
objective is on the roadmap. Output is byte-identical either way (the constant is
inert today).

This is out of scope for finding #0093 (a Tier4-spec doc-sync pass); filed
separately because it touches live code/tunables/rules.md, not the Tier4 spec.

## Resolution

Took the canonical path: removed the dead constant at source, no
re-introduction of an oblique-motion objective (none is on the roadmap).

Removed:
- `OBLIQUE_MOTION_BONUS` from `src/subject_generator/sg_constants.py`
  (the `tunable_int("oblique_motion_bonus")` line under the Phase-4+
  countersubject objective-weights block).
- The `oblique_motion_bonus: 20` entry from `data/rules/sg_tunables.yaml`.
- The dead `OBLIQUE_MOTION_BONUS` row from `src/subject_generator/rules.md`
  (§4.4 CP-SAT Objective Terms) — there is no oblique-motion term in the
  model, so the row is deleted rather than re-priced.
- The `OBLIQUE_MOTION_BONUS: int = 20` line from the code-mirror block in
  `docs/Tier4_Specs/subject_generator.md`.
- The now-dangling lab knob: the `oblique_motion_bonus` curated entry in
  `tools/lab/manifest.yaml` (countersubject group) and its
  `CS oblique motion` paragraph in `tools/lab/MANUAL.md`. These had to go
  with the YAML key: `lab_core.build_manifest` asserts every curated key
  exists in its file, and `resolve_desc` asserts every manifest knob has a
  MANUAL paragraph — a lab knob pointing at a deleted key would have thrown.

Test fix: `tests/exordium_unusual_shapes_test.py` imported
`OBLIQUE_MOTION_BONUS` but never referenced it (the `ObjectiveWeights` it
builds has no `oblique_motion_bonus` field — that field was removed in
Wave-1, #0093). Dropped the unused import only; the test's behaviour is
unchanged.

The byte-identity guard (`tests/byte_identity_guard_test.py`) passes
unchanged, confirming the constant was inert: removing it leaves the
engraved `.note` corpus byte-for-byte identical.
