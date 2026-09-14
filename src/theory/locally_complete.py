"""The locally-complete chord-quality palette per scale degree (quality_layering.md Phase A).

The palette the chord-quality draw is ALLOWED to choose from on a diatonic degree: the
diatonic triad and its diatonic seventh, and nothing that imposes a dependency on a
neighbour. The draw (`planner.quality_draw`) runs downstream of the planner and is
neighbour-blind -- it stamps one quality on one slot -- so a dependency-creating chord (a
secondary dominant needing its resolution, a prepared mixture needing its preparation) is
the PLANNER's, not the draw's (quality_layering.md sections 3-4). This is that derived
vocabulary; the draw vetoes every emittable quality NOT in it.

It lives beside `harmony_scale` (whose scale forms it unions) rather than inside it so
neither the scale arithmetic nor this policy pushes the other past the M008 statement cap.
"""
from __future__ import annotations

from theory.chord_spelling import QUALITY_OFFSETS, identify_quality
from theory.harmony_scale import (
    MAJOR_SCALE_ST, MINOR_HARMONIC_ST, MINOR_MELODIC_ST, MINOR_SCALE_ST,
)

_MAJOR_FORMS: tuple[tuple[int, ...], ...] = (MAJOR_SCALE_ST,)
_MINOR_FORMS: tuple[tuple[int, ...], ...] = (
    MINOR_SCALE_ST, MINOR_HARMONIC_ST, MINOR_MELODIC_ST)

# A dependency-creating SEVENTH is locally-complete only on the degrees where it is the
# genuine diatonic seventh of the key; everywhere else the third-stack that spells it is a
# borrowed / applied chord that demands a neighbour, so it leaves the draw for the planner.
#   * dom7 -- the dominant seventh: diatonic only on major V, minor v/V, minor VII
#     (quality_layering.md section 4, stated).
#   * halfdim7 -- a leading-tone / supertonic half-diminished seventh: diatonic only on
#     major vii and minor ii. Its structural mirror of the dom7 rule: a raised-6 melodic
#     form spells a halfdim7 on minor vi/vii, but that is a borrowed colour, not local.
_DEPENDENCY_SEVENTH_HOME: dict[str, frozenset[tuple[str, int]]] = {
    "dom7":     frozenset({("major", 5), ("minor", 5), ("minor", 7)}),
    "halfdim7": frozenset({("major", 7), ("minor", 2)}),
}


def _stacked_quality(scale: tuple[int, ...], degree: int, *, seventh: bool) -> str | None:
    """The quality of the third-stacked chord on `degree` (1-7) of `scale`, or None.

    `scale` is a tuple of semitone offsets from the tonic, so its values ARE pitch classes
    in the key of C and the identified quality is key-invariant. None when the pc-set
    matches no emittable template (the harmonic-minor i7 = minmaj7 and III+ = augmaj7 do).
    """
    # lawcheck: L028 the arithmetic here is on SCALE-DEGREE INDICES (0-6), one unit --
    # `(i + 2) % 7` is the ring-step to the chord's third, a coordinate fold into a 7-note
    # scale, not a quantity derived across two musical units.
    i: int = degree - 1  # lawcheck: L028 degree (1-based) -> index (0-based), one unit
    tones: set[int] = {scale[i % 7], scale[(i + 2) % 7], scale[(i + 4) % 7]}  # lawcheck: L028 ring index into the 7-note scale, one unit
    if seventh:
        tones.add(scale[(i + 6) % 7])  # lawcheck: L028 ring index into the 7-note scale, one unit
    return identify_quality(root_pc=scale[i], pcs=frozenset(tones))


