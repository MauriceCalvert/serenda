"""Falsifiable tests for the NCT context assembly (Tier 2, T3 / E007).

Written when `chord_pcs_at`'s end boundary flipped to half-open (the 2026-08-04 adversarial
pass): under the retired gap-free tiling the epsilon's direction never mattered, because the
next span's onset caught every boundary note first; against the beat-windowed identifier's
real withheld gaps it served the EXPIRED chord's pitches to a note attacking exactly at a
span's end.
"""
from __future__ import annotations

from corpus.tools.canonical.interpret_nct_context import chord_pcs_at

_C = frozenset({0, 4, 7})
_G = frozenset({7, 11, 2})


def check_span_coverage_is_half_open() -> None:
    onsets, ends, pcs = [1.0, 3.0], [2.0, 4.0], [_C, _G]
    assert chord_pcs_at(1.0, onsets, ends, pcs) == _C          # onset included
    assert chord_pcs_at(1.75, onsets, ends, pcs) == _C
    assert chord_pcs_at(3.0, onsets, ends, pcs) == _G          # next span's onset
    # reject: a note attacking exactly at a span's end that borders a WITHHELD GAP gets no
    # chord -- the expired chord may not judge it. Span ends are exact dyadic beat
    # boundaries, so this equality is systematic, not a float accident.
    assert chord_pcs_at(2.0, onsets, ends, pcs) is None
    assert chord_pcs_at(2.5, onsets, ends, pcs) is None        # inside the gap
    # reject: before the first span, or with no spans at all, there is nothing to judge by.
    assert chord_pcs_at(0.5, onsets, ends, pcs) is None
    assert chord_pcs_at(1.0, [], [], []) is None
