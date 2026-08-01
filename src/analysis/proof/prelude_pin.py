"""Bach's opening pinned into the engine -- the divergence study's prelude rung.

Exactly two things are pinned from one corpus movement, and nothing else is:

  * the invariant CELL -- the opening figure as signed diatonic intervals plus its
    coupled rhythm, handed to `prelude_arch` through the `GestureVocab` port so every
    HEAD/SPIN chord spins BACH's figure instead of a drawn one;
  * the literal first N BARS, spliced over whatever the engine opened with.

Everything after those bars is the engine's own decision, and that is what the study
reads. The splice is honest about its one gap: nothing carries the pitches at the end
of the pinned bars into the engine's first generated bar, so the join is a SEAM, not a
voice-leading. Closing it needs a continuation mode, which does not exist anywhere in
driver, planner or any model -- so the seam is a known artefact to read past, never
evidence about the engine's decisions.
"""
from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from fractions import Fraction

from analysis.io.canonical_grid import MovementGrid, movement_grid
from analysis.io.canonical_stream import raw_streams
from analysis.io.ornament_collapse import SignedNote, collapse_stream
from common.domain import Note
from theory.gestures import GestureSeed
from theory.harmony_scale import MAJOR_SCALE_ST, MINOR_SCALE_ST, parse_key

# The engine numbers voices from 0 with 0 the UPPER line. The corpus's two actuators are
# mapped onto that by mean pitch, never by `tActuator.ordinal` -- that is MIDI order and
# explicitly NOT register (canonical entity model E5/E6).
_UPPER_VOICE: int = 0
_LOWER_VOICE: int = 1

# A pinned note states no degree and no local key: neither is a corpus fact. The same
# placeholder `analysis.proof.corpus_check` uses, for the same reason -- stating it here
# is cheaper than a reader inferring a degree from it.
_NO_DEGREE: int = 1


@dataclass(frozen=True)
class PinnedVocab:
    """A `GestureVocab` serving exactly ONE seed: the pinned Bach figure.

    The same port `choose_head` already takes and `FakeGestureVocab` already implements
    (melody_head.py) -- a parameter with a production default, never a global. A
    vocabulary of one leaves `choose_head`'s mode-congruence filter nothing to choose
    between, so the draw is deterministic whatever seed the brief carries. That is the
    point: the cell is PINNED, not drawn.
    """

    seed: GestureSeed

    def head_seeds(self, composers: tuple[str, ...]) -> list[GestureSeed]:
        """The pinned seed, whatever composers are asked for -- the pin is the whole
        vocabulary, exactly as `FakeGestureVocab` ignores the argument."""
        return [self.seed]


def diatonic_position(*, pitch: int, root_pc: int, scale: tuple[int, ...]) -> int:
    """The pitch's diatonic position in the key, asserting it IS in the scale.

    A chromatic note has no diatonic position, and a cell must never silently absorb
    one: BWV 847's bar 2 carries an E natural, and a cell derived through it would
    encode a passing chromaticism as a scale step and then spin that error through
    every phase of the piece. Positions are absolute (measured from the tonic across
    octaves), so their DIFFERENCES are the signed diatonic intervals a cell wants.
    """
    octave, step = divmod(pitch - root_pc, 12)
    assert step in scale, (
        f"pitch {pitch} is chromatic in this key (semitone {step} above the tonic is "
        f"not in {scale}), so it has no diatonic position and no cell may be derived "
        f"through it. Pin a diatonic stretch of the opening.")
    return octave * 7 + scale.index(step)


