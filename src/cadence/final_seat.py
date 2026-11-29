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

import itertools
from collections.abc import Callable

# A gesture is shifted by whole octaves only; these are the octave counts scanned. The widest
# possible move is bounded by the MIDI span itself (128 semitones, under 11 octaves), so this
# covers every placement that can exist rather than a guessed range.
_OCTAVE_SHIFTS: tuple[int, ...] = tuple(12 * k for k in range(-10, 11))

Line = tuple[tuple[object, object, int], ...]
Compass = tuple[int, int]


# How far under the BODY's own floor a close may still speak (#0417). Bach's two-voice close sits
# a median ONE SEMITONE ABOVE the floor its body held, goes under it at all in 10 movements of 82,
# and then by at most this many semitones (`tools/research/probe_close_floor.py`, n=82). So the floor is a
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


def seats_in_order(
    *, lines: tuple[Line, ...], ideal: tuple[int, ...], delta_pc: int, windows: tuple[Compass, ...],
    unheld: Callable[[tuple[int, ...]], int] | None = None,
) -> tuple[int, ...]:
    """A per-line close's transposes (key delta plus octave), top line first, the foundation (the last line) at its own
    seat *ideal* -- or, where that leaves an upper line no seat over it, its nearest legal seat that does
    (`_foundation_and_options`). Each upper line takes one of its own legal seats (`line_seat_shifts` in its window) whose last note
    sounds at or above the foundation's -- HARD: the closing chord stands over its own bass (lane d: fugue4's tenor final
    under the bass, a 6/4). Among those, the seats with the FEWEST upper lines whose last note sounds under the next
    line's below it (lane b: fugue4 Dm 2 on recorder_quartet ended its tenor F#5 over the soprano's D5, "the cadence
    loses its top line"), then the least total move from *ideal*, then the lowest. So a close already in order does not
    move; a crossing line may DROP as well as rise (the tenor to F#4, under the alto), and where full order is not
    reachable (a mixed consort, its oboe capped at 70: the viola must clear the cello's C4 and cannot then stay under the oboe's E4) the fewest crossings
    stand. A unison is in order. An upper line with no seat over the foundation is a draw that should never have been
    taken (L030): it throws. *unheld* (one player's hands, lane C 2026-10-03: the close's moments those hands cannot
    hold, given every line's transpose) ranks FIRST where the scoring has a hand-spanned body; None ranks as before."""
    assert len(lines) == len(ideal) == len(windows) >= 2, (
        f"{len(lines)} lines, {len(ideal)} seats, {len(windows)} windows: one each, at least two, in close order")
    bass, options = _foundation_and_options(lines=lines, ideal=ideal[-1], delta_pc=delta_pc, windows=windows)

    def rank(uppers: tuple[int, ...]) -> tuple[int, int, int, tuple[int, ...]]:
        finals: list[int] = [line[-1][2] + t for line, t in zip(lines, uppers)]
        crossed: int = sum(1 for hi, lo in zip(finals, finals[1:]) if hi < lo)
        held: int = unheld(uppers + (ideal[-1],)) if unheld is not None else 0
        return held, crossed, sum(abs(t - i) for t, i in zip(uppers, ideal)), uppers

    return min(itertools.product(*options), key=rank) + (bass,)


def _uppers_over(
    *, lines: tuple[Line, ...], floor: int, delta_pc: int, windows: tuple[Compass, ...],
) -> list[tuple[int, ...]]:
    """Each upper line's legal transposes whose last note sounds at or above *floor* (one tuple per upper line)."""
    return [tuple(delta_pc + s for s in line_seat_shifts(line=lines[k], delta_pc=delta_pc, compass=windows[k])
                  if lines[k][-1][2] + delta_pc + s >= floor)
            for k in range(len(lines) - 1)]   # lawcheck: L028 line index, top first: a plain count, not a musical unit


def _foundation_and_options(
    *, lines: tuple[Line, ...], ideal: int, delta_pc: int, windows: tuple[Compass, ...],
) -> tuple[int, list[tuple[int, ...]]]:
    """The foundation's transpose and the upper lines' options over it. The foundation keeps its *ideal* seat wherever
    every upper line has a seat over it -- so a close that seats today does not move -- else its legal seat nearest
    the ideal (the lower on a tie) under which they all do: a bass whose compass-centred seat leaves an upper line no
    room above it (a bass viol on C4 under a bass recorder, the since-deleted trio_continuo) DROPS an octave rather than the close
    standing over a wrong bass. No seat of the foundation lets every upper line stand over it: the draw should never
    have taken this final (L030), and it throws."""
    bass_line: Line = lines[-1]
    seats: list[int] = sorted({ideal} | {delta_pc + s for s in line_seat_shifts(
        line=bass_line, delta_pc=delta_pc, compass=windows[-1])}, key=lambda t: (t != ideal, abs(t - ideal), t))
    for bass in seats:
        options: list[tuple[int, ...]] = _uppers_over(
            lines=lines, floor=bass_line[-1][2] + bass, delta_pc=delta_pc, windows=windows)
        if all(options):
            return bass, options
    floor: int = bass_line[-1][2] + ideal
    stuck: list[int] = [k for k, legal in enumerate(_uppers_over(
        lines=lines, floor=floor, delta_pc=delta_pc, windows=windows)) if not legal]
    assert False, (
        f"the retrieved final's line {stuck[0] if stuck else '?'} cannot sound its last note at or above the "
        f"foundation's (MIDI {floor}) from any seat in its window, nor over any other seat of the foundation in "
        f"{windows[-1]}: the closing chord would stand over a wrong bass. The draw must refuse a final whose lines "
        f"cannot seat over their foundation in these compasses (L030); never render it")
