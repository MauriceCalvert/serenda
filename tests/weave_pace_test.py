"""A part's PACE (stage O.1b, output/nvoice_parts/o/design.md S11): the organ pedal plays every line on its quaver grid.

Falsifiers: unpaced, `paced_notes` is the line note for note; paced, the grid is LINE-LOCAL (the first sounding note
is always kept, even off the grid), no kept note is shorter than the pace except the last held to the window's end,
the kept notes tile the window exactly; the organ trio's pedal states `pace: 1/8` and no other shipped part does;
REJECT a pace longer than a crotchet, a malformed pace, and a frame realised against a paced complex.
"""
from dataclasses import replace
from fractions import Fraction as F

import pytest

from common.formation_load import _pace, load_formation
from weave.weave_complex import example_a
from weave.weave_example_a import EXAMPLE_A_FRAME
from weave.weave_frame import realize_frame
from weave.weave_line import WeaveLine
from weave.weave_pace import paced_notes
from weave.weave_place import realize_line

_S = F(1, 16)
# A semiquaver figure, a quaver, then a crotchet: onsets 0, 1/16, 1/8, 3/16, 1/4, 3/8.
_RUN = WeaveLine((1, 2, 3, 2, 1, 5), (_S, _S, _S, _S, F(1, 8), F(1, 4)), (0, 1, 2, 1, 0, -3), "RUN")


def check_unpaced_is_the_line_note_for_note() -> None:
    got = paced_notes(line=_RUN, pace=None, drop_head=0, drop_tail=0)
    assert got == [(i, sum(_RUN.durations[:i], F(0)), d) for i, d in enumerate(_RUN.durations)]


def check_a_quaver_pace_keeps_the_figures_quaver_frame() -> None:
    got = paced_notes(line=_RUN, pace=F(1, 8), drop_head=0, drop_tail=0)
    assert [(i, on, d) for i, on, d in got] == [(0, F(0), F(1, 8)), (2, F(1, 8), F(1, 8)), (4, F(1, 4), F(1, 8)),
                                                (5, F(3, 8), F(1, 4))], got


def check_the_first_sounding_note_is_kept_off_the_grid() -> None:
    """drop_head 1 starts the window on the off-grid note 1: it sounds, and holds to the next grid note."""
    got = paced_notes(line=_RUN, pace=F(1, 8), drop_head=1, drop_tail=0)
    assert got[0] == (1, F(1, 16), F(1, 16)) and got[1][0] == 2, got


def check_the_kept_notes_tile_the_window() -> None:
    for head, tail in ((0, 0), (1, 0), (0, 1), (2, 2)):
        got = paced_notes(line=_RUN, pace=F(1, 8), drop_head=head, drop_tail=tail)
        start = sum(_RUN.durations[:head], F(0))
        end = sum(_RUN.durations[:len(_RUN.durations) - tail], F(0))
        assert got[0][1] == start and got[-1][1] + got[-1][2] == end, (head, tail, got)
        assert all(a[1] + a[2] == b[1] for a, b in zip(got, got[1:])), (head, tail, got)


def check_realize_line_sounds_the_paced_notes_and_their_ficta() -> None:
    placed = realize_line(line=_RUN, key="C", seat_octave=4, level=0, voice=2, onset=F(2), role="S", prov="p",
                          pace=F(1, 8), ficta={2: 1, 3: 1})
    assert [p.onset for p in placed] == [F(2), F(17, 8), F(9, 4), F(19, 8)]
    assert placed[1].pitch == realize_line(line=_RUN, key="C", seat_octave=4, level=0, voice=2, onset=F(2),
                                           role="S", prov="p", pace=None)[2].pitch + 1


def check_only_the_organ_pedal_is_paced() -> None:
    trio = load_formation("organ_trio")
    assert [p.pace for p in trio.parts] == [None, None, F(1, 8)]
    for name in ("trio_sonata", "trio_3"):
        assert all(p.pace is None for p in load_formation(name).parts), name


def check_a_pace_longer_than_a_crotchet_is_refused() -> None:
    with pytest.raises(AssertionError, match="longer than a crotchet"):
        _pace([1, 2], "fixture")


def check_a_malformed_pace_is_refused() -> None:
    for bad in ([1], [0, 8], [1, 8, 1], "1/8", [1.0, 8]):
        with pytest.raises(AssertionError, match="must be"):
            _pace(bad, "fixture")


def check_a_frame_is_never_realised_on_a_paced_complex() -> None:
    with pytest.raises(AssertionError, match="never a frame"):
        realize_frame(cx=replace(example_a(), pace={2: F(1, 8)}), frame=EXAMPLE_A_FRAME)


def check_a_full_subject_statement_keeps_its_rhythm_and_its_cells_do_not() -> None:
    """The pace binds the counter-lines and every episode cell; a full subject statement ("S", or its inversion, the
    inversion device's "S" + "inv" + axis) is stated as written."""
    cx = replace(example_a(), pace={2: F(1, 8)})
    assert cx.pace_for(2, "S") is None
    assert cx.pace_for(2, "Sinv3") is None
    assert cx.pace_for(2, "Sinv3[0:4]") == F(1, 8)
    assert cx.pace_for(2, "CS1") == cx.pace_for(2, "S[4:9]") == F(1, 8)
    assert cx.pace_for(0, "CS1") is None


def check_a_window_the_drops_empty_sounds_nothing_paced_or_not() -> None:
    """The old body's behaviour, kept: drops covering every note leave silence, never a refusal."""
    for pace in (None, F(1, 8)):
        assert paced_notes(line=_RUN, pace=pace, drop_head=1, drop_tail=5) == []
