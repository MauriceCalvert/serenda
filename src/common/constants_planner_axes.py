"""Constants for the planner-axis draw machinery (planner_authority_specs.md S6.5).

L002 governs where each constant lives: cross-module or normative here, single-module
private to that module, single-function local to it. The module-private ones are NOT
here by design -- `_WEIGHT_MAX_ATTEMPTS` belongs to axis_hull.py,
`_QUOTE_MAX_ATTEMPTS` to axis_quote.py, and the S9 statistics to axis_distribution.py,
each beside its only reader. The per-slice planner-axis artefact and the rhythm plan were
refused 2026-09-15 (planner_authority_rejected.md S9); the constants only they read went
with them.

Re-exported through the `common/constants.py` facade, which defines no values of its own.
"""

# --- Per-axis RNG salts (A005) ------------------------------------------------------
# Distinct primes, all >= 601 so no stream collides with the brief resolver's unsalted
# Random(seed) / Random(seed + 1) base streams or with the existing salts. Each axis gets
# its OWN stream: one shared stream means adding an axis later re-rolls every existing
# draw and every seed composes differently (S6.3). 601, 607 and 613 (the lead class, the
# density centre, the surface rhythm) were retired with the rhythm plan.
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
# The peer's RHYTHMIC UNIT per span (his Q2 ruling, 2026-10-02): the piece's restatement rate, drawn from the mined
# population, and one restate coin per bar. Its own stream for the shape's reason: the density, shape and slot coins
# stay byte-identical, so the unit's effect is attributable. Clear of the register windows (<= 715).
SEED_AXIS_PEER_UNIT_SALT:       int = 761

# The BREAK PLAN (prelude_break_plan.md S5.1): one member's event set drawn per piece, on its
# own stream for the reason above -- adding it re-rolls nothing that existed.
SEED_AXIS_BREAK_SALT:           int = 719
# The HALF-BAR CLOCK (prelude_break_plan.md S5.3 B3): the second chord of each split bar is drawn
# on its own stream, so a bar-clock piece's streams are untouched and a half-bar piece's walk,
# figure and break plan are the bar-clock piece's own.
SEED_AXIS_HALF_BAR_CLOCK_SALT:  int = 727
# The W3 SEAM GRADES (fingerprints_w3_seams.md S2.3): one draw per interior key arrival, in bar
# order, from the genre's mined interior-cadence table -- its own stream, so adding it re-rolls
# nothing that existed. 733 lies above every register-frame +2*voice window (the highest is 709..715).
SEED_AXIS_SEAM_GRADE_SALT:      int = 733
# The OWNER PERIOD (prelude_voices.md S4.4, `planner.device_schedule_owner.period_pair`): the
# per-piece carrier-swap period P, drawn by inverse CDF from the clock population on its own
# stream, so it re-rolls nothing that existed. At N=2 the population is one point and P is the
# same for any draw. 739 is prime and clear of every window above (the register frame's
# +2*voice windows end at 715).
SEED_AXIS_OWNER_PERIOD_SALT:    int = 739
# The PRAELUDIUM'S BASS (design_c3.md S6.4, `planner.leapbass_rhythm`): a fixed-division piece's
# bass draws a hull of k mined Bach bass models ONCE per piece on the hull stream, then ONE
# sequential stream picks each run's model and each bar's unit -- two streams, so the number of
# bars never re-rolls the hull, and neither re-rolls anything that existed. 743 and 751 are prime
# and clear of every window above (the register frame's +2*voice windows end at 715). The THIRD, the
# restatement coins (design C, output/nvoice_parts/bass/design_c.md: one coin per bar, drawn before any
# run reads them), so a run's length never shifts another run's coins; 757 is prime and clear likewise.
SEED_AXIS_LEAPBASS_HULL_SALT:   int = 743
SEED_AXIS_LEAPBASS_BAR_SALT:    int = 751
SEED_AXIS_LEAPBASS_UNIT_SALT:   int = 757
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
# A formation part's drawn HOME (nvoice_parts.md S3.1; T1c, `planner.part_home_draw`): each part draws on its own
# stream, this base offset by REG_VOICE_SALT_STRIDE * part. 769 is prime and its 769..775 window (parts 0..3) is
# clear of every salt above and every register-frame window (<= 715). Drawn only for a `bound` home, which no shipped
# consort binds, so no existing stream moves.
SEED_PART_HOME_SALT:   int = 769
# The SECONDARY's role at N>=3 (stage KB3.6a, `planner.texture_secondary_roles`; prelude_voices_s2_plan.md S2.8 named
# 743, which the praeludium's bass hull took since): one coin per span, in span order, every span consuming its coin
# whatever it seats, so the stream is stable by index. 787 is prime and clear of every salt and window above. Drawn
# only where a span seats a secondary (N>=3), which no shipped piece does, so no existing stream moves.
SEED_TEXTURE_SECONDARY_SALT: int = 787

