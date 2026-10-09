"""The ARIOSO (docs/Tier3_Design/toccata/toccata_implement.md S4f): its ornaments (planner.ornament_devices), its plan
of one sigh (planner.arioso_plan) and its struck entry (planner.arioso_struck), each rule with fixtures it must
reject."""
from __future__ import annotations

from dataclasses import replace
from fractions import Fraction

import pytest

from common.constants_duration import VALID_DURATIONS
from common.domain import HarmonicSlot
from common.domain_chordal import ChordalPlan, ChordalStrike
from planner.arioso_accompaniment import accompaniments, plays, pool
from planner.arioso_plan import ARIOSO, BASS, CARRIERS, INNER, TOP, arioso_roles, carried, plan_arioso, sighs
from planner.arioso_struck import struck_arrivals
from planner.idea_plan import INNER_CARRIES
from planner.body_witnesses import load_body_witnesses
from planner.cell_rows import HALF, CellRow, Line
from planner.chordal_figure import generic
from planner.opening_witnesses import opening_witnesses_path
from planner.ornament_devices import TRILL, TURN, clean, ornamented
from planner.rhythm_devices import BROADENED, PLAIN, apply
from planner.sigh_rates import EIGHTH, QUARTER, RATES, SIXTEENTH, at_rate

_F = Fraction
_EMPTY: Line = Line((), ())
# 910/1's sigh as mined: a quarter, then the note repeated, then a semitone down (`0 1/4 3/8`, steps `0 0 -1`).
_SIGH: CellRow = CellRow(top=Line((_F(0), _F(1, 4), _F(3, 8)), (0, 0, -1)), bass=Line((_F(0), _F(1, 4)), (0, 2)),
                         inner=_EMPTY, count=1, works=("test",))


def _cell(top: Line) -> CellRow:
    return CellRow(top=top, bass=_EMPTY, inner=_EMPTY, count=1, works=("t",))


def _scale(line: Line) -> list[int]:
    """The line's notes as scale positions from its head (the way `chordal_figure.line_notes` reads its steps)."""
    out = [0]
    for s in line.steps:
        out.append(out[-1] + generic(s))
    return out[1:]


def _cells() -> tuple[CellRow, ...]:
    return load_body_witnesses(opening_witnesses_path(named="manualiter_toccata/t2.yaml", source="test")).cells


def check_a_trill_takes_the_note_that_falls_on_by_a_step() -> None:
    done = ornamented(_SIGH)
    assert done is not None and done[1] == TRILL
    # The repeated note at 1/4 (an eighth, then a semitone down) takes it: four 32nds from 1/4, the fall at 3/8 kept.
    assert done[0].top.onsets == (_F(0), _F(1, 4), _F(9, 32), _F(5, 16), _F(11, 32), _F(3, 8))
    assert _scale(done[0].top) == [0, 1, 0, 1, 0, -1]


def check_a_turn_takes_a_note_that_rises_on_and_keeps_its_hold() -> None:
    done = ornamented(_cell(Line((_F(0), _F(1, 4)), (0, 2))))
    assert done is not None and done[1] == TURN
    assert done[0].top.onsets == (_F(0), _F(1, 8), _F(5, 32), _F(3, 16), _F(7, 32), _F(1, 4))
    assert _scale(done[0].top) == [0, 1, 0, -1, 0, 1]
    assert all(v in VALID_DURATIONS for v in done[0].top.lengths)


def check_no_ornament_writes_an_illegal_value() -> None:
    """The values an ornament ADDS are legal (a mined cell's own values are Bach's, untouched)."""
    for cell in _cells():
        done = ornamented(cell)
        assert done is None or set(done[0].top.lengths) - set(cell.top.lengths) <= VALID_DURATIONS, cell


