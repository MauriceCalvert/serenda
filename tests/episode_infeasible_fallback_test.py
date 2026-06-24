"""#0069: a statement-clean but episode-infeasible subject must NOT abort
the compose. When no transform pair admits a clean JOINT solve against the
pinned leader (even at a full-octave follower window), the renderer falls
back to leader-aware organum (solo follower, hard blocks off) and renders
the full output for diagnosis (D015), signalling the degradation -- it never
asserts on a feasibility fault.

Falsifiable: with the pre-#0069 fatal assert, forcing every joint solve to
fail raises AssertionError and this test fails."""

import logging
from fractions import Fraction

import episode.episode_renderer as er
import episode.render_repetition as rr
from common.domain import (
    EpisodeSpec,
    HarmonicGrid,
    HarmonicSlot,
    Note,
    PairedSkeleton,
)
from driver import harpsichord_scoring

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


def _spec() -> EpisodeSpec:
    return EpisodeSpec(
        start_bar=1,
        bars=4,
        from_key="C",
        to_key="C",
        lead_voice=0,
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


def check_infeasible_joint_solve_falls_back_to_organum_not_abort(
    monkeypatch, caplog,
) -> None:
    """Forcing every JOINT solve to fail (the #0069 pathology) must yield a
    rendered episode with both voices carried to the boundary plus a logged
    degradation -- not an AssertionError."""
    # The leader solo solve (solve_episode_voice) is left intact; only the
    # joint pair solve is forced infeasible, reproducing "leader fine,
    # follower joint-infeasible against the pinned leader". The pair solve and
    # the #0069 organum warning now live in the render_repetition phase module
    # (the renderer split behind episode_renderer's facade), so patch and read
    # the warning there -- patch where the name is looked up.
    monkeypatch.setattr(rr, "solve_episode_pair", lambda **kwargs: None)

    with caplog.at_level(logging.WARNING, logger=rr.logger.name):
        notes: list[Note] = er.render_episode(
            spec=_spec(),
            pair=None,  # unused by the renderer
            scoring=harpsichord_scoring(),
            bar_length=BL,
            metre=METRE,
            harmonic_grid=_grid(end=Fraction(4)),
        )

    episode_end: Fraction = Fraction(4)
    for voice in (0, 1):
        vnotes: list[Note] = [n for n in notes if n.voice == voice]
        assert vnotes, (
            f"voice {voice} produced no notes -- the organum fallback did "
            f"not render this voice (#0069)"
        )
        last_end: Fraction = max(n.onset + n.duration for n in vnotes)
        assert episode_end - last_end <= Fraction(1, 4), (
            f"voice {voice} falls silent at {last_end}; the organum fallback "
            f"must carry both voices to the boundary (#0069)"
        )

    assert any(
        "organum" in rec.message and "#0069" in rec.message
        for rec in caplog.records
    ), (
        "the organum fallback must be NON-SILENT: no #0069 organum warning "
        "was logged"
    )
