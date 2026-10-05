"""Tier A tests of check C5 cadence_spec_sounds (``checker.cadence_spec_fidelity``; spec S6 row [20]).

Hand-laid cadences, 4/4, bar = one whole note: the plan's cadence resolves at bar 3 over two bars ([1, 3)), the
penultimate bass attacked at 1 and the arrival at 2, three parts (0 soprano, 1 inner, 2 bass) over a held tonic in
bar 1 (the suspension's preparation). Every pitch is laid here by hand (E008); each must-reject fixture is one change
of an admitted cadence.
"""
from dataclasses import replace
from fractions import Fraction as F

from checker.cadence_spec_fidelity import cadence_spec_breaches
from checker.woven_fidelity_types import BreachStatus, FidelityBreach, FidelityInput
from common.domain import Note
from common.domain_deviation import Deviation
from common.domain_realisation_entry import Recorded, StampRealisation, WovenRecord
from common.testing.dto_builders import a_cadence_spec, a_pair, a_plan
from tests.woven_surface_fixture import fidelity_input

Line = list[tuple[int, F, F]]   # (pitch, onset, duration)
HALF, WHOLE = F(1, 2), F(1)
# A PAC in C with a held 4-3: the soprano's C prepared over the bar-1 tonic, held into the G, falling to B.
PAC_43: dict[int, Line] = {0: [(72, HALF, WHOLE), (71, F(3, 2), HALF), (72, F(2), WHOLE)],
                           1: [(64, F(0), WHOLE), (62, F(1), WHOLE), (64, F(2), WHOLE)],
                           2: [(48, F(0), WHOLE), (43, F(1), WHOLE), (48, F(2), WHOLE)]}


def piece(lines: dict[int, Line], *, cadence_type: str = "PAC", key: str = "C", suspension: str | None = None,
          third_quality: str | None = None, interior: bool = False, rests: tuple[int, ...] = (),
          thirdless: bool = False) -> FidelityInput:
    """The cadence of *lines* planned as the final (bar 3 of 3), or as an interior stamp (body_bars 3 of 5)."""
    spec = a_cadence_spec(bar=3, bars=2, cadence_type=cadence_type, local_key=key, suspension=suspension)
    spec = replace(spec, third_quality=third_quality)
    plan = a_plan(voice_count=3, total_bars=5 if interior else 3, body_bars=3 if interior else 1, cadences=[spec])
    notes: list[Note] = [Note(pitch=p, onset=t, duration=d, voice=v, degree=1, local_key=key)
                         for v, line in lines.items() for p, t, d in line]
    recorded = (Recorded(Deviation.THIRDLESS_I, "the resolution sounds no third"),) if thirdless else ()
    stamps = (StampRealisation(bar=3, seats=((0, 0), (2, 0)), support=(), rests=rests, deviations=recorded),) if interior else ()
    record = WovenRecord(entries=(), stamps=stamps, episodes=(), edits=(), spellings=(), body=())
    return fidelity_input(plan=plan, pair=a_pair(), notes=sorted(notes, key=lambda n: (n.onset, n.voice)),
                          record=record)


def changed(lines: dict[int, Line], voice: int, onset: F, pitch: int) -> dict[int, Line]:
    return {v: [(pitch if (v, t) == (voice, onset) else p, t, d) for p, t, d in line] for v, line in lines.items()}


def breaches(inp: FidelityInput, home_key: str = "C") -> list[FidelityBreach]:
    return cadence_spec_breaches(inp, home_key=home_key)


def one(inp: FidelityInput, words: str, home_key: str = "C") -> FidelityBreach:
    found: list[FidelityBreach] = breaches(inp, home_key)
    assert len(found) == 1 and words in found[0].detail, [b.line for b in found]
    assert found[0].fact == "C5"
    return found[0]


# --- PAC ----------------------------------------------------------------------------------------------------------

def check_pac_with_a_held_4_3_admitted() -> None:
    assert breaches(piece(PAC_43, suspension="4-3")) == []


def check_pac_4_3_restruck_preparation_admitted() -> None:
    lines = {**PAC_43, 0: [(72, HALF, HALF), (72, F(1), HALF), (71, F(3, 2), HALF), (72, F(2), WHOLE)]}
    assert breaches(piece(lines, suspension="4-3")) == []


def check_pac_lacking_its_planned_4_3() -> None:
    lines = {**PAC_43, 0: [(74, HALF, HALF), (71, F(1), WHOLE), (72, F(2), WHOLE)]}
    assert one(piece(lines, suspension="4-3"), "4-3").status == BreachStatus.UNRECORDED


def check_pac_4_3_as_an_unprepared_appoggiatura() -> None:
    lines = {**PAC_43, 0: [(74, HALF, HALF), (72, F(1), HALF), (71, F(3, 2), HALF), (72, F(2), WHOLE)]}
    one(piece(lines, suspension="4-3"), "4-3")


def check_pac_7_6_wrongly_planned_over_a_4_3() -> None:
    one(piece(PAC_43, suspension="7-6"), "7-6")


def check_pac_soprano_ending_on_3() -> None:
    lines = changed(changed(PAC_43, 0, F(2), 76), 1, F(2), 67)
    one(piece(lines), "soprano")


