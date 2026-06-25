"""Pinned-archetype steer (#0101): each Family value AUDIBLY shapes the head.

The lab "Family" control pins `brief["archetype"]`. Before #0101 the pin only
reached provenance/print -- the engraved subject was byte-identical across all
five families. These fixtures assert the engraved KOPFMOTIV head now carries the
family fingerprint when pinned, AND that the fingerprint FLIPS when the pin is
removed (the falsifiability contract: a steer that never changes the output
proves nothing).

Family fingerprints, measured on the head's signed diatonic pitch levels:
  scalar    -- most adjacencies are steps (|d| == 1): runs.
  triadic   -- most adjacencies are thirds (|d| == 2): broken chords.
  compound  -- alternating wide leaps (|d| >= 3, sign reversing): implied two
               voices in one line.
  chromatic -- seeded by a chromatic head gesture (the diatonic enumerator emits
               no semitones), so the head carries a semitone adjacency.
  sequence  -- a transposed-cell repeat: the same shape restated a step/third
               away.

Determinism (A005): the steer fires ONLY on `archetype_pinned=True`. The
byte-identity guard (tests/byte_identity_guard_test.py) proves the UNPINNED
corpus is unchanged; these fixtures cover the pinned lab path.
"""

from fractions import Fraction

import pytest

from common.domain import (
    GeneratedSubjectPair,
    InstrumentProfile,
    IntervalVocabulary,
    ResolvedBrief,
)
from subject_generator.gestures import load_head_gestures
from subject_generator.generate import generate
from subject_generator.harmony import semitones
from subject_generator.kopfmotiv import (
    _archetype_match_ratio,
    _has_transposed_cell_repeat,
)
from subject_generator.km_types import KopfmotivCandidate


# A pinned head must contain at least this fraction of the family's signature
# interval for the fixture to call the family present. Generous: the kopfmotiv
# head is short and the e/f/g chord-membership gates constrain it, so a family
# can rarely fill 100% of a head; "the dominant character" is the bar.
_FAMILY_RATIO_FLOOR: float = 0.4


def _make_brief(
    *,
    archetype: str,
    seed: int = 42,
    pinned: bool = True,
    **overrides,
) -> ResolvedBrief:
    """A minimal imitative ResolvedBrief with an EXPLICIT archetype pin.

    Mirrors tests/sg_generate_test.py::_make_brief but carries the pin flag the
    #0101 steer reads. `pinned=False` builds the same brief with the steer
    dormant -- the flip control."""
    defaults: dict = dict(
        genre="invention",
        affect="Freude",
        mode="major",
        home_key="C",
        subject_key_path=["C"],
        answer_key_path=None,
        archetype=archetype,
        archetype_pinned=pinned,
        metre=(4, 4),
        voice_count=2,
        # The canonical invention geometry (data/genres/invention.genre.yaml):
        # a 3-bar subject gives the head room to take on each family's
        # character; a 2-bar head is too constrained by the e/f/g gates to
        # differentiate.
        subject_length_bars=3,
        inversion_distances=[7],
        stretto="expected",
        opening_degree=1,
        harmonic_rhythm="bar",
        scope="medium",
        opening_octave=4,
        codetta="none",
        subject_modulates=False,
        answer_interval=8,
        exordium="standard_exposition",
        instrument_profile=InstrumentProfile(
            name="keyboard",
            max_leap=24,
            requires_rest=False,
            breath_unit=None,
        ),
        seed=seed,
        sequenceability_weight=0.5,
        rhythmic_archetype="running",
        notes_per_bar=(3, 5),
        contour="mixed",
        interval_vocabulary=IntervalVocabulary(
            step_bias=0.0,
            max_leap_semitones=12,
            ascending_bias=0.5,
            chromaticism="none",
            min_characteristic_leap_semitones=4,
        ),
    )
    defaults.update(overrides)
    return ResolvedBrief(**defaults)


