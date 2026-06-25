---
id: 96
slug: oblique-motion-bonus-dead-constant
severity: low
scope: subject_generator/sg_constants
rules: [D014]
blocked_by: []
disposition: open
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
