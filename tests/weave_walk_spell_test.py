"""The walk INERT in the engine's spelling (`weave_walk_spell`, design_fortspinnung.md S8.13.20 C6): inert implies
`unmoved`, so `checked` skips the full re-spell there. Each fixture is checked against `unmoved` itself: a walk note
that sounds, in its slot, the natural pitch class of a run note the speller raises there MUST NOT be inert (and the
re-spell does move the run -- the witness is real); the same pitch class in a slot that raises nothing MUST be inert;
a walk note whose drawn pitch class its slot raises MUST NOT be inert (the re-spell moves the walk).

The fixture episode (`tests.weave_walk_fixture`): bars 3-4 of A minor 4/4 -- [5/2, 3) VI, [3, 7/2) iv, [7/2, 4) V
(raising G). Here iv ALSO raises G (a forward raise, its G# no chord tone of iv): a G falling by step keeps its natural
form there (`spell_line`'s descent clause), one rising is raised.
"""
from dataclasses import replace
from fractions import Fraction

from common.testing.dto_builders import a_grid
from tests.weave_walk_fixture import walk_frame, walk_plan, walk_slots
from weave.weave_note import Placed
from weave.weave_run_place import heard
from weave.weave_walk_seat import BassNote
from weave.weave_walk_spell import inert, raised_runs
from weave.weave_walk_step import unmoved

F = Fraction
Q = F(1, 8)
_IV: int = 4                    # the iv slot's index in the fixture grid, [3, 7/2)
# A minor's diatonic positions for the pitches used (A2 = 14)
_POS: dict[int, int] = {50: 17, 52: 18, 53: 19, 55: 20, 57: 21}


def _frame():
    slots = list(walk_slots())
    slots[_IV] = replace(slots[_IV], raised_natural_pcs=frozenset({7}))
    return walk_frame(plan=replace(walk_plan(), harmonic_grid=a_grid(slots=tuple(slots))))


def _runs() -> list[Placed]:
    """Voice 0 rises G4 -> A4 at bar 4's downbeat: the speller raises the G (iv raises G, and it rises)."""
    return [Placed(pitch=p, onset=t, duration=F(1, 4), voice=0, degree=1, role="CS1", prov="", local_key="Am")
            for p, t in ((67, F(3)), (69, F(13, 4)))]


def _walk(pitches: list[int], at: Fraction) -> list[BassNote]:
    return [BassNote(_POS[p], p, at + i * Q, Q) for i, p in enumerate(pitches)]


def _verdicts(line: list[BassNote]) -> tuple[bool, bool]:
    fr = _frame()
    runs = _runs()
    return inert(fr, line, raised_runs(fr, runs)), unmoved(fr, runs, line, heard(fr, runs))


def check_the_runs_raise_is_recorded() -> None:
    fr = _frame()
    assert (F(3), 7) in raised_runs(fr, _runs())


def check_a_walk_witnessing_a_raised_run_note_is_not_inert() -> None:
    """D3 G3 F3 E3 from bar 4's downbeat: the G falls by step, natural -- the natural form of the run's raised G."""
    is_inert, is_unmoved = _verdicts(_walk([50, 55, 53, 52], F(3)))
    assert not is_inert
    assert not is_unmoved, "the re-spell suppresses the run's G#: the witness is real"


def check_the_same_pitch_class_in_a_slot_raising_nothing_is_inert() -> None:
    is_inert, is_unmoved = _verdicts(_walk([50, 55, 53, 52], F(5, 2)))     # in VI, which raises nothing
    assert is_inert and is_unmoved


def check_a_walk_note_its_slot_raises_is_not_inert() -> None:
    """D3 G3 A3 across into V: the G rises, and V raises it -- the re-spell moves the walk."""
    is_inert, is_unmoved = _verdicts(_walk([50, 55, 57], F(27, 8)))
    assert not is_inert
    assert not is_unmoved