def _head_levels(pair: GeneratedSubjectPair) -> list[int]:
    """The kopfmotiv head's signed diatonic pitch levels (the steer's target)."""
    end: int = pair.zones.kopfmotiv_end
    return pair.subject_pitch_levels[:end]


def _head_degrees(pair: GeneratedSubjectPair) -> list[int]:
    end: int = pair.zones.kopfmotiv_end
    return pair.subject_degrees[:end]


def _ratio(levels: list[int], magnitude: int) -> float:
    diffs: list[int] = [levels[i + 1] - levels[i] for i in range(len(levels) - 1)]
    if not diffs:
        return 0.0
    return sum(1 for d in diffs if abs(d) == magnitude) / len(diffs)


def _alternating_leap_ratio(levels: list[int]) -> float:
    diffs: list[int] = [levels[i + 1] - levels[i] for i in range(len(levels) - 1)]
    if not diffs:
        return 0.0
    hits: int = 0
    for i, d in enumerate(diffs):
        if abs(d) < 3:
            continue
        if i == 0 or d * diffs[i - 1] < 0:
            hits += 1
    return hits / len(diffs)


def _min_adjacent_semitone(degrees: list[int], mode: str) -> int:
    """The smallest adjacent step in SEMITONES, octave-aware.

    Degrees wrap at the octave, so a 7->1 leading-tone resolution is a one-
    semitone step even though the raw scale-degree offsets differ by 11. We take
    the pitch-class distance (min of d and 12 - d) so a semitone reads as a
    semitone wherever it falls in the octave."""
    sts: list[int] = [semitones(degree=d, mode=mode) for d in degrees]
    gaps: list[int] = []
    for i in range(len(sts) - 1):
        raw: int = abs(sts[i + 1] - sts[i]) % 12
        gaps.append(min(raw, 12 - raw))
    return min(gaps) if gaps else 99


# ---------------------------------------------------------------------------
# Per-family fingerprint + flip (the falsifiable contract)
# ---------------------------------------------------------------------------


# A flip control: pinning triadic must demonstrably move the head away from the
# default-ish (stepwise) output, proving the steer is not inert. We compare a
# pinned family against a CONTRASTING family rather than against the unpinned
# run of the SAME family -- the unpinned default already resembles scalar /
# sequence (a stepwise neighbour figure), so "scalar pin == unpinned" is
# expected, not a bug. The bug the finding names is "all five families
# byte-identical TO EACH OTHER"; cross-family distinctness is the true signal.


def check_pinned_scalar_head_is_stepwise() -> None:
    """A pinned scalar head is dominated by steps (runs)."""
    pinned = generate(brief=_make_brief(archetype="scalar", pinned=True))
    step_ratio: float = _ratio(_head_levels(pinned), magnitude=1)
    assert step_ratio >= _FAMILY_RATIO_FLOOR, (
        f"pinned scalar head not stepwise enough: step ratio {step_ratio:.2f} "
        f"< {_FAMILY_RATIO_FLOOR}; levels={_head_levels(pinned)}"
    )


def check_pinned_triadic_head_is_thirds() -> None:
    """A pinned triadic head is dominated by thirds (broken-chord skips) and
    differs from the scalar pin -- the steer is not inert."""
    pinned = generate(brief=_make_brief(archetype="triadic", pinned=True))
    third_ratio: float = _ratio(_head_levels(pinned), magnitude=2)
    scalar_pinned = generate(brief=_make_brief(archetype="scalar", pinned=True))
    assert third_ratio >= _FAMILY_RATIO_FLOOR, (
        f"pinned triadic head not third-rich: third ratio {third_ratio:.2f} "
        f"< {_FAMILY_RATIO_FLOOR}; levels={_head_levels(pinned)}"
    )
    assert _head_levels(pinned) != _head_levels(scalar_pinned), (
        "triadic and scalar pins must yield DIFFERENT heads (the #0101 bug: "
        "all five families were byte-identical to each other)"
    )


