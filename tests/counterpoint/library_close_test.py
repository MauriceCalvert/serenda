# Degree convention: 1-based (tonic=1, leading tone=7)
# Duration convention: whole-note units; the close's values are grid cells of _UNIT

"""The library's close (counterpoint.library_close; subject_quality_first.md addendum A5, operator ruling E1):
the final degree drawn first from Bach's endings over all seven degrees, exactly one lead, both seams clean, any
open leading-note duty paid, the final kept off the subject's first pitch while another seat exists, the values
Bach's and seated on the metric grid -- and every refusal. Properties over the committed tables, never past
output (E008). C major and level 0 = C unless stated."""
from __future__ import annotations

import math
import random
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from statistics import NormalDist

import pytest

from counterpoint.gesture_spin import weighted_key
from counterpoint.library_close import _approach, close_seats, draw_close_values, library_close
from counterpoint.spin_seam import SpinContext, line_degrees, realised
from counterpoint.spin_table import spin_tables
from counterpoint.subject_endings import close_approaches, close_value_pairs, ending_weights
from theory.leading_tone_duty import duty_broken, open_duties
from theory.melodic_leap import clean
from theory.metric_grid import MetricState, state_after

_UNIT: Fraction = Fraction(1, 16)
_EIGHTH: Fraction = Fraction(1, 8)
_METRE: tuple[int, int] = (4, 4)
_ALL: frozenset[int] = frozenset(range(1, 8))
_HEADS: tuple[tuple[int, ...], ...] = ((0, 2, 4), (0, -1, 0, 1, 2, 3))
# An 8th lead then a crotchet final at the end of a 4/4 bar: the lead at 5/8, the final on beat 4.
_VALUES: tuple[int, int] = (2, 4)
_STATE: MetricState = MetricState(metre=_METRE, onset=Fraction(5, 8))
_SE_LINE: tuple[int, ...] = (0, 2, 4, 3, 2, 1)
_SE_CLOSES: int = 30_000
_SE_BOUND: float = 3.0
_FAMILY_ERROR: float = 0.01


def _ctx(head: tuple[int, ...] = (0, 2, 4), key: str = "C", opening: int = 1) -> SpinContext:
    h = len(head)
    return SpinContext(head_levels=head, head_values=(_EIGHTH,) * h, head_class="arpeggio", opening_degree=opening,
                       home_key=key, metre=_METRE, h=h, table=spin_tables()[h], unit=_UNIT)


def _close(line: list[int], ctx: SpinContext, seed: int, *, state: MetricState = _STATE,
           values: tuple[int, int] = _VALUES) -> list[tuple[int, int]] | None:
    return library_close(line_levels=line, ctx=ctx, state=state, values=values, rng=random.Random(seed))


def _drawn_degree(opening: int, seed: int) -> int:
    """The final degree library_close draws FIRST from a fresh rng of *seed*: ending_weights over all seven."""
    weights = ending_weights(_ALL, opening)
    return weighted_key({d: float(w) for d, w in weights.items()}, sorted(weights), random.Random(seed))


def _cases() -> list[tuple[list[int], SpinContext]]:
    """Exhaustive: the chain's last note at every level -14..14 after each fixture head, openings 1 and 5, C and
    Am."""
    return [([*head, near], _ctx(head, key, opening)) for head in _HEADS for near in range(-14, 15)
            for opening in (1, 5) for key in ("C", "Am")]


def check_every_close_keeps_the_contract_exhaustively() -> None:
    """Over near -14..14 x openings 1/5 x C/Am x two heads x 3 seeds: exactly one lead, never the chain's last
    note; the final never a unison with the lead; both seams clean on the whole line's realisation (A3); no
    leading-note duty broken over the closed line, an open one paid (A4); the final on the degree drawn first;
    the values the ones passed. Non-vacuous: most cases close and some carried an open duty."""
    closed, paid = 0, 0
    for line, ctx in _cases():
        for seed in range(3):
            out = _close(line, ctx, seed)
            if out is None:
                continue
            closed += 1
            assert len(out) == 2 and [cells for _level, cells in out] == list(_VALUES)
            (lead, _lc), (final, _fc) = out
            joined = [*line, lead, final]
            midi, _alt = realised(levels=joined, ctx=ctx)
            degrees = line_degrees(levels=joined, opening_degree=ctx.opening_degree)
            assert lead != line[-1] and final != lead and midi[-2] != midi[-3] and midi[-1] != midi[-2]
            assert clean(levels=lead - line[-1], semitones=midi[-2] - midi[-3])
            assert clean(levels=final - lead, semitones=midi[-1] - midi[-2])
            assert not duty_broken(levels=joined, degrees=degrees, key=ctx.home_key, bound_from=ctx.h, closed=True)
            assert degrees[-1] == _drawn_degree(ctx.opening_degree, seed)
            paid += bool(open_duties(levels=line, degrees=degrees[:-2], key=ctx.home_key, bound_from=ctx.h))
    assert closed > len(_cases()) * 3 // 2 and paid > 0, f"{closed} closes, {paid} paying an open duty"


