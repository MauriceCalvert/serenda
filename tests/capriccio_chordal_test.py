"""The Adagio's chordal body as a sequence of ideas (docs/Tier3_Design/toccata.md S6h.3, S6i.3): its strikes
(planner.chordal_strikes), the cells and their development (planner.cell_rows, planner.idea_plan), a line realised by
its exact intervals (planner.chordal_figure), the suspension rule (planner.chordal_suspend) and the lines
(planner.chordal_lines). Each rule ships the input it must refuse."""
from __future__ import annotations

from dataclasses import replace
from fractions import Fraction

import pytest

from common.testing.dto_builders import a_slot
from planner.cell_rows import CellRow, Line
from planner.chordal_bass import plan_bass
from planner.chordal_cost import _between_lines, _doubling, _hollow, _joins, _outer_parallels, _tritone_held, _turn
from planner.chordal_clear import head_clear, inner_order
from planner.chordal_cost_arioso import astray, parallel_seconds, resolves_under, returns as _returns, tendency
from planner.chordal_keys import struck_held
from planner.chordal_figure import dissonant, generic, leans, line_notes, playable_top, resolvable, unresolved
from planner.chordal_heads import ChordalRequest, Step
from planner.chordal_options import options
from planner.chordal_lines import part_line
from planner.chordal_search import _holds, plan_chordal
from planner.chordal_strikes import plan_strikes
from planner.chordal_suspend import _resolves, head_sets, suspension_option
from planner.idea_kinds import SPEEDS, kind_cells
from planner.idea_plan import INNER_CARRIES, Role, plan_ideas, roles
from planner.rhythm_devices import apply
from playability.playability_body_reach import body_reach
from playability.playability_hand_reach import ReachBody

_Q = Fraction(1, 4)
_E = Fraction(1, 8)
_H = Fraction(1, 2)
_BODY = ReachBody(name="keyboard", voices=(0, 1, 2, 3), reach=body_reach(instrument="harpsichord", hand_span=12))
_I = a_slot(start=Fraction(0), end=_H)                                                     # C E G
_V = a_slot(start=_H, end=Fraction(1), numeral="V", function="D", root_pc=7, chord_pcs=frozenset({7, 11, 2}))
_IV = a_slot(start=_H, end=Fraction(1), numeral="IV", function="PD", root_pc=5, chord_pcs=frozenset({5, 9, 0}))
_NONE = Line((), ())
_V0 = a_slot(start=Fraction(0), end=_H, numeral="V", function="D", root_pc=7, chord_pcs=frozenset({7, 11, 2}))
_HELD = CellRow(top=Line((Fraction(0),), (0,)), bass=Line((Fraction(0),), (0,)), inner=_NONE, count=1, works=("W",))
_RUN = CellRow(top=Line((Fraction(0), _E, _Q, 3 * _E), (0, 4, -3, -2)), bass=Line((Fraction(0),), (0,)),
               inner=Line((Fraction(0), _Q), (0, 2)), count=3, works=("W",))


def _strikes(*, slots=(_I, _V)):
    return plan_strikes(slots=list(slots), start=Fraction(0), end=Fraction(1), value=_H, floor=36, ceiling=55, near=None)


def _req(*, cells=(_HELD, _HELD), slots=(_I, _V), seams: frozenset[Fraction] = frozenset()) -> ChordalRequest:
    strikes = _strikes(slots=slots)
    return ChordalRequest(
        strikes=strikes, slots=slots, roles=tuple(Role(c, "cell") for c in cells),
        bass_notes=[(s.onset, s.duration, s.bass) for s in strikes], following=_I, parts=(0, 1, 2), homes=(67, 60),
        top_range=(53, 89), inner_ranges=((48, 79), (43, 72)), arch=((0.0, 72.0), (1.0, 72.0)), bass_part=3,
        before=None, context={},
        rates=(1.0, 1.0, 1.0), bar=Fraction(1), beat=_Q, metre=(4, 4), body=_BODY, witness="test", seams=seams)


def check_a_strike_never_outlasts_its_half_bar() -> None:
    whole = a_slot(start=Fraction(0), end=Fraction(1))
    strikes = plan_strikes(slots=[whole], start=Fraction(0), end=Fraction(1), value=_H, floor=36, ceiling=55, near=48)
    assert [(s.onset, s.duration, s.opens_slot) for s in strikes] == [(0, _H, True), (_H, _H, False)]


def check_a_line_keeps_its_exact_intervals() -> None:
    """913's broken chord (up a third, down a fourth, down a second) stays one: never a step-path turn (F2)."""
    assert [generic(s) for s in (0, 1, 2, 3, 4, 5, 7, 12, -14)] == [0, 1, 1, 2, 2, 3, 4, 7, -8]
    notes, price = line_notes(line=_RUN.top, onset=Fraction(0), head=72, slot=_I)
    assert [m for _o, _d, m in notes] == [72, 76, 72, 71] and [d for _o, d, _m in notes] == [_E, _E, _E, _E]
    assert price == 0


def check_a_skip_onto_a_non_chord_tone_costs() -> None:
    skip = Line((Fraction(0), _Q), (0, 5))                    # C5 up a fourth to F5 over C E G: a skip to no chord tone
    assert line_notes(line=skip, onset=Fraction(0), head=72, slot=_I)[1] == 1


def check_a_held_line_holds_its_head() -> None:
    assert line_notes(line=Line((), ()), onset=_H, head=60, slot=_V) == ([(_H, _H, 60)], 0)


def check_the_answer_swaps_the_lines_and_inverts() -> None:
    answer = _RUN.answered(inverted=True)
    assert answer.top == Line((Fraction(0),), (0,)) and answer.bass == Line(_RUN.top.onsets, (0, -4, 3, 2))
    assert _RUN.fragment().top == Line(_RUN.top.onsets[:2], _RUN.top.steps[:2])


