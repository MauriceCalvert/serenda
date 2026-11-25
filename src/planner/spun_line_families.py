"""The SPUN line families as fill 2 reads them (docs/Tier3_Design/figure_memory.md S4.1 "The kernel", S6).

Three families walk a line, each one `SpunAdapter` -- the line kernel's `LineAdapter` over the family's per-onset
realizer functions (its onsets, its per-onset context, its candidates after its hard filters, its ranker under its
state, its `start` and `advance`), handing the kernel its own D013 veto for G, seeded with the window's two tails at
every spun window and span seam (S4.2 change 3) -- a FAULT G ranks last, never a veto, since 2026-10-07 -- : the
moving PEER (`spun_dialogue`, `spun_peer`), the HELD support
(`spun_support`) and the LEAPING bass (`spun_leapbass`). Since stage M1w (S4.2 "M1w") the peer's adapter is the SOLVED
peer, built in `planner.spun_line_peer` and passed in (`families`' *peer*). The leaping bass is *drawn_bass*
(`planner.spun_line_bass`, the bass under a drawn Bach bar) where the piece's leaping-bass spans carry one -- every
2/4, 3/4 and 4/4 praeludium since design C, and 9/8 by the floor ruling of 2026-11-25 -- else BWV 850's every-beat adapter here (a 6/8 praeludium, under the hull
floor: `spun_lines._lines` passes None).

Two families are FIXED (S4.3 "Fixed layers"): G is their whole line, so they are no adapter. Each is its own window
step over the same windows: the SUSPENSION, whose lean makes its onsets pitch-dependent (S4.2), and the parallel
SHADOW, a locked sixth with no veto -- and its `shadow_ordered` is no ranking of its candidates: it seats the one locked
sixth by the window's seam shift, a state-held octave its state-free `shadow_candidates` does not list (the wave-A
review's item, closed by declaring the shadow fixed).

(The adapters' protection keys -- L's state-free and edge prefix keys, its marks -- went with L, deleted 2026-10-07:
survey_2026-10-07_constraints S4, his answer 8.)

`families` maps every spun family to its adapter or its fixed window step; its key set is SPUN_FIGURE_FAMILIES
(asserted), the coupling `realize_spun_delegate._LABELS` holds for the render.
"""
from collections.abc import Callable, Hashable, Sequence
from dataclasses import dataclass, field
from fractions import Fraction
from typing import Any

from common.constants_figuration import (
    FIGURE_FAMILY_CORUN,
    FIGURE_FAMILY_DIALOGUE,
    FIGURE_FAMILY_GESTURE,
    FIGURE_FAMILY_LEAPBASS,
    FIGURE_FAMILY_PARALLEL,
    FIGURE_FAMILY_SUSPENSION,
    SPUN_FIGURE_FAMILIES,
)
from common.domain import Note
from common.domain_line_plan import RawNote
from planner.line_kernel_types import Place
from planner.spun_line_profile import LineProfile
from realizer.spun_leapbass import leap_onset, leap_onsets, leap_ordered
from realizer.spun_parallel import spin_bar_parallel
from realizer.spun_request import SpunOnset, SpunWindow, window_strikes
from realizer.spun_support import (HeldState, held_advance, held_start, support_advance, support_candidates,
                                   support_ordered, support_start)
from realizer.spun_suspension import spin_bar_suspension
from realizer.spun_vertical import parallel_veto, sustained_onset, veto_lines

# A window step: (window, threaded position) -> (notes, position), the fixed families' G.
FixedStep = Callable[[SpunWindow, int | None], tuple[list[RawNote], int]]


def window_place(*, window: SpunWindow, onset: Fraction, end: Fraction) -> Place:
    """Where a second-voice note of *window* sits (`line_kernel_types.Place`)."""
    return Place(part=window.part, bar=window.key[0], onset=onset, end=end, window=window.key)


