"""Transform a base rhythm into a varied rhythm grid for episode repetitions.

Preserves recognisability while preventing literal repetition across
sequential statements.  See docs/Tier4_Specs/rhythm_transform.md.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

import yaml

from theory.sg_constants import VALID_DURATIONS
from theory.metre import split_to_valid

# ---------------------------------------------------------------------------
# Data types
# ---------------------------------------------------------------------------

_VALID_PATTERNS: frozenset[str] = frozenset({
    "equal", "dotted", "reverse_dotted",
})

_VALID_TYPES: frozenset[str] = frozenset({
    "original", "diminish", "augment",
})

_VALID_SCOPES: frozenset[str] = frozenset({
    "any", "short", "extended",
})

_DEFAULT_YAML: Path = (
    Path(__file__).resolve().parents[2] / "data" / "episode" / "rhythm_transforms.yaml"
)


@dataclass(frozen=True)
class TransformedGrid:
    """Result of applying a rhythm transform to a base rhythm."""

    positions: tuple[tuple[Fraction, Fraction], ...]  # (onset, duration)
    knot_mask: tuple[bool, ...]                       # True = skeleton knot
    transform_name: str
    # #0019 (OD-5): True marks the SHORT of a dotted pair (the snap).
    # Grid post-processing must never stretch a marked position -- a
    # stretched snap degenerates the figure (3/16+1/16 -> 3/16+3/16, a
    # tresillo). None = the producer creates no dotted pairs.
    dotted_short_mask: tuple[bool, ...] | None = None

    def __post_init__(self) -> None:
        assert len(self.positions) == len(self.knot_mask), (
            f"positions length {len(self.positions)} != "
            f"knot_mask length {len(self.knot_mask)}"
        )
        assert len(self.positions) > 0, "TransformedGrid must have at least one position"
        assert (
            self.dotted_short_mask is None
            or len(self.dotted_short_mask) == len(self.positions)
        ), (
            f"dotted_short_mask length {len(self.dotted_short_mask)} != "
            f"positions length {len(self.positions)}"
        )

    def short_at(self, index: int) -> bool:
        """True iff position *index* is a marked dotted short."""
        if self.dotted_short_mask is None:
            return False
        return self.dotted_short_mask[index]


@dataclass(frozen=True)
class TransformSpec:
    """One named transform loaded from YAML."""

    name: str
    type: str
    subdivisions: tuple[int, ...]
    subdivision_pattern: str
    min_input_duration: Fraction
    weight: float
    scope: str

    def __post_init__(self) -> None:
        assert self.type in _VALID_TYPES, (
            f"TransformSpec '{self.name}': type '{self.type}' "
            f"not in {sorted(_VALID_TYPES)}"
        )
        assert self.subdivision_pattern in _VALID_PATTERNS, (
            f"TransformSpec '{self.name}': subdivision_pattern "
            f"'{self.subdivision_pattern}' not in {sorted(_VALID_PATTERNS)}"
        )
        assert self.scope in _VALID_SCOPES, (
            f"TransformSpec '{self.name}': scope '{self.scope}' "
            f"not in {sorted(_VALID_SCOPES)}"
        )
        assert self.weight > 0, (
            f"TransformSpec '{self.name}': weight must be > 0, got {self.weight}"
        )
        assert self.min_input_duration > Fraction(0), (
            f"TransformSpec '{self.name}': min_input_duration must be > 0"
        )
        assert all(s >= 1 for s in self.subdivisions), (
            f"TransformSpec '{self.name}': all subdivisions must be >= 1, "
            f"got {self.subdivisions}"
        )


# ---------------------------------------------------------------------------
# YAML loader
# ---------------------------------------------------------------------------


def load_transforms(
    path: Path | None = None,
) -> list[TransformSpec]:
    """Load transform specs from YAML.  Default: data/episode/rhythm_transforms.yaml."""
    resolved: Path = path if path is not None else _DEFAULT_YAML
    assert resolved.exists(), f"rhythm_transforms YAML not found: {resolved}"

    with open(resolved, encoding="utf-8") as fh:
        raw: dict = yaml.safe_load(fh)

    assert isinstance(raw, dict) and "transforms" in raw, (
        f"YAML at {resolved} must have a top-level 'transforms' key"
    )
    entries: list = raw["transforms"]
    assert isinstance(entries, list) and len(entries) > 0, (
        f"YAML 'transforms' must be a non-empty list"
    )

    specs: list[TransformSpec] = []
    for i, entry in enumerate(entries):
        assert isinstance(entry, dict), (
            f"transforms[{i}] must be a mapping, got {type(entry).__name__}"
        )
        for key in ("name", "type", "subdivisions", "subdivision_pattern",
                     "min_input_duration", "weight", "scope"):
            assert key in entry, (
                f"transforms[{i}] ('{entry.get('name', '?')}'): missing key '{key}'"
            )

        mid_str: str = str(entry["min_input_duration"])
        assert "/" in mid_str, (
            f"transforms[{i}] ('{entry['name']}'): min_input_duration "
            f"'{mid_str}' must be a fraction string like '1/8'"
        )
        num_s, den_s = mid_str.split("/", maxsplit=1)
        mid: Fraction = Fraction(int(num_s), int(den_s))

        subs_raw: list = entry["subdivisions"]
        assert isinstance(subs_raw, list), (
            f"transforms[{i}] ('{entry['name']}'): subdivisions must be a list"
        )

        specs.append(TransformSpec(
            name=str(entry["name"]),
            type=str(entry["type"]),
            subdivisions=tuple(int(s) for s in subs_raw),
            subdivision_pattern=str(entry["subdivision_pattern"]),
            min_input_duration=mid,
            weight=float(entry["weight"]),
            scope=str(entry["scope"]),
        ))

    return specs


# ---------------------------------------------------------------------------
# Subdivision helpers
# ---------------------------------------------------------------------------


def _subdivide_undot(
    duration: Fraction,
) -> list[Fraction] | None:
    """Split a dotted duration into [undotted, dot-remainder] (long-short).

    Returns None if *duration* is not a dotted value or the parts are
    not in VALID_DURATIONS.  E.g. 3/16 -> [1/8, 1/16].
    """
    if duration.numerator != 3:
        return None
    undotted: Fraction = Fraction(1, duration.denominator)
    remainder: Fraction = duration - undotted
    if undotted not in VALID_DURATIONS or remainder not in VALID_DURATIONS:
        return None
    return [undotted, remainder]


def _subdivide_equal(
    duration: Fraction,
    n: int,
) -> list[Fraction]:
    """Split *duration* into *n* equal parts."""
    part: Fraction = duration / n
    return [part] * n


def _subdivide_dotted(
    duration: Fraction,
) -> list[Fraction]:
    """Split *duration* into dotted pair: [3d/4, d/4]."""
    long: Fraction = duration * Fraction(3, 4)
    short: Fraction = duration * Fraction(1, 4)
    return [long, short]


def _subdivide_reverse_dotted(
    duration: Fraction,
) -> list[Fraction]:
    """Split *duration* into reverse-dotted pair: [d/4, 3d/4]."""
    short: Fraction = duration * Fraction(1, 4)
    long: Fraction = duration * Fraction(3, 4)
    return [short, long]


def _pattern_parts(
    duration: Fraction,
    n: int,
    pattern: str,
) -> tuple[list[Fraction], list[bool]]:
    """(sub-durations, dotted-short mask) for a subdivision *pattern* (A001:
    early-return dispatch, not an if/elif chain). An unknown pattern is a
    construction error."""
    if pattern == "equal":
        # #0019 root cause: halving a DOTTED value "equally" produces
        # two dotted halves (3/8 -> 3/16+3/16), the dot without its
        # snap -- with the next note a 3+3+2 tresillo. A dotted note
        # divides in two as long-short (undotted + remainder), the
        # only baroque reading: 3/8 -> 1/4+1/8, 3/16 -> 1/8+1/16.
        if n == 2 and duration.numerator == 3:
            return (
                [duration * Fraction(2, 3), duration * Fraction(1, 3)],
                [False, True],
            )
        parts: list[Fraction] = _subdivide_equal(duration=duration, n=n)
        return (parts, [False] * len(parts))
    if pattern == "dotted":
        assert n == 2, (
            f"Dotted subdivision requires n=2, got n={n}"
        )
        return (_subdivide_dotted(duration=duration), [False, True])
    if pattern == "reverse_dotted":
        assert n == 2, (
            f"Reverse-dotted subdivision requires n=2, got n={n}"
        )
        return (_subdivide_reverse_dotted(duration=duration), [True, False])
    assert False, f"Unknown subdivision_pattern: {pattern!r}"


def _subdivide_note(
    duration: Fraction,
    n: int,
    pattern: str,
    min_input_duration: Fraction,
) -> tuple[list[Fraction], list[bool], list[bool]]:
    """Subdivide a single note.

    Returns (durations, knot_mask_segment, dotted_short_segment).
    First sub-note is always a knot; subsequent sub-notes are free.
    The dotted-short segment marks the SHORT of a dotted pair (#0019)
    so downstream grid surgery never stretches the snap.
    If the note is too short or the subdivision produces invalid
    durations, returns the original note unchanged (as a knot).
    """
    # Too short to subdivide
    if duration < min_input_duration:
        return [duration], [True], [False]

    # No subdivision requested
    if n <= 1:
        return [duration], [True], [False]

    # Compute sub-durations (pattern dispatch is data-shaped: _pattern_parts)
    parts: list[Fraction]
    shorts: list[bool]
    parts, shorts = _pattern_parts(duration=duration, n=n, pattern=pattern)

    # If any resulting duration falls outside the valid set, try
    # decomposing a dotted value into [undotted, remainder] instead
    # (e.g. 3/16 -> [1/8, 1/16]).  Otherwise keep the note intact.
    if not all(p in VALID_DURATIONS for p in parts):
        undot: list[Fraction] | None = _subdivide_undot(duration=duration)
        if undot is not None:
            # [undotted, dot-remainder]: the remainder is the snap.
            return undot, [True, False], [False, True]
        return [duration], [True], [False]

    # Knot mask: first is knot, rest are free
    mask: list[bool] = [True] + [False] * (len(parts) - 1)
    return parts, mask, shorts


# ---------------------------------------------------------------------------
# Public API: apply_transform
# ---------------------------------------------------------------------------


def apply_transform(
    base_durations: tuple[Fraction, ...],
    transform: TransformSpec,
    onset_offset: Fraction = Fraction(0),
) -> TransformedGrid:
    """Apply a rhythm transform to a base duration sequence.

    For type "original": durations unchanged, all positions are knots.

    For type "diminish": each note at position i is subdivided into
    subdivisions[i] equal parts (or dotted parts per subdivision_pattern).
    The first sub-note of each group is a knot; the rest are free.
    Notes shorter than min_input_duration are not subdivided.

    For type "augment": all durations doubled. All positions are knots.

    onset_offset shifts all onsets by a fixed amount.
    """
    assert len(base_durations) > 0, "base_durations must not be empty"
    assert all(d > Fraction(0) for d in base_durations), (
        f"All base_durations must be positive, got {base_durations}"
    )

    if transform.type == "original":
        return _apply_original(
            base_durations=base_durations,
            onset_offset=onset_offset,
            transform_name=transform.name,
        )
    if transform.type == "diminish":
        return _apply_diminish(
            base_durations=base_durations,
            transform=transform,
            onset_offset=onset_offset,
        )
    if transform.type == "augment":
        return _apply_augment(
            base_durations=base_durations,
            onset_offset=onset_offset,
            transform_name=transform.name,
        )
    assert False, f"Unknown transform type: {transform.type!r}"


def _apply_original(
    base_durations: tuple[Fraction, ...],
    onset_offset: Fraction,
    transform_name: str,
) -> TransformedGrid:
    """Original: no changes, all knots."""
    positions: list[tuple[Fraction, Fraction]] = []
    onset: Fraction = onset_offset
    for dur in base_durations:
        positions.append((onset, dur))
        onset += dur
    return TransformedGrid(
        positions=tuple(positions),
        knot_mask=tuple(True for _ in positions),
        transform_name=transform_name,
    )


def _apply_diminish(
    base_durations: tuple[Fraction, ...],
    transform: TransformSpec,
    onset_offset: Fraction,
) -> TransformedGrid:
    """Diminish: subdivide notes per the subdivisions list."""
    all_durs: list[Fraction] = []
    all_mask: list[bool] = []
    all_shorts: list[bool] = []

    for i, dur in enumerate(base_durations):
        # Get subdivision count; default to 1 if index beyond list
        n: int = (
            transform.subdivisions[i]
            if i < len(transform.subdivisions)
            else 1
        )
        parts, mask, shorts = _subdivide_note(
            duration=dur,
            n=n,
            pattern=transform.subdivision_pattern,
            min_input_duration=transform.min_input_duration,
        )
        all_durs.extend(parts)
        all_mask.extend(mask)
        all_shorts.extend(shorts)

    # Build positions with onsets
    positions: list[tuple[Fraction, Fraction]] = []
    onset: Fraction = onset_offset
    for dur in all_durs:
        positions.append((onset, dur))
        onset += dur

    return TransformedGrid(
        positions=tuple(positions),
        knot_mask=tuple(all_mask),
        transform_name=transform.name,
        dotted_short_mask=tuple(all_shorts),
    )


def _apply_augment(
    base_durations: tuple[Fraction, ...],
    onset_offset: Fraction,
    transform_name: str,
) -> TransformedGrid:
    """Augment: double all durations. Split overlong notes via split_to_valid."""
    all_durs: list[Fraction] = []
    all_mask: list[bool] = []

    for dur in base_durations:
        doubled: Fraction = dur * 2
        if doubled in VALID_DURATIONS:
            all_durs.append(doubled)
            all_mask.append(True)
        else:
            # Split overlong duration into valid pieces; all are knots
            parts: list[Fraction] = split_to_valid(dur=doubled)
            all_durs.extend(parts)
            all_mask.extend([True] * len(parts))

    # Build positions with onsets
    positions: list[tuple[Fraction, Fraction]] = []
    onset: Fraction = onset_offset
    for dur in all_durs:
        positions.append((onset, dur))
        onset += dur

    return TransformedGrid(
        positions=tuple(positions),
        knot_mask=tuple(all_mask),
        transform_name=transform_name,
    )


# ---------------------------------------------------------------------------
# Public API: select_transform
# ---------------------------------------------------------------------------


TENSION_DENSE_THRESHOLD: float = 0.65
TENSION_CALM_THRESHOLD: float = 0.35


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
    if tension is not None and len(candidates) > 1:
        if tension >= TENSION_DENSE_THRESHOLD:
            dense: list[TransformSpec] = [
                c for c in candidates if c.type == "diminish"
            ]
            if dense:
                candidates = dense
        elif tension <= TENSION_CALM_THRESHOLD:
            calm: list[TransformSpec] = [
                c for c in candidates if c.type != "diminish"
            ]
            if calm:
                candidates = calm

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