def _cell(*, top: tuple, bass: tuple) -> CellRow:
    return CellRow(top=Line(tuple(Fraction(o) for o in top), (0,) * len(top)),
                   bass=Line(tuple(Fraction(o) for o in bass), (0,) + (2,) * (len(bass) - 1)), inner=_NONE, count=1,
                   works=("W",))


_EIGHTHS = (_cell(top=("0", "1/8", "1/4", "3/8"), bass=("0",)), _cell(top=("0",), bass=("0", "1/4", "3/8")))
_SIXTEENTHS = (_cell(top=("0", "1/16", "1/8", "3/16"), bass=("0",)), _cell(top=("0",), bass=("0", "1/16", "1/8")))
_THIRTY_SECONDS = (_cell(top=tuple(str(Fraction(k, 32)) for k in range(16)), bass=("0",)),)
_VOCABULARY = _EIGHTHS + _SIXTEENTHS + _THIRTY_SECONDS
_FAST = (CellRow(top=Line((Fraction(0), _E / 2, _E, 3 * _E / 2), (0, 2, 2, 1)),
                 bass=Line((Fraction(0), _E / 2, _E, 3 * _E / 2), (0, -2, -1, -2)), inner=_NONE, count=2,
                 works=("BWV 911/2",)),)


def check_the_body_is_a_chain_of_short_ideas_changing_speed() -> None:
    """S6k.5, S6n: ideas of 1-3 bars, never across a key area's seam; each at another speed than the one before, its
    kind none of the two before (COUNTER excepted); a kind's return replays its first idea's cell (memory)."""
    ideas = plan_ideas(cells=_VOCABULARY, fast=_FAST, start=9, bars=20, area_starts=(9, 18), seed=1)
    assert sum(i.bars for i in ideas) == 20 and all(1 <= i.bars <= 3 for i in ideas)
    assert all(not i.start_bar < 18 < i.start_bar + i.bars for i in ideas), "an idea crosses the seam at bar 18"
    assert all(SPEEDS[a.kind] != SPEEDS[b.kind] for a, b in zip(ideas, ideas[1:]))
    assert all(c.kind not in (a.kind, b.kind) for a, b, c in zip(ideas, ideas[1:], ideas[2:]) if c.kind != "counter")
    for i in ideas:
        first = next(f for f in ideas if f.kind == i.kind)
        assert i.cell == first.cell, f"the {i.kind} at bar {i.start_bar} does not replay its first cell"
    assert all(a.device != b.device or not [d for d in ("dotted", "lombard", "split", "displaced", "crossed",
                                                        "broadened") if apply(d, b.cell) is not None]
               for a, b in zip(ideas, ideas[1:])), "a device repeats where another applies"
    played = roles(ideas)
    assert len(played) == 40 and played[2 * ideas[0].bars - 1].kind in ("fragment", "broadened")
    assert all(i.bars == 1 for i in ideas if i.kind == "heavy"), "struck chords interject, one bar at most"


_RECIT_VOCABULARY = (_cell(top=("0", "1/16", "3/16", "1/4"), bass=("0",)),
                     _cell(top=("0", "1/8", "5/32", "3/16", "3/8"), bass=("0",)),
                     _cell(top=("0", "3/16", "1/4", "5/16"), bass=("0",)))


def check_the_recitative_renews_every_half_bar() -> None:
    """S6l: RECIT draws a fresh Recitativ cell each half bar, never the same twice running, with no fragment; its
    speed is free; without its vocabulary it is never drawn."""
    drawn = (plan_ideas(cells=_VOCABULARY, recit=_RECIT_VOCABULARY, fast=_FAST, start=1, bars=40, area_starts=(),
                        seed=seed) for seed in range(40))
    ideas = next((i for i in drawn if any(x.kind == "recit" for x in i)), None)
    assert ideas is not None, "no RECIT drawn in 40 bodies of 40 bars"
    recits = [i for i in ideas if i.kind == "recit"]
    assert all(len(i.sequence) == 2 * i.bars and all(a != b for a, b in zip(i.sequence, i.sequence[1:]))
               for i in recits[:1])
    assert all(i.sequence[:2] == recits[0].sequence[:2] for i in recits), "a return replays its first half bars"
    played = roles(ideas)
    assert all(r.kind != "fragment" for i, r in zip([i for i in ideas for _j in range(2 * i.bars)], played)
               if i.kind == "recit")
    assert not [i for i in plan_ideas(cells=_VOCABULARY, fast=_FAST, start=1, bars=40, area_starts=(), seed=5)
                if i.kind == "recit"]


def check_counterpoint_is_the_majority_and_a_slow_passage_rare() -> None:
    """S6n, his "the odd slow passage but the majority must be intense, intricate counterpoint": over twenty bodies of
    16 bars, one sedate idea at most, and COUNTER the bars' majority in most; without a fast vocabulary, no COUNTER cell."""
    bodies = [plan_ideas(cells=_VOCABULARY, recit=_RECIT_VOCABULARY, fast=_FAST, start=1, bars=16, area_starts=(),
                         seed=seed) for seed in range(20)]
    assert all(sum(1 for i in b if i.kind in ("slow", "heavy", "recit")) <= 1 for b in bodies), "two slow passages"
    majority = sum(1 for b in bodies if sum(i.bars for i in b if i.kind == "counter") > 8)
    assert majority >= 15, f"COUNTER holds the majority of the bars in only {majority} of 20 bodies"
    assert all(1 < i.bars for b in bodies for i in b if i.kind == "counter" and i.start_bar + i.bars <= 16)
    assert kind_cells(_VOCABULARY, "counter") == () and kind_cells(_VOCABULARY, "counter", fast=_FAST) == _FAST


