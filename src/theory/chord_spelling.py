"""What a chord quality IS, as pitch classes above the root.

The single home for the quality vocabulary. It was private to
`corpus.tools.canonical.interpret_chords`, which is where the corpus IDENTIFIES a
quality; the planner now EMITS one (S18, #0290), and both must spell `dom7` the same way
or a mined table would be read back against a different chord than it measured. A second
copy of this table is the kind of duplication that stays correct until exactly the moment
it matters, so there is one.

It lives in `theory/` rather than `common/constants.py` because it is not a tunable: it is
the definition of the words, and `quality_pcs` is the function that applies it. Corpus
tooling and the planner both sit above `theory/`, so neither has to import the other.

The ORDER of `QUALITY_TEMPLATES` is load-bearing for the identifier and is preserved from
its original home: triads before sevenths, so a bare triad is not over-explained as a
seventh when the two tie on a sparse profile.
"""
from __future__ import annotations

# quality -> pitch-class offsets from the root. Triads before sevenths (see the module
# docstring); deterministic iteration order.
QUALITY_TEMPLATES: tuple[tuple[str, frozenset[int]], ...] = (
    ("major", frozenset({0, 4, 7})),
    ("minor", frozenset({0, 3, 7})),
    ("diminished", frozenset({0, 3, 6})),
    ("augmented", frozenset({0, 4, 8})),
    ("dom7", frozenset({0, 4, 7, 10})),
    ("minor7", frozenset({0, 3, 7, 10})),
    ("halfdim7", frozenset({0, 3, 6, 10})),
    ("dim7", frozenset({0, 3, 6, 9})),
    ("major7", frozenset({0, 4, 7, 11})),
)
QUALITY_OFFSETS: dict[str, frozenset[int]] = dict(QUALITY_TEMPLATES)
# The quality vocabulary, taken FROM the template table rather than restated: the certify
# field rule for tHarmony.quality is built from this, so adding a template extends the
# gate instead of quietly falling outside it.
QUALITIES: frozenset[str] = frozenset(QUALITY_OFFSETS)
# A quality is SEVENTH-BEARING when its tertian stack carries a seventh above the root (a
# diminished, minor or major seventh -- offsets 9, 10, 11). Derived from the templates, not
# restated, so a new tetrad joins the set automatically. The note-stream length gate
# (quality_draw.draw_quality) and its Q3 mirror (quality_invariants) both read this one set.
SEVENTH_QUALITIES: frozenset[str] = frozenset(
    q for q, offs in QUALITY_TEMPLATES if offs & frozenset({9, 10, 11})
)


def identify_quality(*, root_pc: int, pcs: frozenset[int]) -> str | None:
    """The quality name for a chord, or None when `pcs` matches no template.

    The inverse of `quality_pcs`, and the read a CHECKER needs: `HarmonicSlot` carries
    pitch classes rather than a quality name, so a rule stated over qualities (S18 Q2/Q3)
    has to recover one. None is a real answer, not a failure -- the cadence and
    dominant-prep paths build chords that are not plain templates -- so the caller decides
    what an unnameable chord means rather than being handed a wrong name.
    """
    for quality, offsets in QUALITY_TEMPLATES:
        # lawcheck: L028 pitch-class arithmetic -- `p` is a semitone offset and `root_pc` a
        # pitch class, the SAME unit; the mod-12 fold is a coordinate conversion, which S3.7
        # names as a must-pass shape. b3 fires because `p` reads as a bare loop index.
        if frozenset((p + root_pc) % 12 for p in offsets) == pcs:  # lawcheck: L028 semitone offset + pitch class, one unit, mod-12 coordinate fold
            return quality
    return None


def quality_pcs(*, root_pc: int, quality: str) -> frozenset[int]:
    """The pitch classes of a `quality` chord rooted at `root_pc`."""
    assert quality in QUALITY_OFFSETS, (
        f"unknown chord quality {quality!r}; the vocabulary is "
        f"{sorted(QUALITY_OFFSETS)}")
    assert 0 <= root_pc <= 11, f"root_pc {root_pc} is not a pitch class"
    # lawcheck: L028 pitch-class arithmetic, as above -- semitone offset plus pitch class,
    # folded mod 12. A coordinate conversion, not a quantity derived across two units.
    return frozenset((p + root_pc) % 12 for p in QUALITY_OFFSETS[quality])  # lawcheck: L028 as above -- coordinate fold, not a cross-unit derivation
