"""The SPUN line families as fill 2 reads them (docs/Tier3_Design/figure_memory.md S4.1 "The kernel", S4.3, S6).

Three families have a line L may plan, and each is one `SpunAdapter` -- the line kernel's `LineAdapter` over the
family's per-onset realizer functions (its onsets, its per-onset context, its candidates after its hard filters, its
ranker under its state, its `start` and `advance`), handing the kernel its own D013 veto for G, seeded with the
window's two tails at every spun window and span seam (S4.2 change 3), and its protection keys for L: the moving PEER
(`spun_dialogue`, `spun_peer`), the HELD support (`spun_support`) and the LEAPING bass (`spun_leapbass`). Since stage
M1w (S4.2 "M1w") the peer's adapter is the SOLVED peer, built in `planner.spun_line_peer` and passed in (`families`'
*peer*). The leaping bass is *drawn_bass* (`planner.spun_line_bass`, the bass under a drawn Bach bar) where the
piece's leaping-bass spans carry one -- every 2/4, 3/4 and 4/4 praeludium since design C -- else BWV 850's every-beat
adapter here (a 6/8 praeludium, under the hull floor: `spun_lines._lines` passes None).

Two families are FIXED layers (S4.3 "Fixed layers"): G is their whole line and L never recomputes it, so they are no
adapter. Each is its own window step over the same windows: the SUSPENSION, whose lean makes its onsets
pitch-dependent (S4.2), and the parallel SHADOW, a locked sixth with no veto -- and its `shadow_ordered` is no
ranking of its candidates: it seats the one locked sixth by the window's seam shift, a state-held octave its
state-free `shadow_candidates` does not list, so an adapter over it would hand the kernel a G note outside the
candidates (the wave-A review's item, closed by declaring the shadow fixed).

The protection keys (S4.3 "Protected, relative to G"): the STATE-FREE keys are c1 (`attack`, the dissonance form:
dissonant or not, and the semitone class `abs(interval) % 12` where dissonant), c2 (`held`, the same against every
runner note sounding while the note does), the state-free half of the family's safety prefix (item 3), the lane
(item 4) and the owed root with its octave (item 5); the EDGE keys are the prefix keys that read the previous note.
The peer's PINNED-row prefix is its ranker's own key (`spun_peer_rank._peer_key`), cut per row (`_peer_prefix`; its
other rows, since M1w, are the solved line's, `planner.spun_line_peer.solved_prefix`); the held support's is its
ranker's own key too (`spun_support.support_key`), cut at its first three keys.

`families` maps every spun family to its adapter or its fixed window step; its key set is SPUN_FIGURE_FAMILIES
(asserted), the coupling `realize_spun_delegate._LABELS` holds for the render.
"""
from collections.abc import Callable, Hashable, Sequence
from dataclasses import dataclass, field
from fractions import Fraction
from typing import Any

from common.constants_figuration import (
    DIATONIC_DEGREE_COUNT,
    FIGURE_FAMILY_CORUN,
    FIGURE_FAMILY_DIALOGUE,
    FIGURE_FAMILY_GESTURE,
    FIGURE_FAMILY_LEAPBASS,
    FIGURE_FAMILY_PARALLEL,
    FIGURE_FAMILY_SUSPENSION,
    SPUN_FIGURE_FAMILIES,
)
from common.constants_piece import PIECE_OCTAVE_SEMITONES
from common.domain import HarmonicGrid, Note
from common.domain_line_plan import RawNote
from planner.line_kernel_types import Mark, Place
from planner.spun_line_profile import LineProfile
from realizer.spun_leapbass import _move_class, leap_onset, leap_onsets, leap_ordered
from realizer.spun_parallel import spin_bar_parallel
from realizer.spun_peer_rank import PeerState, _peer_key
from realizer.spun_request import SpunOnset, SpunWindow, window_strikes
from realizer.spun_support import (HeldState, SupportState, held_advance, held_start, support_advance,
                                   support_candidates, support_key, support_ordered, support_start)
from realizer.spun_suspension import spin_bar_suspension
from realizer.spun_vertical import _consonance_rank, parallel_veto, sustained_onset, veto_lines
from theory.chord_spelling import QUALITY_OFFSETS, SEVENTH_QUALITIES, identify_quality
from theory.grid_harmony import slot_at

# A key's levels as (state-free, edge): what `SpunAdapter.prefix` returns for a candidate.
Prefix = tuple[tuple[int, ...], tuple[int, ...]]
# The peer's safety prefix per ranker row, as (state-free, edge) indices into `_peer_key`'s tuple (S4.3 item 3's
# table): pinned `cons, clear, root | tier`; change `cons, clear, chord | tritone, tier`; strong `cons, clear, rub |
# tier`; weak `clear, rub | tier, melodic`. Since stage M1w only the pinned row is read (the solved peer's
# `planner.spun_line_peer.solved_prefix`; its other rows are the solved line's).
_PEER_ROWS: dict[str, tuple[tuple[int, ...], tuple[int, ...]]] = {
    "pinned": ((0, 1, 2), (3,)), "change": ((1, 2, 3), (0, 4)), "strong": ((1, 2, 3), (0,)), "weak": ((2, 3), (0, 1))}
