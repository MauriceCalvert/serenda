# Big Picture

*Last updated: 2026-03-18*

---

## Design validation scope

Every validation technique in the system answers one question: *is the
system internally consistent?* None answers the different question: *does
this system produce baroque music?* Rule satisfaction is necessary but not
sufficient. The human ear is the final arbiter (Principle 9).

---

## Gap inventory

| Gap | Description | Status | Resolution |
|-----|-------------|--------|------------|
| A | No valid evaluation mechanism — Bob reads score data, cannot hear | Mitigated | Human composer listens, judges, and articulates. Bob catches structural faults; the ear catches everything else. |
| B | Output space unknown — tested on 3 subjects, 1 metre, 1 genre, 2 voices, 1 affect | Accepted | Self-correcting by use. When N consecutive pieces please the ear, the model works. |
| C | Perception-computation gap — computational model (degrees, fractions, tension values) vs perceptual quality (tension, energy, memorability) | Deferred | Requires post-render tension analysis (Lerdahl/Farbood model). Not addressable at plan level. See planner_design.md §8. |
| D | All validation is local; music quality is partly global — no check asks whether the piece feels like a journey | Addressed | Skeleton planner (planner_design.md) enforces global shape by construction: climax treatment, registral apex, proportional close, final rhetorical weight. |
| E | Variety across runs unaddressed — tension curve is deterministic | Accepted | Self-correcting by use. Seed variation (subject_architecture.md §4) provides run-to-run variety. |
| F | Seams between sections unspecified — registral, harmonic, melodic approach at boundaries | Addressed | Skeleton planner enforces seam key coherence at build time (planner_design.md §5). Seam pitch threading handles note-level continuity (planner_design.md §Seam Pitch Threading). |
| G | Affect and genre realisation unverified — parameters accepted but perceptual effect untested | Accepted | Self-correcting by use. |
| H | Subject-system fit assumed — subject suitability not validated beyond structural correctness | Accepted | Self-correcting by use. Subject quality is bounded by multi-viewpoint assessment (subject_architecture.md §11.11). |
| I | Locally correct decisions compound — no global optimiser, no backtracking | Addressed | Skeleton planner declares global shape before section planners run. Section planners execute; they do not decide. Residual compounding is accepted (planner_design.md §8). |

### Summary

Gaps A, B, E, G, H require no engineering action — they close through
iteration and human judgement. Gaps C and F (note-level) are partially
deferred until post-render analysis is built. Gaps D, F (key-level), and I
are resolved by the skeleton planner's declare-then-fill architecture.
