"""Falsifiable tests for the Tier-2 harmonic grid (Tier 2, T2 / SPEC section 3, E007)."""
from __future__ import annotations

from corpus.tools.canonical.interpret_chords import best_chord
from corpus.tools.canonical.interpret_harmony import ChordSpan, function, inversion, segment


def check_best_chord_identifies_triads_and_sevenths() -> None:
    assert best_chord(frozenset({0, 4, 7})) == (0, "major", 1.0)
    assert best_chord(frozenset({7, 11, 2})) == (7, "major", 1.0)
    assert best_chord(frozenset({0, 4, 7, 10})) == (0, "dom7", 1.0)
    # falsifier: an empty set names no chord; a lone pitch is too ambiguous.
    assert best_chord(frozenset()) is None
    assert best_chord(frozenset({0})) is None


def check_function_in_local_key() -> None:
    # C major (tonic pc 0): G major = dominant, D minor = predominant, A minor = tonic.
    assert function(7, "major", 0, "major") == "dominant"
    assert function(11, "diminished", 0, "major") == "dominant"   # vii-dim, has LT
    assert function(2, "minor", 0, "major") == "predominant"
    assert function(9, "minor", 0, "major") == "tonic"
    assert function(0, "major", 0, "major") == "tonic"


def check_dominant_label_requires_leading_tone() -> None:
    # the faithfulness rule: a chord labelled dominant contains the local leading tone.
    lt = (0 - 1) % 12                                   # B = leading tone of C
    for root, qual in ((7, "major"), (11, "diminished")):
        assert function(root, qual, 0, "major") == "dominant"
        from corpus.tools.canonical.interpret_chords import _TEMPLATES
        template = dict(_TEMPLATES)[qual]
        pcs = {(p + root) % 12 for p in template}
        assert lt in pcs, (root, qual, pcs)
    # falsifier: a minor triad on scale-degree 5 has no leading tone -> NOT dominant.
    assert function(7, "minor", 0, "major") == "other"
    # minor key: the raised-7 vii-dim IS dominant; the natural subtonic dim is NOT.
    assert function(11, "diminished", 0, "minor") == "dominant"      # B-dim in C minor
    assert function(10, "diminished", 0, "minor") != "dominant"      # Bb-dim: no LT


def check_inversion_from_bass() -> None:
    assert inversion(0, 0) == 0 and inversion(0, 4) == 1
    assert inversion(0, 7) == 2 and inversion(0, 10) == 3


def check_segment_merges_consecutive_same_chord() -> None:
    C, G = frozenset({0, 4, 7}), frozenset({7, 11, 2})
    spans = segment([(0.0, C, 0), (1.0, C, 4), (2.0, G, 7), (3.0, C, 0)])
    assert [(s.root_pc, s.quality) for s in spans] == [(0, "major"), (7, "major"), (0, "major")]
    # the two consecutive C-major slices coalesced into one span.
    assert isinstance(spans[0], ChordSpan) and len(spans) == 3
