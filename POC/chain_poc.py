"""POC: Chain cell pairs A+B -> C+D and validate the seam.

Generates a subject pair, picks vertical cell pairs from the cell tables,
chains them using horizontal smoothness, validates the seam zone for
counterpoint faults, and writes a MIDI file with the best chains.

Run from serenda/src:
    python -m POC.chain_poc [--seed N] [--key C] [--chains 5]

Or from serenda/:
    PYTHONPATH=src python POC/chain_poc.py [--seed N]
"""

import argparse
import bisect
import logging
import random
import sys
from fractions import Fraction
from itertools import accumulate
from pathlib import Path

# Ensure src/ is on the path.
_HERE: Path = Path(__file__).resolve().parent
_ROOT: Path = _HERE.parent
_SRC: Path = _ROOT / "src"
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))

import mido

from brief.brief_resolver import resolve
from common.domain import CellTables, CompatEntry, GeneratedSubjectPair, ResolvedBrief
from subject_generator.cells import Cell
from subject_generator.constants import CONSONANT_INTERVAL_CLASSES, SLOTS_PER_WHOLE_NOTE
from subject_generator.generate import generate
from subject_generator.harmony import (
    combined_safe_intervals,
    compute_pitch_levels,
    degree_distance,
    wrap_degree,
)
from subject_generator.subject_writer import (
    AFFECTS_DIR,
    GENRES_DIR,
    TICKS_PER_QUARTER,
    degrees_to_midi_with_octave,
)

logger: logging.Logger = logging.getLogger(__name__)

OUTPUT_DIR: Path = _ROOT / "output" / "chain_poc"

# Tick grid resolution (must match cell_tables.py).
_TPW: int = SLOTS_PER_WHOLE_NOTE

# MIDI range constraints.
MIDI_FLOOR: int = 48   # C3
MIDI_CEILING: int = 84  # C6

# Minimum vertical separation (semitones).
MIN_SEP_ST: int = 3


# ---------------------------------------------------------------------------
# Tick helpers (same as cell_tables.py)
# ---------------------------------------------------------------------------

def _frac_to_tick(f: Fraction) -> int:
    t: int = int(f * _TPW)
    assert t * Fraction(1, _TPW) == f, f"Duration {f} not a multiple of 1/{_TPW}"
    return t


def _tick_to_frac(t: int) -> Fraction:
    return Fraction(t, _TPW)


# ---------------------------------------------------------------------------
# Seam checker: validates the overlap zone between two chained pairs
# ---------------------------------------------------------------------------

def check_seam(
    a_deg: list[int],
    a_ons_t: list[int],
    a_end_t: int,
    b_deg: list[int],
    b_ons_t: list[int],
    b_end_t: int,
    c_deg: list[int],
    c_ons_t: list[int],
    c_end_t: int,
    d_deg: list[int],
    d_ons_t: list[int],
    d_end_t: int,
    slide_t: int,
    safe_set: frozenset[int],
    bar_t: int,
    strong_set: frozenset[int],
) -> tuple[bool, list[str]]:
    """Check the seam zone where tail(A+B) overlaps head(C+D).

    C and D onsets are shifted by slide_t (the point where C starts).
    Returns (clean, faults) where faults is a list of human-readable strings.
    """
    faults: list[str] = []

    c_shifted: list[int] = [o + slide_t for o in c_ons_t]
    c_end_abs: int = c_end_t + slide_t
    d_shifted: list[int] = [o + slide_t for o in d_ons_t]
    d_end_abs: int = d_end_t + slide_t

    # Check cross-pair diagonals: A vs D, B vs C.
    _check_cross(
        upper_ons=a_ons_t, upper_deg=a_deg, upper_end=a_end_t,
        lower_ons=d_shifted, lower_deg=d_deg, lower_end=d_end_abs,
        safe_set=safe_set, bar_t=bar_t, strong_set=strong_set,
        label="A vs D", faults=faults,
    )
    _check_cross(
        upper_ons=c_shifted, upper_deg=c_deg, upper_end=c_end_abs,
        lower_ons=b_ons_t, lower_deg=b_deg, lower_end=b_end_t,
        safe_set=safe_set, bar_t=bar_t, strong_set=strong_set,
        label="C vs B", faults=faults,
    )

    return len(faults) == 0, faults


