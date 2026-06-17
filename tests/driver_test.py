"""Fast unit tests for the driver's pure helpers.

The full compose() path is exercised by tools/compose_cli.py (its
output is the v1 deliverable batch); generate() is far too slow for a
per-commit end-to-end test here.
"""

from fractions import Fraction

from common.domain import GeneratedSubjectPair, SubjectZones
from driver import (
    harpsichord_scoring,
    resolve_tension_curve,
)
# The pair gate lives in the generator since v1.3 item 11 (ruling B).
from subject_generator.generate import (
    _pair_gate_keys,
    _pair_statement_faults,
)


def _make_pair(
    subject_degrees: list[int],
    subject_pls: list[int],
    cs_degrees: list[int],
    cs_pls: list[int],
) -> GeneratedSubjectPair:
    n: int = len(subject_degrees)
    m: int = len(cs_degrees)
    return GeneratedSubjectPair(
        subject_degrees=subject_degrees,
        subject_durations=[Fraction(1, 4)] * n,
        answer_degrees=subject_degrees,
        answer_durations=[Fraction(1, 4)] * n,
        answer_type="octave",
        cs1_degrees=cs_degrees,
        cs1_durations=[Fraction(1, 4)] * m,
        cs2_degrees=None,
        cs2_durations=None,
        subject_pitch_levels=subject_pls,
        cs1_pitch_levels=cs_pls,
        cs2_pitch_levels=None,
        zones=SubjectZones(
            kopfmotiv_end=min(4, n), fortspinnung_end=min(6, n),
            kadenz_end=n, codetta_end=None,
        ),
        home_key="C",
        metre=(4, 4),
        cs1_transform="cp_sat",
        stretto_offset=None,
    )


class _BriefStub:
    def __init__(self, home_key: str, path: list[str]) -> None:
        self.home_key = home_key
        self.subject_key_path = path


def check_pair_gate_keys_one_per_mode() -> None:
    keys = _pair_gate_keys(brief=_BriefStub("C", ["C", "G", "Am", "Dm", "C"]))
    assert keys == ["C", "Am"]
    keys2 = _pair_gate_keys(brief=_BriefStub("C", ["C", "G", "C"]))
    assert keys2 == ["C"]


def check_pair_statement_faults_accepts_clean_pair() -> None:
    """Thirds and sixths in contrary/oblique motion: no faults."""
    pair = _make_pair(
        subject_degrees=[1, 7, 6, 5],
        subject_pls=[0, -1, -2, -3],
        cs_degrees=[3, 4, 4, 3],
        cs_pls=[0, 1, 1, 0],
    )
    assert _pair_statement_faults(pair=pair, key="C") == []


def check_pair_statement_faults_rejects_parallel_octaves() -> None:
    """Subject and CS in degree unison moving together: parallels the
    strong-beat-sampling generator gate misses (weak-position moves)."""
    pair = _make_pair(
        subject_degrees=[1, 2, 3, 1],
        subject_pls=[0, 1, 2, 0],
        cs_degrees=[1, 2, 3, 1],
        cs_pls=[0, 1, 2, 0],
    )
    faults = _pair_statement_faults(pair=pair, key="C")
    assert any(f.kind == "parallel_perfect" for f in faults), faults


def check_resolve_tension_curve_brief_wins() -> None:
    assert resolve_tension_curve(
        brief_dict={"tension_curve": "dramatic"}, affect="Freude",
    ) == "dramatic"


def check_resolve_tension_curve_affect_default() -> None:
    assert resolve_tension_curve(brief_dict={}, affect="Freude") == "arch"
    assert resolve_tension_curve(brief_dict={}, affect="Klage") == "episodic"


def check_harpsichord_scoring_shape() -> None:
    scoring = harpsichord_scoring()
    assert sorted(scoring.assignments) == [0, 1]
    assert scoring.assignments[0].sounding_high == 89
    assert scoring.assignments[1].sounding_low == 29


def check_humanisation_is_the_default_renderer() -> None:
    # The performance layer is the standard renderer; compose must default
    # to it, not to a mechanical .mid. (Falsifiable: reverting the default
    # to None fails here.)
    import inspect

    from common.constants import HUMANISATION_DEFAULT_PROFILE
    from driver import compose

    default = inspect.signature(compose).parameters["humanise_profile"].default
    assert default is not None
    assert default == HUMANISATION_DEFAULT_PROFILE
