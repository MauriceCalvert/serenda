"""Canon-engine constants (`docs/Tier3_Design/canon_engine.md`).

Cross-module canon defaults: the solver's budget and cost weights that a genre's
`canon.solver` block overrides (A003). Provisional magnitudes -- the weights are
tuned by ear at the Stage 2 gate (design section 11). The solver exists
(`canon.canon_solver`): the spec loader (`canon.canon_spec_time`) resolves these
into `SolverWeights`, and `canon.canon_cost` reads the weights to order candidates
(corrected 2026-09-15; this said they rode the spec unused until the solver
existed). Kept here, at minimal reach, because only the loader reads them (L017).
"""

from fractions import Fraction

# The solver's default budget and cost weights (design section 4.3). Clash dominates (a hard-fault
# avoidance already gates; this orders the survivors), the register arch is a moderate pull,
# head-fidelity a light preference. Provisional until the Stage 2 ear gate.
#
# `max_fast_run` is NOT here, and that is the point: it used to default to 0, and 0 means OFF.
# A DEFAULT MAY NOT SELECT A DISABLING VALUE -- "the preset did not say" and "the preset wants it
# off" were the same value, so silence chose the dangerous branch. `octave_accompanied` omitted the
# key and thereby silently disabled three things at once: the draw's dense-subject filter
# (`canon_engine.draw_engine_pair`), the candidate breathing filter (`canon_span_domain.breathes`)
# and the vocabulary's own run cap. The result was a canon that ground through its whole node budget
# forty times over and looked, from outside, like a hang -- measured 2026-09-05, and the reason it
# took a debugger to find is that nothing anywhere reported the effective cap.
#
# It is therefore REQUIRED of every v2 canon block (`CANON_SOLVER_REQUIRED`): a preset must say 0 to
# mean off, and omission REFUSES at parse (L021 -- refuse, never fall back; L029 -- a value that
# decides whether the canon breathes is a musical decision and belongs in data, not in a code
# default).
CANON_SOLVER_DEFAULTS: dict[str, float] = {
    # RE-SCALED with the span walk (design section 11.7). A Stage-2 node ordered its candidates by a
    # cost that read one integer and gated them lazily; a span node builds its whole domain, mints
    # every candidate's images and measures its real soft counts -- ~100x the work, ~100 ms against
    # ~1 ms. The budget bounds an honest REFUSAL, and a refusal must stay seconds (the draw then
    # tries the next subject, up to 40 times), so it comes down by that factor. Measured on the real
    # audition subject: a whole 16-bar body solves in 21 nodes with NO backtracking, so 2000 is two
    # orders of headroom over the healthy case while capping a hopeless one at ~3 minutes.
    "node_budget": 2000,
    "w_clash": 1.0,
    "w_arch": 0.25,
    "w_fidelity": 0.1,
}

# Canon-solver keys a preset must DECLARE, because their absent value would disable rather than
# soften. Every key here is legal in a `solver:` block and has no default; see the note above.
CANON_SOLVER_REQUIRED: tuple[str, ...] = ("max_fast_run",)

# The BREATHING fast-note threshold (design section 11.5): a note this long or shorter is `fast`
# (a 16th). Bach's non-octave canons run fast notes in bursts of 2-4 before a longer note breaks the
# run so the offset voices attack apart; the run cap (`SolverWeights.max_fast_run`) enforces that,
# and a note faster than this (a 32nd) is dropped from a breathing canon at the draw.
CANON_FAST_NOTE: Fraction = Fraction(1, 16)

# The body's strict length in image-lag multiples (design section 11.3): body_bars = the widest
# image lag x this. A FEASIBILITY ratio, not decoration -- the pair solve backtracks over body/lag
# self-consonance cycles, so ~4 stays tractable while ~8 thrashes on the rigid OCTAVE echo (measured
# 2026-09-02). Every engine preset now takes this default (ruling 2026-09-05, canon_breathing_solution.md
# "Scope ruling"): the non-octave presets carried 8 only so a harmonic journey's phases could exceed
# the lag, and the journey was dropped. Four cycles of a 2-bar lag is an 8-bar body -- with the close,
# the corpus length of a short canon (median 13 bars, data/mined/_corpus/genre_length.yaml).
CANON_DEFAULT_BODY_CYCLES: int = 4

# The most consecutive SIMILAR motions (both canonic voices moving one way) the gate allows
# between a pair of image voices (canon_parallel, a counterpoint rule). Bach's octave canons
# hold similar motion in short bursts (18-28% overall, canonical.db); an extended run is the
# parallel-motion weakness this bounds. Three moves (four verticals) is the classic limit.
CANON_SIMILAR_RUN_LIMIT: int = 3

