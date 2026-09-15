"""Tests for the genre-free DCP search frame (subject_dcp_brief).

The builder owns the frame directly -- no genre/affect/key resolution -- and sets
every non-frame field to a valid permissive or inert value, so the brief drives
the generator with invertibility as the only real filter. The falsifier: an
unknown mode is refused, not silently mis-keyed.
"""
import pytest

from subject_generator.subject_dcp_brief import build_search_brief


def check_minor_mode_keys_in_a_minor() -> None:
    """A minor sweep spells in A minor -- the accidental-free canonical minor
    (uppercase root + 'm' per parse_key); C minor (three flats) was the old spelling."""
    b = build_search_brief(
        mode="minor", seed=0, length_bars=2, metre=(4, 4),
        harmonic_rhythm="half_bar",
    )
    assert b.mode == "minor"
    assert b.home_key == "Am"
    assert b.subject_key_path == ["Am"]


def check_major_mode_keys_in_c_major() -> None:
    b = build_search_brief(
        mode="major", seed=3, length_bars=2, metre=(4, 4),
        harmonic_rhythm="half_bar",
    )
    assert b.home_key == "C"
    assert b.subject_key_path == ["C"]


def check_frame_is_passed_through_verbatim() -> None:
    b = build_search_brief(
        mode="major", seed=7, length_bars=3, metre=(3, 4),
        harmonic_rhythm="half_bar",
    )
    assert b.subject_length_bars == 3
    assert b.metre == (3, 4)
    assert b.harmonic_rhythm == "half_bar"
    assert b.seed == 7


def check_brief_is_genre_affect_key_free_and_permissive() -> None:
    b = build_search_brief(
        mode="major", seed=0, length_bars=2, metre=(4, 4),
        harmonic_rhythm="half_bar",
    )
    assert b.genre != "invention"          # the invention-only gates stay off
    assert b.stretto == "none"             # no stretto constraint on the CS solve
    assert b.subject_modulates is False and b.answer_key_path is None
    assert b.voice_count == 2              # subject + countersubject
    assert b.inversion_distances == [7]    # octave discipline; 8/10/12 post-hoc
    assert b.contour == "mixed"            # no forced melodic direction
    iv = b.interval_vocabulary
    assert iv.chromaticism == "none"       # diatonic subjects
    assert iv.max_leap_semitones == 12     # up to an octave
    # All five interval-vocab fields populated -- a missing one is a construct
    # error (IntervalVocabulary has no defaults).
    assert isinstance(iv.step_bias, float)
    assert isinstance(iv.ascending_bias, float)
    assert isinstance(iv.min_characteristic_leap_semitones, int)


def check_unknown_mode_is_refused() -> None:
    """Only major|minor; a bad mode fails loudly rather than mis-keying."""
    with pytest.raises(AssertionError):
        build_search_brief(
            mode="dorian", seed=0, length_bars=2, metre=(4, 4),
            harmonic_rhythm="half_bar",
        )


def check_opening_degree_defaults_to_tonic() -> None:
    """A caller that does not sweep the opening degree gets the tonic (1)."""
    b = build_search_brief(
        mode="major", seed=0, length_bars=2, metre=(4, 4),
        harmonic_rhythm="half_bar",
    )
    assert b.opening_degree == 1


def check_opening_degree_threads_through() -> None:
    """The swept dominant opening (5) reaches the brief verbatim."""
    b = build_search_brief(
        mode="major", seed=0, length_bars=2, metre=(4, 4),
        harmonic_rhythm="half_bar", opening_degree=5,
    )
    assert b.opening_degree == 5


def check_complex_subjects_compose_over_the_unscaled_class_shares() -> None:
    """The sweep brief's archetype is the complex product's head-class quota key, so it must be the
    genre-free value: `mixed`, the unscaled Bach class shares. The falsifier is the old `scalar`
    placeholder, which the complex path read -- doubling the scale heads."""
    from counterpoint.gesture_class import class_weights, corpus_prior
    b = build_search_brief(mode="major", seed=0, length_bars=1, metre=(4, 4),
                           harmonic_rhythm="bar")
    prior = {cls: share for cls, share in corpus_prior().items() if share > 0}
    assert class_weights(b.archetype) == pytest.approx(prior)
    assert class_weights("scalar") != pytest.approx(prior)


def check_only_a_one_bar_frame_draws_corpus_head_rhythms() -> None:
    """The operator's 1-bar ruling (2026-09-15): a 1-bar frame's composed heads draw their rhythm by Bach's
    counts; a longer frame keeps the distinctive draw; a frame of no bars is refused."""
    from common.constants import HEAD_RHYTHM_CORPUS, HEAD_RHYTHM_DISTINCTIVE
    from subject_generator.subject_dcp_brief import sweep_head_rhythm_policy
    assert sweep_head_rhythm_policy(length_bars=1) == HEAD_RHYTHM_CORPUS
    assert sweep_head_rhythm_policy(length_bars=2) == HEAD_RHYTHM_DISTINCTIVE
    with pytest.raises(AssertionError):
        sweep_head_rhythm_policy(length_bars=0)


def check_opening_degree_outside_one_or_five_is_refused() -> None:
    """Only the tonic (1) and dominant (5) openings are swept; a third-opening is
    refused loudly (must-reject)."""
    with pytest.raises(AssertionError):
        build_search_brief(
            mode="major", seed=0, length_bars=2, metre=(4, 4),
            harmonic_rhythm="half_bar", opening_degree=3,
        )