# The tuple exists for the distinctness test: nothing else in the tree guarantees salt
# distinctness -- no registry, no enum, no fixture (S6.3).
AXIS_SALTS: tuple[int, ...] = (
    SEED_AXIS_BREAK_SALT, SEED_AXIS_HALF_BAR_CLOCK_SALT, SEED_AXIS_SEAM_GRADE_SALT,
    SEED_AXIS_OWNER_PERIOD_SALT, SEED_AXIS_LEAPBASS_HULL_SALT, SEED_AXIS_LEAPBASS_BAR_SALT,
    SEED_AXIS_LEAPBASS_UNIT_SALT,
    SEED_AXIS_REGISTER_SALT, SEED_AXIS_CLOSE_LENGTH_SALT, SEED_AXIS_HULL_SALT,
    SEED_AXIS_QUALITY_PROFILE_SALT, SEED_AXIS_QUALITY_SALT, SEED_AXIS_PEER_SALT,
    SEED_AXIS_PEER_SHAPE_SALT, SEED_AXIS_PEER_UNIT_SALT,
    SEED_REG_HOME_SALT, SEED_REG_SHAPE_SALT, SEED_REG_APEX_SALT,
    SEED_REG_OPENING_SALT, SEED_REG_GATHER_SALT, SEED_REG_SHIFT_SALT,
    SEED_PART_HOME_SALT, SEED_TEXTURE_SECONDARY_SALT,
)

# The register frame's per-field base salts, in field order, for the distinctness test's
# +2*voice expansion. Kept beside AXIS_SALTS so the fixture reads the TREE, never a doc.
REG_FRAME_SALT_BASES: tuple[int, ...] = (
    SEED_REG_HOME_SALT, SEED_REG_SHAPE_SALT, SEED_REG_APEX_SALT,
    SEED_REG_OPENING_SALT, SEED_REG_GATHER_SALT, SEED_REG_SHIFT_SALT,
)
# Every base salt drawn per part (+REG_VOICE_SALT_STRIDE * part), for the same test's expansion.
PER_PART_SALT_BASES: tuple[int, ...] = REG_FRAME_SALT_BASES + (SEED_PART_HOME_SALT,)

# --- The hull blend (R5, R4e) -------------------------------------------------------
HULL_BLEND_K:          int = 3      # R4e "k >= 3", at its floor; read by S6.4
HULL_MAX_WEIGHT:     float = 0.50   # the cap on any ONE member's simplex weight, so a blend can
                                    # never collapse onto one movement's fingerprint (R5). Moved
                                    # here from axis_hull._HULL_MAX_WEIGHT when the imitative
                                    # development's trade-link draw became its second reader
                                    # (fingerprints W1, planner.development_links) -- L002.
HULL_MIN_POPULATION:   int = 16     # read by every hull artefact's loader and mine. 15 is
                                    # exactly the census size R5 calls unsafe, so 16 is the
                                    # first it does not -- and 15 is the inventions slice's size.
HULL_MAX_WORK_SHARE: float = 0.90   # read by planner.register_frame_load (S6.7)

# --- The close (steps 2 and 3 read these; declared here as S6.5 specifies) -----------
# The REGISTER GATHER window: how many bars from the end the texture gathers toward the close.
# Read by `planner.register_events` (the A6 dominant-prep window) and
# `planner.register_frame_draw` (`GatherSpec.bars_from_end`) -- and by nothing else. The
# "read by close_length, close_harmony, formal_planner" this line used to claim was drift on
# all three counts: `close_harmony` and `formal_planner` never read it, and #0386 removed
# `ClosePlan.lead_in_bars`, a field that was always this constant and read by no one.
#
# NOT D018 debt (measured 2026-09-21, #0386). 3 is the WIDTH of the one measured band --
# "2-4 bars from the close" (planner_authority_measurements.md S3, 239 movements / 13,965
# two-voice bars, paired within movement): lower voice x0.76 p=6e-06, upper x1.06 p=0.010,
# with 5-8 bars out non-significant in all three classes (0.96 / 1.01 / 1.14). It is the
# measured extent of an effect, and S3's own caveat records that the per-movement spread D018
# would draw from is UNMEASURED -- there is no population. The harmonic quantity that does have
# one is a DIFFERENT quantity: `tools/probe_close_lead_in.py` puts the at-home run immediately
# before the close at median 1 bar (departing n=77: p10 0, median 1, p90 2, max 8; never-left
# n=128: p10 0, median 1, p90 3, max 6), with room for 3 at-home bars in only 7/77 and 16/128.
# Drawing from THAT would collapse a texture window to ~1 bar off a harmonic measurement.
CLOSE_LEAD_IN_BARS:  int = 3
CLOSE_TAIL_BARS:     int = 4        # read by close_handover and the driver
# 15 rests on ONE movement: the mined CDF runs 0.9977 at 6 bars then jumps to 1.0 at 15,
# with nothing between. A guard against absurdity, never a length the draw should reach.
CLOSE_LENGTH_MAX:    int = 15       # read by close_length and close_shape
MIN_BODY_BARS:       int = 8        # the shared body floor: formal_planner AND device_schedule

# --- The close's interval vocabulary -------------------------------------------------
CLOSE_INTERVALS: frozenset[str] = frozenset({          # S5.3's dominant_upper names
    "unison_octave", "minor_third", "major_third", "dissonant_fourth", "fifth",
    "minor_sixth", "major_sixth", "minor_seventh", "major_seventh",
})

# --- Rates --------------------------------------------------------------------------
RATE_SUM_TOLERANCE: float = 1e-9    # floats renormalised, not measured data
