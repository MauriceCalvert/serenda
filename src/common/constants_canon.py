"""Canon-engine constants (`docs/Tier3_Design/canon_engine.md`).

Cross-module canon defaults: the solver's budget and cost weights that a genre's
`canon.solver` block overrides (A003). Provisional magnitudes -- the weights are
tuned by ear at the Stage 2 gate (design section 11); until the solver exists
(Stage 2) they ride the resolved `CanonSpec` unused. Kept here, at minimal reach,
because `canon.canon_spec` (the loader) and the future solver both read them and
nothing else does (L017).
"""

from fractions import Fraction

# The solver's default budget, cost weights and rhythmic caps (design section 4.3). Clash dominates
# (a hard-fault avoidance already gates; this orders the survivors), the register arch is a moderate
# pull, head-fidelity a light preference. `max_fast_run` 0 = OFF (the octave canon keeps its dense
# 16th surface, byte-unchanged); the non-octave breathing presets set it to a small run so a longer
# note breaks each fast passage (design section 11.5). Provisional until the Stage 2 ear gate.
CANON_SOLVER_DEFAULTS: dict[str, float] = {
    "node_budget": 50000,
    "w_clash": 1.0,
    "w_arch": 0.25,
    "w_fidelity": 0.1,
    "max_fast_run": 0,
}

# The BREATHING fast-note threshold (design section 11.5): a note this long or shorter is `fast`
# (a 16th). Bach's non-octave canons run fast notes in bursts of 2-4 before a longer note breaks the
# run so the offset voices attack apart; the run cap (`SolverWeights.max_fast_run`) enforces that,
# and a note faster than this (a 32nd) is dropped from a breathing canon at the draw.
CANON_FAST_NOTE: Fraction = Fraction(1, 16)

# The body's strict length in image-lag multiples (design section 11.3): body_bars = the widest
# image lag x this. A FEASIBILITY ratio, not decoration -- the pair solve backtracks over body/lag
# self-consonance cycles, so ~4 stays tractable while ~8 thrashes on the rigid OCTAVE echo (measured
# 2026-09-02). The default keeps the octave presets at 4; the freer NON-OCTAVE presets (an image that
# is not a rigid echo) carry 8 for the harmonic journey, whose phases must exceed the lag (canon_third
# solves a 16-bar body in 27s, canon_contrary in 89s, while the octave times out -- measured 2026-09-03).
CANON_DEFAULT_BODY_CYCLES: int = 4

# The most consecutive SIMILAR motions (both canonic voices moving one way) the gate allows
# between a pair of image voices (canon_parallel, a counterpoint rule). Bach's octave canons
# hold similar motion in short bursts (18-28% overall, canonical.db); an extended run is the
# parallel-motion weakness this bounds. Three moves (four verticals) is the classic limit.
CANON_SIMILAR_RUN_LIMIT: int = 3
