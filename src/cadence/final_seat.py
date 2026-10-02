"""Where a retrieved Bach final may be SEATED: the whole-octave shifts that put every one of its
lines inside its own voice's compass (#0481).

A retrieved gesture is Bach's own pitches, so it is never respelled -- it is transposed by a
pitch-class delta and shifted by WHOLE OCTAVES, which is what keeps his spacing and internal
chromatic intervals intact (`cadence_gesture_render`). That quantisation is the whole problem
this module exists for: a gesture NARROWER than the compass can still have no legal placement,
because every octave position overshoots one end or the other. `invention G/1002` closed on G6
against an F6 ceiling with nothing able to bring it down -- dropping an octave would have pushed
its bass under the keyboard's bottom F, so the renderer's ceiling safety was blocked and the
piece carried 12 `range` errors (E010: not fit for audition).

Two readings, because the renderer seats two ways -- which one is the final's own line-source row's
seat convention (`RetrievedFinal.line_source`, `cadence_line_sources`, S1.0 C16), never its line count at
the call:

* the LANDING FRAME (a two-voice draw, #0394) takes ONE shared shift, so its legal seats are the
  multiples of 12 in the INTERSECTION of the per-line windows -- which can be empty even when each
  line alone would fit;
* the ACTUATOR VOICES (a three- or four-voice draw) carry the true voices and seat each into its own
  compass independently, so each line has its own window and the gesture is seatable when none is empty.

The compass here is the one the CHECKER gates on (`Scoring.voice_compass()`, which unions a
keyboard's two hands into the one body they share), never the narrower per-hand band. That is
deliberate: this decides whether a `range` FAULT is possible, so it must use the fault's own
bound. The renderer keeps its per-hand musical seating (a soprano gesture in the soprano
register, #0316) and merely clamps the result into this window, so a final that already seats
cleanly is not moved.

Used by the DRAW (reject an unseatable final and walk on -- certify what you deploy, L030) and
by the RENDERER (clamp its musically-chosen shift into the legal set). One authority for both,
so the final a piece draws and the seat it is given cannot disagree (L017).
"""
from __future__ import annotations

# A gesture is shifted by whole octaves only; these are the octave counts scanned. The widest
# possible move is bounded by the MIDI span itself (128 semitones, under 11 octaves), so this
# covers every placement that can exist rather than a guessed range.
_OCTAVE_SHIFTS: tuple[int, ...] = tuple(12 * k for k in range(-10, 11))

Line = tuple[tuple[object, object, int], ...]
Compass = tuple[int, int]


# How far under the BODY's own floor a close may still speak (#0417). Bach's two-voice close sits
# a median ONE SEMITONE ABOVE the floor its body held, goes under it at all in 10 movements of 82,
# and then by at most this many semitones (`tools/probe_close_floor.py`, n=82). So the floor is a
# WINDOW bound and never a target: a close already inside it is not moved, and the register
# handover's gather target still chooses where inside it the gesture sits.
_CLOSE_UNDER_FLOOR_MAX: int = 7


def floored_compasses(
    *, compasses: tuple[Compass, ...], body_floor: int | None,
) -> tuple[Compass, ...]:
    """The seat window with its LAST compass floored at the body's own floor (#0417) -- the
    FOUNDATION's, in close order (`common.close_order`: the foundation last; the parts core's K6).

    The window a retrieved final was seated in was the INSTRUMENT's -- "the instrument floor,
    which is not a musical bound at all" -- so the close could speak far below a register the
    piece had never visited (invention C/1009 went sixteen semitones under a floor its body had
    held for thirty-six bars). Flooring the foundation's line at `body_floor - _CLOSE_UNDER_FLOOR_MAX`
    makes the legal set the seats that respect the register the body established; `nearest_seat`
    then takes the one nearest the musically-chosen shift, so a close already inside the window
    keeps the seat it has.

    `body_floor` None -- a genre whose plan solves no register script, duetto and sinfonia
    included -- leaves the window exactly as it was. `max` keeps it inside the compass, so a floor
    below the instrument never WIDENS the window."""
    if body_floor is None:
        return compasses
    lo, hi = compasses[-1]
    floored: int = max(lo, body_floor - _CLOSE_UNDER_FLOOR_MAX)
    assert floored <= hi, (
        f"the planned body floor {body_floor} puts the close's window above the foundation's "
        f"own ceiling {hi}: the body is seated higher than the instrument can close under, which "
        f"is a register-plan fault (the script's per-bar window lows) and not something the close "
        f"may paper over")
    return compasses[:-1] + ((floored, hi),)


def _line_bounds(*, line: Line, delta_pc: int) -> tuple[int, int]:
    """The key-transposed line's lowest and highest MIDI, before any octave shift."""
    pitches: list[int] = [midi + delta_pc for _onset, _dur, midi in line]
    assert pitches, "a retrieved final's line carries no notes"
    return min(pitches), max(pitches)


