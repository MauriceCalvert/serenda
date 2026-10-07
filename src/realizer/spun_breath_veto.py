"""The VETO of a phrase breath's roles (stage BR, the BR design's S5.3): G's per-candidate hook beside the family's own
D013 veto (`planner.phrase_breath_line.BreathAdapter.vetoed`), reading G's own picks in the window and the window's
seeds -- the part's own previous PLANNED note, as D013's veto reads it; never a search for a nearest pitch (L025), and
every candidate is one of the family's own.

- a LANDING is never the pitch the part just played, and where the part moves into it as its upper part
  (`Segment.step_in`) it is a step from that note (rule 5);
- a comma's leading tone is within `LEADING_TONE_APPROACH` of the part's previous note -- G's pick in the window,
  else its seed, which must sound at one of those positions (by step, or from the tonic's upper step a third above:
  2 -> 7 -> 1);
- the thinning comma's tonic at the arrival is a step from the leading tone (the resolution, LT -> T).

`metric_member` reads, beside the veto, whether a carried principal's on-beat note makes a METRIC-class pair with the
runner against the grid point one beat or one subdivision before (the checker's own `is_metric_parallel_pair`, read:
one predicate, many consumers, L017) -- a checker WARNING kind, so a FAULT G ranks last and the solve's `class` term
prices, never a veto (out of the rut, 2026-10-07).

If every candidate is refused G refuses (`planner.line_kernel.greedy_line`, L030, #0278): a hard stop, no fallback.
"""
from __future__ import annotations

from collections.abc import Sequence
from fractions import Fraction

from checker.piece_checker_beat_octaves import is_metric_parallel_pair
from common.constants_breath import BREATH_ROLE_CARRY, BREATH_ROLE_LAND, LEADING_TONE_APPROACH
from common.constants_piece import PIECE_STEP_MAX_SEMITONES
from realizer.spun_breath import BreathRole
from realizer.spun_request import SpunOnset
from theory.metre import beat_length
from theory.metre_beats import subdivision_length

# A sounding line as (onset, MIDI, end).
_Line = list[tuple[Fraction, int, Fraction]]


def breath_vetoed(*, onset: SpunOnset, role: BreathRole | None, picks: Sequence[tuple[SpunOnset, int]],
                  pos: int) -> bool:
    """Whether *pos* at *onset* breaks its *role* (module docstring), *picks* being G's (onset, position) so far."""
    if role is None:
        return False
    window = onset.window
    mine: list[tuple[Fraction, int]] = [(o.onset, p) for o, p in picks if o.window is window]
    here: int = window.seat.pos_midi(pos)
    if role.reaches_leading_tone:
        if mine:
            return mine[-1][1] - pos not in LEADING_TONE_APPROACH
        # Across the window from the seed: its pitch must sound at one of the leading tone's approach positions.
        return bool(window.prev_second) and all(
            window.seat.pos_midi(pos + d) != window.prev_second[-1].pitch for d in LEADING_TONE_APPROACH)
    if role.chord:
        return False
    prev: int | None = window.seat.pos_midi(mine[-1][1]) if mine else (
        window.prev_second[-1].pitch if window.prev_second else None)
    if role.kind == BREATH_ROLE_CARRY and role.first and role.segment.opens_on_tonic:
        return prev is not None and not _step(a=here, b=prev)
    if role.kind != BREATH_ROLE_LAND or prev is None:
        return False
    return not _step(a=here, b=prev) if role.segment.step_in else here == prev


def metric_member(*, onset: SpunOnset, role: BreathRole | None, picks: Sequence[tuple[SpunOnset, int]],
                  pos: int) -> bool:
    """Whether *pos* at a CARRIED principal's on-beat onset makes a metric-class pair with the runner (module
    docstring); False off such an onset."""
    if role is None or not role.chord:
        return False
    window = onset.window
    mine: list[tuple[Fraction, int]] = [(o.onset, window.seat.pos_midi(p)) for o, p in picks if o.window is window]
    return _metric_member(onset=onset, mine=mine, here=window.seat.pos_midi(pos))


def _step(*, a: int, b: int) -> bool:
    return 1 <= abs(a - b) <= PIECE_STEP_MAX_SEMITONES


def _at(*, line: _Line, when: Fraction) -> int | None:
    """The pitch *line* sounds at *when*, None where it is silent."""
    return next((m for o, m, e in line if o <= when < e), None)


def _metric_member(*, onset: SpunOnset, mine: Sequence[tuple[Fraction, int]], here: int) -> bool:
    """Whether the principal's *here* at *onset* forms a metric-class pair with the runner against the grid point one
    beat or one subdivision before: the part's own note there (its previous pick in the window, else its seed) and
    the runner's (the window's figure, else its seed)."""
    window, at = onset.window, onset.onset
    seeds: _Line = [(n.onset, n.pitch, n.onset + n.duration) for n in window.prev_second]
    runner: _Line = [(o, m, o + d) for o, d, m, _g in window.runner_notes] + [
        (n.onset, n.pitch, n.onset + n.duration) for n in window.prev_runner]
    now: int | None = _at(line=runner, when=at)

    def member(*, back: Fraction) -> bool:
        was = at - back
        a1 = [m for o, m in mine if o <= was][-1] if mine and mine[0][0] <= was else _at(line=seeds, when=was)
        b1 = _at(line=runner, when=was)
        return None not in (a1, b1, now) and is_metric_parallel_pair(a1=a1, b1=b1, a2=here, b2=now)
    return any(member(back=back) for back in (beat_length(metre=window.metre), subdivision_length(metre=window.metre)))
