"""Chord-tone ladder + pitch-class seat for a figure spun on absolute MIDI.

Re-homed from the fortspinnung tower (``figure.py``; design step 1,
fortspinnung_circle_of_fifths.md / finding 0162). The tower and the ``spun_thread`` renderer
that shared it are both gone (the renderer deleted 2026-09-15);
``realizer.realize_parallel_filter`` is the live consumer.

A figure rides these rungs so every note is a chord tone by construction -- the
reconciliation of a spun figure against strong-beat consonance. Pure, zero-import.
"""


def chord_tone_ladder(pcs: frozenset[int], anchor: int, half: int) -> list[int]:
    """The ascending MIDI notes within ``[anchor-half, anchor+half]`` whose pitch
    class is a chord tone of ``pcs`` -- the rungs the figure steps between."""
    return [m for m in range(anchor - half, anchor + half + 1) if m % 12 in pcs]


def nearest_index(ladder: list[int], anchor: int) -> int:
    """The ladder index nearest ``anchor``; ties resolve to the lower rung (an
    ascending scan with a strict improve). A free chord-tone seat -- the figure opens
    on the chord tone nearest its register anchor."""
    assert ladder, "empty ladder has no nearest rung"
    best: int = 0
    for k in range(1, len(ladder)):
        if abs(ladder[k] - anchor) < abs(ladder[best] - anchor):
            best = k
    return best


def seat_on_pc(ladder: list[int], seat_pc: int, target: int) -> int:
    """The ladder index of the pitch-class-``seat_pc`` rung nearest ``target`` (ties
    to the lower rung -- descent-friendly). ``target`` is the register anchor at a
    sequence seam, or the exact diatonic step below the previous seat inside a
    sequence, so a pinned stepwise line stays CONTINUOUS instead of wrapping at an
    octave boundary. Throws if ``seat_pc`` is not a chord tone of the ladder: a pin
    dissonant against its chord cannot ride the chord-tone ladder."""
    rungs: list[int] = [k for k, m in enumerate(ladder) if m % 12 == seat_pc]
    assert rungs, (
        f"pinned pitch class {seat_pc} is not a chord tone of "
        f"{sorted({m % 12 for m in ladder})} -- fix the seat/bass degree, or use a "
        f"held texture"
    )
    best: int = rungs[0]
    for k in rungs[1:]:
        if abs(ladder[k] - target) < abs(ladder[best] - target):
            best = k
    return best
