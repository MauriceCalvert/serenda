"""Hand-built ``SpunWindow`` / ``SpunOnset`` fixtures for the spun families' per-onset tests (figure_memory.md S6).

The families take one window object and one onset object over it, so a test that pins one ranking key states the
few fields it means and lets the rest default here -- a defaulted FIXTURE argument, never a defaulted contract field
(`spun_request_contract_test` holds the contract to that). ``rank_peer`` / ``rank_support`` route a
keyword-spelled ranking question (the figure note, the extreme, the seat, the previous position, the onset's flags)
through ``(onset, state)``, the signature the rankers take. ``g_window`` runs G over one window: the line kernel's
greedy walk (`planner.line_kernel.greedy_line`) over the family's adapter (`planner.spun_line_families`), its ranker
resumed at a stated previous position -- the walk fill 2 runs window by window.
"""
from collections.abc import Hashable, Sequence
from dataclasses import dataclass
from fractions import Fraction
from typing import Any

from common.constants_figuration import DIATONIC_DEGREE_COUNT
from common.domain import HarmonicGrid, Note, RootPin
from common.domain_breath import BreathTouch
from common.domain_leapbass import BassOnset
from common.domain_line_plan import RawNote
from common.testing.dto_builders import a_slot
from planner.line_kernel import greedy_line
from planner.spun_line_families import SpunAdapter, _peer_prefix, families
from realizer.spun_dialogue import _window_onsets
from realizer.spun_peer import peer_advance, peer_start
from register.skeleton import PosMidi, key_pos_midi
from realizer.spun_peer_rank import PeerState, peer_candidates, ranked_peer_positions
from realizer.spun_request import PeerWindow, SpunOnset, SpunWindow, WindowChord, WindowSeat
from realizer.spun_support import _ranked_support_positions
from realizer.spun_vertical import figure_clear_midi, sustained_onset

# The whole MIDI range: a lane that never binds, so the peer's ranked `in_window` key is the constant 0.
ANY_LANE: tuple[int, int] = (0, 127)
_WHOLE_BAR: tuple[Fraction, Fraction] = (Fraction(0), Fraction(1))


def a_spun_window(
    *, runner_notes: Sequence[RawNote] = (), base_pos: int = 24, runner_above: bool = True,
    compass: tuple[int, int] = (29, 89), pos_midi: PosMidi | None = None, lane: tuple[int, int] = ANY_LANE,
    clear_midi: int | None = None, bounds: tuple[Fraction, Fraction] = _WHOLE_BAR,
    bar_span: tuple[Fraction, Fraction] | None = None, metre: tuple[int, int] = (4, 4),
    raised_pcs: frozenset[int] = frozenset(), quality_pcs: frozenset[int] = frozenset(),
    chord_pcs: frozenset[int] = frozenset(), root_pin: RootPin | None = None, peer: PeerWindow | None = None,
    prev_runner: tuple[Note, ...] = (), prev_second: tuple[Note, ...] = (), key: tuple[int, int] = (1, 0),
    breath: BreathTouch | None = None, bass: tuple[BassOnset, ...] | None = None,
) -> SpunWindow:
    """A window of C major by default: the runner part 0 over the second voice part 1. *clear_midi* defaults to the
    runner notes' extreme on the second voice's side (0 for a window with no runner notes)."""
    notes: tuple[RawNote, ...] = tuple(runner_notes)
    extreme: int = clear_midi if clear_midi is not None else (
        figure_clear_midi(fig_notes=notes, fig_is_upper=runner_above) if notes else 0)
    return SpunWindow(
        part=1, runner=0, key=key, bounds=bounds, bar_span=bar_span if bar_span is not None else bounds,
        metre=metre, runner_notes=notes, runner_above=runner_above, clear_midi=extreme,
        seat=WindowSeat(base_pos=base_pos, compass=compass,
                        pos_midi=pos_midi if pos_midi is not None else key_pos_midi("C"), lane=lane),
        chord=WindowChord(raised_pcs=raised_pcs, quality_pcs=quality_pcs, chord_pcs=chord_pcs, root_pin=root_pin),
        peer=peer, prev_runner=prev_runner, prev_second=prev_second, breath=breath, bass=bass)


def an_onset(
    *, window: SpunWindow, fig_midi: int, strong: bool = True, fig_dir: int = 0, states_root: bool = False,
    rub_pcs: frozenset[int] = frozenset(), change_pcs: frozenset[int] = frozenset(), approach: int | None = None,
) -> SpunOnset:
    """The window's first onset, sounding the whole window, with the per-onset values stated outright."""
    return SpunOnset(
        window=window, j=0, onset=window.bounds[0], end=window.bounds[1], strong=strong, fig_midi=fig_midi,
        fig_dir=fig_dir, rub_pcs=rub_pcs, states_root=states_root, change_pcs=change_pcs, approach=approach)