def _check_cross(
    upper_ons: list[int],
    upper_deg: list[int],
    upper_end: int,
    lower_ons: list[int],
    lower_deg: list[int],
    lower_end: int,
    safe_set: frozenset[int],
    bar_t: int,
    strong_set: frozenset[int],
    label: str,
    faults: list[str],
) -> None:
    """Check one cross-pair diagonal for consonance and parallel faults."""
    ov_start: int = max(upper_ons[0] if upper_ons else 0, lower_ons[0] if lower_ons else 0)
    ov_end: int = min(upper_end, lower_end)
    if ov_start >= ov_end:
        return

    pts: list[int] = sorted(
        {o for o in upper_ons if ov_start <= o < ov_end}
        | {o for o in lower_ons if ov_start <= o < ov_end}
    )
    if not pts:
        return

    prev_iv: int = -1
    prev_du: int = 0
    prev_dl: int = 0

    for pt in pts:
        idx_u: int = bisect.bisect_right(upper_ons, pt) - 1
        du: int = upper_deg[max(idx_u, 0)]
        idx_l: int = bisect.bisect_right(lower_ons, pt) - 1
        dl: int = lower_deg[max(idx_l, 0)]
        iv: int = (du - dl) % 7

        # Seam is untested territory — check consonance at every beat,
        # not just strong beats.  Cells within a pair were pre-validated;
        # cross-pair diagonals were not.
        if iv not in safe_set:
            beat: float = float(_tick_to_frac(pt)) * 4 + 1
            faults.append(
                f"{label}: dissonant interval {iv} at beat {beat:.1f}"
            )

        if prev_iv == iv and iv in (0, 4):
            dir_u: int = du - prev_du
            dir_l: int = dl - prev_dl
            if dir_u != 0 and dir_l != 0 and (dir_u > 0) == (dir_l > 0):
                beat = float(_tick_to_frac(pt)) * 4 + 1
                faults.append(
                    f"{label}: parallel {'unisons' if iv == 0 else '5ths'} at beat {beat:.1f}"
                )

        prev_iv = iv
        prev_du = du
        prev_dl = dl


# ---------------------------------------------------------------------------
# Cell rendering helpers
# ---------------------------------------------------------------------------

def _cell_onsets_ticks(cell: Cell) -> list[int]:
    ons: list[int] = []
    pos: int = 0
    for dur in cell.durations:
        ons.append(pos)
        pos += _frac_to_tick(dur)
    return ons


def _cell_end_ticks(cell: Cell) -> int:
    return sum(_frac_to_tick(d) for d in cell.durations)


def _cell_pitch_levels(cell: Cell) -> list[int]:
    return [0] + list(accumulate(cell.intervals))


def _find_octave_no_crossing(
    degrees: list[int],
    pitch_levels: list[int],
    home_key: str,
    default_oct: int,
    upper_midi: list[int] | None,
) -> int:
    """Pick an octave that keeps the voice in range and below upper_midi if given."""
    for offset in range(0, 4):
        for direction in (0, -1, 1):
            oct: int = default_oct + direction * offset
            if oct < 1 or oct > 7:
                continue
            midi: list[int] = degrees_to_midi_with_octave(
                degrees=degrees, pitch_levels=pitch_levels,
                home_key=home_key, opening_degree=degrees[0],
                opening_octave=oct,
            )
            if min(midi) < MIDI_FLOOR or max(midi) > MIDI_CEILING:
                continue
            if upper_midi is not None and max(midi) >= min(upper_midi):
                continue
            return oct
    return default_oct


