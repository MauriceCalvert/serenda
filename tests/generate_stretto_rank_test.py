"""Tests for enumerate-and-rank subject selection for stretto genres
(subject_generator.generate_stretto_rank + the generate() dispatch).

Four falsifiable kinds (E004): the pure richness blend (positive/negative +
weight-monotonicity, so a broken weight or dropped saturation clamp fails --
E005), the stretto-genre gate, and the generate()-level behaviour: a stretto
genre now ships a strettoable subject the first-passer was not, deterministically
(A005), while a non-stretto genre routes unchanged through the first-passer path.
"""
from fractions import Fraction
from types import SimpleNamespace

import pytest

from common.domain import (
    GeneratedSubjectPair,
    IntervalVocabulary,
    ResolvedBrief,
)
import subject_generator.generate as gen
from subject_generator.generate import MAX_PAIR_ATTEMPTS, generate
from subject_generator.generate_stretto_rank import (
    STRETTO_RANK_STRENGTHS,
    _blend_richness,
    is_stretto_rank_genre,
    subject_stretto_richness,
)
from subject_generator.subject_stretto import OffsetResult


def _offset(delay: Fraction, quality: Fraction) -> OffsetResult:
    """A viable OffsetResult stub; the blend reads only .offset and .quality."""
    return OffsetResult(
        offset=delay, viable=True, consonant_count=int(quality * 13),
        total_count=13, dissonance_cost=0, quality=quality,
    )


# ---------------------------------------------------------------------------
# The pure blend (andante 50/30/20). Directly falsifiable: each assertion
# fails under a mutated weight, a dropped count-saturation clamp, or a flipped
# tightness sign.
# ---------------------------------------------------------------------------

def check_blend_empty_is_zero() -> None:
    """No viable offset -> 0.0: the hard gate excluding a non-strettoable subject."""
    assert _blend_richness([], Fraction(2)) == 0.0


def check_blend_one_tight_clean_offset_value() -> None:
    """One offset at 1/4-span, quality 10/13, span 2: 0.50*(1/6) + 0.30*0.75 +
    0.20*(10/13) ~= 0.462 (the seed-42 fughetta winner's richness)."""
    score: float = _blend_richness([_offset(Fraction(1, 2), Fraction(10, 13))], Fraction(2))
    assert abs(score - 0.462) < 1e-3, score


def check_blend_prefers_tighter_entry() -> None:
    """Tightness term: a closer follower entry scores higher, quality/count equal."""
    tight: float = _blend_richness([_offset(Fraction(1, 4), Fraction(4, 5))], Fraction(2))
    loose: float = _blend_richness([_offset(Fraction(3, 4), Fraction(4, 5))], Fraction(2))
    assert tight > loose, (tight, loose)


def check_blend_prefers_higher_quality() -> None:
    """Quality term: a cleaner overlap scores higher, tightness/count equal."""
    hi: float = _blend_richness([_offset(Fraction(1, 2), Fraction(9, 10))], Fraction(2))
    lo: float = _blend_richness([_offset(Fraction(1, 2), Fraction(7, 10))], Fraction(2))
    assert hi > lo, (hi, lo)


def check_blend_count_helps_then_saturates() -> None:
    """Count term: more viable delays score higher UP TO the ceiling (6), then
    saturate -- so a bland subject cannot win on raw count alone. Same tightness
    and quality per offset, so only the count term moves."""
    o: OffsetResult = _offset(Fraction(1, 2), Fraction(4, 5))
    three: float = _blend_richness([o, o, o], Fraction(2))
    six: float = _blend_richness([o] * 6, Fraction(2))
    twelve: float = _blend_richness([o] * 12, Fraction(2))
    assert three < six, "below the ceiling, more viable delays must help"
    assert six == twelve, "past the ceiling (6) the count term must saturate"


# ---------------------------------------------------------------------------
# The stretto-genre gate. Pins the operative rule (stretto FIELD VALUE, not the
# genre name): "required"/"expected" rank; "optional" (ricercar) / "none" first-
# pass unchanged.
# ---------------------------------------------------------------------------

def check_gate_selects_required_and_expected() -> None:
    assert is_stretto_rank_genre(brief=SimpleNamespace(stretto="required"))
    assert is_stretto_rank_genre(brief=SimpleNamespace(stretto="expected"))
    assert STRETTO_RANK_STRENGTHS == frozenset({"required", "expected"})


def check_gate_excludes_optional_and_none() -> None:
    """ricercar (optional) and non-stretto genres keep the first-passer path."""
    assert not is_stretto_rank_genre(brief=SimpleNamespace(stretto="optional"))
    assert not is_stretto_rank_genre(brief=SimpleNamespace(stretto="none"))


def check_richness_zero_for_non_strettoable_pair() -> None:
    """A too-short subject has < 3 overlap check-points at its one candidate delay,
    so it strettos nowhere and scores 0 -- the pair-level hard gate."""
    pair = SimpleNamespace(
        subject_degrees=[1, 2], subject_durations=[Fraction(1, 2), Fraction(1, 2)],
        answer_degrees=[5, 6], answer_durations=[Fraction(1, 2), Fraction(1, 2)],
        metre=(4, 4), home_key="C",
    )
    assert subject_stretto_richness(pair=pair) == 0.0


