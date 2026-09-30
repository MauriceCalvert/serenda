"""The register-arch draw gate (subject_source_register_admits.register_admits).

A committed row is REFUSED for a consort when one of its lines perforates the register arch in
EVERY voice -- its head seats under the apex nowhere, so it would sound above the register plan
wherever the imitative scheme deploys it. The must-reject fixture is the REAL seed-1 culprit
(`prize_C_1002_02`), whose CS2 leaps a composed eleventh (pl 0 -> -11); the must-admit fixture is
compact and MUST NOT be flagged. The gate is KEY-EXACT: the excursion is absolute-MIDI and a key
shift is not a whole number of octaves, so the same row can perforate in one key and fit in another
(the real culprit fits in C but perforates in G -- exactly what the driver reproduced).
"""
from __future__ import annotations

from common.domain_formation_binding import FormationBinding
from mix.consort import load_consort_binding
from subject_source_register_admits import register_admits

# The stepped wind trio the sinfonia scores (flute / bass-recorder-as-middle / bassoon).
_TRIO: FormationBinding = load_consort_binding("wind_trio", voice_count=3)
_METRE: tuple[int, int] = (4, 4)

# A compact subject + CS1: stepwise thirds that fit under any reasonable apex.
_COMPACT_S: dict = {
    "subject_degrees": [1, 2, 3, 2, 1], "subject_durations": ["1/5"] * 5,
    "subject_pitch_levels": [0, 1, 2, 1, 0],
    "cs_degrees": [3, 4, 5, 4, 3], "cs_durations": ["1/5"] * 5,
    "cs_pitch_levels": [0, 1, 2, 1, 0],
}


def _wide_cs2_row() -> dict:
    """The real seed-1 culprit `prize_C_1002_02`: its CS2 leaps a composed eleventh (pl 0 -> -11),
    the load-bearing stack voicing no octave seat compacts -- arch-unplaceable in the trio's upper
    keys."""
    return {**_COMPACT_S,
            "cs2_degrees": [7, 6, 7, 3, 4, 5, 4, 3, 2],
            "cs2_durations": ["1/8"] * 7 + ["1/16", "1/16"],
            "cs2_pitch_levels": [0, -1, 0, -11, -10, -9, -10, -11, -12]}


def _compact_row() -> dict:
    """A row whose every line is compact (a third) -- nothing perforates the arch in any key."""
    return {**_COMPACT_S,
            "cs2_degrees": [5, 4, 3, 4, 5], "cs2_durations": ["1/5"] * 5,
            "cs2_pitch_levels": [0, -1, -2, -1, 0]}


class CheckRegisterAdmits:
    def check_wide_cs2_is_refused_in_G(self) -> None:
        reasons = register_admits(
            row=_wide_cs2_row(), binding=_TRIO, key="G", metre=_METRE)
        assert reasons, "the eleventh-wide CS2 must perforate the trio arch in G"
        assert any("CS2" in r for r in reasons), reasons

    def check_compact_row_is_admitted(self) -> None:
        # the must-NOT-reject fixture: an over-eager gate would wrongly flag this
        for key in ("C", "E", "G", "B"):
            assert register_admits(
                row=_compact_row(), binding=_TRIO, key=key, metre=_METRE) == [], key

    def check_reason_names_every_voice(self) -> None:
        reasons = register_admits(
            row=_wide_cs2_row(), binding=_TRIO, key="G", metre=_METRE)
        assert all("every voice" in r for r in reasons), reasons

    def check_key_exact(self) -> None:
        # The SAME wide row fits under the arch in C but perforates in G -- absolute-MIDI, so a
        # +7 key shift is not absorbed by the octave grid. This is why the gate reads home_key.
        assert register_admits(
            row=_wide_cs2_row(), binding=_TRIO, key="C", metre=_METRE) == []
        assert register_admits(
            row=_wide_cs2_row(), binding=_TRIO, key="G", metre=_METRE)

    def check_a_hand_bound_consort_scores_for_the_gate(self) -> None:
        # The hold fixture for a consort binding keyboard hands (flute + harpsichord): the gate
        # scores the consort's own binding, so it neither refuses the harpsichord as a single-line
        # instrument nor flags a compact row. Falsifiable: scoring the stems one body per stem (the
        # retired `instrumentation:` path) threw on the two-actuator harpsichord.
        binding: FormationBinding = load_consort_binding("flute_harpsichord", voice_count=3)
        assert register_admits(row=_compact_row(), binding=binding, key="C", metre=_METRE) == []
