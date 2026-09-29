"""Config constants for the chromatic harmonic planner (Appendix B.3).

All typed, all A005-free (no value is drawn at runtime). The project law
keeps constants in common/constants.py; this component is a self-contained
package (src/chromatic/), so its constants live here, beside the code they
tune -- the narrowest scope that covers their reach. They are the knobs the
design's probe loop (chromatic_planner.md s10) calibrates against the
operator's pairwise ear verdict, never by RNG.
"""

from fractions import Fraction

# --- Section 7 pipeline -----------------------------------------------------

# K in s7: candidate derivations drawn per panel. The grammar concentrates
# its support on coherent regions, so a few dozen seeded draws suffice; the
# pool is wide enough to almost always contain a fully-moving (stasis-free)
# candidate for the dominating stasis veto to pick.
CHROMATIC_CANDIDATE_DRAWS: int = 48

# Selector weights (s5.2). selector = -alpha*R + beta*I. Calibrated (the role
# the probe loop / operator ear owns, s5.2/s10) so the arc dramaturgy leads:
# this is the CHROMATIC planner, so the journey-to-remote-and-home that fits
# the planned arch must outweigh the coherence bonus a flat diatonic panel
# earns. alpha is kept low (coherence as a mild regulariser against sprawl, not
# the driver); the grammar already guarantees coherence by construction.
SELECTOR_R_WEIGHT: float = 0.4   # alpha (reducibility / coherence)
SELECTOR_I_WEIGHT: float = 1.0   # beta  (information-dynamics)

# gamma: weight of the mean orbifold voice-leading cost in the panel score
# (s4.3 - the cost vector feeds the selector). A graded preference for smooth
# voice-leading; small, so it breaks ties toward smoothness without vetoing an
# otherwise excellent chromatic candidate.
SELECTOR_VL_WEIGHT: float = 0.5

# Stasis penalty: cost per ADJACENT pair of regions identical in
# (numeral, function, key). Such a pair renders as two verbatim bars (the
# figure renderer draws the same arpeggio for the same chord in the same key),
# which reads as mechanical padding. Set to DOMINATE the other terms (which sum
# to ~O(20)): effectively a lexicographic veto - a candidate with fewer
# verbatim adjacencies always wins, ties broken by the musical score, so the
# planner emits harmonic motion every bar unless no draw can avoid it.
SELECTOR_STASIS_WEIGHT: float = 100.0

# lambda in s7: weight of the Farbood arc-fit penalty in the panel score. Set
# high so the planned tension arch leads selection - the planner reaches remote
# territory at the climax and returns, which is the whole point of a chromatic
# fantasia panel.
ARC_FIT_WEIGHT: float = 4.0

# Deterministic per-candidate seed derivation (A005): candidate i of a panel
# drawn under `seed` uses seed*this + i. A fixed arithmetic salt, never
# Python's per-process-randomised hash().
CANDIDATE_SEED_MULTIPLIER: int = 1_000_003

# --- Layer 1 grammar --------------------------------------------------------

# The closed production set (Appendix B.1), as data (A003).
GRAMMAR_PATH_PARTS: tuple[str, ...] = ("data", "grammars", "tonal_functional.yaml")

# The start symbol's panel budget: a termination-pressure scalar, not a hard
# leaf count. Each non-terminal expansion drains it; a larger budget yields a
# longer, more elaborated panel. The realised bar count is the derivation's
# leaf count (D005: shaped by budget, not predefined).
PANEL_BUDGET_DEFAULT: int = 6

# Hard recursion guard (L011): beyond this derivation depth only terminal
# productions are legal, guaranteeing termination regardless of the draw.
GRAMMAR_MAX_DEPTH: int = 24

# Remoteness cap (max_remoteness in s3.3/s7): a tonicization whose cumulative
# remoteness would exceed this is illegal at the draw, bounding how far the
# panel may wander from home.
MAX_REMOTENESS: int = 12

