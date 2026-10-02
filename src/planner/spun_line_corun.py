"""The CO-RUNNER as fill 2's third SOLVED family (stage A3b.2, `output/nvoice_parts/a3b/design.md` revision 4.1;
A3b.3 revision 5): its RHYTHM is the head's at the turn's pace, its PITCHES M1w's exact solve against the runner's
planned notes (`planner.spun_line_problem.solve`), in its member's SHAPE: a stepwise `line`, or an `outline` of the
window's chord tones. No contour is drawn (Bach's co-run seconds are never a mirror, revision 5 S0).

- `CoRunLiteral`: what the head's literal build (`realizer.spun_corun.corun_window_notes`) gives the solve -- each
  window's onsets -- and whether the shape is an outline. Its pitches are discarded.
- `band_candidates`: the register's reach around the window seat (the turn's union reach, the register stage's own,
  `register_corun_turns.corun_reach_of`), on the co-runner's side of the figure, in compass, a to-be-raised tone
  excluded as the peer excludes it, but the seat's root itself (the pin states it even where the chord raises it). The
  root must be among them: the bar's first onset is pinned there (the root pin `BAR_START`; a breath's hold or landing
  onset too, `breath_onset`). An OUTLINE keeps only the window's chord tones (the root is one).
- `exit_ok`: the last onset of the turn keeps only the notes whose close the following SHADOW opens against without a
  D013 across the exit barline (`planner.spun_corun_successor.exit_parallel`; revision 4.1 N3).
- `corun_adapter`: the family as fill 2's walk reads it, its profile the co-run's (`planner.spun_line_profile`), its
  order bound once solved (`corun_order`, the solved note first).
"""
from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from fractions import Fraction
from functools import partial

from common.constants_piece import PIECE_OCTAVE_SEMITONES
from common.domain import HarmonicGrid
from planner.spun_line_families import SpunAdapter
from planner.spun_line_peer import LineState, line_advance, line_start, local_key, solved_prefix
from planner.spun_line_profile import TURN_FREE, TURN_LEAP, LineProfile
from planner.spun_line_tiers import PEER_MAX_STEP
from realizer.spun_request import SpunOnset, SpunWindow
from realizer.spun_vertical import on_own_side, sustained_onset

Key = tuple[int, int]


@dataclass(frozen=True)
class CoRunLiteral:
    """The head's literal build as the solve reads it (module docstring); *reach* (diatonic steps up, down)."""
    onsets: Mapping[Key, tuple[Fraction, ...]]
    outline: bool
    reach: tuple[int, int]
    last: Fraction
    exit_ok: Callable[[SpunOnset, int], bool]

    def __post_init__(self) -> None:
        assert self.onsets and all(self.onsets.values()) and self.reach[0] >= 0 and self.reach[1] >= 0, (
            f"a co-run literal holds onsets in every window and a non-negative reach, got reach {self.reach}")


def band_candidates(onset: SpunOnset, *, literal: CoRunLiteral) -> list[int]:
    """The co-run's candidates at *onset* (module docstring)."""
    window = onset.window
    seat = window.seat
    up, down = literal.reach
    band: list[int] = [p for p in range(seat.base_pos - down, seat.base_pos + up + 1)
                       if _admitted(window=window, pos=p, outline=literal.outline)]
    root: int = seat.pos_midi(seat.base_pos)
    assert seat.base_pos in band, (
        f"window {window.key}: the co-run's seat root {root} cannot sound (in compass {seat.compass}: "
        f"{seat.compass[0] <= root <= seat.compass[1]}; below the figure's clear {window.clear_midi}: "
        f"{on_own_side(midi=root, clear_midi=window.clear_midi, fig_is_upper=window.runner_above)}; not to be raised "
        f"{sorted(window.chord.raised_pcs)}: {root % PIECE_OCTAVE_SEMITONES not in window.chord.raised_pcs}) "  # lawcheck: L028 midi -> pitch class
        f"(L030, revision 4.1 F4) -- the fix is the register's seat, never an unpinned opening")
    if onset.onset != literal.last:
        return band
    kept: list[int] = [p for p in band if literal.exit_ok(onset, p)]
    assert kept, (f"window {window.key}: every co-run close at {onset.onset} parallels the runner into the following "
                  f"shadow's first note (D013 across the exit barline, L030, revision 4.1 N3)")
    return kept


