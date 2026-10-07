"""planner.phrase_breath_ends: a spun piece's phrase ends (the BR design's S3.1), on hand-built plans.

A device-schedule plan of five spans over twelve 4/4 bars (C to bar 4, G after):

    bars 1-4   dialogue, runner part 0      block 1-4
    bars 5-6   dialogue, runner part 1      block 5-6
    bars 7-8   runner alone (part 0)        block 7-8
    bars 9-10  pedal                        block 9-10
    bars 11-12 dialogue, runner part 1      block 11-12

Written out by hand: bar 4 is an interior phrase close, a key-change block seam and a hand-over; bar 6 a runner-change
block seam and a hand-over. Every other phrase end the plan states is refused, each by ONE rule shown to be the one
that refuses it (the same phrase end, the rule lifted, is a phrase end). The arch's seams are read off the spin's
own progression, never its bar index (the arch breathes again by his answer 6, 2026-10-07). E008: no past output.
"""
from dataclasses import replace
from fractions import Fraction

from common.constants import FIGURE_FAMILY_DIALOGUE
from common.constants_breath import (
    BREATH_KIND_BLOCK_KEY,
    BREATH_KIND_BLOCK_TURN,
    BREATH_KIND_HEAD,
    BREATH_KIND_PHRASE,
    BREATH_KIND_SEAM,
    BREATH_KIND_SPIN_END,
    BREATH_KIND_TURN,
)
from common.constants_phase_bank_arch import STATIONS_SPIN
from common.constants_phrase_grammar import PHRASE_CLOSE_BY_FINAL_PREP, PHRASE_CLOSE_TERMINAL
from common.domain import FigurationSpec, HarmonicGrid
from common.testing.dto_builders import a_figuration_spec, a_grid, a_scoring, a_slot, a_textured
from planner.phrase_breath_ends import arch_phrase_ends, device_phrase_ends
from planner.phrase_plan import Phrase

_BAR = Fraction(1)                       # a 4/4 bar in whole notes
_AUTHENTIC, _HALF, _PLAGAL = "authentic", "half", "plagal"


def _span(*, start: int, bars: int, lead: int, spun: bool = True, tacet: bool = False,
          progression: tuple[int, ...] | None = None) -> FigurationSpec:
    spec = a_figuration_spec(start_bar=start, bars=bars, lead_part=lead, progression=progression)
    spec = replace(spec, figure_family=FIGURE_FAMILY_DIALOGUE) if spun else spec
    return a_textured(spec=spec, scoring=a_scoring(), tacet=tacet)


def _grid(keys: dict[int, str], bars: int) -> HarmonicGrid:
    return a_grid(slots=tuple(a_slot(start=Fraction(b - 1), end=Fraction(b), local_key=keys.get(b, "G"))
                              for b in range(1, bars + 1)))


_SPANS = [_span(start=1, bars=4, lead=0), _span(start=5, bars=2, lead=1), _span(start=7, bars=2, lead=0, tacet=True),
          _span(start=9, bars=2, lead=0, spun=False), _span(start=11, bars=2, lead=1)]
_GRID = _grid({b: "C" for b in range(1, 5)}, 12)
_BLOCKS = [(1, 4, "D.trade"), (5, 2, "D.imitate"), (7, 2, "D.solo"), (9, 2, "D.pedal"), (11, 2, "D.imitate")]


def _phrase(end: int, close: str) -> Phrase:
    return Phrase(start_bar=end, bars=1, key="G", close_name=close, close=(5, 1))


def _ends(phrases: list[Phrase], spans: list[FigurationSpec] = _SPANS) -> dict[int, frozenset[str]]:
    return device_phrase_ends(figurations=spans, harmonic_grid=_GRID, phrases=phrases, blocks=_BLOCKS, bar_length=_BAR)


