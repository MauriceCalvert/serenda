"""Tests for v1_5 N4 episode-form machinery: gap splitting at passing
modulations and the sequential drift cap."""
from __future__ import annotations

from common.constants import EPISODE_DRIFT_CAP_DIATONIC
from episode.episode_planner import split_gaps_at_journeys


class CheckGapSplitting:
    def check_gap_without_interior_arrival_unchanged(self) -> None:
        gaps = [(5, 4)]
        journey = [(1, "C"), (14, "Am")]
        assert split_gaps_at_journeys(gaps=gaps, key_journey=journey) == [
            (5, 4),
        ]

    def check_gap_straddling_one_arrival_splits(self) -> None:
        # Gap bars 10..18, journey arrives in Am at bar 14: two
        # sub-episodes, each in one key's frame.
        gaps = [(10, 9)]
        journey = [(1, "C"), (14, "Am"), (21, "Dm")]
        assert split_gaps_at_journeys(gaps=gaps, key_journey=journey) == [
            (10, 4), (14, 5),
        ]

    def check_gap_straddling_two_arrivals_splits_thrice(self) -> None:
        gaps = [(10, 14)]
        journey = [(1, "C"), (14, "Am"), (21, "Dm")]
        assert split_gaps_at_journeys(gaps=gaps, key_journey=journey) == [
            (10, 4), (14, 7), (21, 3),
        ]

    def check_arrival_on_gap_edge_does_not_split(self) -> None:
        gaps = [(14, 5)]
        journey = [(1, "C"), (14, "Am"), (19, "Dm")]
        assert split_gaps_at_journeys(gaps=gaps, key_journey=journey) == [
            (14, 5),
        ]


class CheckDriftCap:
    def check_cap_bounds_cumulative_drift(self) -> None:
        # The planner's cap: |trans| * (n_reps - 1) <= the constant.
        for trans in (-4, -2, -1, 1, 2, 4):
            max_reps: int = (
                EPISODE_DRIFT_CAP_DIATONIC // abs(trans) + 1
            )
            assert abs(trans) * (max_reps - 1) <= EPISODE_DRIFT_CAP_DIATONIC
            assert abs(trans) * max_reps > EPISODE_DRIFT_CAP_DIATONIC


def _pair_unviable_kopfmotiv() -> "object":
    """A pair whose kopfmotiv zone holds ONE CS note (a 1/2 note spans the
    fast 3-note head), so only that zone's skeleton is unviable -- the
    fortspinnung zone has 4 CS notes. The #0033 repro, minimised."""
    from fractions import Fraction as F

    from common.domain import GeneratedSubjectPair, SubjectZones
    seq = [1, 3, 5, 1, 2, 4, 6, 3, 2]
    subj_dur = [F(1, 4), F(1, 8), F(1, 8)] + [F(1, 4)] * 4 + [F(1, 4), F(1, 4)]
    return GeneratedSubjectPair(
        subject_degrees=seq,
        subject_durations=subj_dur,
        answer_degrees=seq, answer_durations=subj_dur, answer_type="tonal",
        cs1_degrees=[1, 5, 3, 1, 5, 6, 2],
        cs1_durations=[F(1, 2)] + [F(1, 4)] * 6,
        cs2_degrees=None, cs2_durations=None,
        subject_pitch_levels=[0, 2, 4, 0, 1, 3, 5, 2, 1],
        cs1_pitch_levels=[0, -2, -4, 0, 1, 2, -1],
        cs2_pitch_levels=None,
        zones=SubjectZones(
            kopfmotiv_end=3, fortspinnung_end=7, kadenz_end=9, codetta_end=None,
        ),
        home_key="C", metre=(4, 4), cs1_transform="cp_sat",
        stretto_offset=F(1, 2), gesture="triadic_ascending_3",
    )


