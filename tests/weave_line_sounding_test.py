"""The REST CHANNEL through the weave geometry and the canon (spec S2.1/S2.2).

`durations` is the inter-onset interval, so a line carrying only it can never rest. `sounding` is
how long each note is HELD; the difference is silence. These fixtures pin what must travel with it
(the slice, the transpositions, the generator, the image mint, the link note) and what must refuse.
"""

from fractions import Fraction

import pytest

from canon.canon_generator import Generator
from canon.canon_image import images
from canon.canon_invariant import derivation_breaches
from canon.canon_solution import CanonSolution
from canon.canon_span_domain import linked
from common.domain_canon import CanonSpec, GeneratorSpec, TimeStructure, TransportMap, VoiceSpec
from common.domain_canon import SolverWeights
from weave.weave_line import WeaveLine, inverted, sliced, transposed
from weave.weave_note import to_notes

_Q = Fraction(1, 4)
_E = Fraction(1, 8)


def _line(*, sounding=None) -> WeaveLine:
    return WeaveLine((1, 2, 3, 4), (_Q, _Q, _Q, _Q), (0, 1, 2, 3), "S", sounding)


def _breathing() -> WeaveLine:
    return _line(sounding=(_Q, _E, _Q, _Q))


# ---- the geometry ----------------------------------------------------------------------------

def check_a_legato_line_carries_no_sounding() -> None:
    assert _line().sounding is None


def check_a_sounding_longer_than_its_interval_refuses() -> None:
    with pytest.raises(AssertionError, match="within \\(0, its duration\\]"):
        _line(sounding=(_Q, Fraction(1, 2), _Q, _Q))


def check_a_zero_sounding_refuses() -> None:
    with pytest.raises(AssertionError, match="within \\(0, its duration\\]"):
        _line(sounding=(_Q, Fraction(0), _Q, _Q))


def check_a_slice_keeps_its_own_sounding_values() -> None:
    cell = sliced(_breathing(), 1, 3)
    assert cell.sounding == (_E, _Q)
    assert cell.durations == (_Q, _Q)


def check_the_transports_carry_the_sounding() -> None:
    line = _breathing()
    assert transposed(line, 2).sounding == line.sounding
    assert inverted(line, 1).sounding == line.sounding


# ---- the generator ---------------------------------------------------------------------------

def check_the_generator_emits_none_for_a_wholly_legato_line() -> None:
    """A canon that does not breathe must be byte-identical to one built before the channel."""
    gen = Generator.opening(_line())
    gen.append_cell(cell=sliced(_line(), 0, 2), step=1)
    assert gen.line().sounding is None


def check_the_generator_carries_a_cell_that_breathes() -> None:
    gen = Generator.opening(_line())
    added = gen.append_cell(cell=sliced(_breathing(), 1, 3), step=1)
    line = gen.line()
    assert line.sounding is not None and line.sounding[-2] == _E
    gen.pop(added)
    assert gen.line().sounding is None                   # the pop undoes the breath too


# ---- the image mint --------------------------------------------------------------------------

def _mint(line: WeaveLine, *, delay: Fraction = Fraction(0)) -> list:
    m = TransportMap(delay=delay, scale=Fraction(1), reverse=False, level=0, inversion=False,
                     axis=1, mode="tonal")
    return images(line=line, key="C", seat_octave=4, m=m, voice=0, span=line.total,
                  role="dux", body_end=None)


def check_an_image_takes_its_ONSETS_from_the_interval_and_its_LENGTH_from_the_sounding() -> None:
    legato = _mint(_line())
    breathing = _mint(_breathing())
    assert [p.onset for p in breathing] == [p.onset for p in legato]
    assert [p.duration for p in breathing] == [_Q, _E, _Q, _Q]


def check_to_notes_carries_the_sounding_length() -> None:
    notes = to_notes(_mint(_breathing()), "C")
    assert [n.duration for n in notes] == [_Q, _E, _Q, _Q]


def check_the_link_note_is_legato_and_keeps_the_cell_s_breath() -> None:
    cell = sliced(_breathing(), 1, 3)
    padded = linked(cell=cell, step=1, pad=_E)
    assert padded.sounding == (_E, _Q, _E)               # the link sounds its whole pad
    assert linked(cell=sliced(_line(), 1, 3), step=1, pad=_E).sounding is None


# ---- the derivation invariant ------------------------------------------------------------------

def _spec() -> CanonSpec:
    return CanonSpec(
        generators=(GeneratorSpec(id="dux", material="subject", cantus=None, span="body"),),
        voices=(VoiceSpec(voice=0, kind="image", source="dux",
                          map=TransportMap(delay=Fraction(0), scale=Fraction(1), reverse=False,
                                           level=0, inversion=False, axis=1, mode="tonal"),
                          rhythm=None),),
        time_structure=TimeStructure(mode="open", cycle_bars=0, step_semitones=0, cycles=1,
                                     body_cycles=1, sections=1, exchange=()),
        key_plan="single", harmonic_grid="inferred", close="appended", coda_bars=0,
        presentation="plain",
        solver=SolverWeights(node_budget=10, w_clash=1.0, w_arch=0.0, w_fidelity=0.0,
                              max_fast_run=0))


def check_a_breathing_image_re_derives_and_a_lengthened_one_does_not() -> None:
    """The invariant re-mints through the SAME function, so a rest travels with the material; an
    image whose note was lengthened back to its interval is a breach, loudly."""
    line = _breathing()
    solution = CanonSolution(generators={"dux": line}, seats={0: 4},
                             placed=tuple(_mint(line)), nodes=1)
    notes = to_notes(list(solution.placed), "C")
    assert derivation_breaches(notes=notes, solution=solution, spec=_spec(), key="C",
                               bar_length=Fraction(1), body_end=None) == []
    from dataclasses import replace
    lengthened = [replace(n, duration=_Q) for n in notes]
    assert derivation_breaches(notes=lengthened, solution=solution, spec=_spec(), key="C",
                               bar_length=Fraction(1), body_end=None)