def check_the_closes_the_block_seams_and_the_turns() -> None:
    assert _ends([_phrase(4, _AUTHENTIC)]) == {
        4: frozenset({BREATH_KIND_PHRASE, BREATH_KIND_BLOCK_KEY, BREATH_KIND_TURN}),
        6: frozenset({BREATH_KIND_BLOCK_TURN, BREATH_KIND_TURN})}


def check_an_interior_close_is_a_phrase_end_where_nothing_else_is() -> None:
    assert _ends([_phrase(3, _HALF)])[3] == frozenset({BREATH_KIND_PHRASE})


def check_a_terminal_or_final_prep_close_is_refused() -> None:
    assert 3 not in _ends([_phrase(3, PHRASE_CLOSE_TERMINAL)])
    assert 3 not in _ends([_phrase(3, PHRASE_CLOSE_BY_FINAL_PREP)])


def check_a_runner_alone_spans_end_is_refused() -> None:
    """Bar 8 ends the runner-alone span: refused; the same close over an accompanied span is a phrase end."""
    assert 8 not in _ends([_phrase(8, _PLAGAL)])
    accompanied = _SPANS[:2] + [_span(start=7, bars=2, lead=0)] + _SPANS[3:]
    assert BREATH_KIND_PHRASE in _ends([_phrase(8, _PLAGAL)], accompanied)[8]


def check_a_pedal_span_is_refused() -> None:
    assert 10 not in _ends([_phrase(10, _PLAGAL)])
    spun = _SPANS[:3] + [_span(start=9, bars=2, lead=0)] + _SPANS[4:]
    assert BREATH_KIND_PHRASE in _ends([_phrase(10, _PLAGAL)], spun)[10]


def check_the_bodys_last_bar_is_refused() -> None:
    assert 12 not in _ends([_phrase(12, _AUTHENTIC)])
    assert 11 in _ends([_phrase(11, _AUTHENTIC)])


# ---- the arch -----------------------------------------------------------------------------------

def _arch(spin_progressions: tuple[tuple[int, ...], ...]) -> dict[int, frozenset[str]]:
    """HEAD bars 1-2 (part 0), the SPIN spans from bar 3 alternating parts 1 and 0, then a pedal GATHER."""
    head = _span(start=1, bars=2, lead=0)
    spin, start = [], 3
    for i, progression in enumerate(spin_progressions):
        spin.append(_span(start=start, bars=len(progression), lead=1 - i % 2, progression=progression))
        start += len(progression)
    gather = _span(start=start, bars=2, lead=0, spun=False)
    return arch_phrase_ends(figurations=[head, *spin, gather], head=head, spin=spin)


def check_the_arch_breathes_at_its_head_end_its_seams_and_its_spin_end() -> None:
    assert STATIONS_SPIN == (4, 7, 3, 6, 2)
    assert _arch((STATIONS_SPIN, STATIONS_SPIN)) == {
        2: frozenset({BREATH_KIND_HEAD, BREATH_KIND_TURN}),
        7: frozenset({BREATH_KIND_SEAM, BREATH_KIND_TURN}),
        12: frozenset({BREATH_KIND_SEAM, BREATH_KIND_SPIN_END})}


def check_a_hand_trade_alone_is_no_arch_phrase_end() -> None:
    """The second spin span's hand-trade at bar 9 (part 1 to 0) falls mid-circle: no phrase end."""
    ends = _arch(((4, 7, 3, 6, 2, 4, 7), (3, 6, 2)))
    assert 9 not in ends and ends[7] == frozenset({BREATH_KIND_SEAM})


def check_a_seam_read_off_a_bar_index_is_refused() -> None:
    """A progression whose last station falls off the five-bar period: the seam is where ii IS (bar 5), never the
    period's bar (bar 7, where only the hand-trade falls)."""
    ends = _arch(((4, 7, 2, 6, 3), STATIONS_SPIN))
    assert ends.get(5) == frozenset({BREATH_KIND_SEAM}) and 7 not in ends
