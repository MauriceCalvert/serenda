"""Core transform catalogue: named transforms and their composition."""

from fractions import Fraction

from theory.sg_constants import VALID_DURATIONS

from subject_generator.transform_result import TransformResult


def apply_compound_transform(
    degrees: tuple[int, ...],
    durations: tuple[Fraction, ...],
    transforms: list[str],
    pivot_degree: int = 1,
) -> TransformResult | None:
    """Apply transforms in sequence; return None if any step fails."""
    assert len(transforms) > 0, "transforms list must not be empty"
    cur_deg: tuple[int, ...] = degrees
    cur_dur: tuple[Fraction, ...] = durations
    for t in transforms:
        result: TransformResult | None = apply_transform(
            degrees=cur_deg,
            durations=cur_dur,
            transform=t,
            pivot_degree=pivot_degree,
        )
        if result is None:
            return None
        cur_deg = result.degrees
        cur_dur = result.durations
    compound_name: str = "_".join(transforms)
    return TransformResult(
        degrees=cur_deg,
        durations=cur_dur,
        transform_name=compound_name,
        source="compound",
    )


def apply_transform(
    degrees: tuple[int, ...],
    durations: tuple[Fraction, ...],
    transform: str,
    pivot_degree: int = 1,
) -> TransformResult | None:
    """Apply a named transformation. Return None if a duration is invalid."""
    assert len(degrees) == len(durations), (
        f"degrees length {len(degrees)} != durations length {len(durations)}"
    )
    assert len(degrees) > 0, "Empty degree sequence"
    if transform == "inversion":
        new_degrees: tuple[int, ...] = tuple(
            _invert_degree(d=d, pivot=pivot_degree) for d in degrees
        )
        return TransformResult(
            degrees=new_degrees,
            durations=durations,
            transform_name="inversion",
            source="",
        )
    if transform == "augmentation":
        doubled: tuple[Fraction, ...] | None = _scale_durations(
            durations=durations,
            factor=Fraction(2),
        )
        if doubled is None:
            return None
        return TransformResult(
            degrees=degrees,
            durations=doubled,
            transform_name="augmentation",
            source="",
        )
    if transform == "diminution":
        halved: tuple[Fraction, ...] | None = _scale_durations(
            durations=durations,
            factor=Fraction(1, 2),
        )
        if halved is None:
            return None
        return TransformResult(
            degrees=degrees,
            durations=halved,
            transform_name="diminution",
            source="",
        )
    if transform == "retrograde":
        return TransformResult(
            degrees=tuple(reversed(degrees)),
            durations=tuple(reversed(durations)),
            transform_name="retrograde",
            source="",
        )
    if transform == "pitch_reversal":
        return TransformResult(
            degrees=tuple(reversed(degrees)),
            durations=durations,
            transform_name="pitch_reversal",
            source="",
        )
    if transform == "retrograde_inversion":
        inv: TransformResult | None = apply_transform(
            degrees=degrees,
            durations=durations,
            transform="inversion",
            pivot_degree=pivot_degree,
        )
        if inv is None:
            return None
        return TransformResult(
            degrees=tuple(reversed(inv.degrees)),
            durations=tuple(reversed(inv.durations)),
            transform_name="retrograde_inversion",
            source="",
        )
    assert False, (
        f"Unknown transform {transform!r}; expected "
        f"inversion|augmentation|diminution|retrograde|retrograde_inversion|pitch_reversal"
    )


def _invert_degree(
    d: int,
    pivot: int,
) -> int:
    """Invert degree d around pivot, wrapped to [1, 7]."""
    return ((2 * pivot - d - 1) % 7) + 1


def _scale_durations(
    durations: tuple[Fraction, ...],
    factor: Fraction,
) -> tuple[Fraction, ...] | None:
    """Scale each duration by factor; return None if any result is invalid."""
    scaled: list[Fraction] = []
    for dur in durations:
        value: Fraction = dur * factor
        if value not in VALID_DURATIONS:
            return None
        scaled.append(value)
    return tuple(scaled)