def check_the_final_leaves_the_first_pitch_whenever_another_seat_exists() -> None:
    """Exhaustive over the cases and every degree: a seat whose final sounds the subject's first pitch is offered
    only when EVERY qualifying seat does (Bob: "comes back to the note it left")."""
    for line, ctx in _cases():
        for degree in sorted(_ALL):
            seats = close_seats(line_levels=line, ctx=ctx, degree=degree)
            home = [seat for seat in seats if _sounds_first_pitch(line, seat, ctx)]
            assert not home or len(home) == len(seats), (line, ctx.home_key, ctx.opening_degree, degree, seats)


def _sounds_first_pitch(line: list[int], seat: tuple[int, int], ctx: SpinContext) -> bool:
    midi, _alt = realised(levels=[*line, *seat], ctx=ctx)
    return midi[-1] == midi[0]


def check_a_first_pitch_seat_that_qualifies_is_not_offered_beside_others() -> None:
    """MUST-REJECT: after C E G D, B3 -> C4 is a qualifying close onto degree 1 (a semitone up, Bach's (1, 1)),
    and it is withheld because C4 is the first pitch while C5 and C3 seats qualify."""
    line, ctx = [0, 2, 4, 1], _ctx()
    assert _approach(line=line, lead=-1, final=0, ctx=ctx, approaches=close_approaches()) == ((1, 1), True)
    seats = close_seats(line_levels=line, ctx=ctx, degree=1)
    assert (-1, 0) not in seats and seats and all(final != 0 for _lead, final in seats)


def check_a_seat_breaking_an_open_duty_is_not_offered() -> None:
    """MUST-REJECT (A4, LN-b): C E G B leaves the leading note B open; B -> G -> E (a third down into Bach's (-2,
    -3) approach) drops it by a leap, and no such seat is offered, though both its seams are clean."""
    line, ctx = [0, 2, 4, 6], _ctx()
    joined = [*line, 4, 2]
    degrees = line_degrees(levels=joined, opening_degree=1)
    assert open_duties(levels=line, degrees=degrees[:-2], key="C", bound_from=3) == (3,)
    assert duty_broken(levels=joined, degrees=degrees, key="C", bound_from=3, closed=True)
    assert clean(levels=-2, semitones=-4) and clean(levels=-2, semitones=-3) and close_approaches()[(-2, -3)] > 0
    seats = close_seats(line_levels=line, ctx=ctx, degree=3)
    assert seats and (4, 2) not in seats
    assert all(not duty_broken(levels=[*line, *seat], degrees=line_degrees(levels=[*line, *seat], opening_degree=1),
                               key="C", bound_from=3, closed=True) for seat in seats)


def check_a_peak_leading_note_lead_is_not_left_unpaid_at_the_end() -> None:
    """MUST-REJECT (A4, LN-a over the CLOSED line): after C E G A, a lead on B4 -- the peak, climbed to -- falling
    a step to A4 (Bach's (-1, -2)) is refused: the subject ends inside its two-note window, so the open line's check
    carries it and only the closed one breaks it. Its rise into C5 is offered."""
    line, ctx = [0, 2, 4, 5], _ctx()
    joined = [*line, 6, 5]
    degrees = line_degrees(levels=joined, opening_degree=1)
    assert not duty_broken(levels=joined, degrees=degrees, key="C", bound_from=3, closed=False)
    assert duty_broken(levels=joined, degrees=degrees, key="C", bound_from=3, closed=True)
    assert (6, 5) not in close_seats(line_levels=line, ctx=ctx, degree=6)
    assert close_seats(line_levels=line, ctx=ctx, degree=1).get((6, 7)) == (1, 1)


def check_a_line_over_the_ambitus_cap_is_refused() -> None:
    """MUST-REJECT (D008): a line already spanning two octaves has no qualifying seat, so the close refuses."""
    line, ctx = [0, 2, 4, 14], _ctx()
    assert all(not close_seats(line_levels=line, ctx=ctx, degree=d) for d in sorted(_ALL))
    assert all(_close(line, ctx, seed) is None for seed in range(20))


def _at(onset: Fraction) -> MetricState:
    return MetricState(metre=_METRE, onset=onset)


def check_a_lead_value_off_its_grid_is_refused() -> None:
    """MUST-REJECT (A1): an 8th lead on an odd 16th (M1); a crotchet lead off the beat; a final across the bar
    line (M2); a lead covering a beat after a covered one (M3). The same values seat where the grid admits them."""
    line, ctx = [0, 2, 4, 3, 2, 1], _ctx()
    assert _close(line, ctx, 0, state=_at(Fraction(9, 16)), values=(2, 1)) is None
    assert _close(line, ctx, 0, state=_at(Fraction(10, 16)), values=(2, 1)) is not None
    assert _close(line, ctx, 0, state=_at(Fraction(3, 8)), values=(4, 2)) is None
    assert _close(line, ctx, 0, state=_at(Fraction(1, 2)), values=(4, 2)) is not None
    assert _close(line, ctx, 0, state=_at(Fraction(3, 4)), values=(2, 4)) is None
    covered = state_after(values=[_EIGHTH, Fraction(1, 4)], metre=_METRE)
    assert covered.covered and not covered.on_beat
    assert _close(line, ctx, 0, state=covered, values=(3, 2)) is None
    assert _close(line, ctx, 0, state=covered, values=(2, 2)) is not None


