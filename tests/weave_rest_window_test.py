# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""The rest pass's clip judged on its WINDOW (`weave_rest_window`, design_fortspinnung.md S8.13.20 C3).

Each fixture is a surface whose added hard fault lies where a narrower read would miss it, and asserts the window
read SEES it (and, where the reach is the point, that a two-bar window of notes alone does NOT -- the proof the
reach is needed): the parallel D013 pairs across a rest the clip opens (the pair's last common moment bars back),
the same parallel close by, a literal repeat a clip completes three bars back (the whole clipped voice), and a masked
resolution decided by an other-voice note's successor three bars on (the neighbour rule). Example A's complex: A
minor, 4/4, compass 0 (57, 84), 1 (50, 77), 2 (36, 67); it vetoes no pair.
"""
from fractions import Fraction

from common.domain import Note
from weave import weave_rest_pass
from weave.weave_complex import example_a
from weave.weave_gate import fault_keys
from weave.weave_note import Placed, surface_sorted, to_notes
from weave.weave_rest_window import clip_faults

F = Fraction
_CX = example_a()


def _p(voice: int, pitch: int, onset: Fraction, duration: Fraction) -> Placed:
    return Placed(pitch=pitch, onset=onset, duration=duration, voice=voice, degree=1, role="S", prov="t",
                  local_key="Am")


def _clipped(surface: list[Placed], key: tuple[int, Fraction], clip: Fraction) -> list[Note]:
    return to_notes(surface_sorted([_p(p.voice, p.pitch, p.onset, p.duration - clip) if (p.voice, p.onset) == key
                                    else p for p in surface]), "Am")


def _added(surface: list[Placed], key: tuple[int, Fraction], span: tuple[Fraction, Fraction],
           clip: Fraction) -> frozenset[tuple]:
    """What the window read says the clip adds."""
    def read(notes: list[Note]) -> frozenset[tuple]:
        return clip_faults(notes=notes, voice=key[0], span=span, metre=_CX.metre, compass=_CX.compass)
    return read(_clipped(surface, key, clip)) - read(to_notes(surface_sorted(surface), "Am"))


def _added_naive(surface: list[Placed], key: tuple[int, Fraction], lo: Fraction, hi: Fraction,
                 clip: Fraction) -> frozenset[tuple]:
    """What a two-bar window of NOTES ALONE (no whole streams, no neighbours) says the clip adds -- the reach proof."""
    def read(notes: list[Note]) -> frozenset[tuple]:
        return fault_keys(notes=[n for n in notes if n.onset < hi and n.onset + n.duration > lo], metre=_CX.metre,
                          compass=_CX.compass)
    return read(_clipped(surface, key, clip)) - read(to_notes(surface_sorted(surface), "Am"))


def _kinds(keys: frozenset[tuple]) -> set[str]:
    return {k[0] for k in keys}


# --- the parallel across the opened rest ------------------------------------------------------------------------------

def _rest_surface(early: Fraction) -> list[Placed]:
    """Voices 0 and 2 a fifth apart (E4 over A3) at *early*; voice 0 then RESTS until inside the clipped note's tail
    (re-entering on G4 at 3 3/8, a fifth above the successor C4 at 3 1/2); the clipped note B3 sounds [3, 3 1/2). The
    1/8 clip ends it at 3 3/8, so the pair's verticals at 3 3/8 vanish and *early*'s fifth links to 3 1/2's:
    parallel fifths. The 1/16 clip keeps the vertical at 3 3/8 (a sixth) between them."""
    bass: list[Placed] = [_p(2, 57, early, F(1, 2)), _p(2, 60, early + F(1, 2), F(1, 2))] + [
        _p(2, p, t, F(1, 2)) for p, t in ((62, F(2)), (64, F(5, 2))) if t >= early + 1]   # bars 3 and 4's fill
    return bass + [_p(0, 64, early, F(1, 2)), _p(2, 59, F(3), F(1, 2)), _p(2, 60, F(7, 2), F(1, 2)),
                   _p(0, 67, F(27, 8), F(5, 8))]


_KEY: tuple[int, Fraction] = (2, F(3))
_SPAN: tuple[Fraction, Fraction] = (F(3), F(7, 2))


def check_the_parallel_across_a_rest_opened_bars_back_is_seen() -> None:
    surface = _rest_surface(F(0))                      # the pair's last common moment in bar 1
    assert "parallel_perfect" in _kinds(_added(surface, _KEY, _SPAN, F(1, 8)))


def check_a_two_bar_window_of_notes_alone_misses_that_parallel() -> None:
    """The reach proof: the earlier vertical lies three bars back, outside two bars of the clipped note."""
    surface = _rest_surface(F(0))
    assert "parallel_perfect" not in _kinds(_added_naive(surface, _KEY, F(1), F(11, 2), F(1, 8)))


def check_the_rest_pass_refuses_the_eighth_and_takes_the_sixteenth() -> None:
    surface = _rest_surface(F(0))
    clipped = weave_rest_pass._clip(_CX, surface, _KEY)
    assert [p.duration for p in clipped if (p.voice, p.onset) == _KEY] == [F(7, 16)]


def check_the_parallel_at_the_successors_attack_close_by_is_seen() -> None:
    surface = _rest_surface(F(2))                      # the pair's last common moment in bar 3, inside the window
    assert "parallel_perfect" in _kinds(_added(surface, _KEY, _SPAN, F(1, 8)))


def check_the_sixteenth_adds_no_fault() -> None:
    assert not _added(_rest_surface(F(0)), _KEY, _SPAN, F(1, 16))


# --- a literal repeat completed three bars back ----------------------------------------------------------------------

def _repeat_surface() -> list[Placed]:
    """Voice 2 plays (A3 1/2, C4 3/8) in bars 1 and 2, then (A3 1/2, C4 1/2) in bar 3: the 1/8 clip of that C4
    completes the third identical copy, a literal repeat stamped at bar 1, three bars before the clipped note."""
    cells = [_p(2, 57, F(b), F(1, 2)) for b in range(3)] + [_p(2, 60, F(b) + F(1, 2), F(3, 8)) for b in range(2)]
    return cells + [_p(2, 60, F(5, 2), F(1, 2))] + [
        _p(2, p, F(3) + i * F(1, 2), F(1, 2)) for i, p in enumerate((52, 50, 53, 55))]


def check_a_literal_repeat_a_clip_completes_three_bars_back_is_seen() -> None:
    added = _added(_repeat_surface(), (2, F(5, 2)), (F(5, 2), F(3)), F(1, 8))
    assert ("literal_repeat", F(0), (2,)) in added


def check_a_two_bar_window_of_notes_alone_misses_the_repeat() -> None:
    assert "literal_repeat" not in _kinds(_added_naive(_repeat_surface(), (2, F(5, 2)), F(1, 2), F(5), F(1, 8)))


# --- a masked resolution decided three bars on -----------------------------------------------------------------------

def _masked_surface() -> list[Placed]:
    """At bar 2's downbeat voice 0 attacks C4 over voice 1's G3: a fourth, supported (a 6/3) by the bass E3 sounding
    [1/2, 9/8). C4 lasts three bars and LEAPS an octave to C5 at bar 5. The 1/8 clip ends E3 at bar 2's downbeat: the
    fourth stands bare, dissonant, G3 nearer than the leap -- a masked resolution whose leap only the successor, three
    bars on, decides."""
    return [_p(2, 52, F(1, 2), F(5, 8)), _p(1, 55, F(1), F(1)), _p(0, 60, F(1), F(3)), _p(0, 72, F(4), F(1, 2))]


def check_a_masked_resolution_its_successor_decides_three_bars_on_is_seen() -> None:
    added = _added(_masked_surface(), (2, F(1, 2)), (F(1, 2), F(9, 8)), F(1, 8))
    assert "masked_resolution" in _kinds(added)


def check_a_two_bar_window_of_notes_alone_misses_the_masked_resolution() -> None:
    assert "masked_resolution" not in _kinds(_added_naive(_masked_surface(), (2, F(1, 2)), F(-3, 2), F(25, 8), F(1, 8)))