def check_a_top_with_a_wrong_note_from_every_head_is_unplayable() -> None:
    """S6n.5: a line leaping a fourth twice (C-F-B over C E G, and so from every chord tone) has a wrong note or ends
    unresolved wherever it starts, so its half bar yields to the kind's next cell; an arpeggio is playable."""
    leaps = Line((Fraction(0), _E, _Q), (0, 5, 5))
    assert not playable_top(line=leaps, onset=Fraction(0), slot=_I, after=None)
    assert playable_top(line=Line((Fraction(0), _E, _Q), (0, 4, 3)), onset=Fraction(0), slot=_I, after=None)


def check_a_tritone_over_a_major_root_is_dissonant() -> None:
    """S6n.5 (Bob's BLOCKER on C/1000 b17-18): E over B-flat major is a tritone, a dissonance owed a resolution; F in B
    diminished is the chord's own fifth; the seventh stays a dissonance."""
    b_flat = a_slot(start=Fraction(0), end=_H, numeral="IV", function="PD", root_pc=10, chord_pcs=frozenset({10, 2, 5}))
    b_dim = a_slot(start=Fraction(0), end=_H, numeral="vii", function="D", root_pc=11, chord_pcs=frozenset({11, 2, 5}))
    seventh = a_slot(start=Fraction(0), end=_H, numeral="V", function="D", root_pc=7, chord_pcs=frozenset({7, 11, 2, 5}))
    assert dissonant(pitch=76, slot=b_flat) and not dissonant(pitch=65, slot=b_dim) and dissonant(pitch=65, slot=seventh)


def check_a_dissonance_resolves_into_the_note_that_sounds() -> None:
    """S6n.5 (Bob's BLOCKER on C/1000 b17-18): a held dissonance resolves by step into the top's first SOUNDED note; a
    line attacking at the strike a fourth below its head does not resolve it, though its head would."""
    fall = CellRow(top=Line((Fraction(0), _Q), (-5, 2)), bass=Line((Fraction(0),), (0,)), inner=_NONE, count=1,
                   works=("W",))
    r = _req(cells=(_HELD, fall))
    held = ((65, _H), (60, _H), (55, _H))           # F4 over C E G: a dissonance, a step above E
    first = r.top_line(k=1, head=67)[0][0][2]
    assert first != 67, f"the fixture's line must attack at the strike off its head, sounding {first}"
    assert not _resolves(r, k=1, i=0, head=67, held_from=held), "G4's line sounds a fourth lower: F4 left by a leap"


def check_a_detached_bar_is_light() -> None:
    """S6k.6, his "lighter, less plodding": in a DETACHED half bar the upper parts sound an eighth, then rest; nothing
    is tied out of it into the next strike."""
    heavy = kind_cells(_VOCABULARY, "heavy")[0]
    r = _req(cells=(heavy, _HELD))
    steps = [Step(heads=(72, 67, 64), walker=1)]
    assert part_line(r, steps, i=0) == [(Fraction(0), _E, 72), (_Q, _E, 72)]
    assert part_line(r, steps, i=2) == [(Fraction(0), _E, 64)]
    sets = head_sets(r, k=1, held_from=((72, _E), (67, _E), (60, _E)))
    assert sets and not any(s.held for s in sets), "a detached note reaches no strike: no suspension"


def check_the_kinds_take_their_speeds() -> None:
    """SLOW, FIGURE and RUN take Bach's cells at their speed; RACE runs both outer lines, the bass contrary; HEAVY
    strikes every part on each beat; a kind with no cell at its speed has none."""
    assert kind_cells(_VOCABULARY, "slow") == _EIGHTHS and kind_cells(_VOCABULARY, "figure") == _SIXTEENTHS
    race = kind_cells(_VOCABULARY, "race")[0]
    assert race.bass == Line(race.top.onsets, tuple(-s for s in race.top.steps)) and race.speed == Fraction(1, 32)
    heavy = kind_cells(_VOCABULARY, "heavy")[0]
    assert heavy.top.onsets == (Fraction(0), _Q) and heavy.bass.onsets == (Fraction(0),) and heavy.detached == _E
    assert kind_cells(_EIGHTHS, "run") == ()


def _line(*onsets: str) -> Line:
    return Line(tuple(Fraction(o) for o in onsets), (0,) + (2,) * (len(onsets) - 1))


def check_the_rhythmic_devices() -> None:
    """Each device re-times a line and keeps its pitches; each refuses a line it cannot serve; none writes a dotted
    16th (his hold on 3/32)."""
    eighths = _cell(top=("0", "1/8", "1/4", "3/8"), bass=("0",))
    sixteenths = _cell(top=("0", "1/16", "1/8", "3/16"), bass=("0",))
    assert apply("dotted", eighths).top.onsets == tuple(Fraction(o) for o in ("0", "3/16", "1/4", "7/16"))
    assert apply("lombard", eighths).top.onsets == tuple(Fraction(o) for o in ("0", "1/16", "1/4", "5/16"))
    assert apply("dotted", sixteenths) is None, "no pair of eighths: and a dotted 16th is held"
    split = apply("split", sixteenths).top
    assert split.onsets[:4] == tuple(Fraction(o) for o in ("0", "1/16", "3/32", "1/8")), "1/16, 1/32, 1/32, ..."
    def scale(steps: tuple[int, ...]) -> Line:
        return apply("split", CellRow(top=Line(sixteenths.top.onsets, steps), bass=sixteenths.bass, inner=_NONE,
                                      count=1, works=("W",))).top
    assert scale((0, 2, 2, 2)).steps[1:4] == (2, -2, 4), "toward a step it turns away, never the next note re-struck"
    assert scale((0, 2, 5, 2)).steps[1:4] == (2, 2, 3), "toward a skip it passes"
    assert apply("crossed", eighths).top.onsets == (Fraction(0), Fraction(3, 16), Fraction(3, 8))
    assert apply("crossed", sixteenths) is None, "only an eighth line regroups in threes"
    assert apply("displaced", eighths).top.onsets == (Fraction(0), _Q, Fraction(3, 8))
    assert apply("broadened", eighths).top.onsets == (Fraction(0), _Q)
    assert apply("split", eighths) is None and apply("plain", eighths) == eighths
    both = _cell(top=("0", "1/16", "1/8", "3/16"), bass=("0", "1/16", "1/8", "3/16"))
    split_both = apply("split", both)
    assert split_both.top != both.top and split_both.bass == both.bass, "SPLIT ornaments ONE line, the top on a tie (S4q)"
    busier_bass = _cell(top=("0", "1/8", "1/4", "3/8"), bass=("0", "1/16", "1/8", "3/16", "1/4"))
    assert apply("split", busier_bass).top == busier_bass.top, "the busier line takes the ornament, the other stays plain"
    for device in ("dotted", "lombard", "split", "displaced", "crossed", "broadened"):
        for c in _VOCABULARY:
            done = apply(device, c)
            assert done is None or Fraction(3, 32) not in done.top.lengths + done.bass.lengths, device


