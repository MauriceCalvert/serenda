# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""THE objective layer (design S11.12): solve_best ranks the unchanged legal set and the
ranked front is music-shaped. The per-attack objective profiles the voices, so the SUBJECT
(voice 0, soprano profile) moves and never re-articulates a wall; the countersubject's bass
profile (repeats un-priced, leaps == steps) is an ear-gated tendency, not a unit invariant, so
it is validated by the A/B render, not asserted here. Feasibility is objective-independent: the
front is the unchanged legal set, so it out-moves the bare DFS drone corner (the S11.9 fixture)
and the distinctness cut separates successive solutions."""

from counterpoint.solve import enumerate_pairs, solve_best
from tests.counterpoint.support import make_frame


def _rearticulations(voice) -> int:
    """Attacked repeats of the sounding pitch (the 'wall of repeated notes')."""
    return sum(1 for i in range(1, len(voice.midis)) if voice.midis[i] == voice.midis[i - 1])


def check_subject_moves_and_never_rearticulates() -> None:
    # On a free tonic frame a stepwise move always beats a repeat under the SOPRANO profile
    # (the price plus the forgone move reward), so the subject carries zero walls and real
    # motion. The bass CS may repeat (un-priced) -- an ear-gated tendency, not asserted here.
    pairs = solve_best(frame=make_frame(n_bars=1), limit=1)
    assert pairs, "a tonic 1-bar frame must solve"
    subject = pairs[0].voices[0]
    assert _rearticulations(subject) == 0, f"the subject re-articulates: {subject.midis}"
    assert len(set(subject.midis)) >= 4, f"the subject barely moves: {subject.midis}"


def check_front_is_not_the_dfs_corner() -> None:
    # The feasibility walk's first solution is the drone corner (the S11.9 fixture); the
    # objective front must move more.
    frame = make_frame(n_bars=1)
    corner = enumerate_pairs(frame=frame, limit=1)[0]
    best = solve_best(frame=frame, limit=1)[0]
    corner_moves = sum(len(set(v.midis)) for v in corner.voices)
    best_moves = sum(len(set(v.midis)) for v in best.voices)
    assert best_moves > corner_moves, (
        f"objective front ({best_moves} distinct pitches) does not out-move the "
        f"DFS corner ({corner_moves})"
    )


def check_solve_best_yields_distinct_pairs() -> None:
    pairs = solve_best(frame=make_frame(n_bars=1), limit=3)
    assert len(pairs) == 3
    surfaces = {
        (tuple(p.voices[0].midis), tuple(p.voices[1].midis),
         tuple(p.voices[0].onsets), tuple(p.voices[1].onsets))
        for p in pairs
    }
    assert len(surfaces) == 3, "the distinctness cut failed to separate solutions"
