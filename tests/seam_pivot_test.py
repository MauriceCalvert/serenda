"""The elided seam pivot: the device schedule's pass (`_apply_seam_applied_dominant`) and the
imitative model's graded pass (`_apply_seam_applied_dominant_imitative`, fingerprints W3).

At an interior key change the outgoing bar is re-stamped a secondary dominant of the incoming key
(V/incoming), carried by the running figure with no cadence -- so a modulation is a subtle
harmonic joint, not a stated interior cadence (operator 2026-08-14: Bach never wrote a blunt
interior cadence, and neither do we).

Falsifiable, device schedule: the pass MUST voice a fifth-up figuration->figuration seam, and
MUST NOT voice a dialogue/pedal seam (false relation), a non-fifth seam (wrong applied root), a
seam abutting a cadence (the cadence owns its approach), or a non-seam bar. `voices_seam` -- the one
predicate the pass and the device schedule's body planner share (#0527) -- answers True on exactly
the fifth-up spinning seam with an un-owned arrival; the pass leaves a seam whose ARRIVAL is the
final prep's bar or an authored (gather) bar un-voiced, and the same seam with neither IS voiced.

Falsifiable, imitative: each drawn grade MUST stamp its exact halves (light the last, approach
V/(V of incoming) then V/incoming, dwell both), deceptive MUST stamp light, a seam a cadence joins
or a functioning dominant blocks MUST be left and traced, and an entry-owned approach, a missing
grade, a missing half and a re-keyed half MUST be refused.
"""

from dataclasses import replace
from fractions import Fraction
from types import SimpleNamespace

import pytest

from common.constants import FIGURE_FAMILY_DIALOGUE, FIGURE_FAMILY_GESTURE, FIGURE_FAMILY_PEDAL
from common.testing.dto_builders import a_cadence_spec
from planner.harmonic_planner_seam import (
    _apply_seam_applied_dominant,
    _apply_seam_applied_dominant_imitative,
    voices_seam,
)
from planner.harmonic_planner_seam_grade import stamp_episode_seam
from planner.harmonic_planner_proto import Proto
from planner.key_planner import dominant
from planner.seam_grade_draw import SeamGrade, SeamGrades
from tracer import NullTracer

_BL: Fraction = Fraction(1)              # one whole-bar slot per bar (4/4)
_HOME: str = "C"
_DOM: str = dominant(key=_HOME)          # the incoming key of a fifth-up modulation


def _proto(bar: int, key: str, degree: int) -> Proto:
    return Proto(
        start=(bar - 1) * _BL, end=bar * _BL, local_key=key, root_degree=degree,
        force_dominant=False, secondary_target=None, numeral_override=None,
        is_dominant_prep=False,
    )


def _figuration_owner(total_bars: int, family: str = "spun_gesture") -> dict:
    spec = SimpleNamespace(figure_family=family)
    return {b: ("figuration", spec) for b in range(1, total_bars + 1)}


def _run(
    *, protos: list[Proto], journey: list[tuple[int, str]], owner: dict[int, tuple[str, object]],
    authored: frozenset[int] = frozenset(),
) -> list[Proto]:
    return _apply_seam_applied_dominant(
        protos=protos, key_journey=journey, owner=owner,
        total_bars=len(protos), bl=_BL, authored=authored,
    )


def check_voices_fifth_up_seam() -> None:
    """The last outgoing bar of a fifth-up modulation becomes V/incoming."""
    protos = [_proto(1, _HOME, 1), _proto(2, _HOME, 5),
              _proto(3, _DOM, 1), _proto(4, _DOM, 5)]
    out = _run(protos=protos, journey=[(1, _HOME), (3, _DOM)],
               owner=_figuration_owner(4))
    seam = out[1]                        # bar 2, the last outgoing bar
    assert seam.secondary_target == _DOM, seam
    assert seam.numeral_override == "V/V", seam
    assert seam.local_key == _HOME, "local_key must stay the OUTGOING key (clash-free)"
    # every non-seam bar is left exactly as planned
    assert out[0].secondary_target is None
    assert out[2].secondary_target is None
    assert out[3].secondary_target is None


def check_leaves_dialogue_seam_unvoiced() -> None:
    """A dialogue peer would false-relate on the raised leading tone -- skip it."""
    protos = [_proto(1, _HOME, 1), _proto(2, _HOME, 5), _proto(3, _DOM, 1)]
    out = _run(protos=protos, journey=[(1, _HOME), (3, _DOM)],
               owner=_figuration_owner(3, family="spun_dialogue"))
    assert out[1].secondary_target is None, "dialogue seam must stay un-voiced"


