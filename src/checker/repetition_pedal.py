"""P1 -- the OPEN-STRING PEDAL partner of the literal-repeat HARD gate (D019; violin_prelude.md S11.8).

A bowed bariolage over an open string is a FIGURE, not a rut: BWV 1006/1 bars 16-28 and 66-78 re-strike
the open E5 / A4 on one fixed onset of every beat while another rank walks by step, and the hard gate's
literal-run scan (`repetition_scan.literal_runs(hard=True)`) calls both an error. So does it BWV 1007/1
bars 31-33 (the open A3) and BWV 1009/1 bars 45-47 (the open G2) on the cello. P1 exempts exactly that
class. A literal run is exempt when BOTH hold:

(a) some open string is the k-th onset, for ONE fixed k, of every beat lying WHOLLY inside the run (at
    least one such beat; a beat the run only grazes is not judged, because `literal_runs` can carry a copy
    one note onto the next passage), and the chain of beats carrying it at k, extended both ways, covers
    at least `min_bars` WHOLE bars;
(b) fewer than two whole bars lie inside the run: a run that holds two whole bars restates a BAR, which
    is D019's rut whatever string it rings (1006/1 bar 18 held for three bars is refused).

A beat is `onset // beat_length`, a bar `onset // bar_length` (same-unit coordinates, L028); a bar is
WHOLE in a stretch when every onset of it lies there. `min_bars` is the gate's own `_MIN_LOOP_BARS`,
passed in by `checker.repetition._voice_loops`, which imports this module (importing it here would close
the cycle). Measured over the violin family F3 and the cello control, P1 takes F3's `literal_repeat`
5 -> 3 and the cello's 10 -> 8, and nothing else: no pitch literal, no P2 (on today's corpus, committed as
`tests/analysis/checker_bowed_preludes_test.py`; V1 step 3 read F3 7 -> 5 before the 2026-09-23 rebuild,
whose 1005/4 source wrote its repeats out).

SCOPE is the caller's: the piece checker applies P1 to an unaccompanied bowed line only
(`piece_checker_repeat_runs.bowed_solo`), the population it was measured on.
"""
from fractions import Fraction

from common.domain import Note
from theory.metre import bar_length, beat_length

# (b): the whole bars a pedal run may hold is fewer than this. One bar is the pedal's own cycle; two
# whole bars inside one literal run is a bar stated again, D019's rut (violin_prelude.md S11.8).
_RESTATED_BARS: int = 2


def pedal_exempt(*, events: list[Note], run: tuple[int, int, int], metre: tuple[int, int],
                 open_strings: frozenset[int], min_bars: int) -> bool:
    """Whether the literal run `(start, end, period)` over the voice's ordered `events` is P1's open-string
    pedal (module docstring): (a) and (b) both hold."""
    start, end, _period = run
    beats: dict[int, list[int]] = _beats(events=events, metre=metre)
    judged: list[int] = [beat for beat in sorted(beats) if start <= beats[beat][0] and beats[beat][-1] < end]
    if not judged:
        return False
    if _whole_bars(events=events, metre=metre, covered=frozenset(range(start, end))) >= _RESTATED_BARS:
        return False
    return any(
        _whole_bars(events=events, metre=metre,
                    covered=_chain(beats=beats, events=events, judged=judged, rank=rank, pitch=pitch)) >= min_bars
        for rank, pitch in enumerate(events[index].pitch for index in beats[judged[0]])
        if pitch in open_strings
        and all(_carries(beats=beats, events=events, beat=beat, rank=rank, pitch=pitch) for beat in judged))


def _beats(*, events: list[Note], metre: tuple[int, int]) -> dict[int, list[int]]:
    """Each beat's event indices, in stream order."""
    length: Fraction = beat_length(metre=metre)
    found: dict[int, list[int]] = {}
    for index, note in enumerate(events):
        found.setdefault(note.onset // length, []).append(index)
    return found


def _carries(*, beats: dict[int, list[int]], events: list[Note], beat: int, rank: int, pitch: int) -> bool:
    """Whether `pitch` is the `rank`-th onset of `beat` (a beat with no onset carries nothing)."""
    members: list[int] = beats.get(beat, [])
    return len(members) > rank and events[members[rank]].pitch == pitch


def _chain(*, beats: dict[int, list[int]], events: list[Note], judged: list[int], rank: int,
           pitch: int) -> frozenset[int]:
    """The event indices of the chain of beats carrying `pitch` at `rank`, from the judged beats extended
    both ways while the next beat carries it too."""
    low, high = judged[0], judged[-1]
    while _carries(beats=beats, events=events, beat=low - 1, rank=rank, pitch=pitch):
        low -= 1
    while _carries(beats=beats, events=events, beat=high + 1, rank=rank, pitch=pitch):
        high += 1
    return frozenset(index for beat in range(low, high + 1) for index in beats.get(beat, []))


def _whole_bars(*, events: list[Note], metre: tuple[int, int], covered: frozenset[int]) -> int:
    """How many bars have EVERY onset inside `covered` (event indices)."""
    length: Fraction = bar_length(metre=metre)
    whole: dict[int, bool] = {}
    for index, note in enumerate(events):
        bar: int = note.onset // length
        whole[bar] = whole.get(bar, True) and index in covered
    return sum(whole.values())
