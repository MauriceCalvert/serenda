"""The two repairs a split cello-suite movement may carry over its raw source events (#0474).

Both edit what the SOURCE says, so both are named in `cello_suite_split.yaml`, validated here,
and written into the split file's provenance text.

A **seam** moves every event at or after a repeated section's entry tick by a measured shift,
putting that entry back on the previous section's bar grid. Measured over all six suites: the
two copies of every section are onset for onset identical (16/16 pairs, front- and back-aligned,
equal onset counts), so there is no first- or second-time ending anywhere in these dances; and
no copy holds an onset past its own last bar line, so the whole drift sits in the silent gap at
the seam -- the source mis-shortens a section's last bar against the upbeat. A note already
sounding keeps its onset and its gate, truncated to the repaired seam: a gate is a MIDI gate,
never notation, and the shifts are measured so the window a seam vacates holds no onset.

A **dropped metre** removes one time-signature event the source states inside a movement whose
music never leaves its own metre. BWV 1011's Gavotte II toggles 2/2 -> 4/4 -> 2/2 twice over
stretches of exactly three bars (the bar length is 1536 ticks either way, so the toggles say
nothing); BWV 1012's Gigue toggles 6/8 -> 4/4 -> 6/8 twice over 3456 ticks, three bars of 6/8
but 2.25 bars of 4/4, so the return lands mid-bar and the build leaves the whole movement
unbarred.
"""
from __future__ import annotations

import mido

Timed = tuple[int, mido.Message]
Seam = tuple[int, int]                     # (source tick of the entry, ticks to move it)


def _inside(tick: int, segments: tuple[tuple[int, int], ...]) -> bool:
    return any(lo <= tick < hi for lo, hi in segments)


def parse_seams(raw: object, segments: tuple[tuple[int, int], ...], where: str) -> tuple[Seam, ...]:
    assert isinstance(raw, list), f"{where} seams must be a list of [tick, shift] pairs, got {raw!r}"
    pairs = tuple(tuple(s) for s in raw if isinstance(s, list) and len(s) == 2)
    assert len(pairs) == len(raw), f"{where} seams: every entry must be a [tick, shift] pair: {raw!r}"
    for tick, shift in pairs:
        assert isinstance(tick, int) and isinstance(shift, int) and shift, (
            f"{where} seams: [{tick!r}, {shift!r}] must be two integers with a non-zero shift")
        assert _inside(tick, segments), (
            f"{where} seams: tick {tick} is not inside any segment of this movement")
    ticks = [t for t, _ in pairs]
    assert ticks == sorted(set(ticks)), f"{where} seams: ticks must be increasing and distinct: {ticks}"
    return pairs


def parse_dropped_metres(raw: object, segments: tuple[tuple[int, int], ...],
                         where: str) -> tuple[int, ...]:
    assert isinstance(raw, list), f"{where} dropped_metres must be a list of ticks, got {raw!r}"
    ticks = tuple(raw)
    for tick in ticks:
        assert isinstance(tick, int), f"{where} dropped_metres: {tick!r} is not a tick"
        assert _inside(tick, segments), (
            f"{where} dropped_metres: tick {tick} is not inside any segment of this movement")
    assert list(ticks) == sorted(set(ticks)), (
        f"{where} dropped_metres: ticks must be increasing and distinct: {list(ticks)}")
    return ticks


def shift_at(seams: tuple[Seam, ...], tick: int) -> int:
    """The ticks an EVENT at `tick` moves: every seam at or before it has already been passed."""
    return sum(shift for entry, shift in seams if tick >= entry)


def shift_before(seams: tuple[Seam, ...], tick: int) -> int:
    """The ticks a segment BOUNDARY at `tick` moves: the shift in force strictly before it.

    A seam exactly on a boundary must open its gap against the material before the boundary, so
    the boundary itself stays put while the section entering on it moves -- `shift_at` there would
    move both alike and the repair would cancel itself.
    """
    return sum(shift for entry, shift in seams if tick > entry)


def drop_metres(timed: list[Timed], dropped: tuple[int, ...]) -> list[Timed]:
    return [(tick, msg) for tick, msg in timed
            if not (msg.type == "time_signature" and tick in dropped)]


def _release(seams: tuple[Seam, ...], onset: int, release: int) -> int:
    """A sounding note keeps its gate, truncated to any repaired seam it would then sound across.

    The test is against the seam's REPAIRED position, not its source tick: pulling a section
    earlier is exactly what makes the note before it overrun, and at its source tick it did not.
    """
    moved = release + shift_at(seams, onset)
    crossed = [entry + shift_at(seams, entry) for entry, _ in seams if onset < entry]
    return min([moved] + [at for at in crossed if at < moved])


def apply_seams(timed: list[Timed], seams: tuple[Seam, ...]) -> list[Timed]:
    if not seams:
        return list(timed)
    sounding: dict[tuple[int, int], list[int]] = {}
    moved: list[Timed] = []
    for tick, msg in timed:
        if msg.type == "note_on" and msg.velocity > 0:
            sounding.setdefault((msg.channel, msg.note), []).append(tick)
            moved.append((tick + shift_at(seams, tick), msg))
            continue
        if msg.type not in ("note_on", "note_off"):
            moved.append((tick + shift_at(seams, tick), msg))
            continue
        starts = sounding.get((msg.channel, msg.note))
        assert starts, f"a release of pitch {msg.note} at tick {tick} has no onset"
        onset = starts.pop(0)
        at = _release(seams, onset, tick)
        assert at > onset + shift_at(seams, onset), (
            f"repairing a seam silences pitch {msg.note} sounding from {onset} to {tick}")
        moved.append((at, msg))
    assert not any(sounding.values()), "a note is still sounding at the end of its track"
    moved.sort(key=lambda event: event[0])
    return moved
