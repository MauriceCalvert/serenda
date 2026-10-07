"""planner.phrase_breath_suit: which phrase ends can breathe, and in which tier (the BR design's S3.3), on hand-built
grids in 4/4 at crotchet = 93 (his exemplar's tempo: the felt beat a crotchet, 0.65 s; two of them 1.29 s).

Bar 1 sounds V of C and bar 2 the phrase end's chord. Every expected landing, arrival, approach and release is
written out by hand; each refused fixture is shown refused by its one rule. A V -> I is a comma wherever the
upper runner's seats lie (BR.1b's one-seat refusal dropped by his answer 6, 2026-10-07). E008: no past output.
"""
from dataclasses import replace
from fractions import Fraction

import pytest

from common.constants import FIGURE_FAMILY_DIALOGUE
from common.constants_breath import BREATH_KIND_PHRASE, BREATH_TIER_COMMA, BREATH_TIER_PLAIN, BREATH_TIER_THINNING
from common.domain import FigurationSpec, HarmonicSlot
from common.domain_breath import BreathSite
from common.testing.dto_builders import a_figuration_spec, a_grid, a_scoring, a_slot, a_textured
from planner.phrase_breath_suit import assess, comma_capable, tier_of, upper_landing_pc

_TEMPO = 93
_FELT = Fraction(1, 4)
_BAR = Fraction(1)
_KINDS = frozenset({BREATH_KIND_PHRASE})


def _chord(*, start: Fraction, end: Fraction, numeral: str, root: int, pcs: set[int], function: str,
           prep: bool = False, raised: frozenset[int] = frozenset()) -> HarmonicSlot:
    return a_slot(start=start, end=end, numeral=numeral, root_pc=root, chord_pcs=frozenset(pcs), function=function,
                  is_dominant_prep=prep, raised_natural_pcs=raised)


def _v(start: Fraction, end: Fraction, *, prep: bool = False) -> HarmonicSlot:
    return _chord(start=start, end=end, numeral="V", root=7, pcs={7, 11, 2}, function="D", prep=prep)


def _i(start: Fraction, end: Fraction) -> HarmonicSlot:
    return _chord(start=start, end=end, numeral="I", root=0, pcs={0, 4, 7}, function="T")


def _spans(*leads: int, bar_bars: int = 1) -> dict[int, FigurationSpec]:
    """One dialogue span per bar, led by *leads* in order."""
    out = {}
    for bar, lead in enumerate(leads, start=1):
        spec = replace(a_figuration_spec(start_bar=bar, bars=bar_bars, lead_part=lead), figure_family=FIGURE_FAMILY_DIALOGUE)
        out[bar] = a_textured(spec=spec, scoring=a_scoring())
    return out


def _assess(slots: tuple[HarmonicSlot, ...], *, spans: dict[int, FigurationSpec] | None = None, bar: int = 2,
            bar_length: Fraction = _BAR, felt: Fraction = _FELT,
            tempo: int = _TEMPO) -> tuple[str, BreathSite | None, str | None]:
    return assess(bar=bar, kinds=_KINDS, spans=spans or _spans(0, 0, 0), harmonic_grid=a_grid(slots=slots),
                  bar_length=bar_length, felt=felt, tempo_bpm=tempo)



def check_a_v_i_is_a_comma_wherever_the_seats_lie() -> None:
    """Must-reject BR.1b's one-seat refusal (dropped by his answer 6, 2026-10-07: "prefer the comma"): the V -> I into a
    whole bar is a thinning comma, nothing refuses it to plain."""
    slots = (_v(Fraction(0), Fraction(1)), _i(Fraction(1), Fraction(2)), _i(Fraction(2), Fraction(3)))
    _c, site, why = _assess(slots)
    assert why is None and site is not None and site.tier == BREATH_TIER_THINNING


def check_v_i_into_a_whole_bar_is_a_thinning_comma() -> None:
    """W is the whole bar (four felt beats): the bass arrives on the downbeat, the joint landing two felt beats before
    the barline (1.29 s, beat 3), the approach the span before the arrival, inside V."""
    chord, site, why = _assess((_v(Fraction(0), Fraction(1)), _i(Fraction(1), Fraction(2)), _i(Fraction(2), Fraction(3))))
    assert (chord, why) == ("I in C", None) and site is not None
    assert (site.tier, site.arrival, site.landing, site.approach, site.span, site.release) == (
        BREATH_TIER_THINNING, Fraction(1), Fraction(3, 2), Fraction(1, 2), Fraction(1, 2), Fraction(15, 8))
    assert (site.root_pc, site.upper_landing_pc, site.dominant_root_pc) == (0, 4, 7)