def check_the_drawn_values_are_bachs_and_seat_at_their_onsets() -> None:
    """Over 1- and 2-bar 4/4 and 3/4 ends: every drawn pair is one of Bach's close pairs on the grid, its lead
    and final admitted at the onsets laid back from the end, a lead as long as the beat on a beat."""
    frames = (((4, 4), Fraction(1)), ((4, 4), Fraction(2)), ((3, 4), Fraction(3, 4)), ((3, 4), Fraction(3, 2)))
    for metre, end in frames:
        bach = close_value_pairs([_UNIT * k for k in range(1, 17)])
        for seed in range(400):
            cells = draw_close_values(end=end, metre=metre, unit=_UNIT, rng=random.Random(seed))
            assert cells is not None
            lead, final = cells[0] * _UNIT, cells[1] * _UNIT
            assert (lead, final) in bach
            state = MetricState(metre=metre, onset=end - lead - final)
            assert state.admits(lead) and state.after(lead).admits(final)
            assert lead < Fraction(1, 4) or state.on_beat


def check_no_values_seat_in_a_subject_too_short_for_them() -> None:
    """MUST-REJECT (D008): no pair of Bach's fits in one 16th, so the draw refuses; two 16ths take his 16th pair."""
    assert draw_close_values(end=_UNIT, metre=_METRE, unit=_UNIT, rng=random.Random(0)) is None
    assert draw_close_values(end=2 * _UNIT, metre=_METRE, unit=_UNIT, rng=random.Random(0)) == (1, 1)


@lru_cache(maxsize=None)
def _population(opening: int) -> tuple[tuple[int, tuple[int, int]], ...]:
    """Half of the 30,000 seeded closes of the fixture line: (final degree, approach) per close, C then Am, every
    close on its OWN seed (the degree is the first draw of its rng, so a seed shared by the two keys would draw
    one degree twice and halve the sample the SE assumes)."""
    out: list[tuple[int, tuple[int, int]]] = []
    per_key: int = _SE_CLOSES // 4
    for index, key in enumerate(("C", "Am")):
        ctx = _ctx(key=key, opening=opening)
        for seed in range(index * per_key, (index + 1) * per_key):
            closed = _close(list(_SE_LINE), ctx, seed)
            assert closed is not None, (key, opening, seed)
            (lead, _lc), (final, _fc) = closed
            midi, _alt = realised(levels=[*_SE_LINE, lead, final], ctx=ctx)
            degree = line_degrees(levels=[final], opening_degree=opening)[0]
            out.append((degree, (final - lead, midi[-1] - midi[-2])))
    return tuple(out)


@pytest.mark.parametrize("opening", (1, 5))
def check_the_final_degree_shares_equal_bachs_endings(opening: int) -> None:
    """E1: over 15,000 seeded closes per opening degree (30,000 in all), every final degree's share lies within
    3 SE of ending_weights over all seven degrees -- the degree drawn first is never redrawn."""
    closes = _population(opening)
    counts = Counter(degree for degree, _approach_key in closes)
    for degree, weight in ending_weights(_ALL, opening).items():
        p = float(weight)
        se = math.sqrt(p * (1 - p) / len(closes))
        assert abs(counts[degree] / len(closes) - p) <= _SE_BOUND * se, (degree, counts[degree], p)


def check_the_approach_is_drawn_by_bachs_count_over_the_offered_seats() -> None:
    """A5 step 4: on the fixture line in C, the closes onto each degree take each offered approach at Bach's count
    renormalised over the approaches its seats make; every share within a Bonferroni bound (family error 1%)."""
    closes = _population(1)[:_SE_CLOSES // 4]
    counts = close_approaches()
    offered = {degree: sorted(set(close_seats(line_levels=list(_SE_LINE), ctx=_ctx(), degree=degree).values()))
               for degree in sorted(_ALL)}
    bound = NormalDist().inv_cdf(1 - _FAMILY_ERROR / (2 * sum(map(len, offered.values()))))
    for degree, approaches in offered.items():
        taken = Counter(approach for d, approach in closes if d == degree)
        assert set(taken) <= set(approaches)
        mass, n = sum(counts[a] for a in approaches), sum(taken.values())
        for approach in approaches:
            p = counts[approach] / mass
            assert abs(taken[approach] / n - p) <= bound * math.sqrt(p * (1 - p) / n), (degree, approach, taken, p)
