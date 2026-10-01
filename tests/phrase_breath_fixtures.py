"""Hand-built phrase-breath fixtures for the BR tests (stage BR): breath sites in 4/4 (the felt beat a crotchet), each
geometry written out, never produced by the planner under test."""
from fractions import Fraction

from common.constants_breath import BREATH_KIND_PHRASE, BREATH_TIER_COMMA, BREATH_TIER_PLAIN, BREATH_TIER_THINNING
from common.domain_breath import BreathSite
from theory.tempo_seconds import seconds_of

TEMPO: int = 60                          # a whole note lasts 4 s, so 30 s is 15/2 whole notes
FELT: Fraction = Fraction(1, 4)
SPAN: Fraction = Fraction(1, 2)          # two felt beats: his exemplar's half bar
RELEASE: Fraction = Fraction(1, 8)       # a quaver
DOMINANT_PC: int = 7


def a_site(*, bar: int = 2, landing: Fraction = Fraction(3, 2), tier: str = BREATH_TIER_PLAIN,
           kinds: frozenset[str] = frozenset({BREATH_KIND_PHRASE}), tempo_bpm: int = TEMPO) -> BreathSite:
    """A site landing at *landing* with a two-felt-beat span: plain (W the bar's second half), a full comma (W the
    span, landing at W's start) or a thinning comma (arriving one felt beat before the landing)."""
    barline = landing + SPAN
    window_start = {BREATH_TIER_PLAIN: landing - SPAN, BREATH_TIER_COMMA: landing,
                    BREATH_TIER_THINNING: landing - FELT}[tier]
    arrival = window_start if tier == BREATH_TIER_THINNING else None
    into = landing if arrival is None else arrival
    return BreathSite(
        bar=bar, kinds=kinds, tier=tier, window_start=window_start, barline=barline, release=barline - RELEASE,
        landing=landing, arrival=arrival, approach=into - SPAN, span=SPAN, felt=FELT,
        seconds=seconds_of(duration=landing, tempo_bpm=tempo_bpm), root_pc=0,
        upper_landing_pc=0 if tier == BREATH_TIER_COMMA else 4,
        dominant_root_pc=None if tier == BREATH_TIER_PLAIN else DOMINANT_PC)