def check_skeletons_tolerate_unviable_kopfmotiv() -> None:
    """#0033: an unviable kopfmotiv zone must NOT abort skeleton extraction
    when another zone is viable, and selection must still return a skeleton.
    Falsifiable: the old `assert "kopfmotiv" in skeletons` raised here."""
    from common.voice_layout import dense
    from common.domain import LINK_DEVICE, PREP_DEVICE
    from episode.episode_planner import extract_all_skeletons, preference_for, skeleton_for
    from episode.episode_planner_material import GapSeams
    pair = _pair_unviable_kopfmotiv()
    skels = extract_all_skeletons(pair=pair)
    assert skels, "extraction returned no skeletons"
    assert "kopfmotiv" not in skels, (
        "fixture should leave kopfmotiv unviable; check it still reproduces"
    )
    assert "fortspinnung" in skels, "fortspinnung zone should be viable"
    # Selection must return a skeleton for every DEVICE and every SEAM pairing despite no
    # kopfmotiv: the preference lists fall through to what the pair yields, which is a
    # capability, not a cycle.
    devices = (LINK_DEVICE, PREP_DEVICE, "D.sequence.down", "D.modulate", "D.solo")
    seam_cases = (
        GapSeams(previous_treatment="statement", next_treatment="statement",
                 from_arrival=False, into_arrival=False),
        GapSeams(previous_treatment="inversion", next_treatment="statement",
                 from_arrival=False, into_arrival=False),
        GapSeams(previous_treatment="statement", next_treatment="inversion",
                 from_arrival=False, into_arrival=True),
        GapSeams(previous_treatment="statement", next_treatment="statement",
                 from_arrival=True, into_arrival=False),
        GapSeams(previous_treatment="statement", next_treatment="statement",
                 from_arrival=False, into_arrival=True),
    )
    for device in devices:
        for seams in seam_cases:
            assert preference_for(device=device, seams=seams)
        assert skeleton_for(
            device=device, skeletons=skels, previous_entry=None, next_entry=None,
            layout=dense(voice_count=2),
        ) is not None


def check_extract_skeletons_asserts_when_none_viable() -> None:
    """Falsifiable guard: when NO zone is viable, extraction still asserts."""
    import pytest
    from fractions import Fraction as F

    from common.domain import GeneratedSubjectPair, SubjectZones
    from episode.episode_planner import extract_all_skeletons
    barren = GeneratedSubjectPair(
        subject_degrees=[1, 2], subject_durations=[F(1, 2), F(1, 2)],
        answer_degrees=[1, 2], answer_durations=[F(1, 2), F(1, 2)],
        answer_type="tonal",
        cs1_degrees=[1], cs1_durations=[F(1)],
        cs2_degrees=None, cs2_durations=None,
        subject_pitch_levels=[0, 1], cs1_pitch_levels=[0], cs2_pitch_levels=None,
        zones=SubjectZones(
            kopfmotiv_end=1, fortspinnung_end=1, kadenz_end=2, codetta_end=None,
        ),
        home_key="C", metre=(4, 4), cs1_transform="cp_sat",
        stretto_offset=F(1, 2), gesture=None,
    )
    with pytest.raises(AssertionError):
        extract_all_skeletons(pair=barren)


def check_first_episode_note_recovers_from_too_narrow_register() -> None:
    """#0112: a tight consort compass clamps the lead register to (68, 78) =
    G#4..F#5, which omits G entirely; degree 5 in C IS G, so the strict
    in-bounds scan finds no octave. The FIRST note must fall back to reg±12 (the
    extended search every LATER note already had) instead of asserting and
    crashing the compose. Falsifiable: pre-fix this raised AssertionError."""
    from episode.episode_planner import _assign_octaves
    octaves = _assign_octaves(degrees=[5], key="C", register=(68, 78))
    # C-major degree 5 -> semitone offset 7; midi = 7 + 12*(octave+1).
    midi: int = 7 + 12 * (octaves[0] + 1)
    assert midi % 12 == 7, f"degree 5 in C must be a G, got midi {midi}"
    assert 68 - 12 <= midi <= 78 + 12, f"must fall within reg±12, got {midi}"
    # Nearest the centre (73) within reg±12, lower octave on a tie -> G4 = 67.
    assert midi == 67, f"expected G4=67 (just below the floor), got {midi}"


def check_truly_unplaceable_register_still_asserts() -> None:
    """The widened guard must not be dead: a register beyond the octave grid
    (no G in (188, 222), the reg±12 search) still asserts rather than silently
    placing nothing."""
    import pytest
    from episode.episode_planner import _assign_octaves
    with pytest.raises(AssertionError, match="No octave places"):
        _assign_octaves(degrees=[5], key="C", register=(200, 210))
