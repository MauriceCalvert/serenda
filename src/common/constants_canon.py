"""Canon-engine constants (`docs/Tier3_Design/canon_engine.md`).

Cross-module canon defaults: the solver's budget and cost weights that a genre's
`canon.solver` block overrides (A003). Provisional magnitudes -- the weights are
tuned by ear at the Stage 2 gate (design section 11); until the solver exists
(Stage 2) they ride the resolved `CanonSpec` unused. Kept here, at minimal reach,
because `canon.canon_spec` (the loader) and the future solver both read them and
nothing else does (L017).
"""

# The solver's default budget and cost weights (design section 4.3). Clash dominates
# (a hard-fault avoidance already gates; this orders the survivors), the register arch
# is a moderate pull, head-fidelity a light preference. Provisional until Stage 2.
CANON_SOLVER_DEFAULTS: dict[str, float] = {
    "node_budget": 50000,
    "w_clash": 1.0,
    "w_arch": 0.25,
    "w_fidelity": 0.1,
}

# The most consecutive SIMILAR motions (both canonic voices moving one way) the gate allows
# between a pair of image voices (canon_parallel, a counterpoint rule). Bach's octave canons
# hold similar motion in short bursts (18-28% overall, canonical.db); an extended run is the
# parallel-motion weakness this bounds. Three moves (four verticals) is the classic limit.
CANON_SIMILAR_RUN_LIMIT: int = 3
