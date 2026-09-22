"""The stated-dominant gate (#0411): a march that COMPLETES a planned dominant run must sound the
run's chromatic leading tone somewhere in it.

Written around the rejections -- the gate must refuse a silent dominant, and must NOT reach what it
does not own: a diatonic leading tone (a major key's V), a run the block does not complete, a
minor chord (no leading tone at all), the grid-free frame path.

D minor throughout: natural scale D E F G A A# C. Its V is A-C#-E, warranting the natural C (pc 0)
raised to C# (pc 1). F major's V (C-E-G) has a DIATONIC leading tone, E, and warrants nothing.
"""
from fractions import Fraction

from common.domain import HarmonicGrid, HarmonicSlot
from theory.grid_harmony import leading_tone_pc
from weave.weave_note import Placed
from weave.weave_stated_dominant import dominant_runs, stating, states_leading_tones

_HALF = Fraction(1, 2)
_C_SHARP5: int = 73
_C5: int = 72
_A4: int = 69
_E5: int = 76


def _slot(*, k: int, key: str, root: int, chord: set[int], raised: set[int]) -> HarmonicSlot:
    return HarmonicSlot(start=k * _HALF, end=(k + 1) * _HALF, local_key=key, function="D",
                        numeral="V", root_pc=root, chord_pcs=frozenset(chord),
                        raised_natural_pcs=frozenset(raised), is_dominant_prep=False)


def _i(k: int) -> HarmonicSlot:
    return _slot(k=k, key="Dm", root=2, chord={2, 5, 9}, raised=set())


def _V(k: int) -> HarmonicSlot:
    return _slot(k=k, key="Dm", root=9, chord={9, 1, 4}, raised={0})


def _note(pitch: int, onset: Fraction, duration: Fraction = Fraction(1, 8)) -> Placed:
    return Placed(pitch=pitch, onset=onset, duration=duration, voice=0, degree=1, role="S",
                  prov="t", local_key="Dm")


def _grid(*slots: HarmonicSlot) -> HarmonicGrid:
    return HarmonicGrid(slots=tuple(slots))


def check_leading_tone_pc_of_a_dominant_a_diminished_and_a_minor_chord() -> None:
    assert leading_tone_pc(slot=_V(0)) == 1                       # A-C#-E: the major third
    vii = _slot(k=0, key="Dm", root=1, chord={1, 4, 7}, raised={0})
    assert leading_tone_pc(slot=vii) == 1                         # C#-E-G: the diminished root
    assert leading_tone_pc(slot=_i(0)) is None                    # D-F-A: nothing leads


def check_runs_join_adjacent_slots_of_one_leading_tone_and_skip_a_diatonic_one() -> None:
    f_major_V = _slot(k=4, key="F", root=0, chord={0, 4, 7}, raised=set())
    runs = dominant_runs(_grid(_i(0), _V(1), _V(2), _i(3), f_major_V, _V(5)))
    assert runs == [(_HALF, 3 * _HALF, 1), (5 * _HALF, 6 * _HALF, 1)], runs


def check_a_march_completing_a_dominant_that_sounds_its_leading_tone_passes() -> None:
    grid = _grid(_i(0), _V(1))
    block = [_note(_A4, Fraction(0), _HALF), _note(_E5, _HALF, Fraction(3, 8)),
             _note(_C_SHARP5, 2 * _HALF - Fraction(1, 8))]
    assert states_leading_tones(prefix=[], block=block, grid=grid)


def check_a_march_completing_a_dominant_WITHOUT_its_leading_tone_is_refused() -> None:
    grid = _grid(_i(0), _V(1))
    block = [_note(_A4, Fraction(0), _HALF), _note(_E5, _HALF), _note(_A4, _HALF + Fraction(1, 8), Fraction(3, 8))]
    assert not states_leading_tones(prefix=[], block=block, grid=grid)


def check_the_NATURAL_seventh_does_not_state_the_dominant() -> None:
    grid = _grid(_i(0), _V(1))
    block = [_note(_A4, Fraction(0), _HALF), _note(_C5, _HALF, _HALF)]
    assert not states_leading_tones(prefix=[], block=block, grid=grid)


def check_one_leading_tone_states_a_whole_run() -> None:
    grid = _grid(_V(0), _V(1))
    tail = [_note(_A4, _HALF), _note(_E5, 3 * _HALF / 2, _HALF / 2)]   # reaches the run's end
    assert states_leading_tones(prefix=[], block=[_note(_C_SHARP5, Fraction(0))] + tail, grid=grid)
    assert not states_leading_tones(prefix=[], block=[_note(_A4, Fraction(0))] + tail, grid=grid)


def check_a_run_the_block_does_not_complete_is_not_its_obligation() -> None:
    grid = _grid(_i(0), _V(1), _V(2))                 # the run ends at 3/2; the block at 1
    block = [_note(_A4, Fraction(0), _HALF), _note(_E5, _HALF, _HALF)]
    assert states_leading_tones(prefix=[], block=block, grid=grid)


def check_a_run_cut_by_the_block_start_reads_the_surface_before_it() -> None:
    grid = _grid(_V(0), _V(1), _i(2))
    prefix = [_note(_C_SHARP5, Fraction(0))]
    block = [_note(_A4, _HALF), _note(_A4, 2 * _HALF)]
    assert states_leading_tones(prefix=prefix, block=block, grid=grid)
    assert not states_leading_tones(prefix=[_note(_C5, Fraction(0))], block=block, grid=grid)


def check_a_major_keys_diatonic_leading_tone_is_never_gated() -> None:
    f_major_V = _slot(k=0, key="F", root=0, chord={0, 4, 7}, raised=set())
    block = [_note(_A4, Fraction(0), _HALF)]
    assert states_leading_tones(prefix=[], block=block, grid=_grid(f_major_V))


def check_the_grid_free_frame_path_is_untouched() -> None:
    assert states_leading_tones(prefix=[], block=[_note(_A4, Fraction(0))], grid=None)


def check_stating_filters_on_the_SOUNDED_block_and_keeps_the_stream_order() -> None:
    """A natural C drawn in the V slot is RAISED by the alteration channel before the gate reads
    it, so it states the dominant; a block that never touches the degree is dropped."""
    grid = _grid(_i(0), _V(1))
    touches = [_note(_A4, Fraction(0), _HALF), _note(_C5, _HALF, Fraction(1, 4)),
               _note(74, 3 * _HALF / 2, Fraction(1, 4))]
    misses = [_note(_A4, Fraction(0), _HALF), _note(_E5, _HALF, _HALF)]
    stream = iter([(misses, ("m",)), (touches, ("t",)), (misses, ("m2",))])
    assert [coord for _, coord in stating(stream=stream, prefix=[], grid=grid)] == [("t",)]
