"""Plan one reachable chromatic summit octave across an entire pedal gather."""

from collections.abc import Iterable

from common.constants import CHROMATIC_RAISE_SEMITONES, DIATONIC_DEGREE_COUNT
from common.constants_piece import PIECE_OCTAVE_SEMITONES
from common.domain import HarmonicSlot, Instrument
from common.domain_gather import GatherBarSeat
from realizer.realize_broken_chord import arpeggio_floor_lift, arpeggio_span_rungs, arpeggio_summit_offset
from realizer.realize_ladder import chord_tone_midi, rungs_per_octave
from register.seat_window import ceiling_for_slot
from register.skeleton import key_pos_midi, octave_seats, root_degree_in_frame, voice_base_fits, voice_base_pos

_MIN_ARCH_RUNGS = 4  # four rungs allow both skipped turns without an immediate oscillation
_THIRD_FROM_ROOT = 2


def _native_top(*, slot: HarmonicSlot, key: str, instrument: Instrument, target: int, headroom: int) -> int | None:
    floor = instrument.sounding_low - arpeggio_floor_lift(slot=slot, frame_key=key)
    roof = ceiling_for_slot(slot=slot, high=instrument.sounding_high, headroom=headroom)
    reach = arpeggio_summit_offset(slot=slot)
    if not voice_base_fits(slot=slot, frame_key=key, max_offset=reach, inst_low=floor, inst_high=roof):
        return None
    base = voice_base_pos(slot=slot, frame_key=key, target_midi=target, max_offset=reach, inst_low=floor, inst_high=roof)
    top = arpeggio_span_rungs(slot, include_root=True) - 1
    return chord_tone_midi(base_pos=base, rung=top, slot=slot, pos_midi=key_pos_midi(key), include_root=True)[0]


def _admits_pitch(*, pitch: int, slot: HarmonicSlot, instrument: Instrument) -> bool:
    raised = pitch % PIECE_OCTAVE_SEMITONES in slot.raised_natural_pcs  # lawcheck: L028 pitch-class identity
    return instrument.in_range(pitch=pitch) and (not raised or instrument.in_range(pitch=pitch + CHROMATIC_RAISE_SEMITONES))


def _ladders(*, slot: HarmonicSlot, key: str, instrument: Instrument, final: bool) -> Iterable[tuple[int, GatherBarSeat]]:
    degree = root_degree_in_frame(slot=slot, frame_key=key)
    midi = key_pos_midi(key)
    width = arpeggio_span_rungs(slot, include_root=True)
    cycle = rungs_per_octave(slot=slot, include_root=True)
    for octave, _ in octave_seats(degree, key, 0, 0, instrument.sounding_high):
        base = octave * DIATONIC_DEGREE_COUNT + degree - 1
        for start in range(cycle):
            for count in range(width, _MIN_ARCH_RUNGS - 1, -1):
                tones = [chord_tone_midi(base_pos=base, rung=rung, slot=slot, pos_midi=midi, include_root=True)
                         for rung in range(start, start + count)]
                summit, position = tones[-1]
                _, native_top = chord_tone_midi(base_pos=base, rung=width - 1, slot=slot, pos_midi=midi, include_root=True)
                if (position - native_top) % DIATONIC_DEGREE_COUNT:  # lawcheck: L028 same summit member in another octave
                    continue
                if not all(_admits_pitch(pitch=pitch, slot=slot, instrument=instrument) for pitch, _ in tones):
                    continue
                landing = next((i for i, (_, pos) in enumerate(tones)
                                if (pos - base) % DIATONIC_DEGREE_COUNT == _THIRD_FROM_ROOT), None)  # lawcheck: L028 chord-member identity
                if landing is not None and (not final or landing <= count - 3):
                    yield summit, GatherBarSeat(base=base, start=start, count=count, land=landing)


def _best_by_summit(*, slot: HarmonicSlot, key: str, instrument: Instrument, target: int,
                    final: bool) -> dict[int, GatherBarSeat]:
    midi = key_pos_midi(key)

    def rank(seat: GatherBarSeat) -> tuple[int, bool, int, int]:
        return -seat.count, seat.start != 0, abs(midi(seat.base) - target), seat.base

    best: dict[int, GatherBarSeat] = {}
    for summit, seat in _ladders(slot=slot, key=key, instrument=instrument, final=final):
        if summit not in best or rank(seat) < rank(best[summit]):
            best[summit] = seat
    return best


def gather_bar_seats(*, slots: tuple[HarmonicSlot, ...], key: str, instrument: Instrument,
                     target: int, headroom: int) -> tuple[GatherBarSeat, ...]:
    """Keep the native sounding arc if reachable, otherwise pick its widest common octave."""
    summit_classes = tuple(chord_tone_midi(
        base_pos=root_degree_in_frame(slot=slot, frame_key=key) - 1,
        rung=arpeggio_span_rungs(slot, include_root=True) - 1, slot=slot,
        pos_midi=key_pos_midi(key), include_root=True)[0] % PIECE_OCTAVE_SEMITONES
        for slot in slots)  # lawcheck: L028 summit pitch-class identity
    distances = tuple((summit_classes[-1] - pc) % PIECE_OCTAVE_SEMITONES for pc in summit_classes)  # lawcheck: L028 sounding summit step
    native = tuple(_native_top(slot=slot, key=key, instrument=instrument, target=target, headroom=headroom)
                   for slot in slots)
    if native[-1] is not None and all(top == native[-1] - step for top, step in zip(native, distances, strict=True)):
        return ()
    tables = [_best_by_summit(slot=slot, key=key, instrument=instrument, target=target, final=i == len(slots) - 1)
              for i, slot in enumerate(slots)]
    admitted = [tuple(table[apex - step] for table, step in zip(tables, distances, strict=True))
                for apex in tables[-1] if all(apex - step in table for table, step in zip(tables, distances, strict=True))]
    assert admitted, (
        f"The complete chromatic gather in {key} has no shared summit octave for {instrument.name} "
        f"[{instrument.sounding_low}, {instrument.sounding_high}].")
    return min(admitted, key=lambda seats: (-sum(seat.count for seat in seats),
                                           sum(abs(key_pos_midi(key)(seat.base) - target) for seat in seats)))