# Grammar nonterminals and the three functional terminals. CAD is the forced
# home-cadence frame the start production appends so every panel returns home
# to a cadence (the "earn its way back" close); it always expands to D-T.
NONTERMINALS: frozenset[str] = frozenset({"Piece", "TR", "CAD", "T", "PD", "D"})
TERMINAL_FUNCTIONS: frozenset[str] = frozenset({"T", "PD", "D"})

# Nonterminals reachable at budget 1 (so they must own a terminal production to
# bottom out); CAD and Piece are only ever reached at budget >= 2.
TERMINATING_NONTERMINALS: frozenset[str] = frozenset({"TR", "T", "PD", "D"})

# --- Layer 2 geometry -------------------------------------------------------

# Orbifold displacement cap (semitones): a region adjacency whose minimal
# voice-leading path exceeds this prunes the whole derivation (D008 -
# prevented at generation, never voiced-and-repaired). This is the
# IMPOSSIBILITY guard: triad-to-triad minimal paths top out near a tritone
# (cost 6), so 8 admits every musical move and prunes only pathological forced
# placements. The graded preference for SMOOTH voice-leading (the orbifold
# metric's real value) lives in the selector via SELECTOR_VL_WEIGHT, exactly
# as s4.3 routes the cost vector to Layer 3.
VL_DISPLACEMENT_CAP: int = 8

# The central register band the abstract skeleton is voiced in (MIDI). The
# surface renderer re-voices for the instrument; this band is only where the
# vl_cost metric is measured, so it must be wide enough to hold any triad.
VL_REGISTER_LOW: int = 48    # C3
VL_REGISTER_HIGH: int = 76   # E5

# Octave offsets each pitch class may be placed at, relative to the previous
# voice pitch, when searching the minimal-displacement voicing.
VL_OCTAVE_SEARCH: tuple[int, ...] = (-12, 0, 12)

# --- Layer 3 selector (IDyOM information dynamics) --------------------------

# Variable-order Markov predictor bound (s5.2). Orders 0..this are blended.
IDYOM_MAX_ORDER: int = 4

# Per-order escape mass for the back-off blend: each higher order is trusted
# this much relative to the order below it (a simple, deterministic PPM-style
# interpolation; no training, online counts only).
IDYOM_ORDER_TRUST: float = 0.6

# --- Layer 4 Farbood arc ----------------------------------------------------

# Per-function raw tension contribution before temporal integration: a
# dominant strains, a pre-dominant leans, a tonic relaxes.
ARC_FUNCTION_TENSION: dict[str, float] = {"T": 0.0, "PD": 0.4, "D": 0.7}

# Weight of harmonic remoteness (normalised by MAX_REMOTENESS) in raw tension,
# relative to the function contribution.
ARC_REMOTENESS_WEIGHT: float = 1.0

# Farbood temporal integration: tension is a windowed response, not an
# instantaneous reading. A causal leaky integrator with this retention blends
# each region's raw tension with the running tension of what preceded it.
ARC_INTEGRATION_RETENTION: float = 0.5

# The default planned harmonic-tension shape: an arch peaking at this fraction
# of the panel (the fantasia climax = maximum harmonic remoteness).
ARC_CLIMAX_FRACTION: float = 0.66

# --- Rendering --------------------------------------------------------------

# 4/4: a whole-note bar in whole-note units, one chord (region) per bar.
PANEL_METRE: tuple[int, int] = (4, 4)
PANEL_BAR_LENGTH: Fraction = Fraction(1)

# Tempo for the rendered .mid (BPM).
PANEL_TEMPO_BPM: int = 80

# Humanisation STYLE and intensity for the rendered .mid (the shipped
# performance layer; the planner's notes stay mechanical, only the .mid is
# shaped). The instrument is not the probe's: it composes on the default binding,
# whose rows' `profile:` it is humanised as (data/formations/_defaults.yaml;
# `common.formation_binding.default_humanise_profile`, the parts core's K9b).
PANEL_HUMANISE_STYLE: str = "baroque"
PANEL_HUMANISE_INTENSITY: float = 0.35