def check_the_answer_keeps_the_inner_line_and_inversion_negates_it() -> None:
    assert _RUN.answered(inverted=False).inner == _RUN.inner
    assert _RUN.answered(inverted=True).inner == Line(_RUN.inner.onsets, (0, -2))
    assert _RUN.fragment().inner == _RUN.inner and _RUN.rate == _E


def check_a_body_needs_a_bar() -> None:
    with pytest.raises(AssertionError, match="one or more"):
        plan_ideas(cells=(_RUN,), start=1, bars=0, area_starts=(), seed=1)


def check_a_suspension_holds_a_dissonance_and_resolves_down_by_step() -> None:
    """C5 over the V: no tone of G B D, B4 a step below is -- the 4-3, prepared on the beat before."""
    assert suspension_option(_req(), k=1, i=0, prev=72, prev_len=_H) == 71
    floor = replace(_req(), top_range=(72, 89))                      # C5 the top's lowest key: B4 lies under it
    assert suspension_option(floor, k=1, i=0, prev=72, prev_len=_H) is None, "S6hh: no resolution out of the compass"


def check_a_suspension_is_refused_where_it_cannot_be_one() -> None:
    r = _req()
    assert suspension_option(r, k=0, i=0, prev=72, prev_len=_H) is None, "no note precedes the first strike"
    assert suspension_option(r, k=1, i=0, prev=74, prev_len=_H) is None, "D5 is a tone of V: held, it is no dissonance"
    assert suspension_option(_req(slots=(_I, _IV)), k=1, i=0, prev=76, prev_len=_H) is None, "E5 over IV: no step below"
    assert suspension_option(_req(seams=frozenset({_H})), k=1, i=0, prev=72, prev_len=_H) is None, "R016: no seam crossing"


def check_a_suspension_is_prepared() -> None:
    """C5 held into a V from a V: a dissonance where it sounded, so no preparation -- refused (S6j.5, F2)."""
    assert suspension_option(_req(slots=(_V0, _V)), k=1, i=0, prev=72, prev_len=_H) is None


def check_only_a_part_that_moves_not_may_suspend() -> None:
    """Over a running top line the top never suspends; an inner part may, but never the part that walks (S6j.5). Read
    at a strike that is not the body's last (S4x: there the top's line must end on a consonance), before a last strike
    that can play: a run there has no consonant end, so no top's dissonance at strike 2 could land (chordal_lands)."""
    r = _req(cells=(_HELD, _RUN, _HELD), slots=(_I, _V, _I))
    sets = head_sets(r, k=1, held_from=((72, _H), (60, _H), (48, _H)))
    assert not any(0 in s.held for s in sets) and any(2 in s.held for s in sets) and any(1 in s.held for s in sets)
    assert all(s.walker not in s.held for s in sets) and {s.walker for s in sets} == {None, 1, 2}


def check_the_bodys_last_strike_ends_the_top_on_a_consonance() -> None:
    """S4x: at the body's LAST strike no strike follows to hold a resolution, so a top head whose line would end on a
    dissonance is refused there even where the following slot offers a step; the same head at an inner strike is kept."""
    inner = _req(cells=(_RUN, _RUN, _RUN), slots=(_I, _V, _I))
    last = _req(cells=(_RUN, _RUN), slots=(_I, _V))
    dissonant_end = [h for h in options(inner, k=1, i=0)
                     if dissonant(pitch=inner.top_line(k=1, head=h)[0][-1][2], slot=inner.slots[1])]
    assert dissonant_end, "the fixture must offer a top head ending on a dissonance at an inner strike"
    assert all(h not in options(last, k=1, i=0) for h in dissonant_end), "the last strike ends the top consonant"


def check_a_walk_takes_the_inner_line_from_its_head() -> None:
    """E4 walks up a step at the quarter (the cell's inner line, its exact interval: F4), held to the half bar's end;
    out of its part's range it may not walk (S6j.5, M2)."""
    r = _req(cells=(_RUN, _RUN))
    assert r.walk(k=0, head=64) == ([(Fraction(0), _Q, 64), (_Q, _Q, 65)], 0)
    assert r.walkable(k=0, i=1, head=64) and not r.walkable(k=0, i=1, head=79), "G5 up a step leaves the alto's range"


def check_a_walk_doubling_the_top_costs() -> None:
    """S6l.4 (Bob's BLOCKER, C/1000 b12): a walk note attacking with the top line on its pitch class costs one; the
    same walk a third away costs nothing."""
    both = CellRow(top=Line((Fraction(0), _Q), (0, 2)), bass=Line((Fraction(0),), (0,)),
                   inner=Line((Fraction(0), _Q), (0, 2)), count=1, works=("W",))
    r = _req(cells=(both, _HELD))
    assert _doubling(r, k=0, step=Step(heads=(72, 60, 55), walker=1)) == 1, "C5-D5 over C4-D4: octaves"
    assert _doubling(r, k=0, step=Step(heads=(72, 64, 55), walker=1)) == 0, "C5-D5 over E4-F4: thirds"