@pytest.mark.parametrize("top", [
    Line((_F(0), _F(1, 8), _F(1, 4), _F(3, 8)), (0, 0, 0, 0)),        # nothing moves on by a step
    Line((_F(0), _F(1, 16), _F(1, 8)), (0, -1, -2)),                   # no note of an eighth moves on
    Line((_F(0), _F(1, 4)), (0, 5)),                                    # the note moves on by a leap
    Line((_F(0), _F(7, 32)), (0, -1)),                                  # its hold would be a dotted 16th (3/32)
    Line((_F(0), _F(1, 16), _F(3, 16)), (0, -2, -1)),                   # unheld, reached by a step down: the trill
])                                                                      # would strike the note before again
def check_an_ornament_refuses_where_it_does_not_apply(top: Line) -> None:
    assert ornamented(_cell(top)) is None


def check_the_sighs_are_bachs_arioso_shapes_only() -> None:
    pool = sighs(_cells())
    assert pool and all(c.speed == _F(1, 8) and -2 <= c.top.steps[-1] <= -1 and c.top.lengths[-2] >= _F(1, 8)
                        and all(abs(s) <= 4 for s in c.top.steps[1:]) for c in pool)
    assert any(c.top.steps == (0, 0, -1) for c in pool), "910/1's own sigh is in the pool"
    for refused in (Line((_F(0), _F(1, 4)), (0, 2)),                    # rises: no sigh
                    Line((_F(0), _F(1, 8), _F(1, 4), _F(3, 8)), (0, 7, 5, -2)),   # 911's arpeggio: leaps a fifth
                    Line((_F(0), _F(3, 8), _F(7, 16)), (0, 2, -1))):   # falls from a 16th
        assert not sighs((_cell(refused),)), refused


def check_the_arioso_is_one_sigh_passed_in_turn_its_rhythm_renewed() -> None:
    for seed in range(40):
        stretches = plan_arioso(cells=_cells(), start=8, bars=16, area_starts=(8, 12, 15, 17, 19), seed=seed)
        assert sum(s.idea.bars for s in stretches) == 16
        assert len({s.idea.cell for s in stretches}) == 1 and all(s.idea.kind == ARIOSO for s in stretches)
        assert all(1 <= s.idea.bars <= 2 for s in stretches)
        assert all(not (s.idea.start_bar < a < s.idea.start_bar + s.idea.bars) for s in stretches for a in (12, 15))
        # The RATE changes at every stretch (toccata.md S6t.2); the device only re-times a stretch at the eighth.
        assert all(a.rate != b.rate for a, b in zip(stretches, stretches[1:]))
        eighths = [s for s in stretches if s.rate == EIGHTH]
        assert all(a.idea.device != b.idea.device for a, b in zip(eighths, eighths[1:]))
        assert all(s.idea.device == PLAIN for s in stretches if s.rate != EIGHTH)
        assert [s.carrier for s in stretches] == [CARRIERS[k % 3] for k in range(len(stretches))]
        assert all(s.rate != QUARTER for s in stretches if s.carrier == INNER), "an inner stretch never at the quarter"


