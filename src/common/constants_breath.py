"""The PHRASE BREATH's constants (stage BR of the N-voice parts lane; docs/Tier3_Design/nvoice_parts.md S10.6 R-1..R-8,
docs/Tier5_Guides/breath_and_attention.md S5): when a spun piece breathes, which tier, and how long the gesture lasts.

A facade sub-module, re-exported by `common.constants`. Every value is his ruling or his exemplar's measurement
(`invention_C_1008` bars 17 and 26, 4/4 at crotchet = 93), never a corpus ratio: a breath count is no target.
"""
from fractions import Fraction

# His rule (2026-10-01): "after 30 seconds of continuous motion, start looking for a place to place a breath".
BREATH_AFTER_SECONDS: Fraction = Fraction(30)
# His "Prefer the comma" (2026-10-01): a comma-capable phrase end landing this close after the first eligible plain
# one takes the breath instead.
COMMA_PREFERENCE_SECONDS: Fraction = Fraction(10)
# The ceiling census's report-only ceiling: Bach's phrase-built genres keep continuous motion under about 65 s.
BREATH_CEILING_SECONDS: Fraction = Fraction(65)
# His exemplar's span, the landing and the release: two crotchets at crotchet = 93.
EXEMPLAR_SPAN_SECONDS: Fraction = Fraction(120, 93)
# A breath's span is never over twice the exemplar's (critique 1 music minor 1).
BREATH_SPAN_CAP_SECONDS: Fraction = 2 * EXEMPLAR_SPAN_SECONDS
# The exemplar's hold : release is 3 : 1, so the joint silence is a quarter of the span.
BREATH_RELEASE_SHARE: Fraction = Fraction(1, 4)
# A release shorter than a quarter of a second is not heard as a silence.
BREATH_RELEASE_FLOOR_SECONDS: Fraction = Fraction(1, 4)
# A full comma's tonic window is at most the exemplar's half bar: two felt beats.
COMMA_MAX_FELT_BEATS: int = 2
# The diatonic positions, from the comma's leading tone, its previous note may take: a step below, the tonic above, the
# tonic's upper step a third above (his exemplar's 2 -> 7 -> 1, A4 F#4 -> G4).
LEADING_TONE_APPROACH: tuple[int, int, int] = (-1, 1, 2)

# The three tiers: the full comma (V -> I into a tonic window of at most two felt beats), the thinning comma (into a
# longer one: the bass lands at the arrival, the upper part settles a felt beat later) and the plain landing.
BREATH_TIER_COMMA: str = "comma"
BREATH_TIER_THINNING: str = "thinning"
BREATH_TIER_PLAIN: str = "plain"

# The closed set of phrase-end kinds (design S3.1): a device schedule's interior phrase close, its block seams at a
# key change or a runner change, its owner-turn hand-overs (R-7); the arch's head end, circle seams and spin end.
BREATH_KIND_PHRASE: str = "phrase"
BREATH_KIND_BLOCK_KEY: str = "block_key"
BREATH_KIND_BLOCK_TURN: str = "block_turn"
BREATH_KIND_TURN: str = "turn"
BREATH_KIND_HEAD: str = "head"
BREATH_KIND_SEAM: str = "seam"
BREATH_KIND_SPIN_END: str = "spin_end"
BREATH_KINDS: frozenset[str] = frozenset({
    BREATH_KIND_PHRASE, BREATH_KIND_BLOCK_KEY, BREATH_KIND_BLOCK_TURN, BREATH_KIND_TURN, BREATH_KIND_HEAD,
    BREATH_KIND_SEAM, BREATH_KIND_SPIN_END})

# How fill 1's RUNNER meets the breath (design S4.3; `common.domain_breath.BreathTouch`): it walks the slowed approach
# into its landing, it HOLDS the dominant root (a runner below its principal at a comma), or its one approach note IS
# its landing and it lands at P (the residual, one window only). The runner carries the approach rhythm over P when it
# walks it; otherwise the principal does.
BREATH_MODE_APPROACH: str = "approach"
BREATH_MODE_HOLD: str = "hold"
BREATH_MODE_LANDS_AT_P: str = "lands_at_p"
BREATH_MODES: frozenset[str] = frozenset({BREATH_MODE_APPROACH, BREATH_MODE_HOLD, BREATH_MODE_LANDS_AT_P})
BREATH_CARRIER_RUNNER: str = "runner"
BREATH_CARRIER_PRINCIPAL: str = "principal"
# The chord members a breath lands, holds and avoids, as diatonic offsets over a window's seated root (the figure's
# own coordinates, `realizer.spun_cell`): the root (the lower part's landing, the comma's held dominant), the third
# (the upper part's plain landing, the dominant's third being the leading tone) and the fifth.
BREATH_MEMBER_ROOT: int = 0
BREATH_MEMBER_THIRD: int = 2
BREATH_MEMBER_FIFTH: int = 4

# FILL 2's vocabulary (design S5; `realizer.spun_breath_segments`, `realizer.spun_breath`): the roles a principal
# onset takes in a breath, the segment kinds that yield them, and what a carried segment's LAST onset must be.
BREATH_ROLE_HOLD: str = "hold"              # the comma's held dominant root, struck at P
BREATH_ROLE_CARRY: str = "carry"            # an onset of the approach (or continuation) rhythm the principal carries
BREATH_ROLE_LAND: str = "land"              # the part's landing, sounding to the release
BREATH_SEGMENT_BASE: str = "base"           # the family's own onsets over P, no role
BREATH_SEGMENT_BASE_STEP: str = "base_step"         # the same, the last a step into the landing (else carried)
BREATH_SEGMENT_STRIKE_LAND: str = "strike_land"     # a held family's own last strike in W at or before the landing
BREATH_LAST_LEADING_TONE: str = "leading_tone"      # the comma's leading tone
BREATH_LAST_STEP: str = "step"                      # a step from the upper landing tone
# The octaves of a parallel shadow's own seat a breath note may take, in order: the seat's own, below, above
# (`realizer.spun_parallel_breath` seats it there, `planner.phrase_breath_assert_seat` recomputes it).
BREATH_SHADOW_SEAT_OCTAVES: tuple[int, int, int] = (0, -1, 1)