def check_a_suspension_a_tritone_from_another_part_costs() -> None:
    """S6l.6 (Bob's BLOCKER, C/1000 b14-15): a held note a tritone from another part's head costs one; a fourth does
    not."""
    r = _req()
    assert _tritone_held(r, k=1, step=Step(heads=(70, 64, 59), held=frozenset({1}), resolves=((1, 62),))) == 1, \
        "E4 held under B-flat4"
    assert _tritone_held(r, k=1, step=Step(heads=(71, 64, 59), held=frozenset({1}), resolves=((1, 62),))) == 0, \
        "E4 held under B4: a fifth"


def check_outer_parallels_cost() -> None:
    """S6l.8 (Bob's BLOCKER, C/1000 b16-17): the top line and the bass line moving in fifths or octaves cost one a move;
    in contrary motion they cost nothing."""
    run = Line((Fraction(0), _Q), (0, 2))
    both = CellRow(top=run, bass=run, inner=_NONE, count=1, works=("W",))
    r = _req(cells=(both, _HELD))
    r = replace(r, bass_notes=[(Fraction(0), _Q, 48), (_Q, _Q, 50)] + r.bass_notes[1:])
    assert _outer_parallels(r, k=0, step=Step(heads=(67, 64, 55))) == 1, "G4-A4 over C3-D3: fifths, compound"
    assert _outer_parallels(r, k=0, step=Step(heads=(64, 60, 55))) == 0, "E4-F#4 over C3-D3: thirds"


def check_an_attack_on_a_held_key_costs() -> None:
    """S6l.9 (Bob's recurring FLAW): the top line striking, after the strike, the key an inner part holds costs one;
    the same line over an inner part a step away costs nothing."""
    dip = CellRow(top=Line((Fraction(0), _Q), (0, -5)), bass=Line((Fraction(0),), (0,)), inner=_NONE, count=1,
                  works=("W",))
    r = _req(cells=(dip, _HELD))
    assert struck_held(r, k=0, step=Step(heads=(72, 67, 55))) == 1, "C5 down a fourth to G4, on the alto's held G4"
    assert struck_held(r, k=0, step=Step(heads=(72, 64, 55))) == 0, "the alto on E4: no key shared"
    assert all(not struck_held(r, k=0, step=s) for s in head_sets(r, k=0, held_from=())), "never offered (S6l.14)"


def check_parallels_into_a_strike_cost() -> None:
    """S6l.20 (Bob's FLAW on three seeds): two parts moving the same way from a fifth into a fifth at the strike cost
    one; the alto a sixth under the top instead costs nothing for them; a suspension does not move."""
    r = _req()
    r = replace(r, bass_notes=[(Fraction(0), _H, r.strikes[1].bass - 3)] + r.bass_notes[1:])   # a third below
    fifths = _joins(r, k=1, step=Step(heads=(74, 67, 59)), prev=(72, 65, 59))
    sixth = _joins(r, k=1, step=Step(heads=(74, 65, 59)), prev=(72, 65, 59))
    assert fifths - sixth == 1, f"C5/F4 -> D5/G4 in fifths: one unit, got {fifths} vs {sixth}"
    held = Step(heads=(72, 67, 59), held=frozenset({0}), resolves=((0, 71),))
    assert _joins(r, k=1, step=held, prev=(72, 65, 59)) <= sixth, "the held top does not move"


def check_a_dive_under_a_held_inner_part_costs_by_its_notes() -> None:
    """S6l.19 (Bob's FLAW on every read): the top's line diving, while it sounds, under the alto's held note costs one
    for each such note; the same dive over an alto a fourth lower costs nothing for it."""
    dip = CellRow(top=Line((Fraction(0), _Q), (0, -5)), bass=Line((Fraction(0),), (0,)), inner=_NONE, count=1,
                  works=("W",))
    r = _req(cells=(dip, _HELD))
    over = _between_lines(r, k=0, step=Step(heads=(72, 69, 55)))
    clear = _between_lines(r, k=0, step=Step(heads=(72, 64, 55)))
    assert over - clear == 1, f"C5 down a fourth to G4 under the alto's held A4: one unit, got {over} vs {clear}"


def check_a_resolution_onto_a_held_key_is_refused() -> None:
    """S6l.15 (Bob on C/1000 b9, b23): a 4-3 whose resolution attacks, a beat after the strike, the key another part
    struck and still holds; the same resolution with that part a step away is free."""
    r = _req()
    held = dict(held=frozenset({0}), resolves=((0, 71),))
    assert struck_held(r, k=1, step=Step(heads=(72, 71, 62), **held)) == 1, "C5-B4 onto the alto's held B4"
    assert struck_held(r, k=1, step=Step(heads=(72, 67, 62), **held)) == 0, "the alto on G4: no key shared"


def check_a_hollow_strike_costs() -> None:
    """S6l.13 (Bob, 3/4 reads): F-sharp in three octaves costs one, a doubled leading tone one; D-A-D-F# costs
    nothing."""
    assert _hollow(slot_key="D", sounding=[50, 54, 66, 78]) == 1, "F#2 F#3 F#4 F#5 over D... tripled third"
    assert _hollow(slot_key="D", sounding=[45, 61, 64, 73]) == 1, "C#4 and C#5: the leading tone doubled"
    assert _hollow(slot_key="D", sounding=[50, 57, 62, 66]) == 0, "a full D chord, the root doubled"