# The held support's safety prefix: its ranker key's first three keys, root owed, consonance, clearance.
_HELD_PREFIX: int = 3
# `_consonance_rank`'s dissonance (c1, c2's form).
_DISSONANT: int = 2
# A window step: (window, threaded position) -> (notes, position), the fixed families' G.
FixedStep = Callable[[SpunWindow, int | None], tuple[list[RawNote], int]]


def _peer_prefix(onset: SpunOnset, state: PeerState, pos: int) -> Prefix:
    """The peer's prefix: its own ranker key, cut at its row (the row is `_peer_key`'s branch, read state-free)."""
    row: str = ("pinned" if onset.states_root else "change" if onset.change_pcs else
                "strong" if onset.strong else "weak")
    prev: int = state.prev_pos if state.prev_pos is not None else onset.window.seat.base_pos
    key: tuple[int, ...] = _peer_key(pos=pos, onset=onset, state=state, prev=prev)
    free, edge = _PEER_ROWS[row]
    return tuple(key[i] for i in free), tuple(key[i] for i in edge)


def _held_prefix(onset: SpunOnset, state: HeldState | SupportState, pos: int) -> Prefix:
    """The held support's prefix `root_owed, cons, clear`: its ranker key's first three keys (`spun_support.support_key`),
    every one state-free (the voice-leading target the key ends on is never read here)."""
    return support_key(onset=onset, pos=pos, target=onset.window.seat.base_pos, want=frozenset())[:_HELD_PREFIX], ()


def _leap_prefix(onset: SpunOnset, state: HeldState, pos: int) -> Prefix:
    """The leaping bass's prefix `move, floor` then the support's (`spun_leapbass._strike_order`): `move` reads the
    previous strike (an edge key; a span's first strike has none, class 0), the rest are state-free."""
    seat = onset.window.seat
    midi: int = seat.pos_midi(pos)
    move: int = 0 if state.prev_pos is None else _move_class(abs(midi - seat.pos_midi(state.prev_pos)))
    return (1 if midi < seat.pos_midi(seat.base_pos) else 0, *_held_prefix(onset, state, pos)[0]), (move,)


def _contact(*, mine: int, against: int, name: str) -> Mark:
    """c1 / c2 in the dissonance form: whether *mine* is dissonant against *against* (`_consonance_rank`), and where
    it is, its semitone class -- the rank's own reduction, so a major seventh never stands in for a minor second."""
    diss: bool = _consonance_rank(against - mine) == _DISSONANT
    return Mark(name=name, level=int(diss), form=abs(against - mine) % PIECE_OCTAVE_SEMITONES if diss else 0)  # lawcheck: L028 the rank's own reduction


def _seventh(*, grid: HarmonicGrid, onset: Fraction) -> int | None:
    """The chord's seventh as a pitch class (item 12): its stack's top where the slot's chord names a seventh
    quality; a triad, or a chord no template names, has none."""
    slot = slot_at(grid=grid, onset=onset)
    quality: str | None = identify_quality(root_pc=slot.root_pc, pcs=slot.chord_pcs)
    if quality not in SEVENTH_QUALITIES:
        return None
    return (slot.root_pc + max(QUALITY_OFFSETS[quality])) % PIECE_OCTAVE_SEMITONES  # lawcheck: L028 pitch-class fold


def window_place(*, window: SpunWindow, grid: HarmonicGrid, onset: Fraction, end: Fraction) -> Place:
    """Where a second-voice note of *window* sits (`line_kernel_types.Place`): every family's, fixed or planned. What
    the speller can re-spell there is no fact of the place but of G's surface, which fill 2 reads per span
    (`planner.spun_line_spelling`, A.0 R33b)."""
    return Place(part=window.part, bar=window.key[0], onset=onset, end=end, window=window.key,
                 quality=window.chord.quality_pcs, seventh=_seventh(grid=grid, onset=window.bounds[0]))


