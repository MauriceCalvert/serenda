# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""The rest pass's clip judged on its WINDOW (docs/Tier3_Design/fortspinnung/design_fortspinnung.md S8.13.20 C3): the
hard faults a breath's clip can change, read without a whole-piece ``check_piece``. Two reads, the same for the
standing surface and the trial:

- ``parallel_perfect`` on the WHOLE STREAMS of every pair holding the clipped voice, by the checker's own at-source
  predicate (``find_pair_parallels``, L017: identical to what ``check_piece`` reports for the pair). D013 pairs a
  voice pair's CONSECUTIVE simultaneities however far apart, so a clip that opens a rest can re-link the pair's last
  common moment bars back with the next one -- no window bounds that.
- the five other hard kinds by ``check_piece`` over the WINDOW (``clip_window``): the clipped voice entire
  (``literal_repeat`` reads three copies of a cell in one voice), every other part's note sounding within
  ``_REACH_BARS`` bars either side of the clipped NOTE'S SPAN (its onset to its unclipped end), and each such note's
  contiguous predecessor and successor in its own stream, whatever their distance (the neighbour-reading kinds); its
  own ``parallel_perfect`` discarded for the read above.

Every windowed kind's reach lies inside the window (S8.13.20 C3 states each), and a truncation artefact at the window's
edge is the same in the standing read and the trial and cancels, so ``clip_faults(trial) - clip_faults(standing)`` is
the whole-surface difference. A pair of two other voices is untouched by the clip and is never read.
"""
from fractions import Fraction

from checker.piece_checker_parallels import find_pair_parallels
from common.domain import Note
from weave.weave_gate import Band, fault_keys

_PARALLEL: str = "parallel_perfect"
_REACH_BARS: int = 2


def clip_window(notes: list[Note], voice: int, span: tuple[Fraction, Fraction], bar: Fraction) -> list[Note]:
    """*notes* (in their order) the clipped note's window (module docstring); *span* its onset and unclipped end."""
    lo, hi = span[0] - _REACH_BARS * bar, span[1] + _REACH_BARS * bar
    streams: dict[int, list[int]] = {}
    for i, n in enumerate(notes):
        streams.setdefault(n.voice, []).append(i)
    keep: set[int] = set(streams.get(voice, []))
    for v, stream in streams.items():
        if v == voice:
            continue
        ordered: list[int] = sorted(stream, key=lambda i: notes[i].onset)
        for j, i in enumerate(ordered):
            if notes[i].onset < hi and notes[i].onset + notes[i].duration > lo:
                keep.update(ordered[max(0, j - 1):j + 2])
    return [notes[i] for i in sorted(keep)]


def clip_faults(*, notes: list[Note], voice: int, span: tuple[Fraction, Fraction], metre: tuple[int, int],
                compass: dict[int, Band]) -> frozenset[tuple]:
    """The hard faults a clip of *voice*'s note over *span* can change, keyed as ``weave_gate.fault_keys`` keys them
    (module docstring)."""
    assert any(n.voice == voice for n in notes), f"the rest pass clips a note of voice {voice}, which sounds nothing"
    window: list[Note] = clip_window(notes, voice, span, Fraction(metre[0], metre[1]))
    out: set[tuple] = {k for k in fault_keys(notes=window, metre=metre, compass=compass) if k[0] != _PARALLEL}
    for other in sorted({n.voice for n in notes} - {voice}):
        va, vb = min(voice, other), max(voice, other)
        found = find_pair_parallels([n for n in notes if n.voice == va], [n for n in notes if n.voice == vb], va, vb)
        out |= {(f.kind, f.onset, tuple(f.voices)) for f in found}
    return frozenset(out)