def pin_cell(*, pitches: list[int], durations: list[Fraction], key: str,
             name: str) -> GestureSeed:
    """The opening figure as a `GestureSeed`: signed diatonic intervals + its rhythm.

    `minor_affinity` is left None deliberately. The seed is pinned rather than chosen,
    so it must survive `choose_head`'s mode-congruence filter whatever mode the brief
    resolves to -- a habitat preference on a vocabulary of one could only ever reject
    the very thing the caller asked to pin.
    """
    root_pc, mode = parse_key(key)
    scale: tuple[int, ...] = MINOR_SCALE_ST if mode == "minor" else MAJOR_SCALE_ST
    positions: list[int] = [
        diatonic_position(pitch=p, root_pc=root_pc, scale=scale) for p in pitches]
    intervals: tuple[int, ...] = tuple(
        positions[i + 1] - positions[i] for i in range(len(positions) - 1))
    assert len(durations) == len(intervals) + 1, (
        f"a cell couples one duration to each NOTE: {len(pitches)} pitches give "
        f"{len(intervals)} intervals and need {len(intervals) + 1} durations, got "
        f"{len(durations)}")
    return GestureSeed(name=name, intervals=intervals, durations=tuple(durations))


def opening(conn: sqlite3.Connection, movement_id: int, *, bars: int,
            ) -> tuple[list[Note], tuple[int, int]]:
    """The movement's first `bars` SOUNDING bars as engine notes, rebased to onset 0.

    Rebased on the first sounding onset rather than on the grid origin, because 541 of
    the corpus's metred movements carry a MIDI count-in bar their origin does not skip
    (#0242) -- anchoring on the origin would pin a bar of silence.

    The ornament collapse (#0235) runs on the WINDOW, not the movement: a group the
    collapse cannot name (#0237) matters here only if it falls in the bars being
    pinned. BWV 847's coda holds five such groups around bar 35, and refusing the
    whole movement for them would reject an opening that collapses perfectly well.
    Slicing before collapsing also makes a group straddling the window edge a refusal,
    which is correct -- half an ornament is exactly what must not be pinned.
    """
    grid: MovementGrid = movement_grid(conn, movement_id)
    assert len(grid.metre.segments) == 1, (
        f"movement {movement_id} changes metre; pin a single-metre movement")
    segment = grid.metre.segments[0]
    metre: tuple[int, int] = (segment.num, segment.den)
    streams: dict[int, list[SignedNote]] = raw_streams(conn, movement_id, grid=grid)
    assert len(streams) == 2, (
        f"movement {movement_id} has {len(streams)} actuators; the pin is a two-voice "
        f"texture, so pin a two-actuator movement")
    by_register: list[int] = sorted(
        streams, key=lambda a: sum(n.pitch for n in streams[a]) / len(streams[a]))
    voice_of: dict[int, int] = {
        by_register[0]: _LOWER_VOICE, by_register[1]: _UPPER_VOICE}
    first: Fraction = min(n.onset for s in streams.values() for n in s)
    end: Fraction = first + bars * Fraction(metre[0], metre[1])
    notes: list[Note] = []
    for actuator, stream in streams.items():
        window: list[SignedNote] = [n for n in stream if first <= n.onset < end]
        signed, refused = collapse_stream(notes=window, metre=metre)
        assert not refused, (
            f"movement {movement_id} actuator {actuator}: the bars being pinned hold "
            f"ornament groups the collapse cannot name ({'; '.join(refused)}) -- "
            f"pinning them would pin notes nothing has spoken for (#0237).")
        notes.extend(
            Note(pitch=n.pitch, onset=n.onset - first, duration=n.duration,
                 voice=voice_of[actuator], degree=_NO_DEGREE, ornament=n.ornament)
            for n in signed)
    assert notes, f"movement {movement_id}: no notes in its first {bars} bars"
    return sorted(notes, key=lambda n: (n.onset, -n.pitch)), metre


def splice(*, engine: list[Note], pinned: list[Note], bars: int,
           metre: tuple[int, int]) -> list[Note]:
    """Bach's bars over the engine's opening, the engine's own first bars discarded.

    A pinned note is never merged with an engine note at the same onset: the pinned
    bars replace those bars entirely, so what sounds there is Bach and nothing else.
    """
    until: Fraction = bars * Fraction(metre[0], metre[1])
    kept: list[Note] = [n for n in engine if n.onset >= until]
    return sorted(pinned + kept, key=lambda n: (n.onset, n.voice))