# ---------------------------------------------------------------------------
# Chain finder
# ---------------------------------------------------------------------------

def find_chains(
    tables: CellTables,
    safe_set: frozenset[int],
    bar_t: int,
    strong_set: frozenset[int],
    max_chains: int = 8,
    verbose_first: bool = True,
) -> list[dict]:
    """Find valid A+B -> C+D chains from the cell tables.

    Returns a list of chain dicts with keys:
        pair1: (ci, cj), pair2: (ck, cl),
        trans1, trans2, offset1, offset2,
        slide_t, faults
    """
    cells: tuple = tables.cells

    # Collect scored vertical pairs with their best settings.
    vpairs: list[tuple[int, int, int, int, Fraction, int]] = []
    for (ci, cj), elist in tables.vertical.items():
        if cells[ci].intervals == cells[cj].intervals:
            continue
        for e in elist:
            if not e.clean_offsets:
                continue
            # Prefer offset=0 (simultaneous), else smallest.
            zero: Fraction = Fraction(0)
            off: Fraction = zero if zero in e.clean_offsets else sorted(e.clean_offsets)[0]
            total: int = len(e.clean_offsets)
            vpairs.append((ci, cj, e.transposition, total, off, _frac_to_tick(off)))

    # Sort by clean count descending.
    vpairs.sort(key=lambda x: x[3], reverse=True)

    # Try all ordered pairs of vertical pairs.
    # Force diversity: once a pair1 produces a chain, move on to a new pair1.
    chains: list[dict] = []
    used_pair1: set[tuple[int, int]] = set()
    used_cells: set[int] = set()

    for p1_idx, (ci, cj, t1, cnt1, off1, off1_t) in enumerate(vpairs):
        if len(chains) >= max_chains:
            break
        if (ci, cj) in used_pair1:
            continue
        # Avoid reusing cells from earlier chains for variety.
        if ci in used_cells or cj in used_cells:
            continue

        cell_a: Cell = cells[ci]
        cell_b: Cell = cells[cj]

        a_ons_t: list[int] = _cell_onsets_ticks(cell_a)
        a_end_t: int = _cell_end_ticks(cell_a)
        b_ons_t: list[int] = [o + off1_t for o in _cell_onsets_ticks(cell_b)]
        b_end_t: int = _cell_end_ticks(cell_b) + off1_t

        a_deg: list[int] = list(cell_a.degrees)
        b_deg: list[int] = [wrap_degree(d + t1) for d in cell_b.degrees]

        pair1_end_t: int = max(a_end_t, b_end_t)
        found_for_this_pair1: bool = False

        for ck, cl, t2, cnt2, off2, off2_t in vpairs:
            if found_for_this_pair1:
                break
            # No reuse of same cells within a chain or across chains.
            if len({ci, cj, ck, cl}) < 4:
                continue
            if ck in used_cells or cl in used_cells:
                continue

            cell_c: Cell = cells[ck]
            cell_d: Cell = cells[cl]

            # Horizontal smoothness: A->C and B->D.
            h_ac: float = tables.horizontal.get((ci, ck), 0.0)
            h_bd: float = tables.horizontal.get((cj, cl), 0.0)
            if h_ac < 0.5 or h_bd < 0.5:
                continue

            c_deg: list[int] = list(cell_c.degrees)
            d_deg: list[int] = [wrap_degree(d + t2) for d in cell_d.degrees]
            c_ons_t: list[int] = _cell_onsets_ticks(cell_c)
            c_end_t: int = _cell_end_ticks(cell_c)
            d_ons_t_raw: list[int] = _cell_onsets_ticks(cell_d)
            d_end_t_raw: int = _cell_end_ticks(cell_d)
            # D's onsets relative to C's start (offset within pair 2).
            d_ons_t: list[int] = [o + off2_t for o in d_ons_t_raw]
            d_end_t: int = d_end_t_raw + off2_t

            # Slide point: both voices must be clear before next pair.
            # Upper: C starts >= a_end_t.  Lower: D starts >= b_end_t.
            # D starts at slide_t + off2_t, so slide_t >= b_end_t - off2_t.
            slide_t: int = max(a_end_t, b_end_t - off2_t)

            clean, faults = check_seam(
                a_deg=a_deg, a_ons_t=a_ons_t, a_end_t=a_end_t,
                b_deg=b_deg, b_ons_t=b_ons_t, b_end_t=b_end_t,
                c_deg=c_deg, c_ons_t=c_ons_t, c_end_t=c_end_t,
                d_deg=d_deg, d_ons_t=d_ons_t, d_end_t=d_end_t,
                slide_t=slide_t,
                safe_set=safe_set, bar_t=bar_t, strong_set=strong_set,
            )

            if not clean:
                if verbose_first and len(chains) == 0:
                    print(f"  REJECTED [{ci},{cj}]->[{ck},{cl}]: {faults}")
                continue

            chain: dict = {
                "pair1": (ci, cj), "pair2": (ck, cl),
                "trans1": t1, "trans2": t2,
                "offset1": off1, "offset2": off2,
                "offset1_t": off1_t, "offset2_t": off2_t,
                "slide_t": slide_t,
                "h_ac": h_ac, "h_bd": h_bd,
                "faults": faults,
            }

            if verbose_first and len(chains) == 0:
                _print_chain_explanation(chain, tables, safe_set)

            chains.append(chain)
            found_for_this_pair1 = True
            used_pair1.add((ci, cj))
            used_cells.update({ci, cj, ck, cl})

    return chains


