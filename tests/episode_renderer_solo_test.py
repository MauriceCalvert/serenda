"""#0024: both episode voices must carry every span to its boundary --
a truncate-only follower grid ran out of material and left bars-long
solos (the sixth listening's prep complaint)."""

from fractions import Fraction

import pytest

from common.domain import (
    EpisodeSpec,
    HarmonicGrid,
    HarmonicSlot,
    Note,
    PairedSkeleton,
)
from common.testing.scoring_builders import a_keyboard_scoring
from episode.episode_renderer import render_episode

METRE: tuple[int, int] = (4, 4)
BL: Fraction = Fraction(1)


def _grid(end: Fraction) -> HarmonicGrid:
    return HarmonicGrid(slots=(
        HarmonicSlot(
            start=Fraction(0), end=end, local_key="C", function="T",
            numeral="I", root_pc=0, chord_pcs=frozenset({0, 4, 7}),
            raised_natural_pcs=frozenset(), is_dominant_prep=False,
        ),
    ))


def _skeleton() -> PairedSkeleton:
    return PairedSkeleton(
        upper_degrees=(5, 4, 3, 2),
        upper_durations=(
            Fraction(1, 4), Fraction(1, 4), Fraction(1, 4), Fraction(1, 4),
        ),
        upper_pitch_levels=(0, -1, -2, -3),
        lower_degrees=(1, 2, 3),
        lower_durations=(Fraction(1, 4), Fraction(1, 4), Fraction(1, 2)),
        lower_pitch_levels=(0, 1, 2),
        total_duration=Fraction(1),
        source="kopfmotiv",
        lower_onset_offset=Fraction(0),
    )


def check_free_tail_keeps_both_voices_to_the_boundary() -> None:
    """A 4-bar episode whose two repetitions leave a 2-bar free tail:
    before #0024 the follower's tail grid covered only its one-bar
    material and the lower voice fell silent for the remainder."""
    spec: EpisodeSpec = EpisodeSpec(
        start_bar=1,
        bars=4,
        from_key="C",
        to_key="C",
        lead_voice=0,
        follower_voice=1,
        skeleton=_skeleton(),
        transposition_interval=-1,
        repetition_count=2,
        fragmentation_schedule=(4, 4),
        transform_schedule=("original", "original"),
        follower_transform_schedule=("original", "original"),
        register={0: (60, 84), 1: (45, 67)},
        opening_octave={0: 5, 1: 4},
        target_pitch_level=(0, 0),
    )
    notes: list[Note] = render_episode(
        spec=spec,
        scoring=a_keyboard_scoring(),
        bar_length=BL,
        metre=METRE,
        harmonic_grid=_grid(end=Fraction(4)),
    )
    episode_end: Fraction = Fraction(4)
    for voice in (0, 1):
        vnotes: list[Note] = [n for n in notes if n.voice == voice]
        assert vnotes, f"voice {voice} produced no notes"
        last_end: Fraction = max(n.onset + n.duration for n in vnotes)
        assert episode_end - last_end <= Fraction(1, 4), (
            f"voice {voice} falls silent at {last_end} -- "
            f"{float(episode_end - last_end)} whole notes before the "
            f"episode end (the #0024 solo)"
        )


def check_underfilled_episode_is_rejected_loudly() -> None:
    """The illegal grid-stretch guard (fix-at-source): a no-free-tail episode
    whose planned statements do NOT cover the gap must RAISE, not silently pad the
    remainder with dead beat-aligned filler (the former "extend the last
    repetition's grid to fill any remainder" -- the noodling). Here one 1-bar
    statement is asked to fill a 4-bar gap with no free tail; the renderer must
    refuse in `_build_rep_frame` and name the planner. Falsifiable fixture the
    guard must reject -- the planner's _grow_to_cover is what keeps this from ever
    arising in a real plan."""
    spec: EpisodeSpec = EpisodeSpec(
        start_bar=1,
        bars=4,                          # 4-bar gap
        from_key="C",
        to_key="C",
        lead_voice=0,
        follower_voice=1,
        skeleton=_skeleton(),            # total_duration = 1 bar
        transposition_interval=0,
        repetition_count=1,              # ONE statement -- deliberately short
        fragmentation_schedule=(4,),
        transform_schedule=("original",),
        follower_transform_schedule=("original",),
        register={0: (60, 84), 1: (45, 67)},
        opening_octave={0: 5, 1: 4},
        target_pitch_level=None,         # no free tail -> the last-rep extend path
    )
    with pytest.raises(AssertionError, match="UNDERFILL"):
        render_episode(
            spec=spec,
            scoring=a_keyboard_scoring(),
            bar_length=BL,
            metre=METRE,
            harmonic_grid=_grid(end=Fraction(4)),
        )
