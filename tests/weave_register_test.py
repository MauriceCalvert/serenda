# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""Guards for the weave register adapter (design docs/Tier4_Specs/weave_realizer_wiring.md S4.1).

W0: the seam that fills the weave's per-voice register plan (compass/band/centre) from a resolved
consort ``Scoring``. These pin the adapter's contract -- it mirrors the resolved scoring exactly,
seats the trio as a descending stepped register, is constant per bar (the forward-compat shape),
and assembles a ``WeaveComplex`` from a cs2-bearing triple -- with a REJECT half (a negative bar
throws), per E007. Dark: no driver path is exercised here.
"""
from fractions import Fraction

import pytest

from common.domain import GeneratedSubjectPair, SubjectZones
from common.testing.scoring_builders import a_lines_scoring
from tests.formed_scoring import formed
from weave.weave_complex import WeaveComplex
from weave.weave_parts import WeaveParts
from weave.weave_register import complex_from_scoring, register_dicts, window

# The sinfonia stepped wind trio (data/consorts/wind_trio.yaml), part 0 = the flute, the top part in
# trio_3's order.
_TRIO: tuple[str, ...] = ("flute_concert", "recorder_bass", "bassoon")
_VOICES: tuple[int, ...] = (0, 1, 2)


def _dur(n: int) -> list[Fraction]:
    return [Fraction(1, 4)] * n


def _triple() -> GeneratedSubjectPair:
    """A minimal cs2-bearing triple: three same-total lines, enough to build a ``WeaveComplex``.
    (Counterpoint validity is not asserted here -- the register adapter never gates.)"""
    return GeneratedSubjectPair(
        subject_degrees=[1, 3, 5, 3], subject_durations=_dur(4), subject_pitch_levels=[0, 2, 4, 2],
        answer_degrees=[1, 3, 5, 3], answer_durations=_dur(4), answer_type="real",
        cs1_degrees=[3, 4, 5, 4], cs1_durations=_dur(4), cs1_pitch_levels=[0, 1, 2, 1],
        cs2_degrees=[5, 4, 3, 2], cs2_durations=_dur(4), cs2_pitch_levels=[0, -1, -2, -3],
        zones=SubjectZones(kopfmotiv_end=1, fortspinnung_end=2, kadenz_end=4, codetta_end=None),
        home_key="Am", metre=(4, 4),
    )


def check_dicts_mirror_the_resolved_scoring() -> None:
    """The adapter returns exactly the scoring's per-voice compass and planning band, and centres
    the seat on the planning-band midpoint. This is the W0 exit gate: the trio dicts equal the
    instrument compasses (through the canonical ``Scoring`` accessors, so a shared-body consort
    would union correctly too)."""
    scoring = a_lines_scoring(stems=_TRIO)
    compass, bands, centres = register_dicts(scoring=scoring, voices=_VOICES, homes=None)
    assert compass == scoring.voice_compass(), (compass, scoring.voice_compass())
    assert bands == scoring.voice_planning_band(), (bands, scoring.voice_planning_band())
    for v in _VOICES:
        lo, hi = bands[v]
        assert centres[v] == (lo + hi) // 2, (v, centres[v], bands[v])


def check_trio_is_a_descending_stepped_register() -> None:
    """The three winds seat as a stepped register: flute above recorder-bass above bassoon, with
    every band and centre strictly descending (voice 0 = top). This is the register separation the
    perceptual target S1.1 demands, delivered by construction from the instrument compasses."""
    scoring = a_lines_scoring(stems=_TRIO)
    _compass, bands, centres = register_dicts(scoring=scoring, voices=_VOICES, homes=None)
    assert centres[0] > centres[1] > centres[2], centres
    assert bands[0][1] > bands[1][1] > bands[2][1], bands   # ceilings descend
    assert bands[0][0] > bands[1][0] > bands[2][0], bands   # floors descend


def check_window_is_constant_per_bar() -> None:
    """The forward-compat invariant: today ``window`` is constant across bars (a fixed instrument
    compass), so a per-bar RegisterFrame can later vary it through this one accessor without a
    signature change."""
    scoring = a_lines_scoring(stems=_TRIO)
    for v in _VOICES:
        assert window(scoring=scoring, voice=v, bar=0, homes=None) == window(scoring=scoring, voice=v, bar=7, homes=None)


def check_window_rejects_negative_bar() -> None:
    """REJECT half: a bar index is 0-based non-negative; a negative bar is a caller bug, not a
    silent clamp."""
    scoring = a_lines_scoring(stems=_TRIO)
    with pytest.raises(AssertionError):
        window(scoring=scoring, voice=0, bar=-1, homes=None)


def check_complex_builds_from_scoring() -> None:
    """The from_pair wiring (S4.2): a cs2-bearing triple plus the trio scoring (carrying its formation,
    trio_3, which the parts are read from) assembles a ``WeaveComplex`` with the three named lines, the
    trio register plan and the trio's parts top to bottom (the foundation last)."""
    scoring = formed(a_lines_scoring(stems=_TRIO), formation="trio_3")
    cx = complex_from_scoring(pair=_triple(), scoring=scoring, homes=None)
    assert isinstance(cx, WeaveComplex)
    assert cx.roles == ("S", "CS1", "CS2"), cx.roles
    assert cx.key == "Am" and cx.metre == (4, 4), (cx.key, cx.metre)
    compass, bands, centres = register_dicts(scoring=scoring, voices=_VOICES, homes=None)
    assert cx.compass == compass and cx.bands == bands and cx.centres == centres
    assert cx.parts == WeaveParts(order=(0, 1, 2), first=0, foundation=2), cx.parts