def _print_chain_explanation(chain: dict, tables: CellTables, safe_set: frozenset[int]) -> None:
    """Print a detailed explanation of how the first chain was found."""
    ci, cj = chain["pair1"]
    ck, cl = chain["pair2"]
    cells = tables.cells

    print("=" * 70)
    print("CHAIN EXPLANATION (first accepted chain)")
    print("=" * 70)
    print()

    print("STEP 1: Select vertical pair A+B")
    print(f"  Pair ({ci}, {cj})")
    print(f"  Cell A [{ci}]: degrees={list(cells[ci].degrees)}, "
          f"source={cells[ci].source}/{cells[ci].source_zone}, "
          f"transform={cells[ci].transform}")
    print(f"  Cell B [{cj}]: degrees={list(cells[cj].degrees)}, "
          f"source={cells[cj].source}/{cells[cj].source_zone}, "
          f"transform={cells[cj].transform}")
    print(f"  Transposition for B: {chain['trans1']}")
    print(f"  Vertical offset: {chain['offset1']} whole notes")
    entry_desc: str = "simultaneously" if chain["offset1"] == 0 else f"{chain['offset1']} after A"
    print(f"  -> B enters {entry_desc}")
    print()

    print("STEP 2: Select vertical pair C+D")
    print(f"  Pair ({ck}, {cl})")
    print(f"  Cell C [{ck}]: degrees={list(cells[ck].degrees)}, "
          f"source={cells[ck].source}/{cells[ck].source_zone}, "
          f"transform={cells[ck].transform}")
    print(f"  Cell D [{cl}]: degrees={list(cells[cl].degrees)}, "
          f"source={cells[cl].source}/{cells[cl].source_zone}, "
          f"transform={cells[cl].transform}")
    print(f"  Transposition for D: {chain['trans2']}")
    print(f"  Vertical offset: {chain['offset2']} whole notes")
    print()

    print("STEP 3: Horizontal smoothness (boundary check)")
    print(f"  A[{ci}] -> C[{ck}]: last degree {cells[ci].degrees[-1]} -> "
          f"first degree {cells[ck].degrees[0]}, smoothness={chain['h_ac']:.2f}")
    print(f"  B[{cj}] -> D[{cl}]: last degree {cells[cj].degrees[-1]} -> "
          f"first degree {cells[cl].degrees[0]}, smoothness={chain['h_bd']:.2f}")
    print()

    slide_frac: Fraction = _tick_to_frac(chain["slide_t"])
    print("STEP 4: Slide C+D into position")
    print(f"  C starts at: {float(slide_frac):.3f} whole notes (= end of cell A)")
    print(f"  D starts at: {float(slide_frac + chain['offset2']):.3f} whole notes")
    print()

    print("STEP 5: Seam validation")
    print(f"  Safe interval classes: {sorted(safe_set)}")
    print(f"  Cross-pair checks: A vs D, C vs B")
    print(f"  Result: CLEAN (no dissonances, no parallel 5ths/unisons)")
    print()
    print("=" * 70)


