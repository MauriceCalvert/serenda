# Duration convention: whole-note units.

"""The consecutive-similar-motion limit (a counterpoint rule the pair gate lacks).

The two canonic voices may move in the SAME direction for only so many attacks in a row.
Bach's octave canons hold similar motion to 18-28% overall, in SHORT runs (canonical.db
tMotion, measured 2026-09-02); an extended similar run is the parallel-motion weakness -- the
dux sequenced at the delay period, so the follower parallels it a third or a sixth away. The
pair gate forbids only parallel PERFECT intervals, so parallel thirds/sixths run unchecked;
this bounds them. Local and cheap: it reads only the seam's vertical events. Pure.
"""

from weave.weave_note import Placed


def _verticals(*, notes: list[Placed], va: int, vb: int) -> list[tuple[int, int]]:
    """The (pitch_a, pitch_b) sounding at each onset where both voices sound, in time order."""
    a = sorted((n for n in notes if n.voice == va), key=lambda n: n.onset)
    b = sorted((n for n in notes if n.voice == vb), key=lambda n: n.onset)
    onsets = sorted({n.onset for n in a} | {n.onset for n in b})
    out: list[tuple[int, int]] = []
    for at in onsets:
        pa = next((n.pitch for n in reversed(a) if n.onset <= at < n.off), None)
        pb = next((n.pitch for n in reversed(b) if n.onset <= at < n.off), None)
        if pa is not None and pb is not None:
            out.append((pa, pb))
    return out


def longest_similar_run(*, notes: list[Placed], va: int, vb: int) -> int:
    """The longest run of consecutive SIMILAR motions (both voices moving the same way) between
    voices `va` and `vb` over `notes` -- counted in moves (a run of 3 spans 4 verticals)."""
    verts = _verticals(notes=notes, va=va, vb=vb)
    best = run = 0
    for (pa0, pb0), (pa, pb) in zip(verts, verts[1:]):
        da, db = pa - pa0, pb - pb0
        if da != 0 and db != 0 and (da > 0) == (db > 0):
            run += 1
            best = max(best, run)
        else:
            run = 0
    return best