def check_pac_bass_not_5_1() -> None:
    one(piece(changed(PAC_43, 2, F(1), 41)), "penultimate bass")


def check_final_in_the_dominant() -> None:
    lines = {0: [(74, F(1), WHOLE), (79, F(2), WHOLE)], 1: [(66, F(1), WHOLE), (71, F(2), WHOLE)],
             2: [(50, F(1), WHOLE), (43, F(2), WHOLE)]}
    assert breaches(piece(lines, key="G"), home_key="G") == []
    one(piece(lines, key="G"), "home key")


def check_interior_cadence_away_from_home_admitted() -> None:
    lines = {0: [(74, F(1), WHOLE), (79, F(2), WHOLE)], 1: [(66, F(1), WHOLE), (71, F(2), WHOLE)],
             2: [(50, F(1), WHOLE), (43, F(2), WHOLE)]}
    assert breaches(piece(lines, key="G", interior=True)) == []


# --- the third ----------------------------------------------------------------------------------------------------

AM_FINAL: dict[int, Line] = {0: [(68, F(1), WHOLE), (69, F(2), WHOLE)], 1: [(59, F(1), WHOLE), (61, F(2), WHOLE)],
                             2: [(40, F(1), WHOLE), (45, F(2), WHOLE)]}


def check_am_final_major_third_under_third_quality_major_admitted() -> None:
    assert breaches(piece(AM_FINAL, key="Am", third_quality="major"), home_key="Am") == []


def check_third_quality_major_sounding_minor() -> None:
    found = breaches(piece(changed(AM_FINAL, 1, F(2), 60), key="Am", third_quality="major"), home_key="Am")
    assert {b.detail.split(": ")[-1] for b in found} == {"the tonic's major third 1 is missing",
                                                        "the tonic's other third 0 sounds"}


def check_am_final_mode_third_when_quality_unset() -> None:
    assert breaches(piece(changed(AM_FINAL, 1, F(2), 60), key="Am"), home_key="Am") == []
    found = breaches(piece(AM_FINAL, key="Am"), home_key="Am")
    assert {b.detail.split(": ")[-1] for b in found} == {"the tonic's minor third 0 is missing",
                                                        "the tonic's other third 1 sounds"}


def check_thirdless_i_unrecorded() -> None:
    b = one(piece(changed(PAC_43, 1, F(2), 67)), "third")
    assert (b.member, b.status) == (None, BreachStatus.UNRECORDED)


def check_thirdless_i_at_a_stamp_with_a_support_rest_unlawful_r7() -> None:
    b = one(piece(changed(PAC_43, 1, F(2), 67), interior=True, rests=(1,), thirdless=True), "third")
    assert (b.member, b.status) == (Deviation.THIRDLESS_I, BreachStatus.UNLAWFUL)


# --- IAC, HC, DC, PHRYGIAN ----------------------------------------------------------------------------------------

def check_iac_soprano_on_3_admitted_on_1_refused() -> None:
    lines = changed(changed(PAC_43, 0, F(2), 76), 1, F(2), 67)
    assert breaches(piece(lines, cadence_type="IAC")) == []
    one(piece(PAC_43, cadence_type="IAC"), "neither 3 nor 5")


HC: dict[int, Line] = {0: [(72, F(1), WHOLE), (71, F(2), WHOLE)], 1: [(64, F(1), WHOLE), (62, F(2), WHOLE)],
                       2: [(48, F(1), WHOLE), (43, F(2), WHOLE)]}


def check_hc_on_v_with_leading_tone_admitted() -> None:
    assert breaches(piece(HC, cadence_type="HC")) == []


def check_hc_ending_on_i() -> None:
    found = breaches(piece(PAC_43, cadence_type="HC"))
    assert {"arrival bass pc 0, not 5", "the leading tone 11 is missing"} == {b.detail.split(": ")[-1] for b in found}


def check_dc_onto_vi_admitted_onto_i_refused() -> None:
    dc = {0: [(71, F(1), WHOLE), (72, F(2), WHOLE)], 1: [(62, F(1), WHOLE), (64, F(2), WHOLE)],
          2: [(43, F(1), WHOLE), (45, F(2), WHOLE)]}
    assert breaches(piece(dc, cadence_type="DC")) == []
    one(piece(PAC_43, cadence_type="DC"), "arrival bass pc 0, not 6")


PHRYGIAN: dict[int, Line] = {0: [(69, F(1), WHOLE), (68, F(2), WHOLE)], 1: [(62, F(1), WHOLE), (64, F(2), WHOLE)],
                             2: [(41, F(1), WHOLE), (40, F(2), WHOLE)]}


def check_phrygian_b6_5_admitted() -> None:
    assert breaches(piece(PHRYGIAN, cadence_type="PHRYGIAN", key="Am"), home_key="Am") == []


def check_phrygian_bass_by_whole_step_refused() -> None:
    found = breaches(piece(changed(PHRYGIAN, 2, F(1), 38), cadence_type="PHRYGIAN", key="Am"), home_key="Am")
    assert {"penultimate bass pc 2, not b6", "the bass does not fall a semitone onto 5"} == {
        b.detail.split(": ")[-1] for b in found}


def check_no_bass_attacked() -> None:
    one(piece({0: [(72, F(0), F(3))]}), "no bass")