# ---------------------------------------------------------------------------
# MIDI writer
# ---------------------------------------------------------------------------

def _build_chain_notes(
    chains: list[dict],
    tables: CellTables,
    home_key: str,
    opening_octave: int,
) -> list[tuple[int, int, int, int]]:
    """Render chains to a flat note list: (onset_tick, pitch, dur_tick, channel)."""
    notes: list[tuple[int, int, int, int]] = []
    pos_t: int = 0
    gap_t: int = _frac_to_tick(Fraction(1))

    for chain in chains:
        ci, cj = chain["pair1"]
        ck, cl = chain["pair2"]
        t1: int = chain["trans1"]
        t2: int = chain["trans2"]
        off1_t: int = chain["offset1_t"]
        off2_t: int = chain["offset2_t"]
        slide_t: int = chain["slide_t"]

        cells = tables.cells
        cell_a, cell_b = cells[ci], cells[cj]
        cell_c, cell_d = cells[ck], cells[cl]

        a_deg: list[int] = list(cell_a.degrees)
        a_pls: list[int] = _cell_pitch_levels(cell_a)
        b_deg: list[int] = [wrap_degree(d + t1) for d in cell_b.degrees]
        b_pls: list[int] = compute_pitch_levels(b_deg)
        c_deg: list[int] = list(cell_c.degrees)
        c_pls: list[int] = _cell_pitch_levels(cell_c)
        d_deg: list[int] = [wrap_degree(d + t2) for d in cell_d.degrees]
        d_pls: list[int] = compute_pitch_levels(d_deg)

        a_midi: list[int] = degrees_to_midi_with_octave(
            degrees=a_deg, pitch_levels=a_pls, home_key=home_key,
            opening_degree=a_deg[0], opening_octave=opening_octave,
        )
        c_midi: list[int] = degrees_to_midi_with_octave(
            degrees=c_deg, pitch_levels=c_pls, home_key=home_key,
            opening_degree=c_deg[0], opening_octave=opening_octave,
        )
        b_oct: int = _find_octave_no_crossing(
            degrees=b_deg, pitch_levels=b_pls, home_key=home_key,
            default_oct=opening_octave - 1, upper_midi=a_midi,
        )
        b_midi: list[int] = degrees_to_midi_with_octave(
            degrees=b_deg, pitch_levels=b_pls, home_key=home_key,
            opening_degree=b_deg[0], opening_octave=b_oct,
        )
        d_oct: int = _find_octave_no_crossing(
            degrees=d_deg, pitch_levels=d_pls, home_key=home_key,
            default_oct=b_oct, upper_midi=c_midi,
        )
        d_midi: list[int] = degrees_to_midi_with_octave(
            degrees=d_deg, pitch_levels=d_pls, home_key=home_key,
            opening_degree=d_deg[0], opening_octave=d_oct,
        )

        _emit(notes, a_midi, cell_a.durations, pos_t, 0, 0)
        _emit(notes, b_midi, cell_b.durations, pos_t, off1_t, 1)
        _emit(notes, c_midi, cell_c.durations, pos_t, slide_t, 0)
        _emit(notes, d_midi, cell_d.durations, pos_t, slide_t + off2_t, 1)

        pair2_end: int = slide_t + max(
            _cell_end_ticks(cell_c),
            _cell_end_ticks(cell_d) + off2_t,
        )
        pos_t += pair2_end + gap_t

    return notes


