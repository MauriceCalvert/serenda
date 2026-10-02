"""The drawn home reaches the weave window (T1d.1: output/nvoice_parts/t1/design.md S17; nvoice_parts.md S3.4).

Falsifiers: on the trio sonata (bound homes) the window's centre is the piece's drawn home and the complex seats on
it; on trio_3 (band_centre) it is the planning-band midpoint and no homes are needed. REJECT: a bound part with no
homes (the midpoint never stands in). The seed-blind subject register gate reads BOTH ends of each bound (S3.4's
two-end rule): the two ends seat differently, yet answer alike, because the arch check reads no centre (F5).
"""
import pytest

from common.domain_formation import Formation
from common.domain_formation_binding import FormationBinding, PartBinding
from common.formation_load import load_formation
from driver_scoring import scoring_from_formation
from planner.part_home_draw import bound_end_homes, draw_part_homes
from subject_source_register_admits import _register_frame, register_admits
from weave.weave_register import register_dicts, window

_TRIO_STEMS = ("flute_concert", "flute_concert", "cello")
_METRE = (4, 4)
# A row whose CS2 leaps a composed eleventh (the gate test's `prize_C_1002_02` culprit) and a compact one.
_COMPACT_S: dict = {
    "subject_degrees": [1, 2, 3, 2, 1], "subject_durations": ["1/5"] * 5, "subject_pitch_levels": [0, 1, 2, 1, 0],
    "cs_degrees": [3, 4, 5, 4, 3], "cs_durations": ["1/5"] * 5, "cs_pitch_levels": [0, 1, 2, 1, 0],
}
_WIDE: dict = {**_COMPACT_S, "cs2_degrees": [7, 6, 7, 3, 4, 5, 4, 3, 2],
               "cs2_durations": ["1/8"] * 7 + ["1/16", "1/16"],
               "cs2_pitch_levels": [0, -1, 0, -11, -10, -9, -10, -11, -12]}


def _binding(formation: Formation, stems: tuple[str, ...]) -> FormationBinding:
    return FormationBinding(formation=formation, rows=tuple(
        PartBinding(part=p.name, instrument=s, actuators=()) for p, s in zip(formation.parts, stems)))


def check_the_window_centres_a_bound_part_on_its_drawn_home() -> None:
    scoring = scoring_from_formation(_binding(load_formation("trio_sonata"), _TRIO_STEMS))
    homes = draw_part_homes(scoring=scoring, seed=7)
    compass, bands, centres = register_dicts(scoring=scoring, voices=(0, 1, 2), homes=homes)
    assert centres == {p: homes.centre(p) for p in (0, 1, 2)}, (centres, homes)
    assert compass[0] == (60, 91) and bands[2] == scoring.voice_planning_band()[2]


def check_a_band_centre_part_keeps_the_midpoint_and_needs_no_homes() -> None:
    scoring = scoring_from_formation(_binding(load_formation("trio_3"), ("flute_concert", "recorder_bass", "bassoon")))
    for voice in (0, 1, 2):
        lo, hi = scoring.voice_planning_band()[voice]
        assert window(scoring=scoring, voice=voice, bar=0, homes=None)[2] == (lo + hi) // 2


def check_a_bound_part_without_homes_is_refused() -> None:
    """REJECT: the midpoint never stands in for a drawn home."""
    scoring = scoring_from_formation(_binding(load_formation("trio_sonata"), _TRIO_STEMS))
    with pytest.raises(AssertionError, match="needs the piece's PartHomes"):
        window(scoring=scoring, voice=0, bar=0, homes=None)


def check_the_gate_reads_both_bound_ends_and_they_agree() -> None:
    """The low and high ends seat the trebles at 71 and 76; the arch verdict is the same at both (F5)."""
    binding = _binding(load_formation("trio_sonata"), _TRIO_STEMS)
    scoring = scoring_from_formation(binding)
    assert [h.centre for h in bound_end_homes(scoring=scoring, high=False).homes] == [71, 71, 47]
    assert [h.centre for h in bound_end_homes(scoring=scoring, high=True).homes] == [76, 76, 50]
    assert _register_frame(binding, False)[2] != _register_frame(binding, True)[2]
    for key in ("C", "G", "D"):
        assert register_admits(row=_COMPACT_S, binding=binding, key=key, metre=_METRE) == [], key
    wide = register_admits(row=_WIDE, binding=binding, key="G", metre=_METRE)
    assert len(wide) == len(set(wide)), wide
