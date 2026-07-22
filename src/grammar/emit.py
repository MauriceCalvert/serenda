"""Two-voice emission primitives for the ritornello renderers.

The texture-state machine's plumbing (bwv1054_grammar.md S7): voice 0 = RH,
voice 1 = LH; positions are diatonic (octave*7 + degree-1) in the SEGMENT's
local key; every emitted pitch is the natural position spelled against the
grid slot AT ITS OWN ONSET (_spell_chord_tone -- the sub-bar grid is why the
existing barline-sampling renderers are not reused). Explicit chromatics
(dim7 cascades, chromatic neighbours) go through emit_midi. Durations stay in
VALID_DURATIONS: nothing longer than a half; sustained bars are re-struck or
split (the writer coalesces equal adjacent pitches, L006).
"""

from dataclasses import dataclass
from fractions import Fraction

from common.domain import HarmonicGrid, HarmonicSlot, Note
from figuration._skeleton import PosMidi, _root_degree_in_frame, key_pos_midi
from figuration.figuration_chromatic import _spell_chord_tone
from grammar.plan_types import Segment
from theory.grid_harmony import slot_at

RH: int = 0
LH: int = 1
BAR: Fraction = Fraction(1)          # 4/4: one whole note per bar (fixed metre)
S16: Fraction = Fraction(1, 16)
S8: Fraction = Fraction(1, 8)
QUARTER: Fraction = Fraction(1, 4)
HALF: Fraction = Fraction(1, 2)
# Bach's own hands in the witness (bwv1054_genre.md S5).
RH_COMPASS: tuple[int, int] = (52, 86)   # E3..D6
LH_COMPASS: tuple[int, int] = (36, 67)   # C2..G4
# Register anchors: tutti spreads the hands (>= 2 octaves), solo lifts the LH.
RH_TUTTI_TARGET: int = 69
LH_TUTTI_TARGET: int = 45
RH_SOLO_TARGET: int = 72
LH_SOLO_TARGET: int = 52


@dataclass(frozen=True)
class Frame:
    """One segment's rendering context: its plan record, the movement grid,
    and the local-key position mapper."""

    seg: Segment
    grid: HarmonicGrid
    pos_midi: PosMidi


def frame_for(*, seg: Segment, grid: HarmonicGrid) -> Frame:
    return Frame(seg=seg, grid=grid, pos_midi=key_pos_midi(key=seg.local_key))


def bar_onset(*, frame: Frame, bar_index: int) -> Fraction:
    """Absolute onset of the segment's 0-based bar_index."""
    return (frame.seg.start_bar - 1 + bar_index) * BAR


def slot_of(*, frame: Frame, onset: Fraction) -> HarmonicSlot:
    return slot_at(grid=frame.grid, onset=onset)


def pos_of(*, degree: int, octave: int) -> int:
    assert 1 <= degree <= 7, f"degree {degree} outside [1, 7]"
    return octave * 7 + (degree - 1)


def root_pos(*, frame: Frame, slot: HarmonicSlot, target_midi: int,
             tie_high: bool = False) -> int:
    """The slot chord's root as a diatonic position nearest target_midi. On an
    exact equidistant tie between two octaves, `tie_high` picks the higher one;
    the default keeps the lower (the historical choice all approved keys were
    voiced against). `tie_high` is for anchors that must not drop a register
    below a high neighbour in the sharp keys, where the root can fall exactly
    between octaves of the target (#0153); it is a no-op wherever one octave is
    strictly nearer (so G, D and the like stay byte-identical)."""
    degree: int = _root_degree_in_frame(slot=slot, frame_key=frame.seg.local_key)
    best: int | None = None
    for octave in range(0, 9):
        p: int = pos_of(degree=degree, octave=octave)
        dp: int = abs(frame.pos_midi(p) - target_midi)
        db: int = abs(frame.pos_midi(best) - target_midi) if best is not None else -1
        if best is None or dp < db or (tie_high and dp == db):
            best = p
    assert best is not None, "no octave found for the slot root"
    return best


def chord_steps(*, frame: Frame, slot: HarmonicSlot, from_pos: int,
                count: int, step: int) -> tuple[int, ...]:
    """`count` chord-member positions walking from from_pos by `step`
    (+1/-1 = next member up/down). Members = naturals whose pc (or pc+1)
    is in the slot chord."""
    out: list[int] = []
    p: int = from_pos
    guard: int = 0
    while len(out) < count:
        assert guard < 64, "chord_steps found too few members (L011 guard)"
        m: int = frame.pos_midi(p)
        if m % 12 in slot.chord_pcs or (m + 1) % 12 in slot.chord_pcs:
            out.append(p)
        p += step
        guard += 1
    return tuple(out)


def octave_below(*, frame: Frame, pos: int, voice: int) -> int:
    """pos an octave down when it stays in the voice's compass, else pos
    unchanged (the octave-alternation figures degrade to repetition at the
    compass floor rather than asserting)."""
    lo, _hi = RH_COMPASS if voice == RH else LH_COMPASS
    return pos - 7 if frame.pos_midi(pos - 7) >= lo else pos


def emit(notes: list[Note], *, frame: Frame, voice: int, onset: Fraction,
         dur: Fraction, pos: int) -> None:
    """One natural-position note, chord-spelled against the slot at onset and
    re-seated inside the compass if the key transposition pushed it out."""
    slot: HarmonicSlot = slot_of(frame=frame, onset=onset)
    midi: int = _spell_chord_tone(natural_midi=frame.pos_midi(pos), slot=slot)
    midi = _seat_in_compass(midi=midi, slot=slot, voice=voice)
    emit_midi(notes, voice=voice, onset=onset, dur=dur, midi=midi,
              degree=pos % 7 + 1)


def _seat_in_compass(*, midi: int, slot: HarmonicSlot, voice: int) -> int:
    """Re-seat a chord tone the key transposition pushed past the compass onto
    the NEAREST chord tone inside the compass (finding #0153's "cap the peak
    member" option, not an octave fold): the figure keeps its place, so no
    unplayable leap opens against its neighbour, and the harmony is preserved
    (the seat is another member of the SAME chord). A note already in compass is
    returned unchanged, so a key that never overflows (G, D) is byte-identical.
    Deterministic (A005)."""
    lo, hi = RH_COMPASS if voice == RH else LH_COMPASS
    if lo <= midi <= hi:
        return midi
    ladder: range = range(hi, lo - 1, -1) if midi > hi else range(lo, hi + 1)
    seated: int | None = next(
        (p for p in ladder if p % 12 in slot.chord_pcs), None
    )
    assert seated is not None, (
        f"no chord tone of pcs {sorted(slot.chord_pcs)} fits the compass "
        f"[{lo}, {hi}] for voice {voice}; the chord cannot be seated"
    )
    return seated


def emit_midi(notes: list[Note], *, voice: int, onset: Fraction, dur: Fraction,
              midi: int, degree: int) -> None:
    """One explicit-pitch note (chromatic figuration path). Compass-asserted:
    natural-position figures are re-seated in `emit` before they reach here, so
    a compass breach at this guard is a real register bug (an un-seatable
    chromatic anchor), not a key transposition."""
    lo, hi = RH_COMPASS if voice == RH else LH_COMPASS
    assert lo <= midi <= hi, (
        f"voice {voice} pitch {midi} outside compass [{lo}, {hi}] at {onset}; "
        f"fix the cell's register anchor"
    )
    assert dur <= HALF, f"duration {dur} exceeds the half-note grid cap (L006)"
    notes.append(Note(pitch=midi, onset=onset, duration=dur, voice=voice,
                      degree=degree))
