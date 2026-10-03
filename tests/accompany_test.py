"""The accompany stage and its two producers (docs/Tier3_Design/trio_continuo.md S3; the operator, 2026-10-03:
"2 leads voices intertwined, a supporting lower voice and some sort of continuous bass to keep the rhythm audible").

Must-pass: the stage writes nothing on every shipped formation but trio_continuo; the walking bass attacks only on
8ths and sounds a chord tone of its slot at every harmony change; the support attacks only on beats (never a 16th),
every struck tone a tone of its slot's chord, and rests on a beat neither lead attacks.

Must-reject (E007): the core has written notes into an accompanied part inside the body.
"""
from dataclasses import replace
from fractions import Fraction

import pytest

from accompany.accompany_frame import KeyArea, key_areas
from accompany.accompany_grids import support_grid, walk_grid
from accompany.accompany_line import Voicing, solve_line
from accompany.accompany_stage import accompany_parts
from common.constants_formation import FORMATIONS_DIR
from common.domain import Note
from common.domain_part_homes import NO_HOMES
from common.formation_load import load_formation
from common.testing.dto_builders import a_grid, a_slot
from common.testing.scoring_builders import a_consort_scoring, a_keyboard_scoring
from theory.grid_harmony import slot_at
from tracer import NULL_TRACER
from weave.weave_note import Placed

_F = Fraction
# Two bars of 4/4 in C: I | V, then I where the line closes.
_GRID = a_grid(slots=(
    a_slot(start=_F(0), end=_F(1)),
    a_slot(start=_F(1), end=_F(2), function="D", numeral="V", root_pc=7, chord_pcs=frozenset({7, 11, 2})),
    a_slot(start=_F(2), end=_F(3))))
# lead 1: quarters, then a held minim on bar 2's second half; lead 2: minims -- beat 4 of bar 2 (onset 7/4) is
# attacked by neither.
_LEADS: list[Placed] = [
    Placed(pitch=p, onset=_F(o), duration=_F(d), voice=v, degree=1, role="S", prov="lead")
    for v, notes in ((0, ((72, 0, "1/4"), (76, "1/4", "1/4"), (79, "1/2", "1/4"), (76, "3/4", "1/4"),
                          (74, 1, "1/4"), (71, "5/4", "1/4"), (67, "3/2", "1/2"), (72, 2, 1))),
                     (1, ((64, 0, "1/2"), (67, "1/2", "1/2"), (67, 1, "1/2"), (62, "3/2", "1/2"), (64, 2, 1))))
    for p, o, d in notes]
_AREAS: tuple[KeyArea, ...] = key_areas(grid=_GRID, start=_F(0), end=_F(2))


def _walk() -> list[Placed]:
    v = Voicing(part=2, prov="accompany.walk", anchor=64 - 17, band=(36, 62), below=frozenset(), third=False)
    return solve_line(fixed=_LEADS, areas=_AREAS, v=v, grid=_GRID, metre=(4, 4), close_midi=48,
                      grid_of=lambda area: walk_grid(area=area, grid=_GRID, beat=_F(1, 4)))


def check_the_walk_attacks_every_8th_and_takes_a_chord_tone_on_every_beat() -> None:
    walk = _walk()
    assert [p.onset for p in walk] == [_F(i, 8) for i in range(16)]
    on_beats = [p for p in walk if p.onset % _F(1, 4) == 0]
    assert len(on_beats) == 8
    assert all(p.pitch % 12 in slot_at(grid=_GRID, onset=p.onset).chord_pcs for p in on_beats), on_beats