def check_leaves_pedal_seam_unvoiced() -> None:
    protos = [_proto(1, _HOME, 1), _proto(2, _HOME, 5), _proto(3, _DOM, 1)]
    out = _run(protos=protos, journey=[(1, _HOME), (3, _DOM)],
               owner=_figuration_owner(3, family="pedal"))
    assert out[1].secondary_target is None, "pedal seam must stay un-voiced"


def check_leaves_non_fifth_seam_unvoiced() -> None:
    """`secondary_target=incoming` only names the right V/x for a fifth-up arrival."""
    not_a_fifth = "D"                    # D is not the dominant of C
    assert not_a_fifth != _DOM
    protos = [_proto(1, _HOME, 1), _proto(2, _HOME, 5), _proto(3, not_a_fifth, 1)]
    out = _run(protos=protos, journey=[(1, _HOME), (3, not_a_fifth)],
               owner=_figuration_owner(3))
    assert out[1].secondary_target is None, "non-fifth seam must stay un-voiced"


def check_leaves_cadence_abutting_seam_unvoiced() -> None:
    """A seam where the incoming bar is a cadence -- the cadence owns its approach."""
    protos = [_proto(1, _HOME, 1), _proto(2, _HOME, 5), _proto(3, _DOM, 1)]
    owner = _figuration_owner(3)
    owner[3] = ("cadence", SimpleNamespace())
    out = _run(protos=protos, journey=[(1, _HOME), (3, _DOM)], owner=owner)
    assert out[1].secondary_target is None, "cadence-abutting seam must stay un-voiced"


def check_leaves_non_modulating_body_untouched() -> None:
    """No key change -> no pivot anywhere."""
    protos = [_proto(1, _HOME, 1), _proto(2, _HOME, 5), _proto(3, _HOME, 1)]
    out = _run(protos=protos, journey=[(1, _HOME)], owner=_figuration_owner(3))
    assert all(p.secondary_target is None for p in out)


def check_leaves_already_dominant_seam_untouched() -> None:
    """A seam bar already carrying a functioning dominant (a cadence's own prep) is
    not re-stamped."""
    protos = [_proto(1, _HOME, 1), replace(_proto(2, _HOME, 5), force_dominant=True),
              _proto(3, _DOM, 1)]
    out = _run(protos=protos, journey=[(1, _HOME), (3, _DOM)],
               owner=_figuration_owner(3))
    assert out[1].secondary_target is None, "an existing dominant must be left alone"


# ---------------------------------------------------------------------------
# voices_seam, and the arrival an authored approach owns (#0527)
# ---------------------------------------------------------------------------

_NOT_A_FIFTH: str = "D"                  # D is not the dominant of C
_ARRIVAL_BAR: int = 3                    # the fixture's seam: bar 2 (C) into bar 3 (G)
_ELSEWHERE_BAR: int = 4                  # an authored bar that is NOT the arrival


def check_voices_seam_answers_true_on_the_one_voiced_shape() -> None:
    assert voices_seam(from_key=_HOME, incoming=_DOM, outgoing_family=FIGURE_FAMILY_GESTURE,
                       arrival_owned=False)


def check_voices_seam_refuses_each_disqualifier_alone() -> None:
    """Each fixture changes ONE term of the voiced shape above, and each alone refuses the pivot."""
    assert _NOT_A_FIFTH != _DOM
    assert not voices_seam(from_key=_HOME, incoming=_NOT_A_FIFTH, outgoing_family=FIGURE_FAMILY_GESTURE,
                           arrival_owned=False), "not a fifth-up modulation"
    assert not voices_seam(from_key=_HOME, incoming=_DOM, outgoing_family=FIGURE_FAMILY_DIALOGUE,
                           arrival_owned=False), "the dialogue peer would false-relate"
    assert not voices_seam(from_key=_HOME, incoming=_DOM, outgoing_family=FIGURE_FAMILY_PEDAL,
                           arrival_owned=False), "the pedal drone would false-relate"
    assert not voices_seam(from_key=_HOME, incoming=_DOM, outgoing_family=FIGURE_FAMILY_GESTURE,
                           arrival_owned=True), "an authored approach owns the arrival"


def _seam_protos(*, arrival_is_prep: bool) -> list[Proto]:
    """C I, C V | G I, G V: a fifth-up seam into bar 3. With *arrival_is_prep* bar 3 is the final
    prep's V/V (the prep pass's stamp, `_prep_stamps`)."""
    arrival: Proto = _proto(_ARRIVAL_BAR, _DOM, 1)
    if arrival_is_prep:
        arrival = replace(_proto(_ARRIVAL_BAR, _DOM, 5), secondary_target=dominant(key=_DOM),
                          numeral_override="V/V", is_dominant_prep=True)
    return [_proto(1, _HOME, 1), _proto(2, _HOME, 5), arrival, _proto(4, _DOM, 5)]