def check_the_walker_takes_turns() -> None:
    """An inner line nobody walks costs one, and so does the same walker twice running (S6j.5, F2)."""
    r = _req(cells=(_RUN, _RUN))
    s = Step(heads=(72, 64, 55), walker=1)
    assert _turn(r, k=1, step=s, before=Step(heads=(72, 64, 55), walker=1)) == 1
    assert _turn(r, k=1, step=s, before=Step(heads=(72, 64, 55), walker=2)) == 0
    assert _turn(r, k=1, step=Step(heads=(72, 64, 55)), before=None) == 1


def check_a_suspension_is_prepared_tied_and_resolved() -> None:
    r = _req()
    steps = [Step(heads=(72, 67, 64)), Step(heads=(72, 67, 62), held=frozenset({0}), resolves=((0, 71),))]
    assert part_line(r, steps, i=0) == [(0, _Q, 72), (_Q, _H, 72), (3 * _Q, _Q, 71)]


def check_a_wrong_note_is_refused_and_a_dissonance_must_resolve() -> None:
    """F5 over C E G entered and left by a fourth is a wrong note (Bob's BLOCKER, S6i.5); a passing F is not. A line
    ending on F resolves only where the next chord has a tone a step from it."""
    assert unresolved(notes=[(Fraction(0), _Q, 77), (_Q, _Q, 72)], head=72, slot=_I)
    assert not unresolved(notes=[(Fraction(0), _Q, 74), (_Q, _Q, 77), (_H, _Q, 76)], head=72, slot=_I)
    assert resolvable(last=77, slot=_I, after=_V) and not resolvable(last=77, slot=_I, after=None)
    assert resolvable(last=76, slot=_I, after=None), "a consonance needs no resolution"


def check_a_dissonance_may_resolve_by_anticipation() -> None:
    """S4f.2: a line's last dissonance resolves a step away into the next chord or AT a tone of it (an anticipation:
    Gm/1005 b13, B-flat over V into i); one with no next-chord tone within a step is refused."""
    assert resolvable(last=77, slot=_I, after=_IV), "F over C E G, held into F A C: an anticipation"
    assert resolvable(last=77, slot=_I, after=_V), "F over C E G, a step from E or G of G B D: resolved"
    anticipated = a_slot(start=_H, end=Fraction(1), numeral="i", root_pc=7, chord_pcs=frozenset({7, 10, 2}))
    assert resolvable(last=70, slot=_V0, after=anticipated), "Gm/1005 b13: B-flat over V(G B D) held into G B-flat D"
    assert not resolvable(last=70, slot=_V0, after=None), "a dissonance with no chord after it never resolves"


def check_a_resolution_outside_the_home_window_is_offered() -> None:
    """S4f.2: a part must resolve its last dissonance, so the chord tones within a third of it are heads wherever they
    lie (C/1000: the top's B3 resolved to B-flat3 under its window); without one to resolve, the window alone."""
    r = _req()
    assert 55 not in options(r, k=1, i=0), "G3 lies under the top's window (home 72 +/- 12)"
    assert 55 in options(r, k=1, i=0, toward=57), "G3 resolves the top's A3 by a step"
    assert 52 not in options(r, k=1, i=0, toward=53), "never under the top's range (53)"


def check_the_executor_commits_one_playable_choice_a_strike() -> None:
    """plan_execute.md S7.2: the body is planned, then executed once -- every strike's committed choice held by the
    hands as struck, a line for every part, at least one choice priced a strike; a stack wider than both hands is
    refused before it is priced."""
    r = _req()
    plan = plan_chordal(r)
    assert set(plan.lines) == {0, 1, 2, 3} and plan.tried >= len(r.strikes) and not plan.fallbacks
    assert not _holds(r, k=0, step=Step(heads=(96, 84, 72))), "a chord spanning four octaves over the bass"


# One chord, C E G, across both half bars; a two-note sigh (the quarter appoggiatura) in the top, a falling fourth in
# the bass: Gm/1005's rocking and its restated bass (toccata.md S6u).
_I2 = a_slot(start=_H, end=Fraction(1))
_SIGH = CellRow(top=Line((Fraction(0), _Q), (2, -2)), bass=Line((Fraction(0), _Q), (0, -5)), inner=_NONE, count=1,
                works=("W",))


def check_a_top_line_sounding_the_half_bar_before_again_costs_in_the_arioso() -> None:
    r = replace(_req(cells=(_SIGH, _SIGH), slots=(_I, _I2)), vary_from=Fraction(0), returns_from=Fraction(0))
    before = Step(heads=(72, 64, 55))
    assert _returns(r, k=1, step=Step(heads=(72, 67, 60)), before=before) == 1, "D5 C5 twice: a literal return"
    assert _returns(r, k=1, step=Step(heads=(76, 67, 60)), before=before) == 0, "F5 E5: the sigh moved"
    assert _returns(replace(r, returns_from=None), k=1, step=Step(heads=(72, 67, 60)), before=before) == 0, (
        "outside the arioso idioms nothing changes")
    assert _returns(replace(r, returns_from=_H + _Q), k=1, step=Step(heads=(72, 67, 60)), before=before) == 0, (
        "before the body's first strike nothing changes (S6cc: the fast section reads it now)")


def check_the_bass_ranks_its_figures_literal_return_last_in_the_arioso() -> None:
    strikes = _strikes(slots=(_I, _I2))
    plan = dict(strikes=strikes, slots=(_I, _I2), roles=(Role(_SIGH, "cell"), Role(_SIGH, "cell")), floor=36,
                ceiling=55, compass=(30, 60), near=48)
    assert [s.bass for s in plan_bass(**plan)[0]] == [48, 48], "C3 G2 twice: the nearest octave"
    assert [s.bass for s in plan_bass(**plan, vary_from=0)[0]] == [48, 36], "the return ranks last: C2 G1"
    held = dict(plan, roles=(Role(_HELD, "cell"), Role(_HELD, "cell")))
    assert [s.bass for s in plan_bass(**held, vary_from=0)[0]] == [48, 48], "a struck root is no figure: held as it lies"