@dataclass(frozen=True, eq=False)
class SpunAdapter:
    """One spun family as the line kernel reads it (`planner.line_kernel.LineAdapter`). Its fields are the family's
    per-onset functions; `seeded` is whether its D013 read takes the window's two tails (every family's does, S4.2
    change 3); `profile` a SOLVED family's line profile (None for a family the solve never reads); `priced` a walk
    bound to its span's solve (`spun_line_chain.bind_solved`), which already priced every fault: G takes the solved
    note."""
    onsets_of: Callable[[SpunWindow], list[Fraction]]
    onset_at: Callable[[SpunWindow, int, Sequence[Fraction]], SpunOnset]
    cands: Callable[[SpunOnset], list[int]]
    order: Callable[[SpunOnset, Any], list[int]]
    begin: Callable[[SpunWindow, int | None], Any]
    step: Callable[[Any, SpunOnset, int], Any]
    seeded: bool
    profile: LineProfile | None = field(default=None, kw_only=True)
    priced: bool = field(default=False, kw_only=True)

    def onsets(self, *, window: SpunWindow) -> tuple[Fraction, ...]:
        return tuple(self.onsets_of(window))

    def onset(self, *, window: SpunWindow, j: int, onsets: tuple[Fraction, ...]) -> SpunOnset:
        return self.onset_at(window, j, onsets)

    def place(self, *, onset: SpunOnset) -> Place:
        return window_place(window=onset.window, onset=onset.onset, end=onset.end)

    def candidates(self, *, onset: SpunOnset) -> tuple[int, ...]:
        return tuple(self.cands(onset))

    def midi(self, *, onset: SpunOnset, pos: int) -> int:
        return onset.window.seat.pos_midi(pos)

    def ordered(self, *, onset: SpunOnset, state: Hashable) -> tuple[int, ...]:
        return tuple(self.order(onset, state))

    def start(self, *, window: SpunWindow, state: Hashable | None) -> Hashable:
        return self.begin(window, None if state is None else state.prev_pos)

    def advance(self, *, state: Hashable, onset: SpunOnset, pos: int) -> Hashable:
        return self.step(state, onset, pos)

    def vetoed(self, *, onset: SpunOnset, picks: tuple[tuple[Any, int], ...], pos: int) -> bool:
        """A family has no hard veto of its own (the breath's roles are `BreathAdapter`'s)."""
        return False

    def faulted(self, *, onset: SpunOnset, picks: tuple[tuple[Any, int], ...], pos: int) -> bool:
        """The family's own D013 read (`spun_vertical.parallel_veto`) over the window's figure and the voice's notes
        so far in the window, each seeded with the window's tail where the family is (`veto_lines`); never on a priced
        walk (its solve paid `d013` already)."""
        if self.priced:
            return False
        figure, seed = veto_lines(window=onset.window, seeded=self.seeded)
        sounded: list[Note] = [Note(pitch=self.midi(onset=o, pos=p), onset=o.onset, duration=o.end - o.onset,
                                    voice=o.window.part, degree=0) for o, p in picks if o.window is onset.window]
        return parallel_veto(runner=figure, second=list(seed) + sounded)(Note(
            pitch=self.midi(onset=onset, pos=pos), onset=onset.onset, duration=onset.end - onset.onset,
            voice=onset.window.part, degree=0))


def _suspension(window: SpunWindow, prev_pos: int | None) -> tuple[list[RawNote], int]:
    """The suspension's one window step (`spin_bar_suspension`, which closes on a position or refuses)."""
    notes, state = spin_bar_suspension(window, HeldState(prev_pos=prev_pos))
    return notes, state.prev_pos


def _unbound_corun(window: SpunWindow, prev_pos: int | None) -> tuple[list[RawNote], int]:
    """The families table's co-run entry: never walked -- a co-run span reads its turn's solved line (A3b.2,
    `planner.spun_lines._corun_line`)."""
    raise AssertionError(f"window {window.key}: a co-run span reached fill 2's family table unplanned; its turn is "
                         f"solved by planner.spun_corun_fill.plan_turn (prev {prev_pos})")


def families(*, peer: SpunAdapter, drawn_bass: SpunAdapter | None) -> dict[str, SpunAdapter | FixedStep]:
    """Every spun family's G: an adapter, or a fixed window step, every adapter's veto seeded (S4.2 change 3). The
    moving *peer* is the SOLVED peer (stage M1w: `planner.spun_line_peer.peer_adapter`, its order bound per span); the
    leaping bass is *drawn_bass* where the piece's leaping-bass spans carry a drawn Bach bar
    (`planner.spun_line_bass.bass_adapter`), else BWV 850's every-beat strike below (a 6/8 praeludium: the drawn
    bass's metre is under the hull floor, figure_memory.md S4.2 "M1w")."""
    table: dict[str, SpunAdapter | FixedStep] = {
        FIGURE_FAMILY_DIALOGUE: peer,
        FIGURE_FAMILY_GESTURE: SpunAdapter(
            onsets_of=window_strikes, onset_at=sustained_onset, cands=support_candidates, order=support_ordered,
            begin=support_start, step=support_advance, seeded=True),
        FIGURE_FAMILY_LEAPBASS: drawn_bass if drawn_bass is not None else SpunAdapter(
            onsets_of=leap_onsets, onset_at=leap_onset, cands=support_candidates, order=leap_ordered,
            begin=held_start, step=held_advance, seeded=True),
        FIGURE_FAMILY_SUSPENSION: _suspension,
        FIGURE_FAMILY_PARALLEL: spin_bar_parallel,
        FIGURE_FAMILY_CORUN: _unbound_corun,
    }
    assert set(table) == SPUN_FIGURE_FAMILIES, (
        f"fill 2 plans {sorted(table)} but the spun families are {sorted(SPUN_FIGURE_FAMILIES)}: give the new family "
        f"its adapter (or declare it fixed) here, beside its render label (realize_spun_delegate)")
    return table
