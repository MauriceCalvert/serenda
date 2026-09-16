"""Diatonic degree arithmetic and pitch-level helpers."""


def wrap_degree(d: int) -> int:
    """Wrap a raw degree value into [1, 7]."""
    return ((d - 1) % 7) + 1


def degree_distance(d1: int, d2: int) -> int:
    """Signed shortest distance from d1 to d2 on the degree circle [1, 7]."""
    raw: int = d2 - d1
    if raw > 3:
        return raw - 7
    if raw < -3:
        return raw + 7
    return raw


def compute_pitch_levels(
    degrees: list[int] | tuple[int, ...],
) -> list[int]:
    """Cumulative diatonic pitch level from a degree sequence. pl[0] = 0."""
    pls: list[int] = [0]
    for d1, d2 in zip(degrees, degrees[1:]):
        pls.append(pls[-1] + degree_distance(d1=d1, d2=d2))
    return pls


def melodic_inversion(
    degrees: list[int] | tuple[int, ...],
    pitch_levels: list[int] | tuple[int, ...],
    opening_degree: int,
) -> tuple[list[int], list[int]]:
    """Melodic (contour) inversion of a realised line around its FIRST note.

    Every diatonic interval measured from the head is reflected: a rising third
    becomes a falling third, an octave up an octave down. The head note is the
    pivot (pl[0] = 0 stays 0), so the inverted line opens on the same degree and
    octave as the subject -- it is heard as the subject "upside down". Ported from
    andante/motifs/writers.py ``invert_degrees`` (pivot = degrees[0]).

    serenda represents an absolute pitch as (degree 1-7, pitch_level), where the
    diatonic position is ``opening_octave*7 + (opening_degree-1) + pitch_level``
    (theory.harmony_scale.degrees_to_midi_with_octave). Reflecting the contour is
    exactly negating each pitch level; the wrapped degree follows from the negated
    level so the returned (degree, pitch_level) pair stays consistent for the MIDI
    realiser. The levels MUST be the line's OWN explicit levels: they cannot be
    reconstructed from the degrees alone (compute_pitch_levels takes the shortest
    diatonic path and would flip every leap of a fifth or wider).
    """
    assert len(degrees) == len(pitch_levels), (
        f"degrees ({len(degrees)}) and pitch_levels ({len(pitch_levels)}) length mismatch"
    )
    assert len(degrees) > 0, "an empty line has no inversion"
    assert pitch_levels[0] == 0, (
        f"pitch_levels[0] must be 0 (the head is the inversion pivot), got "
        f"{pitch_levels[0]}"
    )
    head_deg0: int = (opening_degree - 1) % 7   # 0-based degree of the pivot note
    inv_pitch_levels: list[int] = [-pl for pl in pitch_levels]
    # abs_pos of the inverted note is base_pos - pl, so its wrapped degree is
    # ((base_pos - pl) % 7) + 1; base_pos % 7 == head_deg0.
    inv_degrees: list[int] = [((head_deg0 - pl) % 7) + 1 for pl in pitch_levels]
    return inv_degrees, inv_pitch_levels


def answer_pitch_levels(
    subject_degrees: list[int] | tuple[int, ...],
    answer_degrees: list[int] | tuple[int, ...],
    subject_pitch_levels: list[int] | tuple[int, ...],
) -> list[int]:
    """The answer restates the subject's CONTOUR; its pitch levels come
    from the subject's, each note moved by the diatonic step the answer
    transposes it by. Reconstructing them from degrees alone (compute_pitch_levels)
    takes the shortest diatonic path per move and flips every leap of a
    fifth or wider into its inversion -- an octave answer then drifts
    octaves away from the subject's shape. Falls back to reconstruction
    only when the answer's note count differs (modulating real answers).

    Single source of truth for the answer's realised contour (#0056):
    the second entry (counterpoint.answer_transposition.second_entry, read by the
    exposition's material and the answer-clean gate) and the
    subject generator (which couples the cs1 solve against the answer as
    double counterpoint) both derive it here."""
    if len(answer_degrees) != len(subject_degrees):
        return compute_pitch_levels(degrees=answer_degrees)
    # The step is the UPWARD transposition in [0, 6] -- exactly the representation
    # counterpoint.answer.answer_steps issues (a fifth 4, a fourth 3, the octave 0) and
    # transport_line applies to the countersubject (pl + step - step0), so the answer
    # and the countersubject transported against it share one contour. The former
    # nearest wrap into [-3, 3] turned every fifth into a fourth DOWN while a fourth
    # stayed up, so a tonal answer, which mixes the two, jumped an octave wherever its
    # step changed (#0436).
    pls: list[int] = []
    for s_deg, a_deg, s_pl in zip(
        subject_degrees, answer_degrees, subject_pitch_levels,
    ):
        step: int = (a_deg - s_deg) % 7  # lawcheck: L028 diatonic transposition wrap (an identity)
        pls.append(s_pl + step)
    # Normalise to the pair convention pl[0] = 0 (#0016): a FIFTH answer
    # shifts every pl uniformly (+4), which the octave-anchored writers
    # reject -- they anchor the OPENING note and expect relative levels.
    # Octave answers have delta 0 throughout, so the invention path is
    # untouched.
    return [p - pls[0] for p in pls]