def line_seat_shifts(*, line: Line, delta_pc: int, compass: Compass) -> tuple[int, ...]:
    """The whole-octave shifts that place ONE key-transposed line wholly inside ``compass``.

    Empty when the line is wider than the compass, and -- the case that motivates this module --
    also when it is narrower but no octave position happens to fit (a window shorter than 12
    semitones can fall between two multiples of 12)."""
    lo, hi = compass
    assert lo <= hi, f"compass {compass} is inverted"
    line_lo, line_hi = _line_bounds(line=line, delta_pc=delta_pc)
    return tuple(s for s in _OCTAVE_SHIFTS if lo <= line_lo + s and line_hi + s <= hi)


def shared_seat_shifts(
    *, lines: tuple[Line, ...], delta_pc: int, compasses: tuple[Compass, ...],
) -> tuple[int, ...]:
    """The whole-octave shifts that seat EVERY line inside its own compass under ONE shift.

    The intersection of the per-line sets: the two-voice frame moves as one body, so a shift
    legal for the soprano and a shift legal for the bass are of no use unless they are the same
    shift."""
    assert len(lines) == len(compasses), (
        f"{len(lines)} retrieved lines against {len(compasses)} compasses; the caller must pass "
        f"one compass per line, in close order (common.close_order)"
    )
    legal: set[int] = set(_OCTAVE_SHIFTS)
    for line, compass in zip(lines, compasses):
        legal &= set(line_seat_shifts(line=line, delta_pc=delta_pc, compass=compass))
    return tuple(sorted(legal))


def is_seatable(
    *, lines: tuple[Line, ...], delta_pc: int, compasses: tuple[Compass, ...], shared: bool,
) -> bool:
    """Whether this gesture has ANY legal seat in these compasses -- the draw's filter.

    ``shared`` for the two-voice frame (one shift for the whole gesture); otherwise each voice is
    seated independently, so it is enough that no single line is stuck."""
    if shared:
        return bool(shared_seat_shifts(lines=lines, delta_pc=delta_pc, compasses=compasses))
    return all(
        line_seat_shifts(line=line, delta_pc=delta_pc, compass=compass)
        for line, compass in zip(lines, compasses)
    )


def nearest_seat(*, ideal: int, shifts: tuple[int, ...]) -> int:
    """The legal seat nearest ``ideal`` -- the renderer's clamp.

    ``ideal`` is the shift the renderer chose on MUSICAL grounds (the register handover's gather
    target, or the top voice's floor). When it is already legal this returns it unchanged, so a
    final that seats cleanly today is not moved; otherwise it is pulled to the closest placement
    that is in compass. A tie takes the LOWER shift: a close sits under its body rather than over
    it. Refuses an empty set -- the draw is what guarantees one exists, and a gesture with no
    seat must be rejected there, never squeezed here (L030)."""
    assert shifts, (
        "no whole-octave shift seats this retrieved final inside the voices' compasses, so it "
        "should never have been drawn -- the draw filters on `is_seatable` (#0481). A gesture "
        "with no legal seat is REJECTED at the draw and another final walked to; it is never "
        "squeezed, respelled or rendered out of compass here (L030)"
    )
    return min(shifts, key=lambda s: (abs(s - ideal), s))


def seats_over_foundation(
    *, lines: tuple[Line, ...], ideal: tuple[int, ...], delta_pc: int, windows: tuple[Compass, ...],
) -> tuple[int, ...]:
    """A per-line close's transposes (key delta plus octave), *ideal* (each line's own seat, top line first) kept
    wherever no upper line's last note sounds UNDER the foundation's (the last line's): the final sonority then stands
    over its own bass. An upper line that would sound under it takes the nearest of its own legal seats
    (`line_seat_shifts` in its window) at or above the foundation's last note (a unison is lawful); every other line is
    untouched, so a close whose bass is already the foundation does not move. Upper lines crossing EACH OTHER are left:
    they keep the chord over its bass, and lifting one past another can cascade out of a narrow compass (fugue4 on
    quadro: the viola lifted over the cello's C4 put the oboe's E4 under it, with no seat above). Lane d: two narrowly
    overlapping compasses sounded fugue4's tenor final under the bass, a 6/4. None legal is a draw that should never
    have been taken (L030): it throws."""
    assert len(lines) == len(ideal) == len(windows) >= 2, (
        f"{len(lines)} lines, {len(ideal)} seats, {len(windows)} windows: one each, at least two, in close order")
    floor: int = lines[-1][-1][2] + ideal[-1]
    out: list[int] = list(ideal)
    for k in range(len(lines) - 1):   # lawcheck: L028 line index, top first: a plain count, not a musical unit
        if lines[k][-1][2] + out[k] >= floor:
            continue
        legal: tuple[int, ...] = tuple(
            delta_pc + s for s in line_seat_shifts(line=lines[k], delta_pc=delta_pc, compass=windows[k])
            if lines[k][-1][2] + delta_pc + s >= floor)
        assert legal, (
            f"the retrieved final's line {k} cannot sound its last note at or above the foundation's (MIDI {floor}) "
            f"from any seat in its window {windows[k]}: the closing chord would stand over a wrong bass. The draw "
            f"must refuse a final whose lines cannot seat over their foundation in these compasses (L030); never "
            f"render it")
        out[k] = min(legal, key=lambda t: (abs(t - ideal[k]), t))
    return tuple(out)