def check_every_rate_is_drawn_about_evenly() -> None:
    drawn = [s.rate for seed in range(40)
             for s in plan_arioso(cells=_cells(), start=8, bars=16, area_starts=(8,), seed=seed)]
    assert all(drawn.count(r) > len(drawn) // 5 for r in RATES), {r: drawn.count(r) for r in RATES}


def check_every_device_keeps_the_sighs_every_attack() -> None:
    for seed in range(40):
        for s in plan_arioso(cells=_cells(), start=8, bars=16, area_starts=(8,), seed=seed):
            if s.rate != EIGHTH:
                continue
            for where in (TOP, BASS):
                plain = carried(s.idea.cell, where)
                done = apply(s.idea.device, plain)
                assert done is not None and len(done.top.onsets) >= len(plain.top.onsets), (s.idea.device, plain)


def check_every_half_bar_plays_the_sigh_in_its_carrier_never_fragmented() -> None:
    stretches = plan_arioso(cells=_cells(), start=8, bars=16, area_starts=(8,), seed=3)
    half_bars = arioso_roles(stretches)
    assert len(half_bars) == 32
    k = 0
    for s in stretches:
        plain = carried(s.idea.cell, s.carrier)
        plain = plain if s.inner is None or s.carrier == INNER else replace(plain, inner=s.inner)
        for j in range(2 * s.idea.bars):
            role = half_bars[k]
            assert role.alternates[-1] == plain and len(role.alternates) <= 2
            assert role.kind == {TOP: "cell", INNER: INNER_CARRIES}.get(s.carrier, "answer")
            part = s.carrier
            line, rated = getattr(role.cell, part), getattr(at_rate(plain, s.rate, part=part), part)
            assert len(line.onsets) >= len(rated.onsets) and line.steps[-1] == rated.steps[-1] < 0  # the fall kept
            assert s.idea.device != BROADENED or j == 2 * s.idea.bars - 1 or role.alternates[-1] == role.cell
            assert all(o < HALF for o in role.cell.top.onsets)
            k += 1


# 911/1's falling sigh in eighths (`0 1/8 1/4 3/8`, steps `0 -2 -1 -2`): C/1000's and D/1010's.
_FALLING: Line = Line((_F(0), _F(1, 8), _F(1, 4), _F(3, 8)), (0, -2, -1, -2))


def check_in_the_bass_the_sigh_leads_and_the_top_holds() -> None:
    """S6y: the answer once handed the top the sigh's own bass line (910/1's: held, then a step up), and over one chord
    the top rocked on two notes; now the sigh sounds in the bass and the top holds its head."""
    answer = carried(_SIGH, BASS)
    assert answer.bass == _SIGH.top and answer.top == _EMPTY
    assert carried(_SIGH, TOP) == _SIGH
    # S6bb: in an inner part the sigh is the inner line the walker plays; the top holds, the bass keeps the sigh's own.
    inner = carried(_SIGH, INNER)
    assert inner.inner == _SIGH.top and inner.top == _EMPTY and inner.bass == _SIGH.bass


def check_the_quarter_is_the_sighs_fall_alone() -> None:
    # In the top, the appoggiatura: a step above the head on the beat, falling onto the head (S6t.4).
    done = at_rate(_cell(_FALLING), QUARTER, part="top")
    assert done is not None and done.top == Line((_F(0), _F(1, 4)), (2, -2)) and _scale(done.top) == [1, 0]
    sigh = at_rate(_SIGH, QUARTER, part="top")
    assert sigh is not None and sigh.top == Line((_F(0), _F(1, 4)), (1, -1)) and sigh.bass == _SIGH.bass
    # In the bass, the root struck, then the fall: a passing step into the next root.
    bass = at_rate(CellRow(top=_EMPTY, bass=_FALLING, inner=_EMPTY, count=1, works=("t",)), QUARTER, part="bass")
    assert bass is not None and bass.bass == Line((_F(0), _F(1, 4)), (0, -2))


def check_the_sixteenth_divides_each_eighth_but_the_fall_by_a_step() -> None:
    done = at_rate(_cell(_FALLING), SIXTEENTH, part="top")
    assert done is not None and done.top.onsets == tuple(_F(k, 16) for k in range(7))
    # Each note before the arrival turns to its upper neighbour (the next a step down): 0 1 -1 0 -2 -1 -3.
    assert _scale(done.top) == [0, 1, -1, 0, -2, -1, -3]
    # 910/1's sigh: its quarter stays whole, the repeated note's eighth turns up, the fall's arrival kept.
    sigh = at_rate(_SIGH, SIXTEENTH, part="top")
    assert sigh is not None and sigh.top.onsets == (_F(0), _F(1, 4), _F(5, 16), _F(3, 8))
    assert _scale(sigh.top) == [0, 0, 1, -1]


def check_a_rate_refuses_where_it_does_not_apply() -> None:
    assert at_rate(_cell(Line((_F(0), _F(1, 4)), (0, -1))), SIXTEENTH, part="top") is None   # no eighth to divide
    with pytest.raises(AssertionError, match="falls at its end"):
        at_rate(_cell(Line((_F(0), _F(1, 4)), (0, 2))), QUARTER, part="top")                  # no sigh: it rises
    with pytest.raises(AssertionError, match="unknown sigh rate"):
        at_rate(_cell(_FALLING), "half", part="top")


def check_the_sixteenths_are_read_for_an_augmented_second_where_asked() -> None:
    """F-sharp falling a scale step to E-flat over V of G minor in 16ths (the critique's M5): refused once the reading
    takes the 16ths, passed by the 32nds-only reading the fast section keeps."""
    v = HarmonicSlot(start=_F(0), end=HALF, local_key="Gm", function="D", numeral="V", root_pc=2,
                     chord_pcs=frozenset({2, 6, 9}), raised_natural_pcs=frozenset({5}), is_dominant_prep=True)
    line = Line((_F(0), _F(1, 16), _F(1, 8)), (0, -2, 2))
    assert clean(line=line, onset=_F(0), slot=v)
    assert not clean(line=line, onset=_F(0), slot=v, quick=_F(1, 16))
    assert not clean(line=line, onset=_F(0), slot=v, quick=_F(1, 16), by_step=True)
    # A minor third is no augmented second: A down two scale steps to F-sharp, three semitones, passes the arioso's
    # reading by the interval (S6t.4); the fast section's reading by three semitones still refuses it (S6t.6).
    third = Line((_F(0), _F(1, 16), _F(1, 8)), (0, -4, 4))
    assert clean(line=third, onset=_F(0), slot=v, quick=_F(1, 16), by_step=True)
    assert not clean(line=third, onset=_F(0), slot=v, quick=_F(1, 16))


def check_an_inner_line_plays_only_where_every_move_is_a_third_or_less() -> None:
    assert plays(Line((_F(0), _F(1, 4)), (0, 0)))                        # the re-strike at the beat (Bach's commonest)
    assert plays(Line((_F(0), _F(1, 4)), (0, -2)))                       # a step down there
    assert not plays(Line((_F(0), _F(1, 16), _F(1, 8)), (0, 9, -11)))    # 911/1's sigh's: a sixth, then a seventh
    assert not plays(Line((_F(0),), (0,)))                               # held: no move after the strike
    lines = pool(_cells(), speed=_F(1, 8))
    assert len(lines) >= 2 and all(plays(line) for line, _n in lines)


def check_the_accompaniment_is_drawn_only_where_the_sighs_inner_line_does_not_play() -> None:
    walking = CellRow(top=_FALLING, bass=_EMPTY, inner=Line((_F(0), _F(1, 4)), (0, -3)), count=1, works=("t",))
    assert accompaniments(walking, cells=_cells(), stretches=6, seed=1) == (None,) * 6
    leaping = replace(walking, inner=Line((_F(0), _F(1, 16), _F(1, 8)), (0, 9, -11)))
    drawn = accompaniments(leaping, cells=_cells(), stretches=12, seed=1)
    assert all(line is not None and plays(line) for line in drawn)
    assert all(a != b for a, b in zip(drawn, drawn[1:])), "never the stretch before's"


def check_an_arioso_without_a_sigh_is_refused() -> None:
    with pytest.raises(AssertionError, match="sigh cell"):
        plan_arioso(cells=(_cell(Line((_F(0), _F(1, 8)), (0, 2))),), start=8, bars=4, area_starts=(8,), seed=1)


def _plan(bass: int, top: int) -> ChordalPlan:
    return ChordalPlan(witness="t", strikes=(ChordalStrike(onset=_F(0), duration=HALF, bass=bass, opens_slot=True),),
                       lines={0: ((_F(0), HALF, top),), 3: ((_F(0), HALF, bass),)}, suspensions=(), cost=0,
                       tried=1, fallbacks=())


def check_the_entry_doubles_the_bass_an_octave_below_for_as_long() -> None:
    struck, why = struck_arrivals(plan=_plan(48, 72), onsets=(_F(0),), part=3, floor=29, bodies=())
    assert struck == {3: ((_F(0), HALF, 36),)} and not why


def check_the_entry_is_not_doubled_under_the_compass_and_a_plan_refuses_a_stray_struck_note() -> None:
    struck, why = struck_arrivals(plan=_plan(40, 72), onsets=(_F(0),), part=3, floor=29, bodies=())
    assert struck == {3: ()} and why
    with pytest.raises(AssertionError, match="struck notes"):
        ChordalPlan(**{**_plan(48, 72).__dict__, "struck": {3: ((_F(0), _F(1, 4), 36),)}})