def check_v_i_into_a_half_bar_is_a_full_comma() -> None:
    """V on beats 1-2, I on beats 3-4: his exemplar's anatomy, landing at W's start, the approach inside V."""
    _chord_, site, _why = _assess((_v(Fraction(0), Fraction(1)), _v(Fraction(1), Fraction(3, 2)),
                                   _i(Fraction(3, 2), Fraction(2)), _i(Fraction(2), Fraction(3))))
    assert site is not None and (site.tier, site.arrival, site.landing, site.approach, site.release) == (
        BREATH_TIER_COMMA, None, Fraction(3, 2), Fraction(1), Fraction(15, 8))
    assert site.upper_landing_pc == 0


def check_another_chord_is_plain() -> None:
    _chord_, site, _why = _assess((_v(Fraction(0), Fraction(1)),
                                   _chord(start=Fraction(1), end=Fraction(2), numeral="IV", root=5, pcs={5, 9, 0},
                                          function="PD"), _i(Fraction(2), Fraction(3))))
    assert site is not None and (site.tier, site.landing, site.approach, site.dominant_root_pc) == (
        BREATH_TIER_PLAIN, Fraction(3, 2), Fraction(1), None)


@pytest.mark.parametrize(("pcs", "quality"), [({11, 2, 5}, "diminished"), ({11, 2, 5, 9}, "halfdim7")])
def check_a_chord_with_no_perfect_fifth_is_refused(pcs: set[int], quality: str) -> None:
    _chord_, site, why = _assess((_v(Fraction(0), Fraction(1)),
                                  _chord(start=Fraction(1), end=Fraction(2), numeral="vii", root=11, pcs=pcs,
                                         function="D"), _i(Fraction(2), Fraction(3))))
    assert site is None and why == f"unstable chord ({quality}): no perfect fifth"


def check_a_last_window_under_a_felt_beat_is_refused() -> None:
    _chord_, site, why = _assess((_v(Fraction(0), Fraction(1)), _i(Fraction(1), Fraction(15, 8)),
                                  _i(Fraction(15, 8), Fraction(2)), _i(Fraction(2), Fraction(3))))
    assert site is None and why == "last window under a felt beat"


def _three_eight(*leads: int) -> tuple[str, BreathSite | None, str | None]:
    """3/8 at 84 (the felt beat the bar): IV in bar 1, I in bar 2 -- a plain landing on bar 2's downbeat, so the
    approach lies in bar 1."""
    bar = Fraction(3, 8)
    slots = (_chord(start=Fraction(0), end=bar, numeral="IV", root=5, pcs={5, 9, 0}, function="PD"),
             _i(bar, 2 * bar), _i(2 * bar, 3 * bar))
    return _assess(slots, spans=_spans(*leads), bar_length=bar, felt=bar, tempo=84)


def check_a_hand_over_with_no_room_in_the_outgoing_window_is_refused() -> None:
    """3/8: the landing falls on the bar's downbeat, so its approach lies in bar 1; at a hand-over (bar 1 another
    part's turn) a span a felt beat into bar 2 leaves no room for fill 1's approach, and the phrase end is
    unsuitable (never an approach-less landing, which fill 1 cannot build)."""
    _chord_, site, why = _three_eight(1, 0, 0)
    assert site is None and why is not None and why.startswith(
        "no approach: the window before the landing is another part's turn"), why
    _chord_, kept, _why = _three_eight(0, 0, 0)
    assert kept is not None and kept.landing == Fraction(3, 8) == kept.window_start


def _fast_plain(*leads: int) -> BreathSite | None:
    """4/4 at 186: a plain span off the rule is the whole bar (four crotchets, 1.29 s, the exemplar's), so the
    landing falls on bar 2's downbeat and its approach in bar 1."""
    slots = (_v(Fraction(0), Fraction(1)),
             _chord(start=Fraction(1), end=Fraction(2), numeral="IV", root=5, pcs={5, 9, 0}, function="PD"),
             _i(Fraction(2), Fraction(3)))
    return _assess(slots, spans=_spans(*leads), tempo=186)[1]


