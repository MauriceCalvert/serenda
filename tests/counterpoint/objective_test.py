# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""The objective layer (design S11.9): solve_best ranks the unchanged legal set, and
the ranked front is music-shaped -- moving lines, no re-articulated walls -- where the
bare feasibility walk surfaced the drone corner. The audition failure is the fixture."""

from counterpoint.solve import enumerate_pairs, solve_best
from tests.counterpoint.support import make_frame


def _rearticulations(voice) -> int:
    """Attacked repeats of the sounding pitch (the 'wall of repeated notes')."""
    return sum(
        1 for i in range(1, len(voice.midis)) if voice.midis[i] == voice.midis[i - 1]
    )


def check_best_pair_moves_and_never_rearticulates() -> None:
    # On a free tonic frame a stepwise move always beats a repeat (the price plus the
    # forgone move reward), so the ranked front carries zero walls and real motion.
    pairs = solve_best(frame=make_frame(n_bars=1), limit=1)
    assert pairs, "a tonic 1-bar frame must solve"
    for voice in pairs[0].voices:
        assert _rearticulations(voice) == 0, (
            f"the best pair re-articulates: {voice.midis}"
        )
        assert len(set(voice.midis)) >= 4, (
            f"the best pair barely moves: {voice.midis}"
        )


def check_best_front_is_not_the_dfs_corner() -> None:
    # The feasibility walk's first solution is the drone corner (the S11.9 fixture);
    # the objective front must be different and must move more.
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
