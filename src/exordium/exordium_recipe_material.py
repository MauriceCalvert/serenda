"""Resolve an exordium recipe material name into (degrees, durations, pitch_levels)."""

from fractions import Fraction

from common.domain import GeneratedSubjectPair
from counterpoint.answer_transposition import second_entry
from theory.harmony import compute_pitch_levels

VALID_MATERIALS: frozenset[str] = frozenset({
    "subject", "answer", "counter_subject", "counter_subject_with_answer",
    "counter_subject_2", "subject_inverted", "silent",
})


def resolve_material(
    material: str,
    pair: GeneratedSubjectPair,
) -> tuple[list[int], list[Fraction], list[int], list[int] | None]:
    """Return (degrees, durations, pitch_levels, alteration) for the material.

    `alteration` is the per-note semitone colour (mined chromatics); None for a
    wholly-diatonic line (the CP-SAT path)."""
    assert material in VALID_MATERIALS, f"Unknown material: {material!r}"

    if material == "subject":
        return (
            list(pair.subject_degrees),
            list(pair.subject_durations),
            list(pair.subject_pitch_levels),
            _alt(pair.subject_alteration),
        )
    if material == "answer":
        return second_entry(pair)[0]
    if material == "counter_subject":
        return (
            list(pair.cs1_degrees),
            list(pair.cs1_durations),
            list(pair.cs1_pitch_levels),
            _alt(pair.cs1_alteration),
        )
    if material == "counter_subject_with_answer":
        # CS1 TRANSPORTED to sound against the ANSWER (the second entry): each note moved by the
        # answer's step for the subject note sounding at its onset, as an EXACT transposition with
        # its accidentals (#0436: Bach's answer and its countersubject move by exact fifths and
        # fourths; the former rule dropped the alteration). A pair whose second entry clashes even
        # transported is refused BEFORE it gets here -- at the sweep for a stage-D frame, and at
        # subject selection (subject_source_dcp_select) for a draw or a pin on an older one -- so
        # reaching this assert means a pair source skipped that gate, not a silent clash.
        assert pair.answer_clean, (
            "recipe uses counter_subject_with_answer but the pair is NOT answer_clean -- its "
            "transported CS1 carries a hard fault against the answer (stage D). Subject "
            "selection (subject_source_dcp_select._select_row) refuses such a pair for this "
            "exposition, drawn or pinned, so this pair came from a source that skipped that "
            "gate: route it through the selection gate, or use an exposition that sounds "
            "counter_subject against the subject entry"
        )
        return second_entry(pair)[1]
    if material == "counter_subject_2":
        # The second counter-subject -- the third voice's line under the
        # subject's third entry (three_voice_texture.md). Generated only for a
        # voice_count >= 3 pair; a recipe that names it for a two-voice brief
        # is a recipe error, not a silent drop.
        assert pair.cs2_degrees is not None, (
            "recipe uses counter_subject_2 but the pair has no second "
            "counter-subject (cs2 is generated only for voice_count >= 3)"
        )
        assert pair.cs2_durations is not None and pair.cs2_pitch_levels is not None
        return (
            list(pair.cs2_degrees),
            list(pair.cs2_durations),
            list(pair.cs2_pitch_levels),
            _alt(pair.cs2_alteration),
        )
    if material == "subject_inverted":
        # Inversion mirrors the intervals, so a stored semitone colour no longer
        # applies note-for-note; the inverted restatement is left diatonic.
        inverted: list[int] = _invert_degrees(degrees=pair.subject_degrees)
        return (
            inverted,
            list(pair.subject_durations),
            compute_pitch_levels(degrees=inverted),
            None,
        )
    # material == "silent"
    return ([], [], [], None)


def _alt(alteration: list[int] | None) -> list[int] | None:
    """Copy the alteration list (None stays None)."""
    return list(alteration) if alteration is not None else None


def _invert_degrees(degrees: list[int]) -> list[int]:
    """Mirror each degree around the first degree, wrapping to 1-7."""
    assert len(degrees) > 0, "Cannot invert empty degree sequence"
    pivot: int = degrees[0]
    result: list[int] = []
    for d in degrees:
        raw: int = 2 * pivot - d
        wrapped: int = ((raw - 1) % 7) + 1
        result.append(wrapped)
    return result
