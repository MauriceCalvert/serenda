"""The moving PEER as fill 2 reads it once its span is SOLVED (stage M1w, the design C's S5, C3's S2.2, S8, S17;
figure_memory.md S4.3): the line kernel's adapter over the peer's per-onset functions, its order the solved note
first.

- **Candidates**: the peer's own (`spun_peer_rank.peer_candidates`, with a breath's long approach note kept to the
  chord at a comma: `spun_line_gates.peer_band`) -- one set for G and the solve. The planned apex is the solve's
  `apex` term (`spun_line_gates.above_apex`), a cost since the weighted sum, never a filter.
- **Order** (`solved_order`): the span's solved note first; the rest by `local_key` under G's own previous note
  `(clear, rub, off-chord, tier, repeat, cons, step, seat)`. G's seeded D013 veto still walks past a solved note it
  refuses; at the gate the walk takes every solved note.
- **State**: the previous position only (`LineState`).
"""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from fractions import Fraction
from functools import partial

from common.constants_piece import PIECE_OCTAVE_SEMITONES
from common.domain_register import RegisterFrame
from planner.spun_line_families import SpunAdapter
from planner.spun_line_gates import above_apex, peer_band
from planner.spun_line_profile import TURN_EVERY, LineProfile, no_contour
from planner.spun_line_weights import PEER_MAX_STEP
from realizer.spun_dialogue import _window_onsets
from realizer.spun_peer_rank import PeerState, _peer_key
from realizer.spun_request import SpunOnset, SpunWindow
from realizer.spun_vertical import _consonance_rank, clears_the_figure, sustained_onset

# The span-start reading of a pinned onset: no previous note, no direction, no owed quality tone.
_FRESH: PeerState = PeerState(prev_pos=None, prev_dir=0, want=frozenset())


@dataclass(frozen=True)
class LineState:
    """A solved line's walk state: the previous position (None at the span's first onset)."""
    prev_pos: int | None


def line_start(window: SpunWindow, prev_pos: int | None) -> LineState:
    return LineState(prev_pos=prev_pos)


def line_advance(state: LineState, onset: SpunOnset, pos: int) -> LineState:
    return LineState(prev_pos=pos)


def pinned_pick(onset: SpunOnset, *, frame: RegisterFrame) -> int:
    """A pinned onset's note: today's pinned key read at the span-start reading (the seat as the previous note) --
    the plan's root at the plan's octave, a pure function of the plan (C S2.1) -- the planned apex kept first (its
    `apex` term, a cost since the weighted sum)."""
    base: int = onset.window.seat.base_pos
    return min(peer_band(onset), key=lambda p: (above_apex(onset, p, frame=frame),
                                                _peer_key(pos=p, onset=onset, state=_FRESH, prev=base)))


def local_key(onset: SpunOnset, prev_pos: int | None, pos: int) -> tuple[int, ...]:
    """G's order among the candidates after the solved note (module docstring)."""
    window = onset.window
    midi: int = window.seat.pos_midi(pos)
    clear: int = int(not clears_the_figure(midi=midi, clear_midi=window.clear_midi, fig_is_upper=window.runner_above))
    rub: int = int(midi % PIECE_OCTAVE_SEMITONES in onset.rub_pcs)  # lawcheck: L028 midi -> pitch class
    nct: int = int(midi % PIECE_OCTAVE_SEMITONES not in window.chord.chord_pcs)  # lawcheck: L028 midi -> pitch class
    step: int = 0 if prev_pos is None else abs(pos - prev_pos)
    return (clear, rub, nct, int(step > PEER_MAX_STEP), int(prev_pos is not None and pos == prev_pos),
            _consonance_rank(onset.fig_midi - midi), step, abs(pos - window.seat.base_pos), pos)


def solved_order(onset: SpunOnset, state: LineState, *, picks: Mapping[Fraction, int], frame: RegisterFrame) -> list[int]:
    """The solved note first, the rest by `local_key` (module docstring)."""
    planned: int = picks[onset.onset]
    rest = sorted((p for p in peer_band(onset) if p != planned),
                  key=lambda p: (above_apex(onset, p, frame=frame), local_key(onset, state.prev_pos, p)))
    return [planned, *rest]


def peer_adapter(*, frame: RegisterFrame) -> SpunAdapter:
    """The moving peer's adapter before its span is solved: its order is bound per span (`with_picks`)."""
    return SpunAdapter(onsets_of=_window_onsets, onset_at=sustained_onset,
                       cands=peer_band, order=_unsolved, begin=line_start,
                       step=line_advance, seeded=True, profile=peer_profile(frame=frame))


def peer_profile(*, frame: RegisterFrame) -> LineProfile:
    """The solved peer's line profile: M1w's non-bass branch, restated (`planner.spun_line_profile`)."""
    return LineProfile(name="peer", pinned=partial(pinned_pick, frame=frame), drawn=no_contour,
                       binder=partial(solved_order, frame=frame), max_step=PEER_MAX_STEP, turn=TURN_EVERY,
                       tritone_change=True, tritone_every=False, tritone_seam=True, floor=False, lane=True, attack=False,
                       rocks=True, chordal_free=False, above_apex=partial(above_apex, frame=frame))


def _unsolved(onset: SpunOnset, state: LineState) -> list[int]:
    raise AssertionError(f"window {onset.window.key}: the peer is walked only after its span is solved -- "
                         f"spun_line_chain binds the solved order (with_picks) before span_line")