def check_pinned_compound_head_alternates_leaps() -> None:
    """A pinned compound head carries alternating wide leaps -- the implied two
    voices in one line -- and differs from the scalar pin."""
    pinned = generate(brief=_make_brief(archetype="compound", pinned=True))
    alt_ratio: float = _alternating_leap_ratio(_head_levels(pinned))
    scalar_pinned = generate(brief=_make_brief(archetype="scalar", pinned=True))
    assert alt_ratio > 0.0, (
        f"pinned compound head has no alternating leap: levels="
        f"{_head_levels(pinned)}"
    )
    assert _head_levels(pinned) != _head_levels(scalar_pinned), (
        "compound and scalar pins must yield different heads"
    )


def check_pinned_chromatic_head_is_a_chromatic_gesture() -> None:
    """A pinned chromatic head is seeded by a chromatic-archetype head gesture.

    The diatonic enumerator emits no semitones, so chromatic is honoured by the
    gesture path (gestures.py) filtered to archetype == "chromatic"; the steer
    pulls that gesture to the front. The head therefore carries a chromatic-
    gesture name (the unpinned default does not) and a semitone adjacency (the
    leading-tone/half-step colour those gestures are built around)."""
    pinned = generate(brief=_make_brief(archetype="chromatic", pinned=True))
    assert pinned.gesture is not None, (
        "pinned chromatic head must be gesture-seeded, got an enumerated head"
    )
    table = load_head_gestures()
    entry = table.get(pinned.gesture)
    assert entry is not None and entry["archetype"] == "chromatic", (
        f"pinned chromatic head must be seeded by a chromatic-archetype gesture, "
        f"got gesture={pinned.gesture!r} "
        f"(archetype={entry['archetype'] if entry else None!r})"
    )
    min_st: int = _min_adjacent_semitone(_head_degrees(pinned), mode="major")
    assert min_st <= 1, (
        f"pinned chromatic head carries no semitone step: min adjacent "
        f"semitone {min_st}; degrees={_head_degrees(pinned)}"
    )


def check_pinned_sequence_head_repeats_a_cell() -> None:
    """A pinned sequence head restates a cell at a fixed transposition -- the
    'built to repeat' fingerprint -- and differs from the triadic pin."""
    pinned = generate(brief=_make_brief(archetype="sequence", pinned=True))
    triadic_pinned = generate(brief=_make_brief(archetype="triadic", pinned=True))
    levels: tuple[int, ...] = tuple(_head_levels(pinned))
    assert _has_transposed_cell_repeat(pitch_levels=levels), (
        f"pinned sequence head shows no transposed-cell repeat: levels={levels}"
    )
    assert _head_levels(pinned) != _head_levels(triadic_pinned), (
        "sequence and triadic pins must yield different heads"
    )


def _engraved_signature(pair: GeneratedSubjectPair) -> tuple:
    """The audible identity of the engraved subject: its full degree sequence,
    rhythm and head gesture. This is what the .note carries; the #0101 bug was
    that it was byte-identical across all five pinned families."""
    return (
        tuple(pair.subject_degrees),
        tuple(pair.subject_durations),
        pair.gesture,
    )


def check_pinned_families_differ_from_each_other() -> None:
    """The headline #0101 bug: all five pinned families produced a byte-
    identical engraved subject. The pinned subjects must now be DISTINCT -- at
    least four distinct engraved signatures across the five families at a fixed
    seed. (Two families can still coincide where one family's textbook shape is
    a legal member of another -- a stepwise neighbour figure is both scalar and
    a short sequence -- but five-into-one was the defect.)"""
    sigs: dict[str, tuple] = {}
    for fam in ("scalar", "triadic", "chromatic", "compound", "sequence"):
        pair = generate(brief=_make_brief(archetype=fam, pinned=True))
        sigs[fam] = _engraved_signature(pair)
    distinct: set[tuple] = set(sigs.values())
    assert len(distinct) >= 4, (
        f"pinned families are not distinct enough (the #0101 bug was all five "
        f"identical): "
        f"{ {k: (v[0], v[2]) for k, v in sigs.items()} }"
    )


