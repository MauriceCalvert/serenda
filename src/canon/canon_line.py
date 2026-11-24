"""Compose the DUX -- the only line a canon composes; the comes is DERIVED.

The dux is written left to right. When its note at time t is chosen, every comes
note sounding over that note is already fixed, because the comes is the dux
`distance` bars ago: the constraint is fully known at the moment of choice, so no
backtracking is needed and no note is ever revised (D008 -- nothing is patched).
The comes is minted in the same breath as its model, by the lock and nothing
else, which is what makes the strictness a property of the construction rather
than something a later pass has to restore.

Returning None means this SUBJECT admits no canon here -- the caller redraws
(canon_draw). The line is never loosened to make a subject work (L021).
"""

from dataclasses import replace
from fractions import Fraction

from common.domain import HarmonicGrid, Note
from common.domain_canon import CanonLock
from realizer.realize_degree import degree_in_key
from theory.grid_harmony import slot_at
from theory.metre import beat_length

from tracer import NULL_TRACER, Tracer

from canon.canon_cells import Cell
from canon.canon_form import plan_canon_cells, trace_canon_departures
from canon.canon_gate import seat_penalty
from canon.canon_seat import (
    band_ladder,
    degree_seat,
    motive_candidates,
    sequenced_degree,
)
from canon.canon_spans import CODA_BARS

_DUX_VOICE: int = 0
_COMES_VOICE: int = 1
_TONIC_DEGREE: int = 1

# The CODA voicing over the two appended V->I bars (canon_spans.CODA_BARS; the
# harmonic frame is there, the voicing is here). Both voices are FREE -- the strict
# comes has already finished -- so they are seated to state each chord COMPLETE with
# no parallel perfect crossing the barline, and broadened out of the perpetual 16ths.
#   LOWER (voice 1): one held note per bar on the chord ROOT -- V's root then I's.
#   UPPER (voice 0): two half-bar notes per bar stating the chord's other two tones.
# The verticals run fifth, third, fifth, third (never two perfects running, so no
# D013 parallel), the union of upper + lower is the whole triad each bar (no
# chord_not_stated), and the close lands on the tonic THIRD -- a full tonic, not the
# bare octave the comes would have trailed off on. `7` is the leading tone, which the
# minor dominant's slot raises by construction (canon_seat.slot_pc).
_CODA_LOWER_DEGREE: tuple[int, ...] = (5, 1)                 # V root, then I root
_CODA_UPPER_DEGREES: tuple[tuple[int, int], ...] = ((2, 7), (5, 3))  # per bar, 2 halves
assert len(_CODA_LOWER_DEGREE) == CODA_BARS == len(_CODA_UPPER_DEGREES)


def _place_note(
    *, onset: Fraction, duration: Fraction, degree: int, grid: HarmonicGrid,
    band: tuple[int, int], metre: tuple[int, int], dux: list[Note],
    comes: list[Note], prev: int, final: bool,
) -> Note | None:
    """The next dux note, or None when no seat in the motive's neighbourhood is
    legal against the comes. Among legal seats the one carrying fewest soft clashes
    wins, ties going to the seat truest to the motive. The FINAL note is pinned to
    the tonic: it is the canon's close, which the comes repeats a distance later."""
    slot = slot_at(grid=grid, onset=onset)
    ladder: tuple[int, ...] = band_ladder(band=band, slot=slot)
    wanted: int = (
        _TONIC_DEGREE if final else sequenced_degree(degree=degree, slot=slot)
    )
    target: int = degree_seat(
        ladder=ladder, slot=slot, degree=wanted, near=prev,
    )
    seats: list[int] = (
        [target] if final
        else motive_candidates(ladder=ladder, target=target, prev=prev)
    )
    best: Note | None = None
    best_rank: tuple[int, int, int, int] | None = None
    for pitch in seats:
        candidate: Note = Note(
            pitch=pitch, onset=onset, duration=duration, voice=_DUX_VOICE,
            degree=degree_in_key(pitch=pitch, local_key=slot.local_key),
            local_key=slot.local_key,
        )
        cost: int | None = seat_penalty(
            candidate=candidate, dux=dux, comes=comes, metre=metre,
        )
        if cost is None:
            continue
        rank: tuple[int, int, int, int] = (
            cost, abs(pitch - target), abs(pitch - prev), pitch,
        )
        if best_rank is None or rank < best_rank:
            best, best_rank = candidate, rank
    return best


