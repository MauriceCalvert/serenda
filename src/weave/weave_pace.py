"""A part's PACE on the weave (stage O.1b, output/nvoice_parts/o/design.md S11): which notes of a line a paced
part sounds, and for how long. `weave_place.realize_line` seats what this returns; the pace itself is the
formation's (`WeaveComplex.pace_for`)."""
from fractions import Fraction

from weave.weave_line import WeaveLine


def paced_notes(*, line: WeaveLine, pace: Fraction | None, drop_head: int, drop_tail: int,
                ) -> list[tuple[int, Fraction, Fraction]]:
    """The (note index, line-local onset, inter-onset) of every note ``line`` SOUNDS between its dropped ends.
    Unpaced: every note, its own duration. Paced (stage O.1b, the organ pedal): the grid is LINE-LOCAL -- the first
    sounding note is always kept, then each note whose local onset lies on a multiple of ``pace`` -- and a kept note
    holds until the next kept one (the last until the window's end), absorbing the notes between: the line's own
    skeleton, never an empty line, its first note unchanged. A window the drops leave empty sounds nothing."""
    n: int = len(line.degrees)
    assert drop_head >= 0 and drop_tail >= 0, (drop_head, drop_tail)
    assert pace is None or pace > 0, f"a pace is a positive length, got {pace}"
    if drop_head >= n - drop_tail:
        return []      # every note rested off (a breathing statement wholly dropped): its time stays silent
    starts: list[Fraction] = []
    local: Fraction = Fraction(0)
    for d in line.durations:
        starts.append(local)
        local += d
    window: range = range(drop_head, n - drop_tail)
    end: Fraction = starts[window[-1]] + line.durations[window[-1]]
    kept: list[int] = [i for i in window if i == window[0] or pace is None or starts[i] % pace == 0]
    nexts: list[Fraction] = [starts[k] for k in kept[1:]] + [end]
    return [(k, starts[k], (line.durations[k] if pace is None else nxt - starts[k])) for k, nxt in zip(kept, nexts)]