@dataclass(frozen=True, eq=False)
class SpunAdapter:
    """One spun family as the line kernel reads it (`planner.line_kernel.LineAdapter`). Its fields are the family's
    per-onset functions; `neutral` is a state the state-free keys are read under (they read none of it); `seeded`
    is whether its veto reads the window's two tails (every family's does, S4.2 change 3); `grid` names each window
    chord's seventh; `profile` a SOLVED family's line profile (None for a family the solve never reads)."""
    onsets_of: Callable[[SpunWindow], list[Fraction]]
    onset_at: Callable[[SpunWindow, int, Sequence[Fraction]], SpunOnset]
    cands: Callable[[SpunOnset], list[int]]
    order: Callable[[SpunOnset, Any], list[int]]
    begin: Callable[[SpunWindow, int | None], Any]
    step: Callable[[Any, SpunOnset, int], Any]
    prefix: Callable[[SpunOnset, Any, int], Prefix]
    neutral: Hashable
    seeded: bool
    grid: HarmonicGrid
    profile: LineProfile | None = field(default=None, kw_only=True)

    def onsets(self, *, window: SpunWindow) -> tuple[Fraction, ...]:
        return tuple(self.onsets_of(window))

    def onset(self, *, window: SpunWindow, j: int, onsets: tuple[Fraction, ...]) -> SpunOnset:
        return self.onset_at(window, j, onsets)

    def place(self, *, onset: SpunOnset) -> Place:
        return window_place(window=onset.window, grid=self.grid, onset=onset.onset, end=onset.end)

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

    def free_marks(self, *, onset: SpunOnset, pos: int) -> tuple[Mark, ...]:
        """c1, c2, the state-free prefix keys, the lane and -- at a pinned onset -- the owed root's octave."""
        window, seat = onset.window, onset.window.seat
        midi, pos_off = seat.pos_midi(pos), pos - seat.base_pos
        held = (_contact(mine=midi, against=m, name="held") for o, d, m, _g in window.runner_notes
                if o < onset.end and o + d > onset.onset)
        rooted = pos_off % DIATONIC_DEGREE_COUNT == 0  # lawcheck: L028 diatonic-octave residue: a root
        root = (Mark(name="root", level=int(not rooted), form=pos_off // DIATONIC_DEGREE_COUNT if rooted else 0),
                ) if onset.states_root else ()
        return (_contact(mine=midi, against=onset.fig_midi, name="attack"), *held,
                *(Mark(name="prefix", level=k, form=0) for k in self.prefix(onset, self.neutral, pos)[0]),
                Mark(name="lane", level=int(not seat.lane[0] <= midi <= seat.lane[1]), form=0), *root)

    def edge_marks(self, *, onset: SpunOnset, state: Hashable, pos: int) -> tuple[Mark, ...]:
        return tuple(Mark(name="prefix", level=k, form=0) for k in self.prefix(onset, state, pos)[1])

    def vetoed(self, *, onset: SpunOnset, picks: tuple[tuple[Any, int], ...], pos: int) -> bool:
        """The family's own D013 veto (`spun_vertical.parallel_veto`) over the window's figure and the voice's notes
        so far in the window, each seeded with the window's tail where the family is (`veto_lines`)."""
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


def families(*, grid: HarmonicGrid, peer: SpunAdapter,
             drawn_bass: SpunAdapter | None) -> dict[str, SpunAdapter | FixedStep]:
    """Every spun family's G: an adapter, or a fixed window step, every adapter's veto seeded (S4.2 change 3). The
    moving *peer* is the SOLVED peer (stage M1w: `planner.spun_line_peer.peer_adapter`, its order bound per span); the
    leaping bass is *drawn_bass* where the piece's leaping-bass spans carry a drawn Bach bar
    (`planner.spun_line_bass.bass_adapter`), else BWV 850's every-beat strike below (a 6/8 praeludium: the drawn
    bass's metre is under the hull floor, figure_memory.md S4.2 "M1w")."""
    table: dict[str, SpunAdapter | FixedStep] = {
        FIGURE_FAMILY_DIALOGUE: peer,
        FIGURE_FAMILY_GESTURE: SpunAdapter(
            onsets_of=window_strikes, onset_at=sustained_onset, cands=support_candidates, order=support_ordered,
            begin=support_start, step=support_advance, prefix=_held_prefix,
            neutral=SupportState(prev_pos=None, want=frozenset()), seeded=True,
            grid=grid),
        FIGURE_FAMILY_LEAPBASS: drawn_bass if drawn_bass is not None else SpunAdapter(
            onsets_of=leap_onsets, onset_at=leap_onset, cands=support_candidates, order=leap_ordered,
            begin=held_start, step=held_advance, prefix=_leap_prefix, neutral=HeldState(prev_pos=None), seeded=True,
            grid=grid),
        FIGURE_FAMILY_SUSPENSION: _suspension,
        FIGURE_FAMILY_PARALLEL: spin_bar_parallel,
        FIGURE_FAMILY_CORUN: _unbound_corun,
    }
    assert set(table) == SPUN_FIGURE_FAMILIES, (
        f"fill 2 plans {sorted(table)} but the spun families are {sorted(SPUN_FIGURE_FAMILIES)}: give the new family "
        f"its adapter (or declare it fixed) here, beside its render label (realize_spun_delegate)")
    return table