def check_the_walker_and_the_top_falling_together_in_sevenths_costs_in_the_arioso() -> None:
    """Bob's BLOCKER on C/1000 b11 (S6v): the quarter appoggiatura D5-C5 over a walker E4-D4, a seventh into a seventh."""
    walking = CellRow(top=Line((Fraction(0), _Q), (2, -2)), bass=_NONE, inner=Line((Fraction(0), _Q), (0, -2)),
                      count=1, works=("W",))
    r = replace(_req(cells=(walking, walking), slots=(_I, _I2)), vary_from=Fraction(0))
    assert parallel_seconds(r, k=0, step=Step(heads=(72, 64, 55), walker=1)) == 1, "D5/E4 to C5/D4"
    assert parallel_seconds(r, k=0, step=Step(heads=(72, 67, 55), walker=1)) == 0, "D5/G4 to C5/F4: fifths, not sevenths"
    assert parallel_seconds(r, k=0, step=Step(heads=(72, 64, 55))) == 0, "no walker, no joint move"
    assert parallel_seconds(replace(r, vary_from=None), k=0, step=Step(heads=(72, 64, 55), walker=1)) == 0, (
        "outside the arioso nothing changes")


def check_the_tops_line_costs_a_unit_a_third_from_its_arch_in_the_arioso() -> None:
    """S6dd: Bob's "the top line circles around C5" -- the arch was planned and read only as the last tie-break."""
    r = replace(_req(), vary_from=Fraction(0))                       # the arch flat at C5 (72)
    costs = [astray(r, k=0, step=Step(heads=(h, 64, 55)), prev=None) for h in (72, 69, 76, 81, 60)]
    assert costs == [0, 0, 1, 2, 3], "free within a third; one unit a major third beyond"
    held = Step(heads=(81, 64, 55), held=frozenset({0}))
    assert astray(r, k=0, step=held, prev=None) == 0, "a suspension's head: its quota's"
    assert astray(replace(r, vary_from=None), k=0, step=Step(heads=(81, 64, 55)), prev=None) == 0, "outside: free"
    running = replace(_req(cells=(_RUN, _RUN)), vary_from=Fraction(0))   # up a third, down a fourth, down a second
    assert astray(running, k=0, step=Step(heads=(69, 64, 55)), prev=None) == 0, "A4 C5 G4 F4: the line's mean, 68, near C5"


def check_a_leap_toward_the_arch_pays_what_it_saves_in_the_arioso() -> None:
    """S6dd.3, Bob's BLOCKER on C/1000 b14: C#5 leapt a seventh to B5 to reach the arch; one unit a third leapt."""
    r = replace(_req(), vary_from=Fraction(0), arch=((0.0, 81.0), (1.0, 81.0)))       # the arch at A5
    step_up = astray(r, k=0, step=Step(heads=(74, 64, 55)), prev=(72, 64, 55))          # C5 to D5: a step
    leap_up = astray(r, k=0, step=Step(heads=(81, 64, 55)), prev=(72, 64, 55))          # C5 to A5: a sixth
    assert (step_up, leap_up) == (1, 2), "the step stays a third off the arch; the leap to it pays two thirds"


def check_a_dissonance_whose_resolution_lies_under_the_next_bass_costs_now_in_the_arioso() -> None:
    """S6ee, Bob on C/1000 b11: the inner part's run ended E3 over D3, resolved to D3 by law, and the next bass rose to
    G3 -- a 6/4. Here the alto holds D3 over C E G; over G B D its only lawful head is D3 itself."""
    r = replace(_req(), vary_from=Fraction(0))
    s0, s1 = r.strikes
    under = replace(r, strikes=(s0, replace(s1, bass=55)),                             # G3: over the resolution
                    bass_notes=[(s0.onset, s0.duration, s0.bass), (s1.onset, s1.duration, 55)])
    dissonant_alto = Step(heads=(72, 64, 50))                                           # D3 over C E G
    assert resolves_under(under, k=0, step=dissonant_alto) == 1, "its only lawful head lies under the bass: one unit"
    over = replace(r, strikes=(s0, replace(s1, bass=43)),                               # G2: under it
                   bass_notes=[(s0.onset, s0.duration, s0.bass), (s1.onset, s1.duration, 43)])
    assert resolves_under(over, k=0, step=dissonant_alto) == 0, "resolving above the bass: free"
    assert resolves_under(under, k=0, step=Step(heads=(72, 64, 48))) == 0, "C3 is consonant: nothing to resolve"
    assert resolves_under(replace(under, vary_from=None), k=0, step=dissonant_alto) == 0, "outside the arioso: free"
    assert resolves_under(under, k=1, step=dissonant_alto) == 0, "the last strike: no next bass to read"


def check_the_tops_tendency_tone_left_by_leap_costs_in_the_arioso() -> None:
    """S6gg, Bob on C/1000 b12-13: B-flat4, the fifth of the leading-tone triad E G B-flat, leapt up a tritone to E5."""
    vii = a_slot(start=Fraction(0), end=_H, numeral="viio", function="D", root_pc=4, chord_pcs=frozenset({4, 7, 10}))
    assert leans(pitch=70, slot=vii) and leans(pitch=64, slot=vii), "B-flat and E: the tritone's two tones"
    assert not leans(pitch=67, slot=vii) and not leans(pitch=67, slot=_I), "G, and every tone of a major triad: free"
    r = replace(_req(slots=(vii, _V)), vary_from=Fraction(0))
    prev = (70, 64, 55)                                                                  # the top's last note B-flat4
    assert tendency(r, k=1, step=Step(heads=(69, 62, 55)), prev=prev) == 0, "B-flat4 to A4: resolved by step"
    assert tendency(r, k=1, step=Step(heads=(76, 62, 55)), prev=prev) == 1, "B-flat4 to E5: left by a tritone"
    assert tendency(r, k=1, step=Step(heads=(76, 62, 55), held=frozenset({0})), prev=prev) == 0, "a held top: free"
    assert tendency(replace(r, vary_from=None), k=1, step=Step(heads=(76, 62, 55)), prev=prev) == 0, "outside: free"