# The cell FAMILIES a span schedule draws from (design section 8, spec section 7), as an
# `archetype_bias`-style list whose MULTIPLICITY is the weight. Head-dominant because a canon's
# leader is motivically saturated by its head (design section 4.1, "Bach's canons are made of the
# head") and its continuation is that head SEQUENCED (design section 8, Fortspinnung); tail and
# countersubject slices carry the contrast that keeps the walk off one figure, and `seq` is
# Fortspinnung itself -- a head cell restated a step down (design section 8), the family that makes
# the idea RETURN transposed instead of disappearing. A preset overrides it with its own
# `cell_families:` list; a family with no material in the drawn subject is filtered out at
# `canon_engine.build_ctx` (a solo pair has no countersubject). Provisional magnitudes,
# ear-tunable at the gate.
CANON_CELL_FAMILIES: tuple[str, ...] = ("head", "head", "tail", "cs", "seq")

# The span-length grid the schedule draws from, in BAR fractions (spec section 7: "a whole-bar /
# half-bar grid"). Two lengths so a span boundary falls on a bar or its midpoint -- the metric
# positions a baroque phrase articulates at -- and so the drawn lengths tile a whole body.
CANON_SPAN_GRID: tuple[Fraction, ...] = (Fraction(1, 2), Fraction(1))

# The LINK's ceiling, in BEAT UNITS -- the metre denominator's note value, `Fraction(1, den)`, the
# same beat `theory.metre.is_strong_beat_onset` counts in (design sections 4.1/8: links are "at most
# a beat", "a gesture, not a walk"). A cell that leaves more than this unfilled does not fit its
# span's budget and is refused there; a cell that fits exactly takes no link. The link note is the
# one place per-note freedom survives, and the one thing that lets a repeated cell re-enter at a NEW
# pitch level -- Bach's sequencing, which a butt-jointed cell walk cannot do.
CANON_LINK_MAX_BEATS: int = 1

# The diatonic steps a LINK note may take from the cell's last note (design section 4.1: "scale
# seats by step from the cell's last note"). A step either way -- the link is a joining gesture, so
# it neither leaps nor stands still.
CANON_LINK_STEPS: tuple[int, ...] = (-1, 1)


# The shortest gap between one note's RELEASE and the next note's ONSET that counts as a REST
# rather than as articulation (design canon_breathing_solution.md section 2). Below a 1/32 the
# gap is a player's detache, not silence the ear hears as breath; at or above it the voice has
# stopped. Read by canon.canon_metrics_rhythm and by the corpus rhythm mine, so both count the
# same thing (L017).
CANON_REST_MIN: Fraction = Fraction(1, 32)

# The rest length a 2-BAR WINDOW must contain to count as "a window with a rest" (design section
# 2.1, which measured the window shares at >= 1/16). A different threshold from CANON_REST_MIN on
# purpose: the time-share statistic counts every silence including the articulation-sized ones,
# while the window statistic asks whether the voice took an audible breath in those two bars --
# and 1/16 is the shortest value the composer's own grid can rest for.
CANON_WINDOW_REST_MIN: Fraction = Fraction(1, 16)

# The long IOI values the corpus rhythm table records a relative share for (spec S0.3
# `long_value_share`) and the composer draws its breath / close arrival from (spec S1.2). The
# five values Bach's canonic voices actually hold: they are the on-grid note values at or above a
# crotchet, so every one lands on the composer's 1/16 cell grid (4, 6, 8, 12, 16 cells).
CANON_LONG_VALUES: tuple[Fraction, ...] = (
    Fraction(1, 4), Fraction(3, 8), Fraction(1, 2), Fraction(3, 4), Fraction(1))

# The fewest movements a mined metre class must carry before a consumer may draw from it (spec
# S0.3). Two movements is one composer's two pieces, not a grammar; a table below the floor is
# written `insufficient_n` and REFUSES at the draw (L021) rather than falling back.
CANON_MINE_MIN_MOVEMENTS: int = 3

# The decimal places the mine ROUNDS every share to when it writes them, and therefore the
# precision at which a reader may check that a distribution sums to one. Stated once because both
# ends need the same number: a table of N values can only sum to 1 within N times this quantum, so
# a reader that demanded exactness would reject the very file the emitter is able to write.
CANON_MINE_SHARE_PRECISION: int = 6

# The SEQUENCE alphabet the cell vocabulary spins a head cell through (design section 4 Stage C,
# spec S4.1): `(step, reps)` pairs, the restatement r seated `-step * r` diatonic steps below the
# head, so the cell descends. Bach's Fortspinnung is a ~1-beat motif restated a step or a third
# down, two or three times (design section 2.3); these are those three shapes. The names they mint
# read `~seq(-1x2)`, `~seq(-1x3)`, `~seq(-2x2)` -- the design's own alphabet, written there with the
# sign of the SHIFT and here with the magnitude the spec's `step >= 1` contract takes.
CANON_SEQUENCE_SHAPES: tuple[tuple[int, int], ...] = ((1, 2), (1, 3), (2, 2))
