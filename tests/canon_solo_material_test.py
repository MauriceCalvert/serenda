"""The SOLO pair's material (spec S1.4): a product-A subject has no countersubject, and the span
schedule is drawn over the families that HAVE material.

`subject_source_dcp._pair_from_subject` puts the SUBJECT's own line in the CS1 fields as a legal
placeholder, so a solo pair that was read for countersubjects would slice one line twice under two
names -- doubling the vocabulary, and making the schedule's `cs` family a mislabel for more of the
same material. Fixed at the source that produces it, not filtered downstream.
"""

from fractions import Fraction

import pytest

from canon.canon_engine import build_ctx, countersubject_lines, subject_line
from canon.canon_spec import spec_from_block
from canon.canon_vocab import cell_family
from common.domain import SubjectZones
from common.domain_subject import GeneratedSubjectPair, Subject
from counterpoint.gesture_rhythm import RhythmSource
from subject_source_dcp import _pair_from_subject
from weave.weave_line import WeaveLine

_KEY = "C"
_METRE = (4, 4)
_COMPASS = {0: (48, 84), 1: (36, 72)}
_Q = Fraction(1, 4)
_SUBJECT = WeaveLine((1, 2, 3, 4, 5, 4, 3, 2),
                     (Fraction(1, 8), Fraction(1, 8), Fraction(1, 16), Fraction(1, 16),
                      Fraction(1, 8), Fraction(1, 8), Fraction(1, 8), _Q),
                     (0, 1, 2, 3, 4, 3, 2, 1), "S")


def _solo_subject() -> Subject:
    return Subject(
        degrees=(1, 2, 3, 1), pitch_levels=(0, 1, 2, 0), durations=(_Q,) * 4, alteration=None,
        zones=SubjectZones(kopfmotiv_end=2, fortspinnung_end=3, kadenz_end=4, codetta_end=None),
        gesture="test", home_key=_KEY, metre=_METRE)


def _complex_pair() -> GeneratedSubjectPair:
    """A pair carrying a REAL countersubject (`cs1_transform` is not the solo marker)."""
    return GeneratedSubjectPair(
        subject_degrees=[1, 2, 3, 1], subject_durations=[_Q] * 4,
        answer_degrees=[5, 6, 7, 5], answer_durations=[_Q] * 4, answer_type="tonal",
        cs1_degrees=[3, 2, 1, 3], cs1_durations=[_Q] * 4,
        cs2_degrees=None, cs2_durations=None,
        subject_pitch_levels=[0, 1, 2, 0], cs1_pitch_levels=[0, -1, -2, 0], cs2_pitch_levels=None,
        zones=SubjectZones(kopfmotiv_end=2, fortspinnung_end=3, kadenz_end=4, codetta_end=None),
        home_key=_KEY, metre=_METRE, cs1_transform="inversion")


def _spec():
    return spec_from_block(block={"distance_bars": 4, "interval_semitones": -12},
                           presets_dir=None, voice_count=2, bar_length=Fraction(1),
                           voice_bodies={0: "kb", 1: "kb"}, ground=(1, 4, 5, 1))


def _ctx(pair, *, spec=None):
    return build_ctx(spec=spec or _spec(), subject=_SUBJECT,
                     extras=countersubject_lines(pair), key=_KEY, key_journey=[(1, _KEY)],
                     metre=_METRE, bar_length_=Fraction(1), body_end=Fraction(12),
                     compass=_COMPASS,
                     centres={v: (_COMPASS[v][0] + _COMPASS[v][1]) // 2 for v in _COMPASS},
                     seed=1000)


# ---- the solo pair has no countersubject -------------------------------------------------------

def check_a_solo_pair_yields_no_countersubject_line() -> None:
    pair = _pair_from_subject(_solo_subject())
    assert pair.cs1_transform == "solo"
    assert countersubject_lines(pair) == ()


def check_a_complex_pair_still_yields_its_countersubject() -> None:
    lines = countersubject_lines(_complex_pair())
    assert [line.name for line in lines] == ["CS1"]


def check_a_solo_vocabulary_carries_no_cs_cell() -> None:
    ctx = _ctx(_pair_from_subject(_solo_subject()))
    assert all(not c.name.startswith("CS") for c in ctx.vocab)
    assert all(cell_family(c.name) != "cs" for c in ctx.vocab)


def check_a_solo_schedule_never_draws_the_cs_family() -> None:
    """A span drawn `cs` prefers a cell that cannot be found, so its fidelity term reads the same
    for every candidate and that span contributes nothing to breaking the walk."""
    ctx = _ctx(_pair_from_subject(_solo_subject()))
    assert ctx.schedule
    assert all(span.family != "cs" for span in ctx.schedule)


def check_a_solo_schedule_still_draws_the_families_that_do_have_material() -> None:
    ctx = _ctx(_pair_from_subject(_solo_subject()))
    drawn = {span.family for span in ctx.schedule}
    assert drawn <= {"head", "tail", "seq"} and drawn


def check_a_sequenced_cell_is_in_the_engine_s_vocabulary() -> None:
    """Stage C: the engine passes the sequence alphabet, so Fortspinnung is choosable."""
    ctx = _ctx(_pair_from_subject(_solo_subject()))
    assert any(cell_family(c.name) == "seq" for c in ctx.vocab)


def check_a_spec_whose_every_family_lacks_material_refuses() -> None:
    """A vocabulary classifying into no declared family is a vocabulary bug, and the draw says so
    rather than silently widening (L021)."""
    spec = _spec()
    only_cs = type(spec)(
        generators=spec.generators, voices=spec.voices, time_structure=spec.time_structure,
        key_plan=spec.key_plan, harmonic_grid=spec.harmonic_grid, close=spec.close,
        coda_bars=spec.coda_bars, presentation=spec.presentation, solver=spec.solver,
        cell_families=("cs",))
    with pytest.raises(AssertionError, match="has material in the drawn vocabulary"):
        _ctx(_pair_from_subject(_solo_subject()), spec=only_cs)


# ---- the composed subject travels into the canon ------------------------------------------------

def check_the_subject_line_carries_the_composed_breath() -> None:
    """A subject that rests at its seam must reach the weave line, or the rest never travels."""
    breathing = Subject(
        degrees=(1, 2, 3, 1), pitch_levels=(0, 1, 2, 0), durations=(_Q,) * 4, alteration=None,
        zones=SubjectZones(kopfmotiv_end=2, fortspinnung_end=3, kadenz_end=4, codetta_end=None),
        gesture="test", home_key=_KEY, metre=_METRE,
        sounding=(_Q, Fraction(1, 8), _Q, _Q))
    line = subject_line(_pair_from_subject(breathing))
    assert line.sounding == (_Q, Fraction(1, 8), _Q, _Q)


def check_a_legato_subject_makes_a_legato_line() -> None:
    assert subject_line(_pair_from_subject(_solo_subject())).sounding is None


def check_the_rhythm_source_is_a_genre_key_not_a_flag() -> None:
    """Both sources must construct for the canon frame's metre; the canon one reads the mine."""
    assert RhythmSource(name="inventions", metre=_METRE) is not None
    assert RhythmSource(name="canon", metre=_METRE) is not None
