"""Seeded sections, harmonic paths and rhythmic profiles for the organ toccata."""

from fractions import Fraction
from random import Random

from common.domain import ResolvedBrief
from composition_model.manual_excursion import excursion_key_marks
from composition_model.manual_development_rules import development_bars, draw_lead_phrase
from composition_model.manual_handoff_rules import Continuation, OpeningArrival
from composition_model.manual_pedal_point import TONIC_PEDAL_BARS
from composition_model.manual_prize_rules import draw_body_layout, max_prize_bars, prize_bars, prize_key_marks, prize_work
from planner.fixed_roots import FixedRoot
from planner.harmonic_grammar import OPEN_CLOSE
from planner.key_planner import dominant, relative, subdominant
from planner.phrase_plan import plan_phrased_body
from rng import RngSource
from tracer import Tracer

MANUAL_PEDAL_METRE: tuple[int, int] = (4, 4)

# Distinct stream: the form is queried both before and after the harmony plan.
_FORM_SALT = 459701
_NAMES = ("manual opening", "pedal entry and sequence", "runs and chordal replies")
_OPENING_LENGTHS = (4, 5, 6)
_PEDAL_LENGTHS = (3, 4, 5)
_REPLY_LENGTHS = (4, 5, 6)
_LENGTH_MENUS = (_OPENING_LENGTHS, _PEDAL_LENGTHS, _REPLY_LENGTHS)
_DEVELOPMENT_BARS = development_bars()
BODY_BARS_RANGE = (sum(min(menu) for menu in _LENGTH_MENUS) + _DEVELOPMENT_BARS,
                   sum(max(menu) for menu in _LENGTH_MENUS) + _DEVELOPMENT_BARS + max_prize_bars())
_QUARTER = Fraction(1, 4)
_HALF = Fraction(1, 2)
_EIGHTH = Fraction(1, 8)
_SIXTEENTH = Fraction(1, 16)


def _original_lengths(brief: ResolvedBrief) -> tuple[int, ...]:
    rng = Random(brief.seed + _FORM_SALT)
    return tuple(rng.choice(menu) for menu in _LENGTH_MENUS)


def section_lengths(brief: ResolvedBrief) -> tuple[int, ...]:
    opening, entry, reply = _original_lengths(brief)
    if prize_work(brief):
        _, lead = draw_lead_phrase(seed=brief.seed)
        return opening, entry, len(lead) + _DEVELOPMENT_BARS + prize_bars(brief)
    return opening, entry, reply + _DEVELOPMENT_BARS


def body_key_journey(brief: ResolvedBrief) -> list[tuple[int, str]]:
    opening, entry, _ = _original_lengths(brief)
    _, transfer = draw_lead_phrase(seed=brief.seed)
    bar = 1 + opening + entry + len(transfer)
    home = brief.home_key
    away = subdominant(home)
    keys = {"home": home, "relative": relative(home), "subdominant": away,
            "relative_subdominant": relative(away), "dominant": dominant(home)}
    journey = [(1, home)]
    for phrase in draw_body_layout(brief):
        key = keys[phrase.area]
        if key != journey[-1][1]:
            journey.append((bar, key))
        journey.extend(excursion_key_marks(entries=phrase.entries, start_bar=bar, key=key, seed=brief.seed))
        journey.extend(prize_key_marks(blocks=phrase.blocks, start_bar=bar, key=key, seed=brief.seed))
        bar += len(phrase.entries)
    return journey


def harmonic_sections(*, brief: ResolvedBrief, handoff: OpeningArrival, rng: RngSource,
                      tracer: Tracer) -> tuple[tuple[str, tuple[int, ...]], ...]:
    """Keep the exposed subject entries in their home harmony and draw the routes between them."""
    lengths = _original_lengths(brief)
    starts = (1, 1 + lengths[0], 1 + sum(lengths[:2]))
    fixed = {bar: FixedRoot(key=brief.home_key, degree=1) for bar in starts}
    if handoff.continuation is Continuation.TONIC_PEDAL:
        fixed.update({bar: FixedRoot(key=brief.home_key, degree=1) for bar in range(1, TONIC_PEDAL_BARS + 1)})
    seam = starts[1]
    assert len(handoff.body) <= lengths[1], f"{handoff.name}: body entries do not fit the pedal phrase"
    if handoff.arrival_degree is not None:
        fixed[seam - 1] = FixedRoot(key=brief.home_key, degree=handoff.arrival_degree)
    fixed.update({seam + i: FixedRoot(key=brief.home_key, degree=event.degree)
                  for i, event in enumerate(handoff.body) if event.degree is not None})
    roots, phrases = plan_phrased_body(start_bar=1, bars=sum(lengths), key_journey=[(1, brief.home_key)],
                                      rng=rng, terminal_close=OPEN_CLOSE, fixed=fixed)
    groups = tuple((name, roots[bar - 1:bar - 1 + length])
                   for name, bar, length in zip(_NAMES, starts, lengths, strict=True))
    tracer.trace_decision(f"L2s Organ section lengths: {lengths}; harmony: {groups}")
    tracer.trace_decision(f"L2s Organ harmony phrases: {[(p.start_bar, p.close_name) for p in phrases]}")
    return groups


RunProfile = tuple[Fraction, tuple[Fraction, ...], bool]


def draw_run_profile(*, index: int, chordal: bool, rng: RngSource) -> RunProfile:
    """Reserve the exposed answer at the seam and draw the intervening phrases."""
    if index == 0:
        return (_QUARTER, (_SIXTEENTH,) * 8, True) if chordal else (_HALF, (_EIGHTH,) * 4, False)
    rhythm = rng.choice(((_SIXTEENTH,) * 6, (_EIGHTH,) * 4,
                         (_EIGHTH, _SIXTEENTH, _SIXTEENTH, _QUARTER),
                         (_SIXTEENTH,) * 8 + (_EIGHTH,) * 2))
    offset = 1 - sum(rhythm, Fraction(0)) if chordal and rng.choice((False, True)) else Fraction(0)
    fifth_above = chordal and rng.choice((False, True))
    return offset, rhythm, fifth_above