def locally_complete_qualities(*, mode: str, degree: int) -> frozenset[str]:
    """The locally-complete chord qualities on diatonic `degree` (1-7) in `mode`.

    Derived, never authored: the union of the triad and seventh third-stacked within each
    of the mode's scale forms (major has one; minor unions natural + harmonic + melodic),
    classified against the chord vocabulary, less the two dependency-creating sevenths on
    the degrees where they are borrowed rather than diatonic. Reproduces the ruled table in
    quality_layering.md section 4 once intersected with the emittable vocabulary (augmented
    and the minmaj7/augmaj7 the 8-word vocabulary cannot spell fall out on that
    intersection). See `locally_complete_qualities_test` for the table as a fixture.
    """
    assert mode in ("major", "minor"), f"mode must be major|minor, got {mode!r}"
    assert 1 <= degree <= 7, f"scale degree must be 1-7, got {degree}"
    forms: tuple[tuple[int, ...], ...] = (
        _MAJOR_FORMS if mode == "major" else _MINOR_FORMS)
    found: set[str] = set()
    for scale in forms:
        for seventh in (False, True):
            quality: str | None = _stacked_quality(scale, degree, seventh=seventh)
            if quality is not None:
                found.add(quality)
    for seventh_quality, home in _DEPENDENCY_SEVENTH_HOME.items():
        if seventh_quality in found and (mode, degree) not in home:
            found.discard(seventh_quality)
    return frozenset(found)


# The reference key each mode's statability is computed in. Statability is a statement about
# INTERVALS -- a member's distance from its own stack reference -- so it is transposition
# invariant, and one key per mode answers for all twelve.
_STATABLE_REFERENCE_KEY: dict[str, tuple[int, ...]] = {
    "major": MAJOR_SCALE_ST, "minor": MINOR_SCALE_ST}


def unstatable_members(*, mode: str, degree: int, quality: str) -> tuple[int, ...]:
    """The members of *quality* on diatonic *degree* that the engine cannot SPELL internally.

    A chord member is statable iff it is diatonic to the key, or sits exactly one semitone
    ABOVE its own tertian stack reference (root = degree d, third = d+2, fifth = d+4, seventh
    = d+6). A member a semitone BELOW its reference needs a FLAT, and internal spelling is
    sharp-only (CLAUDE.md "Musical Notation"; definitions.md S9, L026) -- so such a chord has
    no internal representation at all. Returns the offending pitch classes; empty means
    statable.

    **Why any locally-complete quality can be unstatable** (finding #0360). The palette unions
    the third-stack of each of the mode's scale FORMS, and in minor two of those forms RAISE
    the degree the stack is built on: harmonic minor raises 7, melodic raises 6. The stack is
    then correct only when rooted on the RAISED pitch -- `vii` in G minor is F-sharp/A/C -- but
    the builder roots every chord on the NATURAL degree, giving F/A-flat/C-flat. Three
    combinations are affected, all in minor: `diminished` on 6, and `diminished` / `dim7` on 7.
    They were invisible while `HarmonicSlot` carried a flat-side alteration channel, which
    described the offending members as "lowered" naturals and let every consumer agree.

    This predicate is about SPELLING, not taste: it rejects only what cannot be written down,
    and is why `alterations_from_chord` can be sharp-only without ever meeting a chord it
    cannot describe."""
    assert mode in _STATABLE_REFERENCE_KEY, f"mode must be major|minor, got {mode!r}"
    assert 1 <= degree <= 7, f"scale degree must be 1-7, got {degree}"
    assert quality in QUALITY_OFFSETS, f"unknown chord quality {quality!r}"
    scale: tuple[int, ...] = _STATABLE_REFERENCE_KEY[mode]
    root: int = scale[degree - 1]
    out: list[int] = []
    for position, offset in enumerate(sorted(QUALITY_OFFSETS[quality])):
        member: int = (root + offset) % 12
        if member in scale:
            continue
        reference: int = scale[(degree - 1 + 2 * position) % len(scale)]
        # Both are PITCH CLASSES, so their difference folded mod 12 is the semitone
        # distance between them -- a coordinate difference in one unit, not a quantity
        # derived across two. "Exactly 1" is "a semitone ABOVE its reference".
        if (member - reference) % 12 != 1:  # lawcheck: L028 pitch-class difference, one unit
            out.append(member)
    return tuple(out)


def statable_qualities(*, mode: str, degree: int) -> frozenset[str]:
    """The qualities on *degree* the engine can SPELL -- `locally_complete_qualities` less the
    ones with a member it has no sharp-side form for (#0360). In major this removes nothing."""
    return frozenset(
        q for q in locally_complete_qualities(mode=mode, degree=degree)
        if not unstatable_members(mode=mode, degree=degree, quality=q))
