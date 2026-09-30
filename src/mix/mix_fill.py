"""A played-length fill as the render reads it from YAML: parsed exactly, refused out of range.

A fill is the played length as a fraction of the gap to the next onset in the same voice
(render_mix.md section 5.1). Every fill the render reads comes through here -- an instrument's
per-label and default fill, its `string_ring` and its open strings' `ring_either_way_fill`, a
consort duck's default -- so each construction path refuses with the same fix-obvious message.
Split out of `mix.instrument_mix` (2026-09-30) so `mix.mix_open_strings`, which that module
imports, parses its fill with the same rule.
"""
from fractions import Fraction
from typing import Any

from common.constants import MAX_FILL


def fraction_field(value: Any, where: str) -> Fraction:
    """Coerce a fill field to an EXACT Fraction. ``Fraction(str(x))``
    reads ``0.60`` as 3/5 and the int ``1`` as 1 and the string ``"3/5"`` as 3/5
    -- the authored decimal, never the binary-float approximation a raw
    ``Fraction(0.60)`` would give (which would break the byte-identity move out of
    the writer's ``Fraction(60, 100)`` constants)."""
    assert isinstance(value, (int, float, str)) and not isinstance(value, bool), (
        f"{where} must be a number or a 'p/q' string, got {value!r}"
    )
    return Fraction(str(value))


def assert_fill(fill: Fraction, where: str) -> None:
    """Refuse a played-length fill outside ``(0, MAX_FILL]``. Shared by every fill the
    render reads (an articulation entry, an instrument's default, a consort duck's
    default), so each construction path refuses with the same fix-obvious message."""
    assert isinstance(fill, Fraction), (
        f"{where} must be a Fraction, got {type(fill).__name__}"
    )
    assert fill > 0, (
        f"{where} {fill} must be > 0; a zero-length note is never intended (a written "
        f"rest is the performance's rest_follows, not fill 0)"
    )
    assert fill <= MAX_FILL, (
        f"{where} {fill} exceeds {MAX_FILL}: a fill that large is an authoring slip, "
        f"not an overlap (1.0 releases exactly on the next onset's tick; a connection "
        f"into the next note sits just above 1, e.g. 1.02)."
    )


def fill_field(value: Any, where: str) -> Fraction:
    """Parse a YAML fill (``fraction_field``) and refuse it outside ``(0, MAX_FILL]``,
    naming the file and key it came from."""
    fill: Fraction = fraction_field(value, where)
    assert_fill(fill, where)
    return fill