_SEAM_JOURNEY: list[tuple[int, str]] = [(1, _HOME), (_ARRIVAL_BAR, _DOM)]


def check_a_seam_into_the_final_prep_is_left_unvoiced() -> None:
    """The prep's V/V is itself the joint: a pivot there would sound V before the V/V."""
    protos = _seam_protos(arrival_is_prep=True)
    out = _run(protos=protos, journey=_SEAM_JOURNEY, owner=_figuration_owner(len(protos)))
    assert out == protos, "the seam bar before the final prep must stay exactly as planned"


def check_a_seam_into_an_authored_bar_is_left_unvoiced() -> None:
    """The gather's arc owns its own approach: a pivot there would sound V then V7 on one root."""
    protos = _seam_protos(arrival_is_prep=False)
    out = _run(protos=protos, journey=_SEAM_JOURNEY, owner=_figuration_owner(len(protos)),
               authored=frozenset({_ARRIVAL_BAR}))
    assert out == protos, "the seam bar before an authored arrival must stay exactly as planned"


def check_the_same_seam_with_neither_is_voiced() -> None:
    """Must reject: the seam the two fixtures above leave IS voiced when its arrival is neither the
    prep nor authored -- even with another bar authored, since only the ARRIVAL's ownership counts,
    and even over the prep's own V/V with only its `is_dominant_prep` mark taken off."""
    prep_shaped: list[Proto] = _seam_protos(arrival_is_prep=True)
    prep_shaped[_ARRIVAL_BAR - 1] = replace(prep_shaped[_ARRIVAL_BAR - 1], is_dominant_prep=False)
    seam_index: int = _ARRIVAL_BAR - 2
    for protos in (_seam_protos(arrival_is_prep=False), prep_shaped):
        for authored in (frozenset(), frozenset({_ELSEWHERE_BAR})):
            out = _run(protos=protos, journey=_SEAM_JOURNEY, owner=_figuration_owner(len(protos)),
                       authored=authored)
            seam: Proto = out[seam_index]
            assert (seam.secondary_target, seam.numeral_override) == (_DOM, "V/V"), (authored, seam)
            assert out[:seam_index] + out[seam_index + 1:] == protos[:seam_index] + protos[seam_index + 1:]


# ---------------------------------------------------------------------------
# The imitative pass: the drawn seam GRADE stamped on the episode bar (fingerprints W3)
# ---------------------------------------------------------------------------

_HALF: Fraction = _BL / 2


def _halves(bar: int, key: str) -> list[Proto]:
    """An episode bar: two half-bar protos, I then V, keyed the outgoing key."""
    start: Fraction = (bar - 1) * _BL
    return [replace(_proto(bar, key, degree), start=start + i * _HALF, end=start + (i + 1) * _HALF)
            for i, degree in enumerate((1, 5))]


def _imitative(*, from_key: str = _HOME, incoming: str = _DOM) -> tuple[list[Proto], dict]:
    """Bars 1-2 an entry in the outgoing key, bar 3 its episode (two halves), bar 4 the entry that
    states the incoming key: the seam is the arrival at bar 4."""
    protos = [_proto(1, from_key, 1), _proto(2, from_key, 5), *_halves(3, from_key), _proto(4, incoming, 1)]
    owner = {1: ("entry", SimpleNamespace()), 2: ("entry", SimpleNamespace()),
             3: ("episode", SimpleNamespace()), 4: ("entry", SimpleNamespace())}
    return protos, owner


def _grades(grade: str, *, from_key: str = _HOME, incoming: str = _DOM, woven: bool = False) -> SeamGrades:
    return SeamGrades(slice_name="fixture", grades=(SeamGrade(
        arrival_bar=4, from_key=from_key, incoming=incoming, station="middle", grade=grade,
        woven=woven),))


class _Recorder(NullTracer):
    def __init__(self) -> None:
        self.lines: list[str] = []

    def trace_decision(self, line: str) -> None:
        self.lines.append(line)


def _run_imitative(*, protos, owner, seam_grades, from_key: str = _HOME, incoming: str = _DOM,
                   tracer: _Recorder | None = None) -> list[Proto]:
    return _apply_seam_applied_dominant_imitative(
        protos=protos, key_journey=[(1, from_key), (4, incoming)], owner=owner, total_bars=4, bl=_BL,
        seam_grades=seam_grades, tracer=tracer if tracer is not None else _Recorder())