def write_chain_midi(
    notes: list[tuple[int, int, int, int]],
    metre: tuple[int, int],
    home_key: str,
    path: Path,
    tempo_bpm: int = 100,
) -> None:
    """Write a 2-track MIDI file from a note list."""
    mid = mido.MidiFile(type=1, ticks_per_beat=TICKS_PER_QUARTER)
    tempo_track = mido.MidiTrack()
    tempo_track.append(mido.MetaMessage(
        "set_tempo", tempo=60_000_000 // tempo_bpm, time=0,
    ))
    tempo_track.append(mido.MetaMessage(
        "time_signature", numerator=metre[0], denominator=metre[1], time=0,
    ))
    mid.tracks.append(tempo_track)

    for ch in (0, 1):
        ch_notes = [(on, p, d) for on, p, d, c in notes if c == ch]
        ch_notes.sort()
        track = mido.MidiTrack()
        raw: list[tuple[int, int, mido.Message]] = []
        for on, pitch, dur in ch_notes:
            abs_on: int = _tick_to_midi_tick(on)
            abs_off: int = _tick_to_midi_tick(on + dur)
            raw.append((abs_on, 1, mido.Message(
                "note_on", channel=ch, note=pitch, velocity=80 if ch == 0 else 68, time=0,
            )))
            raw.append((abs_off, 0, mido.Message(
                "note_off", channel=ch, note=pitch, velocity=0, time=0,
            )))
        raw.sort(key=lambda x: (x[0], x[1]))
        prev: int = 0
        for abs_tick, _, msg in raw:
            delta: int = abs_tick - prev
            track.append(msg.copy(time=delta))
            prev = abs_tick
        mid.tracks.append(track)

    path.parent.mkdir(parents=True, exist_ok=True)
    mid.save(str(path))


def write_chain_note(
    notes: list[tuple[int, int, int, int]],
    metre: tuple[int, int],
    path: Path,
) -> None:
    """Write .note CSV from a note list."""
    from subject_generator.subject_writer import _midi_name

    bar_t: int = _frac_to_tick(Fraction(metre[0], metre[1]))
    beat_dur: Fraction = Fraction(1, metre[1])

    rows: list[tuple[float, int, float, int, int, float, str]] = []
    for onset_t, pitch, dur_t, channel in notes:
        onset_f: Fraction = _tick_to_frac(onset_t)
        dur_f: Fraction = _tick_to_frac(dur_t)
        bar_num: int = onset_t // bar_t + 1
        beat_in_bar: float = float((onset_f % Fraction(metre[0], metre[1])) / beat_dur) + 1.0
        rows.append((float(onset_f), pitch, float(dur_f), channel, bar_num, beat_in_bar, _midi_name(pitch)))

    rows.sort(key=lambda r: (r[0], -r[1]))
    lines: list[str] = ["offset,midi,duration,track,bar,beat,pitch"]
    for offset, midi, dur, ch, bar, beat, name in rows:
        lines.append(f"{offset:.4f},{midi},{dur:.4f},{ch},{bar},{beat:.2f},{name}")

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="ascii")


def _emit(
    notes: list[tuple[int, int, int, int]],
    midi: list[int],
    durations: tuple[Fraction, ...],
    pos_t: int,
    local_offset_t: int,
    channel: int,
) -> None:
    """Add notes to the note list."""
    onset: int = 0
    for pitch, dur in zip(midi, durations):
        dur_t: int = _frac_to_tick(dur)
        notes.append((pos_t + local_offset_t + onset, pitch, dur_t, channel))
        onset += dur_t