# ---------------------------------------------------------------------------
# generate() dispatch: non-stretto genres route unchanged through the first-
# passer path. Compares the two code paths IN-RUN (not a golden/past output,
# E008): _select_pair must be a pass-through to _run_attempts when the gate is
# off.
# ---------------------------------------------------------------------------

def _invention_brief(seed: int = 7) -> ResolvedBrief:
    """A non-stretto (stretto="none") keyboard invention brief."""
    return ResolvedBrief(
        genre="invention", affect="Freude", mode="major", home_key="C",
        subject_key_path=["C"], answer_key_path=None, archetype="scalar",
        metre=(4, 4), voice_count=2, subject_length_bars=2,
        inversion_distances=[7], stretto="none", opening_degree=1,
        harmonic_rhythm="bar", scope="medium", opening_octave=4, codetta="none",
        subject_modulates=False, answer_interval=5,
        exordium="standard_exposition", seed=seed, sequenceability_weight=0.5,
        rhythmic_archetype="running", notes_per_bar=(3, 5), contour="mixed",
        interval_vocabulary=IntervalVocabulary(
            step_bias=0.0, max_leap_semitones=12, ascending_bias=0.5,
            chromaticism="none", min_characteristic_leap_semitones=4,
        ),
    )


def check_non_stretto_genre_dispatches_to_first_passer() -> None:
    """For a stretto="none" brief, _select_pair returns exactly the first-passer
    (_run_attempts). Falsifiable: were the gate to admit "none", the ranked path
    could pick a different pair."""
    brief: ResolvedBrief = _invention_brief()
    selected: GeneratedSubjectPair | None = gen._select_pair(
        brief=brief, attempts=MAX_PAIR_ATTEMPTS, clamp_span=False,
    )
    first: GeneratedSubjectPair | None = gen._run_attempts(
        brief=brief, attempts=MAX_PAIR_ATTEMPTS, clamp_span=False,
    )
    assert selected is not None and first is not None
    assert selected.subject_degrees == first.subject_degrees
    assert selected.subject_durations == first.subject_durations
    assert selected.cs1_degrees == first.cs1_degrees


# ---------------------------------------------------------------------------
# generate() on the acceptance seed: the fughetta_C_42 brief is resolved exactly
# as `compose --genre fughetta --home-key C --seed 42` builds it, so these gate
# the real behaviour. Module-scoped so generate() runs once.
# ---------------------------------------------------------------------------

@pytest.fixture(scope="module")
def fughetta_brief() -> ResolvedBrief:
    # Lazy import: brief_resolver pulls in the composition_model registry, whose
    # strategies import this package -- a module-load cycle (subject_writer_cli
    # breaks it the same way).
    from brief.brief_resolver import resolve
    from subject_generator.subject_writer_shared import AFFECTS_DIR, GENRES_DIR
    return resolve(
        genres_dir=GENRES_DIR, affects_dir=AFFECTS_DIR,
        brief={"genre": "fughetta", "seed": 42, "home_key": "C"},
    )


@pytest.fixture(scope="module")
def fughetta_pair(fughetta_brief: ResolvedBrief) -> GeneratedSubjectPair:
    return generate(brief=fughetta_brief)


def check_fughetta_is_a_stretto_rank_genre(fughetta_brief: ResolvedBrief) -> None:
    assert fughetta_brief.stretto == "expected"
    assert is_stretto_rank_genre(brief=fughetta_brief)


def check_fughetta_ships_a_viable_stretto(
    fughetta_pair: GeneratedSubjectPair,
) -> None:
    """The shipped subject strettos at a viable delay (the acceptance property):
    stretto_offset is set (select_stretto_offset found a tight clean overlap) and
    the full-subject richness is positive."""
    assert fughetta_pair.stretto_offset is not None, (
        "fughetta_C_42 must ship a subject that strettos, not a bare one"
    )
    assert subject_stretto_richness(pair=fughetta_pair) > 0.0


def check_fughetta_rank_beats_first_passer(
    fughetta_brief: ResolvedBrief, fughetta_pair: GeneratedSubjectPair,
) -> None:
    """The core improvement: the ranked subject strettos richer than the first-
    passer the old code shipped (which strettos nowhere for this seed)."""
    first: GeneratedSubjectPair | None = gen._run_attempts(
        brief=fughetta_brief, attempts=MAX_PAIR_ATTEMPTS, clamp_span=False,
    )
    assert first is not None
    assert subject_stretto_richness(pair=fughetta_pair) > subject_stretto_richness(
        pair=first,
    ), "enumerate-and-rank must ship a strettoable subject the first-passer is not"


def check_fughetta_deterministic(
    fughetta_brief: ResolvedBrief, fughetta_pair: GeneratedSubjectPair,
) -> None:
    """Same seed -> identical subject (A005): the ranked choice carries no RNG."""
    again: GeneratedSubjectPair = generate(brief=fughetta_brief)
    assert again.subject_degrees == fughetta_pair.subject_degrees
    assert again.subject_durations == fughetta_pair.subject_durations
    assert again.stretto_offset == fughetta_pair.stretto_offset