def _stamp(p: Proto) -> tuple[str | None, str | None, str]:
    return p.secondary_target, p.numeral_override, p.seam_grade


def check_imitative_light_stamps_the_last_half_only() -> None:
    protos, owner = _imitative()
    out = _run_imitative(protos=protos, owner=owner, seam_grades=_grades("light"))
    assert out[2] == protos[2], "light leaves the first half as planned"
    assert _stamp(out[3]) == ("G", "V/V", "light")
    assert out[3].local_key == _HOME and not out[3].is_dominant_prep
    assert out[:2] == protos[:2] and out[4] == protos[4]


def check_imitative_approach_chains_v_of_the_dominant_into_v_of_the_arrival() -> None:
    protos, owner = _imitative()
    recorder = _Recorder()
    out = _run_imitative(protos=protos, owner=owner, seam_grades=_grades("approach"), tracer=recorder)
    assert _stamp(out[2]) == ("D", "V/II", "approach")
    assert _stamp(out[3]) == ("G", "V/V", "approach")
    assert all(p.local_key == _HOME and not p.is_dominant_prep for p in out[2:4])
    # L010 as amended 2026-09-23: the first half declares the chord it moves into; the last does not.
    assert (out[2].leads_into, out[3].leads_into) == ("G", None)
    assert recorder.lines == [
        "L2h Harmony: imitative seam bar 3 elides a pivot into G (V/II->V/V -> I at bar 4, "
        "grade=approach, station=middle, carried by the episode figure, no cadence)"]


def check_imitative_dwell_holds_v_of_the_arrival_across_the_bar() -> None:
    protos, owner = _imitative()
    recorder = _Recorder()
    out = _run_imitative(protos=protos, owner=owner, seam_grades=_grades("dwell"), tracer=recorder)
    assert _stamp(out[2]) == _stamp(out[3]) == ("G", "V/V", "dwell")
    assert out[2].leads_into is None, "a dwell's first half already IS V/incoming"
    assert "(V/V -> I at bar 4, grade=dwell," in recorder.lines[0]


def check_imitative_deceptive_is_stamped_light() -> None:
    """Every imitative arrival is an entry's tonic statement, which a deceptive landing cannot
    turn aside: the grade is stamped light, and the trace says so."""
    protos, owner = _imitative()
    recorder = _Recorder()
    out = _run_imitative(protos=protos, owner=owner, seam_grades=_grades("deceptive"), tracer=recorder)
    assert out[2] == protos[2]
    assert _stamp(out[3]) == ("G", "V/V", "light")
    assert "grade=deceptive->light" in recorder.lines[0]


def check_imitative_woven_approach_and_dwell_stamp_light() -> None:
    """Charter S5.1 item 18: on the woven sinfonia no first half is stamped until W8 S5 -- an
    approach or a dwell writes the light pivot, and the trace names the drawn grade beside it."""
    for grade in ("approach", "dwell"):
        protos, owner = _imitative()
        recorder = _Recorder()
        out = _run_imitative(protos=protos, owner=owner, seam_grades=_grades(grade, woven=True),
                             tracer=recorder)
        assert out[2] == protos[2], grade
        assert _stamp(out[3]) == ("G", "V/V", "light") and out[3].leads_into is None, grade
        assert f"grade={grade}->light" in recorder.lines[0], grade


def check_imitative_approach_into_a_minor_key() -> None:
    """G -> Em: V of Em's dominant (Bm) is V/iii in G, then V of Em is V/vi."""
    protos, owner = _imitative(from_key="G", incoming="Em")
    out = _run_imitative(protos=protos, owner=owner, from_key="G", incoming="Em",
                         seam_grades=_grades("approach", from_key="G", incoming="Em"))
    assert _stamp(out[2]) == ("Bm", "V/iii", "approach")
    assert _stamp(out[3]) == ("Em", "V/vi", "approach")


def check_imitative_approach_into_the_subdominant_reads_plain_v() -> None:
    """C -> F: the dominant of F is C itself, so the first half is the outgoing key's own V --
    labelled V, never V/I."""
    protos, owner = _imitative(incoming="F")
    out = _run_imitative(protos=protos, owner=owner, incoming="F",
                         seam_grades=_grades("approach", incoming="F"))
    assert _stamp(out[2]) == ("C", "V", "approach")
    assert _stamp(out[3]) == ("F", "V/IV", "approach")


