"""HarmonicGrid and seed-aware-form constants (facade group).

Re-exported by `common.constants`; import from there, not from this module
directly. Grouped verbatim from the original single constants module: the
HarmonicGrid function set and dominant-prep bars (v1_2_plan Phase H), and the
seed-aware form knobs, salts, and melody-core head vocabulary (v1_3_plan).
"""
import os
from pathlib import Path

from common.constants_root import _ROOT

# ---------------------------------------------------------------------------
# HarmonicGrid (v1_2_plan Phase H; docs/Tier4_Specs/harmonic_grid.md)
# ---------------------------------------------------------------------------

HARMONIC_FUNCTIONS: frozenset[str] = frozenset({"T", "PD", "D"})

# Dominant preparation (Phase H item 4): bars of D-prolongation taken
# from episode-owned bars immediately before a full cadence. The final
# close gets the 2-bar prep (V/V then V pedal); intermediate full
# cadences get 1 bar of V.
DOMINANT_PREP_BARS_FINAL: int = 2
DOMINANT_PREP_BARS_INTERMEDIATE: int = 1

# ---------------------------------------------------------------------------
# Seed-aware form (v1_3_plan items 1-2, OD-1 tier 1 / OD-2)
# ---------------------------------------------------------------------------

# Interior cadence budget divisor: max(1, total_bars // this).
# v1_5 OD-B (operator-ruled, fifth-listening input "too many
# cadences"): 14, i.e. 2 interior closes for the 30-33 bar range
# (was 10 -> 3); the lowest-tension arrivals demote to passing
# modulations first.
CADENCE_BUDGET_BARS_PER: int = 14

# Maximum cumulative sequential drift of an episode, in diatonic
# steps: |transposition_interval| * (repetitions - 1) never exceeds
# this. Bach sequences run 2-4 statements and then change fabric;
# the bars beyond the cap are filled by the directed free tail.
# (v1_5 N4: uncapped drift on the longer post-demotion spans dove a
# fifth past the instrument's bottom key.)
EPISODE_DRIFT_CAP_DIATONIC: int = 4

# Tier-2 seed knobs (OD-1: wired but FROZEN at defaults; flip to True
# to audition in the lab -- each draw appears in the L1 SeedForm trace
# line when live).
SEED_FORM_VARIES_VOICE_ORDER: bool = False
SEED_FORM_VARIES_EXORDIUM: bool = False

# Melody-core gate (melody_design.md section 5): when True the periodic model
# renders its soprano with the new goal-directed, head-seeded melody core; when
# False (the default) it runs the legacy gait_renderer, so every genre stays
# byte-identical (the minuet_C_42 byte-identity guard pins the OFF path). The
# env override flips it ON for a lab audition WITHOUT editing the committed
# default -- the design's "flip to True to audition in the lab" -- matching the
# SERENDA_* knob convention; absent the env var the default is False.
PERIODIC_USE_MELODY_CORE: bool = os.environ.get("SERENDA_PERIODIC_MELODY_CORE") == "1"

# Fortspinnung-treatment gate (component_refactor_plan.md Part B, I1): when True
# the periodic model develops its material by REUSING the freed soft-cost
# CounterpointSolver + episode machinery -- it replaces the binary second-half
# body span with a spun-out development episode (a motivic cell sequenced through
# the harmonic grid), rather than restating a fresh gait tune. Fortspinnung is a
# SURFACE relation, not a composition_model (genre_pluralism.md S6): the binary
# spine and its I->V || V->I time-governor are untouched; only the second half's
# surface changes. When False (the default) the periodic path is byte-identical
# (the minuet_C_42 byte-identity guard pins the OFF path -- no extra content_rng
# draw, no episode). Part B is ear-gated, not guard-gated: the env override flips
# it ON for a lab audition WITHOUT editing the committed default, matching the
# SERENDA_* knob convention; absent the env var the default is False.
PERIODIC_USE_FORTSPINNUNG: bool = (
    os.environ.get("SERENDA_PERIODIC_FORTSPINNUNG") == "1"
)

# Melody-core head vocabulary: the MINED per-composer gesture pools the melody
# core opens phrases from (gestures/vocab/<composer>_gestures.yaml), replacing
# the retired hand-authored head_gestures.yaml on the melody-core path. The pool
# is the union of these composers' files; the draw prefers heads whose mined
# habitat matches the piece mode, and chromatic heads are skipped (the core is
# diatonic-only until chromatic-head support lands). "shared" = the cross-
# composer common idiom; "bach"/"handel" = each composer's distinctive heads.
# A lab audition can override the pool WITHOUT editing the committed default
# (mirroring SERENDA_PERIODIC_MELODY_CORE above, matching the SERENDA_* knob
# convention): SERENDA_MELODY_HEAD_COMPOSERS is a comma-separated composer list,
# e.g. SERENDA_MELODY_HEAD_COMPOSERS=handel or =bach,shared. Each name must own a
# mined vocab file (melody_head asserts existence); absent or empty the env var,
# the committed default pool stands.
MELODY_HEAD_COMPOSERS_DEFAULT: tuple[str, ...] = ("bach", "shared")
MELODY_HEAD_COMPOSERS: tuple[str, ...] = tuple(
    c.strip().lower()
    for c in os.environ.get("SERENDA_MELODY_HEAD_COMPOSERS", "").split(",")
    if c.strip()
) or MELODY_HEAD_COMPOSERS_DEFAULT
MELODY_HEAD_VOCAB_DIR: Path = _ROOT / "gestures" / "vocab"

# Salts keeping the planner's independent draws decorrelated from the
# brief resolver's (which uses seed and seed+1) and from each other.
SEED_FORM_BARS_SALT: int = 101
SEED_FORM_JITTER_SALT: int = 211
SEED_FORM_TIER2_SALT: int = 307
SEED_FORM_JOURNEY_SALT: int = 2
SEED_FORM_LEAD_SALT: int = 409  # the woven lead-rotation draw (Phase 4)