def _coda_note(
    *, degree: int, grid: HarmonicGrid, band: tuple[int, int], onset: Fraction,
    duration: Fraction, near: int, voice: int,
) -> tuple[Note, int]:
    """One free coda note (and its pitch, to seat the next near it): *degree* of the
    grid's own slot, seated in *band* nearest *near*. Seated from band + near only, so
    the coda transposes with the band like the body (check_band_octave_shift)."""
    slot = slot_at(grid=grid, onset=onset)
    pitch: int = degree_seat(
        ladder=band_ladder(band=band, slot=slot), slot=slot, degree=degree, near=near,
    )
    note: Note = Note(
        pitch=pitch, onset=onset, duration=duration, voice=voice,
        degree=degree_in_key(pitch=pitch, local_key=slot.local_key),
        local_key=slot.local_key,
    )
    return note, pitch


def _build_coda(
    *, grid: HarmonicGrid, band: tuple[int, int], bar_length: Fraction,
    dux: list[Note], comes: list[Note], body_bars: int, total_bars: int,
    lock: CanonLock,
) -> list[Note]:
    """The free two-voice cadential CODA over the appended V->I bars. The strict comes
    has finished, so both voices are free: the LOWER holds each chord's root, the
    UPPER states the other two tones in two half-bar notes, landing on the tonic
    third. So the canon ARRIVES on a full tonic instead of the comes trailing off
    alone on a bare octave. Not derived, so canon_breaches exempts it past the body;
    consonant and complete by construction, so it raises no fault the body would not.
    The comes' register (an octave below the dux) is inherited by the lock so the two
    coda voices keep the canon's own spacing."""
    lower_band: tuple[int, int] = (
        band[0] + lock.interval_semitones, band[1] + lock.interval_semitones,
    )
    half: Fraction = bar_length / 2
    upper_near: int = dux[-1].pitch      # the dux re-enters near its own last note
    lower_near: int = comes[-1].pitch    # the lower under it, near the comes' last
    coda: list[Note] = []
    for index, bar in enumerate(range(body_bars + 1, total_bars + 1)):
        onset: Fraction = (bar - 1) * bar_length
        lower, lower_near = _coda_note(
            degree=_CODA_LOWER_DEGREE[index], grid=grid, band=lower_band, onset=onset,
            duration=bar_length, near=lower_near, voice=_COMES_VOICE,
        )
        coda.append(lower)
        for half_index, degree in enumerate(_CODA_UPPER_DEGREES[index]):
            upper, upper_near = _coda_note(
                degree=degree, grid=grid, band=band, onset=onset + half_index * half,
                duration=half, near=upper_near, voice=_DUX_VOICE,
            )
            coda.append(upper)
    return coda


def build_canon(
    *, cells: tuple[Cell, ...], grid: HarmonicGrid, lock: CanonLock,
    band: tuple[int, int], metre: tuple[int, int], bar_length: Fraction,
    total_bars: int, seed: int = 0, tracer: Tracer = NULL_TRACER,
) -> list[Note] | None:
    """The whole two-voice canon, or None when this subject admits none. The strict
    canon fills the BODY (the first total-CODA_BARS bars: dux bars 1..body-distance,
    its derivation in the comes) and a free two-voice cadential coda fills the final
    CODA_BARS, so the canon closes on a full tonic rather than running out."""
    shift: Fraction = lock.distance_bars * bar_length
    body_bars: int = total_bars - CODA_BARS  # lawcheck: L028 both are plain bar counts
    last_bar: int = body_bars - lock.distance_bars
    assert last_bar >= 1, (
        f"a {total_bars}-bar canon at {lock.distance_bars} bars' distance (over a "
        f"{CODA_BARS}-bar coda) leaves the dux no bar to sing; lengthen the piece or "
        f"shorten the distance"
    )
    dux: list[Note] = []
    comes: list[Note] = []
    prev: int = (band[0] + band[1]) // 2
    form: tuple[Cell, ...] | None = plan_canon_cells(
        cells=cells, distance_bars=lock.distance_bars, last_bar=last_bar,
        beat=beat_length(metre=metre), seed=seed,
    )
    if form is None:
        return None
    for bar, cell in enumerate(form, start=1):
        onset: Fraction = (bar - 1) * bar_length
        for index, (duration, degree) in enumerate(cell):
            note: Note | None = _place_note(
                onset=onset, duration=duration, degree=degree, grid=grid,
                band=band, metre=metre, dux=dux, comes=comes, prev=prev,
                final=(bar == last_bar and index == len(cell) - 1),
            )
            if note is None:
                return None
            dux.append(note)
            comes.append(replace(
                note, onset=note.onset + shift, voice=_COMES_VOICE,
                pitch=note.pitch + lock.interval_semitones,
            ))
            prev = note.pitch
            onset += duration
    coda: list[Note] = _build_coda(
        grid=grid, band=band, bar_length=bar_length, dux=dux, comes=comes,
        body_bars=body_bars, total_bars=total_bars, lock=lock,
    )
    trace_canon_departures(
        tracer=tracer, cells=cells, form=form, dux=dux, comes=comes,
        distance=lock.distance_bars, bar_length=bar_length,
    )
    return dux + comes + coda