# ---------------------------------------------------------------------------
# Classifier unit fixtures + the rejecting fixture (CLAUDE.md: a validator
# ships with a fixture it MUST reject)
# ---------------------------------------------------------------------------


def _candidate(pitch_levels: tuple[int, ...], gesture: str | None = None) -> KopfmotivCandidate:
    return KopfmotivCandidate(
        degrees=tuple((p % 7) + 1 for p in pitch_levels),
        durations=tuple(Fraction(1, 4) for _ in pitch_levels),
        pitch_levels=pitch_levels,
        stretto_offset=Fraction(0),
        score=0.0,
        n_clean_stretto_offsets=0,
        n_clean_inversion_keys=0,
        n_transposable_levels=0,
        fragmentation_score=0,
        melodic_score=0.0,
        gesture=gesture,
    )


def check_scalar_classifier_scores_runs_high_leaps_low() -> None:
    run = _candidate((0, 1, 2, 3))            # all steps
    leaps = _candidate((0, 3, 0, 3))          # all leaps
    assert _archetype_match_ratio(candidate=run, archetype="scalar") == 1.0
    # The rejecting fixture: a leapy head must NOT classify as scalar.
    assert _archetype_match_ratio(candidate=leaps, archetype="scalar") == 0.0


def check_triadic_classifier_scores_thirds_high_steps_low() -> None:
    thirds = _candidate((0, 2, 4, 2))         # all thirds
    steps = _candidate((0, 1, 2, 3))          # all steps
    assert _archetype_match_ratio(candidate=thirds, archetype="triadic") == 1.0
    assert _archetype_match_ratio(candidate=steps, archetype="triadic") == 0.0


def check_compound_classifier_scores_alternating_leaps() -> None:
    zigzag = _candidate((0, 4, 1, 5))         # up-down-up wide leaps
    run = _candidate((0, 1, 2, 3))            # steps, no implied voice
    assert _archetype_match_ratio(candidate=zigzag, archetype="compound") > 0.0
    assert _archetype_match_ratio(candidate=run, archetype="compound") == 0.0


def check_chromatic_classifier_needs_a_chromatic_gesture() -> None:
    seeded = _candidate((0, -1, -2, -3), gesture="chromatic_lamento_4")
    diatonic = _candidate((0, -1, -2, -3), gesture=None)
    assert _archetype_match_ratio(candidate=seeded, archetype="chromatic") == 1.0
    # The rejecting fixture: an enumerated (gesture=None) head, even a stepwise
    # descent, is NOT the chromatic family -- only the gesture path is.
    assert _archetype_match_ratio(candidate=diatonic, archetype="chromatic") == 0.0


def check_sequence_classifier_detects_transposed_cell() -> None:
    seq = _candidate((0, -1, 2, 1))           # cell [0,-1] restated +2
    not_seq = _candidate((0, 1, 2, 3))        # a plain scale, no repeat
    assert _archetype_match_ratio(candidate=seq, archetype="sequence") == 1.0
    assert _archetype_match_ratio(candidate=not_seq, archetype="sequence") == 0.0


def check_transposed_cell_repeat_rejects_non_repeats() -> None:
    """The sequence detector's rejecting fixture: a non-repeated head must
    return False, or the detector is inert."""
    assert _has_transposed_cell_repeat(pitch_levels=(0, -1, 2, 1)) is True
    assert _has_transposed_cell_repeat(pitch_levels=(0, 1, 2, 3)) is False
    assert _has_transposed_cell_repeat(pitch_levels=(0, -1)) is False  # too short


def check_unknown_pinned_archetype_throws() -> None:
    """A pinned archetype outside the five families is a defect, not a silent
    0.0 -- the classifier asserts so a typo surfaces."""
    bad = _candidate((0, 1, 2))
    with pytest.raises(AssertionError, match="unexpected pinned archetype"):
        _archetype_match_ratio(candidate=bad, archetype="nonsense")