def _tick_to_midi_tick(t: int) -> int:
    """Convert internal tick (16 per whole note) to MIDI tick."""
    return t * (TICKS_PER_QUARTER * 4) // _TPW


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> None:
    parser: argparse.ArgumentParser = argparse.ArgumentParser(
        description="Cell chain POC: A+B -> C+D with seam validation",
    )
    parser.add_argument("--seed", type=int, default=None)
    parser.add_argument("--key", type=str, default="C")
    parser.add_argument("--chains", type=int, default=5)
    parser.add_argument("--tempo", type=int, default=100)
    parser.add_argument("--out", type=Path, default=OUTPUT_DIR)
    args: argparse.Namespace = parser.parse_args()

    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")

    seed: int = args.seed if args.seed is not None else random.randint(0, 2**31 - 1)
    print(f"Seed: {seed}")

    brief_dict: dict = {
        "genre": "fugue_2",
        "seed": seed,
        "home_key": args.key,
        "affect": "Freude",
        "subject_length_bars": [2, 2],
        "scope": "medium",
        "stretto": "expected",
        "harmonic_rhythm": "bar",
        "codetta": "optional",
        "opening_degree": 1,
        "opening_octave": 4,
        "exordium": "standard_exposition",
    }
    brief: ResolvedBrief = resolve(
        genres_dir=GENRES_DIR, affects_dir=AFFECTS_DIR, brief=brief_dict,
    )
    pair: GeneratedSubjectPair = generate(brief=brief)
    assert pair.cell_tables is not None, "No cell tables generated"
    tables: CellTables = pair.cell_tables

    # Compute safe intervals and bar grid.
    safe_set: frozenset[int] = combined_safe_intervals(
        distances=brief.inversion_distances,
    )
    bar_length: Fraction = Fraction(brief.metre[0], brief.metre[1])
    bar_t: int = _frac_to_tick(bar_length)
    half_bar_t: int = bar_t // 2
    strong_set: frozenset[int] = frozenset({0, half_bar_t})

    print(f"\nCells: {len(tables.cells)}")
    print(f"Vertical pairs: {len(tables.vertical)}")
    print(f"Horizontal links: {len(tables.horizontal)}")
    print(f"Safe intervals: {sorted(safe_set)}")
    print(f"Bar: {bar_t} ticks, strong beats at {sorted(strong_set)}")
    print()

    chains: list[dict] = find_chains(
        tables=tables,
        safe_set=safe_set,
        bar_t=bar_t,
        strong_set=strong_set,
        max_chains=args.chains,
        verbose_first=True,
    )

    print(f"\nFound {len(chains)} clean chains:")
    for i, ch in enumerate(chains):
        print(f"  [{i}] {ch['pair1']} -> {ch['pair2']}  "
              f"h_ac={ch['h_ac']:.2f} h_bd={ch['h_bd']:.2f}  "
              f"slide={float(_tick_to_frac(ch['slide_t'])):.3f}")

    if not chains:
        print("No valid chains found.")
        return

    notes: list[tuple[int, int, int, int]] = _build_chain_notes(
        chains=chains,
        tables=tables,
        home_key=pair.home_key,
        opening_octave=brief.opening_octave,
    )

    stem: str = f"chain_{args.key}_{seed}"
    mid_path: Path = args.out / f"{stem}.mid"
    note_path: Path = args.out / f"{stem}.note"

    write_chain_midi(
        notes=notes, metre=pair.metre, home_key=pair.home_key,
        path=mid_path, tempo_bpm=args.tempo,
    )
    write_chain_note(
        notes=notes, metre=pair.metre, path=note_path,
    )
    print(f"\nMIDI written: {mid_path}")
    print(f"Note written: {note_path}")


if __name__ == "__main__":
    main()
