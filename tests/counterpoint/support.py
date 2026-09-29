# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""Shared fixtures for the counterpoint-solver conformance suite (design S6).

Not a test file (no _test suffix); imported by the conformance tests.
"""

from fractions import Fraction

from ortools.sat.python import cp_model

from common.domain import HarmonicSlot, Note
from counterpoint.duration_window import DurationWindow, default_window
from counterpoint.frame import MODE_PLAIN, SolveFrame
from counterpoint.laws import build_legal_model
from counterpoint.model_grid import GridModel

# The solver's subject-hard kinds, the legality oracle's filter. Test-local by design: it is NOT
# common.constants_piece.SUBJECT_CLASS_HARD_KINDS -- `beat_octaves` (W4) is a subject law here, and
# must stay out of that production set, which gates episode_exchange's seats (a seat prices the
# class, never vetoes it; counterpoint.laws).
SUBJECT_HARD_KINDS: frozenset[str] = frozenset({
    "parallel_perfect", "unprepared_dissonance", "exposed_second",
    "voice_crossing", "range", "beat_octaves",
})


def tonic_slot(key: str, root_pc: int, start: Fraction, end: Fraction) -> HarmonicSlot:
    return HarmonicSlot(
        start=start, end=end, local_key=key, function="T", numeral="I", root_pc=root_pc,
        chord_pcs=frozenset({root_pc, (root_pc + 4) % 12, (root_pc + 7) % 12}),
        raised_natural_pcs=frozenset(), is_dominant_prep=False,
    )


def dominant_slot(
    key: str, dom_pc: int, raised: frozenset[int], start: Fraction, end: Fraction,
) -> HarmonicSlot:
    return HarmonicSlot(
        start=start, end=end, local_key=key, function="D", numeral="V", root_pc=dom_pc,
        chord_pcs=frozenset({dom_pc, (dom_pc + 4) % 12, (dom_pc + 7) % 12}),
        raised_natural_pcs=raised, is_dominant_prep=True,
    )


def make_frame(
    *, key: str = "C", metre: tuple[int, int] = (4, 4),
    window: DurationWindow | None = None, slots: tuple[HarmonicSlot, ...] | None = None,
    n_bars: int = 2, invertibility: str = MODE_PLAIN,
    ranges: dict[int, tuple[int, int]] | None = None,
) -> SolveFrame:
    win: DurationWindow = window or default_window()
    bar: Fraction = Fraction(metre[0], metre[1])
    if slots is None:
        slots = (tonic_slot(key, 0, Fraction(0), bar * n_bars),)   # `key` is the slots' spelling context
    return SolveFrame(
        metre=metre, window=win, slots=slots,
        voice_ranges=ranges or {0: (60, 84), 1: (48, 72)},
        n_bars=n_bars, invertibility=invertibility,
    )


def _solve(gm: GridModel) -> cp_model.CpSolver:
    solver = cp_model.CpSolver()
    solver.parameters.num_workers = 1
    return solver


def feasible(gm: GridModel) -> bool:
    solver = _solve(gm)
    status = solver.solve(gm.model)
    return status in (cp_model.OPTIMAL, cp_model.FEASIBLE)


def pin_attacks(gm: GridModel, v: int, attacks: list[int]) -> None:
    """Force voice v's attack pattern (a rhythm). Length must equal n_cells."""
    assert len(attacks) == gm.n_cells, "attack pattern length must equal n_cells"
    for c, a in enumerate(attacks):
        gm.model.add(gm.attack[v][c] == a)


def pin_realised(gm: GridModel, v: int, cells_midi: list[int]) -> None:
    """Force voice v's sounding midi per cell. Attack pattern is derived: cell 0 and
    every cell whose midi differs from the previous is an attack (a repeated pitch stays
    a single note, matching the checker's re-struck-pedal read only where pitches equal)."""
    assert len(cells_midi) == gm.n_cells
    gm.model.add(gm.attack[v][0] == 1)
    for c in range(gm.n_cells):
        gm.model.add(gm.midi[v][c] == cells_midi[c])
        if c > 0 and cells_midi[c] == cells_midi[c - 1]:
            gm.model.add(gm.attack[v][c] == 0)


def cells_from_notes(
    durations: list[Fraction], midis: list[int], unit: Fraction, n_cells: int,
) -> list[int]:
    """Expand a note list (durations + one midi each) to a per-cell sounding-midi list."""
    cells: list[int] = []
    for dur, midi in zip(durations, midis):
        span = dur / unit
        assert span.denominator == 1, f"duration {dur} is off the {unit} grid"
        cells.extend([midi] * int(span))
    assert len(cells) == n_cells, f"notes fill {len(cells)} cells, frame has {n_cells}"
    return cells


def detector_hard_faults(notes: list[Note], frame: SolveFrame) -> list:
    """Run the real check_piece with range enabled, return the subject-hard
    faults only (the legality oracle, design S6)."""
    from checker.pair_scope import PAIR_DEFAULT
    from checker.piece_checker import check_piece
    faults = check_piece(
        notes, metre=frame.metre,
        voice_ranges=frame.voice_ranges, pairs=PAIR_DEFAULT,
    )
    return [f for f in faults if f.kind in SUBJECT_HARD_KINDS]


def build(frame: SolveFrame) -> GridModel:
    gm, _vt, _md = build_legal_model(frame=frame)
    return gm
