"""Sequence RUNS with their step and their length -- the search under `detect_seq`.

The DETECT pass reads the bar-initial harmonic root off the decorated `harm` labels and
finds maximal runs of adjacent bars whose folded diatonic root step is constant. That search
lives here, with the run kept WHOLE and its floor a PARAMETER, because two facts it computes
were thrown away by the flat bar list it used to return: the run's extent (a reader of the
list cannot tell one 6-bar run from two 3-bar ones) and the STEP -- the interval W6's
sequence panel needs, and the reason a 2-bar sequence is invisible to every measurement this
campaign makes (item 5: the detector's floor is three, so Bach's shortest sequences cannot
be counted).

`detect_seq` keeps the floor and the flat-list shape its callers expect and delegates the
search here, so there is ONE search (A007) and the parameterised call at `min_bars=3` is the
same walk by construction.

The floor is a DESIGN BOUND, not a threshold: two bars of constant root motion is a
progression, three is the least that states a pattern and repeats it. It does not move for
the composer; this lets a MEASUREMENT look below it.
"""
from __future__ import annotations

from analysis.device.decorated_read import DecoratedPiece
from analysis.device.device_labels import _DEGREE

# The inverse of the decorator's degree table: a `harm` degree token -> its semitones above
# the tonic. PUBLIC and read back by every detector that parses a `harm` label
# (`detect_modulate` imports it through `detect_seq`), so the inversion exists once rather
# than once per reader (L002). It sits here rather than beside `_DEGREE` because
# `device_labels` is already over the M008 statement cap.
DEGREE_SEMI: dict[str, int] = {token: pc for pc, token in _DEGREE.items()}
# semitone-from-tonic -> diatonic scale-degree index 0..6 (accidentals fold to their step)
_DIA: dict[int, int] = {0: 0, 1: 1, 2: 1, 3: 2, 4: 2, 5: 3, 6: 3, 7: 4, 8: 5, 9: 5, 10: 6, 11: 6}
# Descending-fifths circle (root up a 4th, step +3), descending step (-1) or third (-2).
DOWN_STEPS: frozenset[int] = frozenset({3, -1, -2})
# Below two bars there is no pair of bars to take a step between.
_MIN_POSSIBLE_BARS: int = 2


def dia_root(piece: DecoratedPiece, bar: int) -> "int | None":
    """The diatonic index (0..6) of a bar's first-half harmonic root, or None if unknown."""
    if bar not in piece.harm:
        return None
    semi = DEGREE_SEMI.get(piece.harm[bar][0].split(":")[0])
    return _DIA[semi] if semi is not None else None


def norm_step(step: int) -> int:
    """A mod-7 diatonic step folded to the short direction [-3, 3]."""
    step %= 7
    return step - 7 if step > 3 else step


def pair_step(piece: DecoratedPiece, body: list, i: int) -> "int | None":
    """The diatonic step from body[i] to body[i+1] if both roots are known and bars adjacent."""
    if i + 1 >= len(body) or body[i + 1] != body[i] + 1:
        return None
    ra, rb = dia_root(piece, body[i]), dia_root(piece, body[i + 1])
    if ra is None or rb is None:
        return None
    step = norm_step(rb - ra)
    return step or None


def sequence_runs(piece: DecoratedPiece, body: list,
                  *, min_bars: int) -> dict[str, list[tuple[int, int, int]]]:
    """`{direction: [(first_bar, length, step), ...]}` for the runs of at least *min_bars*."""
    assert min_bars >= _MIN_POSSIBLE_BARS, (
        f"a sequence run needs at least {_MIN_POSSIBLE_BARS} bars to have a step at all, "
        f"got min_bars={min_bars}")
    runs: dict[str, list[tuple[int, int, int]]] = {"D.sequence.down": [], "D.sequence.up": []}
    i: int = 0
    while i < len(body) - 1:
        step = pair_step(piece, body, i)
        j: int = i
        while (step and j + 1 < len(body) and body[j + 1] == body[j] + 1
               and pair_step(piece, body, j) == step):
            j += 1
        if step and (j - i + 1) >= min_bars:
            name = "D.sequence.down" if step in DOWN_STEPS else "D.sequence.up"
            runs[name].append((body[i], j - i + 1, step))
        i = j + 1 if j > i else i + 1
    return runs


def flat_runs(runs: dict[str, list[tuple[int, int, int]]]) -> tuple[tuple[int, int, int], ...]:
    """Every direction's runs in one tuple, in bar order -- what a caller asking only
    "is this bar inside a sequence?" needs."""
    return tuple(sorted(run for direction in runs for run in runs[direction]))