def check_the_support_strikes_chord_tones_on_beats_and_rests_where_no_lead_attacks() -> None:
    v = Voicing(part=3, prov="accompany.support", anchor=56, band=(53, 77), below=frozenset({2}), third=True)
    onsets = sorted({p.onset for p in _LEADS})
    support = solve_line(fixed=_LEADS + _walk(), areas=_AREAS, v=v, grid=_GRID, metre=(4, 4), close_midi=55,
                         grid_of=lambda area: support_grid(area=area, beat=_F(1, 4), lead_onsets=onsets))
    assert [p.onset for p in support] == [_F(i, 4) for i in range(8) if i != 7]
    assert all(p.pitch % 12 in slot_at(grid=_GRID, onset=p.onset).chord_pcs for p in support)
    pitches = [p.pitch for p in support]
    assert not any(a == b == c for a, b, c in zip(pitches, pitches[1:], pitches[2:])), pitches   # a common tone once


def check_the_grids_never_attack_a_16th() -> None:
    area = KeyArea(key="C", start=_F(0), end=_F(2))
    assert all(o % _F(1, 8) == 0 for o in walk_grid(area=area, grid=_GRID, beat=_F(1, 4)).onsets)
    assert all(o % _F(1, 4) == 0 for o in support_grid(area=area, beat=_F(1, 4), lead_onsets=[_F(0)]).onsets)


@pytest.mark.parametrize("name", sorted(
    p.stem for p in FORMATIONS_DIR.glob("*.yaml")
    if not p.stem.startswith("_") and all(part.accompany is None for part in load_formation(p.stem).parts)))
def check_the_stage_writes_nothing_on_every_other_formation(name: str) -> None:
    scoring = replace(a_keyboard_scoring(), formation=load_formation(name))
    notes = [Note(pitch=60, onset=_F(0), duration=_F(1), voice=0, degree=1)]
    assert accompany_parts(notes=notes, plan=None, scoring=scoring, metre=(4, 4), homes=NO_HOMES,
                           tracer=NULL_TRACER) == []  # type: ignore[arg-type]


class _Plan:
    """The two plan fields the stage reads before it refuses."""
    body_bars: int = 4
    bar_length: Fraction = _F(1)


def check_a_core_note_in_an_accompanied_part_is_refused() -> None:
    """REJECT: the thematic core plans the eligible parts alone; a note of part 3 (the walking bass) inside the body."""
    notes = [Note(pitch=72, onset=_F(0), duration=_F(1), voice=0, degree=1),
             Note(pitch=48, onset=_F(2), duration=_F(1), voice=3, degree=1)]
    with pytest.raises(AssertionError, match=r"the thematic core wrote 1 note\(s\) into accompanied part\(s\) \[3\]"):
        accompany_parts(notes=notes, plan=_Plan(), scoring=a_consort_scoring(consort="florence_continuo"),  # type: ignore[arg-type]
                        metre=(4, 4), homes=NO_HOMES, tracer=NULL_TRACER)


def _over(pitch: int) -> list[Placed]:
    return [Placed(pitch=pitch, onset=_F(0), duration=_F(1, 2), voice=0, degree=4, role="S", prov="lead")]


def check_a_lead_s_raised_degree_forbids_the_line_its_natural() -> None:
    """Must-reject: an F#5 over a C-major slot that declares no raise of F forbids the line its F (a false relation);
    the same F# over a slot that declares it allows it, and a natural F forbids nothing; a note sounding after the
    window forbids nothing."""
    from accompany.accompany_frame import false_relations
    plain = a_grid(slots=(a_slot(start=_F(0), end=_F(1)),))
    raising = a_grid(slots=(a_slot(start=_F(0), end=_F(1), numeral="V/V", root_pc=2, chord_pcs=frozenset({2, 6, 9}),
                                   raised_natural_pcs=frozenset({5})),))
    assert false_relations(over=_over(78), onset=_F(0), end=_F(1, 4), key="C", grid=plain) == {4}
    assert false_relations(over=_over(78), onset=_F(0), end=_F(1, 4), key="C", grid=raising) == frozenset()
    assert false_relations(over=_over(77), onset=_F(0), end=_F(1, 4), key="C", grid=plain) == frozenset()
    assert false_relations(over=_over(78), onset=_F(1, 2), end=_F(3, 4), key="C", grid=plain) == frozenset()
    assert false_relations(over=_over(77), onset=_F(0), end=_F(1, 4), key="C", grid=raising) == {4}

