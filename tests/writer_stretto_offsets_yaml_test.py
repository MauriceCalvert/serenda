"""The subject-writer .yaml now emits the REAL stretto offsets it plays (was a
hardcoded ``stretto_offsets: []``). This pins that the emitted block round-trips
through the exact parse ``subject_library_yaml`` uses -- Fraction offset string,
float quality -- so a written demo yaml stays loadable.
"""
from __future__ import annotations

from fractions import Fraction

import yaml

from subject_generator.subject_stretto import OffsetResult
from subject_generator.subject_writer_yaml import _emit_stretto_offset_lines


def _load_like_library(header: str, lines: list[str]) -> list[tuple[Fraction, float]]:
    """Parse the emitted block exactly as subject_library_yaml does."""
    data: dict = yaml.safe_load("\n".join(lines))
    return [
        (Fraction(entry[0]), float(entry[1]))
        for entry in data.get(header, [])
    ]


def _offset(offset: Fraction, quality: Fraction) -> OffsetResult:
    return OffsetResult(
        offset=offset, viable=True, consonant_count=1, total_count=1,
        dissonance_cost=0, quality=quality,
    )


def check_real_offsets_round_trip_through_the_loader_parse() -> None:
    offsets: list[OffsetResult] = [
        _offset(Fraction(1, 4), Fraction(5, 6)),
        _offset(Fraction(1, 2), Fraction(1)),
    ]
    lines: list[str] = []
    _emit_stretto_offset_lines(
        lines=lines, header="stretto_offsets", offsets=offsets,
    )
    parsed: list[tuple[Fraction, float]] = _load_like_library("stretto_offsets", lines)
    assert parsed == [(Fraction(1, 4), 0.83), (Fraction(1, 2), 1.0)], parsed


def check_offsets_are_sorted_tightest_first() -> None:
    """The emitter orders by offset ascending, so loaders (and the cell checker,
    which reads offsets[0]) see the tightest delay first regardless of input
    order."""
    offsets: list[OffsetResult] = [
        _offset(Fraction(1, 2), Fraction(1)),
        _offset(Fraction(1, 8), Fraction(3, 4)),
    ]
    lines: list[str] = []
    _emit_stretto_offset_lines(
        lines=lines, header="stretto_offsets", offsets=offsets,
    )
    parsed: list[tuple[Fraction, float]] = _load_like_library("stretto_offsets", lines)
    assert [o for o, _ in parsed] == [Fraction(1, 8), Fraction(1, 2)], parsed


def check_empty_emits_flow_empty_list() -> None:
    """No viable stretto stays the flow-empty ``header: []`` the loader accepts as
    an empty list (not a missing key)."""
    lines: list[str] = []
    _emit_stretto_offset_lines(
        lines=lines, header="stretto_offsets", offsets=[],
    )
    assert lines == ["stretto_offsets: []"], lines
    assert yaml.safe_load(lines[0]) == {"stretto_offsets": []}
