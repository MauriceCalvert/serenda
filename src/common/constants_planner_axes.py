"""Constants for the planner-axis draw machinery (planner_authority_specs.md S6.5).

L002 governs where each constant lives: cross-module or normative here, single-module
private to that module, single-function local to it. The module-private ones are NOT
here by design -- `_HULL_MAX_WEIGHT` and `_WEIGHT_MAX_ATTEMPTS` belong to axis_hull.py,
`_QUOTE_MAX_ATTEMPTS` to axis_quote.py, `_NULL_SHUFFLES` to axis_mine.py, and the S9
statistics to axis_distribution.py, each beside its only reader.

Re-exported through the `common/constants.py` facade, which defines no values of its own.
"""

# --- Per-axis RNG salts (A005) ------------------------------------------------------
# Distinct primes, all >= 601 so no stream collides with the brief resolver's unsalted
# Random(seed) / Random(seed + 1) base streams or with the existing salts. Each axis gets
# its OWN stream: one shared stream means adding an axis later re-rolls every existing
# draw and every seed composes differently (S6.3).
SEED_AXIS_LEAD_SALT:            int = 601
SEED_AXIS_DENSITY_SALT:         int = 607
SEED_AXIS_SURFACE_RHYTHM_SALT:  int = 613
SEED_AXIS_REGISTER_SALT:        int = 617
SEED_AXIS_CLOSE_LENGTH_SALT:    int = 619
SEED_AXIS_HULL_SALT:            int = 631
# Chord quality (S18, #0290) takes TWO streams, for the reason above: the piece's profile
# is drawn ONCE per piece and the per-chord qualities many times, so one shared stream
# would let the number of chords in a piece re-roll the piece's own colour.
SEED_AXIS_QUALITY_PROFILE_SALT: int = 641
SEED_AXIS_QUALITY_SALT:         int = 643
# The spun_dialogue peer density (peer_rhythm_grammar.md): drawn ONCE per piece from the mined
# population, so its own stream -- a shared one would re-roll the peer density whenever an
# unrelated axis was added (S6.3), exactly as the quality profile takes its own.
SEED_AXIS_PEER_SALT:            int = 647
# The peer's density TRAJECTORY (its position curve), drawn once per piece. Its own stream and
# not the peer density's, for the reason above turned into a measurement problem: drawing the
# shape off `SEED_AXIS_PEER_SALT` consumes one value between the density draw and the per-bar
# coins, so every bar's rhythm re-rolls and a with/without comparison shows reseeding noise
# rather than the trajectory. A separate salt keeps the existing draw byte-identical, which is
# what makes the shape's effect measurable at all.
SEED_AXIS_PEER_SHAPE_SALT:      int = 653

# --- Register-authority frame salts (register_authority_specs.md S4.2 / S12.2 B.6) ---
# The register FRAME draws one field per stream, each stream salted PER FIELD then offset
# PER VOICE by +2*voice (register_frame_draw). Because axis_rng is Random(seed + salt),
# the derived salt base+2*voice must stay distinct across every (base, voice) pair AND the
# existing AXIS_SALTS. The spec's first bases (659/661/673/677/683/691) COLLIDE under the
# +2*voice offset (659+2 == 661); these six PRIME bases are spaced >= 8 apart so each
# base..base+6 window (voices 0..3) is disjoint and none aliases an existing stream (all
# < 659). check_every_axis_salt_is_distinct proves the full 24-salt expansion.
SEED_REG_HOME_SALT:    int = 659
SEED_REG_SHAPE_SALT:   int = 673
SEED_REG_APEX_SALT:    int = 683
SEED_REG_OPENING_SALT: int = 691
SEED_REG_GATHER_SALT:  int = 701
SEED_REG_SHIFT_SALT:   int = 709
# The per-voice offset the register frame applies to each base above (register_frame_draw).
REG_VOICE_SALT_STRIDE: int = 2