def rank_peer(
    *, fig_midi: int, clear_midi: int, base_pos: int, fig_is_upper: bool, prev_pos: int | None, fig_dir: int,
    is_strong: bool, states_root: bool, inst_low: int, inst_high: int, pos_midi: PosMidi, window: tuple[int, int],
    prev_dir: int = 0, raised_pcs: frozenset[int] = frozenset(), want: frozenset[int] = frozenset(),
    approach_midi: int | None = None, change_pcs: frozenset[int] = frozenset(), rub_pcs: frozenset[int] = frozenset(),
) -> list[int]:
    """`spun_peer_rank.ranked_peer_positions` at one onset, every input spelled as a keyword (*window* is the lane)."""
    spun = a_spun_window(base_pos=base_pos, runner_above=fig_is_upper, compass=(inst_low, inst_high),
                         pos_midi=pos_midi, lane=window, clear_midi=clear_midi, raised_pcs=raised_pcs,
                         peer=PeerWindow(pattern=(), rates=(), approach=approach_midi))
    onset = an_onset(window=spun, fig_midi=fig_midi, strong=is_strong, fig_dir=fig_dir, states_root=states_root,
                     rub_pcs=rub_pcs, change_pcs=change_pcs, approach=approach_midi)
    return ranked_peer_positions(onset, PeerState(prev_pos=prev_pos, prev_dir=prev_dir, want=want))


def rank_support(
    *, fig_midi: int, clear_midi: int, base_pos: int, fig_is_upper: bool, prev_pos: int | None, inst_low: int,
    inst_high: int, pos_midi: PosMidi, raised_pcs: frozenset[int] = frozenset(), want: frozenset[int] = frozenset(),
    state_root: bool = False,
) -> list[int]:
    """`spun_support._ranked_support_positions` at one onset, every input spelled as a keyword."""
    spun = a_spun_window(base_pos=base_pos, runner_above=fig_is_upper, compass=(inst_low, inst_high),
                         pos_midi=pos_midi, clear_midi=clear_midi, raised_pcs=raised_pcs)
    return _ranked_support_positions(
        onset=an_onset(window=spun, fig_midi=fig_midi, states_root=state_root), prev_pos=prev_pos, want=want)


@dataclass(frozen=True, eq=False)
class _From:
    """A family's adapter whose ranker starts at *prev_pos*, the second voice's position before the window."""
    base: SpunAdapter
    prev_pos: int | None

    def __getattr__(self, name: str) -> Any:
        return getattr(self.base, name)

    def start(self, *, window: SpunWindow, state: Hashable | None) -> Hashable:
        return self.base.begin(window, self.prev_pos) if state is None else self.base.start(window=window, state=state)


def ranked_peer_adapter(*, grid: HarmonicGrid) -> SpunAdapter:
    """The moving peer walked by its per-onset RANKER (`spun_peer_rank.ranked_peer_positions`), unsolved: what a
    one-window unit test of the peer's ranking walks. Fill 2 walks the SOLVED peer (`planner.spun_line_peer`, stage
    M1w); this adapter exists for the ranker's own tests."""
    return SpunAdapter(onsets_of=_window_onsets, onset_at=sustained_onset, cands=peer_candidates,
                       order=ranked_peer_positions, begin=peer_start, step=peer_advance, prefix=_peer_prefix,
                       neutral=PeerState(prev_pos=None, prev_dir=0, want=frozenset()), seeded=True, grid=grid)


def fixture_families(*, grid: HarmonicGrid) -> dict[str, object]:
    """`spun_line_families.families` with the ranked peer and BWV 850's leaping bass."""
    return families(grid=grid, peer=ranked_peer_adapter(grid=grid), drawn_bass=None)


def g_window(*, family: str, window: SpunWindow, prev_pos: int | None) -> tuple[list[RawNote], int]:
    """G over one *window* of *family*'s second voice, its ranker resumed at *prev_pos*: the window's notes, as fill 2
    writes them (onset, duration, MIDI, the position's degree), and its last position. The window's chord is a C-major
    tonic over its bounds (the seventh the kernel reads names none)."""
    grid = HarmonicGrid(slots=(a_slot(start=window.bounds[0], end=window.bounds[1]),))
    adapter = fixture_families(grid=grid)[family]
    assert isinstance(adapter, SpunAdapter), f"{family} is a fixed family: its G is its own window step"
    layers = greedy_line(adapter=_From(base=adapter, prev_pos=prev_pos), windows=[window])
    return ([(lay.place.onset, lay.place.end - lay.place.onset, lay.midi, lay.pick % DIATONIC_DEGREE_COUNT + 1)
             for lay in layers], layers[-1].pick)