def _admitted(*, window: SpunWindow, pos: int, outline: bool) -> bool:
    """In compass, on the co-runner's side, and not a to-be-raised tone -- but the seat's ROOT always: the pin states
    the bar's root even where the chord raises it (a vii or a V/x rooted on a leading tone); every vertical read is in
    the written (natural) pitches the runner's are, and a pinned row skips the chord-tone tiers. Under *outline* only
    the window's chord tones (A3b.3: Bach's 860 second, 90-94% on the bar's chord)."""
    seat = window.seat
    midi: int = seat.pos_midi(pos)
    pc: int = midi % PIECE_OCTAVE_SEMITONES  # lawcheck: L028 midi -> pitch class
    return (seat.compass[0] <= midi <= seat.compass[1] and (pos == seat.base_pos or not raised_or_off(
        window=window, pc=pc, outline=outline))
            and on_own_side(midi=midi, clear_midi=window.clear_midi, fig_is_upper=window.runner_above))


def raised_or_off(*, window: SpunWindow, pc: int, outline: bool) -> bool:
    """A to-be-raised tone, or under *outline* a tone off the window's chord: never a co-run candidate but the root."""
    return pc in window.chord.raised_pcs or (outline and pc not in window.chord.chord_pcs)


def corun_pinned(onset: SpunOnset) -> int:
    """A pinned co-run onset's note: the window's root at the register seat."""
    return onset.window.seat.base_pos


def corun_drawn(onset: SpunOnset) -> None:
    """No drawn contour (A3b.3): the co-run's shape is its solve's."""
    del onset


def corun_order(onset: SpunOnset, state: LineState, *, picks: Mapping[Fraction, int], literal: CoRunLiteral) -> list[int]:
    """The solved note first, the rest by the peer's `local_key`."""
    planned: int = picks[onset.onset]
    rest = sorted((p for p in band_candidates(onset, literal=literal) if p != planned),
                  key=lambda p: local_key(onset, state.prev_pos, p))
    return [planned, *rest]


def corun_profile(*, literal: CoRunLiteral) -> LineProfile:
    """The co-run's line profile (`planner.spun_line_profile`'s table)."""
    return LineProfile(name="corun", pinned=corun_pinned, drawn=corun_drawn,
                       binder=partial(corun_order, literal=literal), max_step=PEER_MAX_STEP, compound=True,
                       octave_carry=True, turn=TURN_FREE if literal.outline else TURN_LEAP, tritone_change=False,
                       tritone_every=True, tritone_seam=True, floor=False, lane=False, attack=True,
                       rocks=False, chordal_free=literal.outline)


def corun_adapter(*, grid: HarmonicGrid, literal: CoRunLiteral) -> SpunAdapter:
    """The co-run's adapter before its turn is solved: its order is bound per span (`spun_line_chain.bind_solved`)."""
    return SpunAdapter(onsets_of=partial(_window_onsets, literal=literal), onset_at=sustained_onset,
                       cands=partial(band_candidates, literal=literal), order=_unsolved, begin=line_start,
                       step=line_advance, prefix=solved_prefix, neutral=LineState(prev_pos=None), seeded=True,
                       grid=grid, profile=corun_profile(literal=literal))


def _window_onsets(window: SpunWindow, *, literal: CoRunLiteral) -> list[Fraction]:
    return list(literal.onsets[window.key])


def _unsolved(onset: SpunOnset, state: LineState) -> list[int]:
    raise AssertionError(f"window {onset.window.key}: the co-run is walked only after its turn is solved "
                         f"(spun_corun_fill binds the solved order before span_line)")