# The tuple exists for the distinctness test: nothing else in the tree guarantees salt
# distinctness -- no registry, no enum, no fixture (S6.3).
AXIS_SALTS: tuple[int, ...] = (
    SEED_AXIS_LEAD_SALT, SEED_AXIS_DENSITY_SALT, SEED_AXIS_SURFACE_RHYTHM_SALT,
    SEED_AXIS_REGISTER_SALT, SEED_AXIS_CLOSE_LENGTH_SALT, SEED_AXIS_HULL_SALT,
    SEED_AXIS_QUALITY_PROFILE_SALT, SEED_AXIS_QUALITY_SALT, SEED_AXIS_PEER_SALT,
    SEED_AXIS_PEER_SHAPE_SALT,
    SEED_REG_HOME_SALT, SEED_REG_SHAPE_SALT, SEED_REG_APEX_SALT,
    SEED_REG_OPENING_SALT, SEED_REG_GATHER_SALT, SEED_REG_SHIFT_SALT,
)

# The register frame's per-field base salts, in field order, for the distinctness test's
# +2*voice expansion. Kept beside AXIS_SALTS so the fixture reads the TREE, never a doc.
REG_FRAME_SALT_BASES: tuple[int, ...] = (
    SEED_REG_HOME_SALT, SEED_REG_SHAPE_SALT, SEED_REG_APEX_SALT,
    SEED_REG_OPENING_SALT, SEED_REG_GATHER_SALT, SEED_REG_SHIFT_SALT,
)

# --- The hull blend (R5, R4e) -------------------------------------------------------
HULL_BLEND_K:          int = 3      # R4e "k >= 3", at its floor; read by S6.4 and S6.4b
HULL_MIN_POPULATION:   int = 16     # read by the loader AND the mine. 15 is exactly the
                                    # census size R5 calls unsafe, so 16 is the first it
                                    # does not -- and 15 is the inventions slice's size.
HULL_MAX_WORK_SHARE: float = 0.90   # read by the loader AND the mine (S6.7)

# --- The close (steps 2 and 3 read these; declared here as S6.5 specifies) -----------
CLOSE_LEAD_IN_BARS:  int = 3        # read by close_length, close_harmony, formal_planner
CLOSE_TAIL_BARS:     int = 4        # read by close_handover and the driver
# 15 rests on ONE movement: the mined CDF runs 0.9977 at 6 bars then jumps to 1.0 at 15,
# with nothing between. A guard against absurdity, never a length the draw should reach.
CLOSE_LENGTH_MAX:    int = 15       # read by close_length and close_shape
OPENING_BARS:        int = 4        # read by close_context
MIN_BODY_BARS:       int = 8        # the shared body floor: formal_planner AND device_schedule
MIN_SLOT_ATTACKS:    int = 4        # read by rhythm_plan and rhythm_plan_counts

# --- Axis vocabulary ----------------------------------------------------------------
DENSITY_AXIS: str = "density_centre"

BAR_CONTEXTS: frozenset[str] = frozenset({
    "opening", "baseline", "pre_interior_cadence", "at_interior_cadence",
    "pre_close", "in_cadence", "penultimate", "final",
})
AXIS_KINDS:   frozenset[str] = frozenset({"scalar", "probability", "distribution", "curve"})
AXIS_DRAWS:   frozenset[str] = frozenset({"blend", "quantile", "fixed"})
# A serial axis is one realised bar by bar, so R4d requires a temporal figure beside its
# rate. A scalar does not vary within a piece; a distribution's per-slot sampling is
# within-bar work and out of scope at this layer (S6.2 rule 10).
SERIAL_KINDS: frozenset[str] = frozenset({"probability", "curve"})
DENSITY_CLASSES: frozenset[str] = frozenset({"upper", "lower", "equal"})
CLOSE_INTERVALS: frozenset[str] = frozenset({          # S5.3's dominant_upper names
    "unison_octave", "minor_third", "major_third", "dissonant_fourth", "fifth",
    "minor_sixth", "major_sixth", "minor_seventh", "major_seventh",
})

# --- Rates --------------------------------------------------------------------------
RATE_SUM_TOLERANCE: float = 1e-9    # three floats renormalised, not measured data
EQUAL_UNISON_SHARE: float = 0.520   # 52.0% of equal bars are in full rhythmic unison
                                    # (pooled onset coincidence 0.7377, per-bar median
                                    # 1.0000, over 1,966 equal bars)
CONTINUO_SHARE:     float = 0.25    # AUTHORED: the 3rd voice's share of a continuo slot.
                                    # The ONLY number in this spec with no corpus behind
                                    # it -- the two-actuator population the ratios come
                                    # from excludes continuo by construction. A continuo
                                    # genre adopting the rhythm plan must ear-gate it.
