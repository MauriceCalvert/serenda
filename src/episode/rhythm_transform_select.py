"""select_transform: pick the rhythm transform for one repetition.

See docs/Tier4_Specs/rhythm_transform.md.
"""
from __future__ import annotations

from fractions import Fraction

from episode.rhythm_transform_types import TransformSpec, TransformedGrid
from episode.rhythm_transform_load import load_transforms
from episode.rhythm_transform_apply import apply_transform

TENSION_DENSE_THRESHOLD: float = 0.65
TENSION_CALM_THRESHOLD: float = 0.35


def _prefer_by_tension(
    candidates: list[TransformSpec],
    tension: float,
) -> list[TransformSpec]:
    """Rule 3b: high tension prefers diminish-class, low tension prefers non-diminish.

    Only narrows when it leaves a non-empty subset; mid-range tension is a
    no-op.  Applied only when more than one candidate survives.
    """
    if len(candidates) <= 1:
        return candidates
    if tension >= TENSION_DENSE_THRESHOLD:
        dense: list[TransformSpec] = [
            c for c in candidates if c.type == "diminish"
        ]
        return dense if dense else candidates
    if tension <= TENSION_CALM_THRESHOLD:
        calm: list[TransformSpec] = [
            c for c in candidates if c.type != "diminish"
        ]
        return calm if calm else candidates
    return candidates


def select_transform(
    repetition_index: int,
    total_repetitions: int,
    base_durations: tuple[Fraction, ...],
    scope: str,
    other_voice_onsets: frozenset[Fraction] | None = None,
    previous_transform: str | None = None,
    transforms: list[TransformSpec] | None = None,
    tension: float | None = None,
) -> TransformSpec:
    """Select the rhythm transform for one repetition.

    Rules (applied as successive filters):
    1. Repetition 0 -> always "original".
    2. Never the same transform as previous_transform.
    3. Augmentation only when scope is "extended" and total_repetitions >= 4.
    3b. Tension preference (v1.1 item 3a): high tension prefers
        diminish-class transforms (denser surface), low tension prefers
        non-diminish (calmer); mid-range tension expresses no
        preference. Skipped when tension is None.
    4. Last repetition: prefer diminish_aggressive or diminish_two.
    5. Complementary density preference if other_voice_onsets provided.
    6. Highest weight wins; ties broken alphabetically by name.

    Fallback: "original" if no candidates survive.
    """
    specs: list[TransformSpec] = (
        transforms if transforms is not None else load_transforms()
    )
    assert len(specs) > 0, "No transforms available"

    # Rule 1: first repetition is always original
    if repetition_index == 0:
        originals: list[TransformSpec] = [s for s in specs if s.name == "original"]
        assert len(originals) > 0, "No 'original' transform in specs"
        return originals[0]

    # Start with all candidates
    candidates: list[TransformSpec] = list(specs)

    # Rule 2: exclude previous
    if previous_transform is not None:
        candidates = [c for c in candidates if c.name != previous_transform]

    # Rule 3: augmentation gate
    augment_allowed: bool = (scope == "extended" and total_repetitions >= 4)
    if not augment_allowed:
        candidates = [c for c in candidates if c.type != "augment"]

    # Exclude "original" from later repetitions (it's for rep 0)
    candidates = [c for c in candidates if c.name != "original"]

    # Rule 3b: tension preference (only when it leaves candidates)
    if tension is not None:
        candidates = _prefer_by_tension(candidates=candidates, tension=tension)

    # Rule 4: last repetition preference
    is_last: bool = (repetition_index == total_repetitions - 1)
    if is_last:
        # Prefer acceleration transforms at the end
        accel_names: frozenset[str] = frozenset({"diminish_aggressive", "diminish_two"})
        accel: list[TransformSpec] = [c for c in candidates if c.name in accel_names]
        if len(accel) > 0:
            candidates = accel

    # Rule 5: complementary density preference
    if other_voice_onsets is not None and len(candidates) > 1:
        candidates = _prefer_complementary(
            candidates=candidates,
            base_durations=base_durations,
            other_voice_onsets=other_voice_onsets,
        )

    # Rule 6: highest weight, alphabetical tiebreak
    if len(candidates) == 0:
        # Fallback: original
        originals = [s for s in specs if s.name == "original"]
        assert len(originals) > 0, "No 'original' transform for fallback"
        return originals[0]

    candidates.sort(key=lambda c: (-c.weight, c.name))
    return candidates[0]


def _prefer_complementary(
    candidates: list[TransformSpec],
    base_durations: tuple[Fraction, ...],
    other_voice_onsets: frozenset[Fraction],
) -> list[TransformSpec]:
    """Prefer transforms whose free positions don't coincide with other voice onsets.

    Scores each candidate by counting how many free positions have onsets
    NOT in other_voice_onsets.  Returns the subset with highest score.
    If all tied, returns all candidates unchanged.
    """
    scored: list[tuple[int, TransformSpec]] = []
    for spec in candidates:
        grid: TransformedGrid = apply_transform(
            base_durations=base_durations,
            transform=spec,
        )
        # Count free positions whose onset is NOT in other_voice_onsets
        score: int = sum(
            1
            for (onset, _dur), is_knot in zip(grid.positions, grid.knot_mask)
            if not is_knot and onset not in other_voice_onsets
        )
        scored.append((score, spec))

    best_score: int = max(s for s, _ in scored)
    best: list[TransformSpec] = [spec for s, spec in scored if s == best_score]
    return best if len(best) > 0 else candidates