def check_imitative_pass_leaves_a_figuration_seam_to_the_other_pass() -> None:
    """The device schedule's seams are figuration-owned: a no-op here, with no grades at all."""
    protos = [_proto(1, _HOME, 1), _proto(2, _HOME, 5), _proto(3, _DOM, 1), _proto(4, _DOM, 5)]
    out = _apply_seam_applied_dominant_imitative(
        protos=protos, key_journey=[(1, _HOME), (3, _DOM)], owner=_figuration_owner(4),
        total_bars=4, bl=_BL, seam_grades=None)
    assert out == protos


def check_imitative_carried_cadence_seam_is_traced_not_stamped() -> None:
    """#0490's carried cadence on the bar before the arrival is the joint (W1 accepts it)."""
    protos, owner = _imitative()
    owner[3] = ("cadence", a_cadence_spec(bar=3, bars=1, local_key=_HOME, template="comma_puntata"))
    recorder = _Recorder()
    out = _run_imitative(protos=protos, owner=owner, seam_grades=_grades("approach"), tracer=recorder)
    assert out == protos
    assert recorder.lines == [
        "L2h Harmony: imitative seam bar 3 into G at bar 4: the comma_puntata cadence in C on the "
        "bar before is the joint; drawn approach (middle), not stamped"]


def check_imitative_cadence_arrival_is_traced_not_stamped() -> None:
    protos, owner = _imitative()
    owner[4] = ("cadence", a_cadence_spec(bar=4, bars=1, local_key=_DOM))
    recorder = _Recorder()
    out = _run_imitative(protos=protos, owner=owner, seam_grades=_grades("light"), tracer=recorder)
    assert out == protos
    assert len(recorder.lines) == 1 and "cadence-owned" in recorder.lines[0]
    assert recorder.lines[0].endswith("drawn light (middle), not stamped")


def check_imitative_light_over_a_dominant_first_half_is_still_stamped() -> None:
    """Light re-stamps only the last half, so a functioning dominant on the first stands beside it."""
    protos, owner = _imitative()
    protos[2] = replace(protos[2], force_dominant=True)
    out = _run_imitative(protos=protos, owner=owner, seam_grades=_grades("light"))
    assert out[2] == protos[2]
    assert _stamp(out[3]) == ("G", "V/V", "light")


def check_imitative_approach_over_a_dominant_first_half_is_left_and_traced() -> None:
    protos, owner = _imitative()
    protos[2] = replace(protos[2], force_dominant=True)
    recorder = _Recorder()
    out = _run_imitative(protos=protos, owner=owner, seam_grades=_grades("approach"), tracer=recorder)
    assert out == protos
    assert recorder.lines == [
        "L2h Harmony: imitative seam bar 3 into G at bar 4: already carries a functioning dominant "
        "(force_dominant); drawn approach (middle), not stamped"]


def check_imitative_entry_before_an_arrival_is_refused() -> None:
    """Must reject: an entry abutting the arrival leaves the seam no joint (the W3 hard stop)."""
    protos, owner = _imitative()
    owner[3] = ("entry", SimpleNamespace())
    with pytest.raises(AssertionError, match="ArrivalPrecededByEpisode"):
        _run_imitative(protos=protos, owner=owner, seam_grades=_grades("light"))


def check_imitative_episode_seam_without_grades_is_refused() -> None:
    protos, owner = _imitative()
    with pytest.raises(AssertionError, match="seam_grades"):
        _run_imitative(protos=protos, owner=owner, seam_grades=None)


def check_imitative_episode_bar_without_its_halves_is_refused() -> None:
    protos, owner = _imitative()
    protos[2:4] = [_proto(3, _HOME, 1)]
    with pytest.raises(AssertionError, match="half-bar protos"):
        _run_imitative(protos=protos, owner=owner, seam_grades=_grades("light"))


def check_imitative_halves_keyed_off_the_outgoing_key_are_refused() -> None:
    """Must reject: a stamp never re-keys, so halves not in the seam's outgoing key are a fault."""
    protos, owner = _imitative()
    protos[2:4] = _halves(3, "Am")
    with pytest.raises(AssertionError, match="never re-keys"):
        _run_imitative(protos=protos, owner=owner, seam_grades=_grades("light"))


def check_stamp_refuses_halves_that_are_not_adjacent() -> None:
    first, second = _halves(3, _HOME)
    seam = _grades("light").grades[0]
    with pytest.raises(AssertionError, match="not adjacent"):
        stamp_episode_seam(first=first, second=replace(second, start=second.start + _HALF), seam=seam)


def check_stamp_refuses_a_grade_outside_the_vocabulary() -> None:
    first, second = _halves(3, _HOME)
    seam = replace(_grades("light").grades[0], grade="heavy")
    with pytest.raises(AssertionError, match="not one of"):
        stamp_episode_seam(first=first, second=second, seam=seam)
