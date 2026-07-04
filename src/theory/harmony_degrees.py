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


def answer_pitch_levels(
    subject_degrees: list[int] | tuple[int, ...],
    answer_degrees: list[int] | tuple[int, ...],
    subject_pitch_levels: list[int] | tuple[int, ...],
) -> list[int]:
    """The answer restates the subject's CONTOUR; its pitch levels come
    from the subject's, adjusted by the per-note degree delta of tonal
    mutations. Reconstructing them from degrees alone (compute_pitch_levels)
    takes the shortest diatonic path per move and flips every leap of a
    fifth or wider into its inversion -- an octave answer then drifts
    octaves away from the subject's shape. Falls back to reconstruction
    only when the answer's note count differs (modulating real answers).

    Single source of truth for the answer's realised contour (#0056):
    the exordium recipe (exordium_recipe._answer_pitch_levels) and the
    subject generator (which couples the cs1 solve against the answer as
    double counterpoint) both derive it here."""
    if len(answer_degrees) != len(subject_degrees):
        return compute_pitch_levels(degrees=answer_degrees)
    pls: list[int] = []
    for s_deg, a_deg, s_pl in zip(
        subject_degrees, answer_degrees, subject_pitch_levels,
    ):
        delta: int = ((a_deg - s_deg + 3) % 7) - 3
        pls.append(s_pl + delta)
    # Normalise to the pair convention pl[0] = 0 (#0016): a FIFTH answer
    # shifts every pl uniformly (-3), which the octave-anchored writers
    # reject -- they anchor the OPENING note and expect relative levels.
    # Octave answers have delta 0 throughout, so the invention path is
    # untouched.
    return [p - pls[0] for p in pls]