def check_after_a_fast_section_the_arch_spans_the_arioso_alone() -> None:
    """S6dd: spanning the whole body, the arch gave Gm/1005's arioso only its falling tail."""
    r = replace(_req(), arch=((0.0, 64.0), (1.0, 78.0)))
    assert r.home(k=1, i=0) == 71.0, "the body's midpoint: halfway up"
    assert replace(r, vary_from=_H).home(k=1, i=0) == 64.0, "the arioso's first strike: the arch's start"


def check_an_inner_part_holds_its_common_tone_over_the_bars_second_strike_in_the_arioso() -> None:
    """S6x: E4 in the alto at both strikes of a bar over C E G is one note, never struck again; the top is struck."""
    r = replace(_req(cells=(_HELD, _HELD), slots=(_I, _I2)), vary_from=Fraction(0))
    steps = [Step(heads=(72, 64, 55)), Step(heads=(72, 64, 52))]
    assert part_line(r, steps, i=1) == [(Fraction(0), Fraction(1), 64)], "the alto's E4 held through the bar"
    assert part_line(r, steps, i=2) == [(Fraction(0), _H, 55), (_H, _H, 52)], "the tenor moves: struck"
    assert len(part_line(r, steps, i=0)) == 2, "the top is struck at every strike"
    assert part_line(replace(r, vary_from=None), steps, i=1) == [(Fraction(0), _H, 64), (_H, _H, 64)], (
        "outside the arioso nothing changes")
    assert part_line(replace(r, seams=frozenset({_H})), steps, i=1) == [(Fraction(0), _H, 64), (_H, _H, 64)], (
        "never across a span's seam (R016)")


def check_an_inner_part_clears_the_bass_by_more_than_a_step_in_the_arioso() -> None:
    """S6oo, Bob's BLOCKER on Gm/1005 b25: the tenor walked C3 A2 B-flat2 a second over the bass, then held A2 over its
    passing G2. A held head and a walk clear the bass line sounding with them by more than a whole step."""
    r = replace(_req(), vary_from=Fraction(0), returns_from=Fraction(0),
                bass_notes=[(Fraction(0), _Q, 48), (_Q, _Q, 50), (_H, _H, 43)])
    assert not head_clear(r, k=0, head=52), "E3 held over the bass's passing D3: a whole step, refused"
    assert head_clear(r, k=0, head=53), "F3 over D3: a third, clear"
    assert not head_clear(r, k=1, head=45), "A2 over G2: a second, refused"
    assert head_clear(replace(r, vary_from=None, returns_from=None), k=1, head=45), "outside the body: free"


def check_the_inner_parts_keep_their_order_in_the_body() -> None:
    """S6ss, Bob on D/1010, C/1000, Am/1206 and Dm/1002: the inner parts crossed as "chord-tone pools". In the body the
    upper inner head lies above the lower's, and a walk never crosses the other inner part's head."""
    r = replace(_req(cells=(_RUN, _RUN)), returns_from=Fraction(0))   # the inner line rises a third: 0 +4 -3 -2
    assert inner_order(r, k=0, heads=(72, 64, 55), walker=None), "E4 over G3: in order"
    assert not inner_order(r, k=0, heads=(72, 55, 64), walker=None), "G3 over E4: crossed"
    assert not inner_order(r, k=0, heads=(72, 64, 62), walker=2), "the tenor walking up from D4 crosses E4"
    assert inner_order(replace(r, returns_from=None), k=0, heads=(72, 55, 64), walker=None), "outside the body: free"


def check_the_top_not_carrying_holds_its_common_tone_in_the_arioso() -> None:
    """S6ii, Bob on Cm/1210: "the top line ... pecks at repeated C5 and Eb5". A top with no line of its own (its head
    alone) holds a consonant common tone over the bar's second strike; a dissonance is struck again, never held."""
    bare = CellRow(top=_NONE, bass=Line((Fraction(0),), (0,)), inner=_NONE, count=1, works=("W",))
    r = replace(_req(cells=(bare, bare), slots=(_I, _I2)), vary_from=Fraction(0))
    held = [Step(heads=(72, 64, 55)), Step(heads=(72, 67, 52))]
    assert part_line(r, held, i=0) == [(Fraction(0), Fraction(1), 72)], "C5 held through the bar"
    struck = [Step(heads=(74, 64, 55)), Step(heads=(74, 67, 52))]
    assert len(part_line(r, struck, i=0)) == 2, "D5 over C E G is a dissonance: struck again"
    assert len(part_line(replace(r, vary_from=None), held, i=0)) == 2, "outside the arioso: struck again"


def check_an_inner_part_carrying_the_idea_must_walk() -> None:
    """S6bb: where an inner part carries the sigh, every choice has a walker; elsewhere walking stays a choice."""
    walking = CellRow(top=_NONE, bass=_NONE, inner=Line((Fraction(0), _E, _Q), (0, -2, -1)), count=1, works=("W",))
    r = _req(cells=(walking, walking), slots=(_I, _I2))
    carried = replace(r, roles=(Role(walking, INNER_CARRIES), Role(walking, INNER_CARRIES)))
    assert all(s.walker is not None for s in head_sets(carried, k=0, held_from=()))
    assert any(s.walker is None for s in head_sets(r, k=0, held_from=())), "a cell's inner line: walking a choice"