def check_a_hand_over_breathes_plain_inside_the_outgoing_runner() -> None:
    """His answer 6 (2026-10-07; must reject the old "no approach" refusal): where bar 1 is another part's turn the
    landing moves a felt beat into bar 2, and the approach starts no earlier than bar 2 -- the outgoing runner's own
    window. The same bars under one runner keep the downbeat landing."""
    same = _fast_plain(0, 0, 0)
    assert same is not None and (same.tier, same.landing, same.approach) == (BREATH_TIER_PLAIN, Fraction(1),
                                                                               Fraction(0))
    handed = _fast_plain(1, 0, 0)
    assert handed is not None and (handed.tier, handed.landing, handed.approach) == (
        BREATH_TIER_PLAIN, Fraction(5, 4), Fraction(1))


def check_a_tempo_no_span_or_release_can_serve_is_unsuitable() -> None:
    """2/2 at 40: a minim felt beat lasts 3 s, over the 2.58 s cap -- no span; 3/8 at 300: the bar's span lasts
    0.3 s and its half holds no silence of a quarter second -- no release. Each is unsuitable, never a refusal; the
    same windows at 64 and at 84 breathe."""
    minim = Fraction(1, 2)
    slots = (_chord(start=Fraction(0), end=_BAR, numeral="IV", root=5, pcs={5, 9, 0}, function="PD"),
             _i(_BAR, 2 * _BAR), _i(2 * _BAR, 3 * _BAR))
    _c, site, why = _assess(slots, felt=minim, tempo=40)
    assert site is None and why == ("no span: the least the rule allows (the bar's second half, or the last window "
                                    "where shorter) is over the 2.58 s cap at this tempo")
    assert _assess(slots, felt=minim, tempo=64)[1] is not None
    bar = Fraction(3, 8)
    slots8 = (_chord(start=Fraction(0), end=bar, numeral="IV", root=5, pcs={5, 9, 0}, function="PD"),
              _i(bar, 2 * bar), _i(2 * bar, 3 * bar))
    _c, site, why = _assess(slots8, bar_length=bar, felt=bar, tempo=300)
    assert site is None and why == "no release: no legal silence of a quarter second fits half the span at this tempo"
    assert _assess(slots8, bar_length=bar, felt=bar, tempo=84)[1] is not None


def check_a_comma_over_a_final_prep_v_is_refused() -> None:
    """The same V -> I as the thinning comma, its V a final-prep slot: plain, never a comma."""
    _chord_, site, _why = _assess((_v(Fraction(0), Fraction(1), prep=True), _i(Fraction(1), Fraction(2)),
                                   _i(Fraction(2), Fraction(3))))
    assert site is not None and site.tier == BREATH_TIER_PLAIN
    assert not comma_capable(last=_i(Fraction(1), Fraction(2)), before=_v(Fraction(0), Fraction(1), prep=True))


def check_a_full_comma_wider_than_two_felt_beats_or_the_cap_is_a_thinning_comma() -> None:
    assert tier_of(comma_capable=True, room=Fraction(1, 2), felt=_FELT, tempo_bpm=_TEMPO) == BREATH_TIER_COMMA
    assert tier_of(comma_capable=True, room=Fraction(3, 4), felt=_FELT, tempo_bpm=_TEMPO) == BREATH_TIER_THINNING
    # two crotchets at 40 last 3 s, over the 2.58 s cap
    assert tier_of(comma_capable=True, room=Fraction(1, 2), felt=_FELT, tempo_bpm=40) == BREATH_TIER_THINNING
    assert tier_of(comma_capable=False, room=Fraction(1, 2), felt=_FELT, tempo_bpm=_TEMPO) == BREATH_TIER_PLAIN


def check_the_upper_landing_tone() -> None:
    tonic = _i(Fraction(0), Fraction(1))
    applied = _chord(start=Fraction(0), end=Fraction(1), numeral="V/V", root=2, pcs={2, 6, 9}, function="D",
                     raised=frozenset({5}))
    assert upper_landing_pc(slot=tonic, tier=BREATH_TIER_PLAIN) == 4
    assert upper_landing_pc(slot=tonic, tier=BREATH_TIER_COMMA) == 0
    assert upper_landing_pc(slot=applied, tier=BREATH_TIER_PLAIN) == 2
