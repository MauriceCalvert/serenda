# lawcheck: M008 analysis tool
"""mine_sinfonia_dwell -- what Bach's held inner voice does while the other two weave (#0410).

The weaver's episode holds its MIDDLE voice on a dwell tone while the outer pair weaves a
sequence copy (weaver_algorithm.md sec 2.4, the dwell law). Finding #0410 caught that dwell
sitting above the lead and leaping 22-28 semitones between copies. This tool measures the corpus
analogue, so the repair is grounded rather than invented (workflow/way_of_working.md).

Population: the 15 keyboard Sinfonias (BWV 787-801), one voice per actuator, the roles and the
loader of `mine_sinfonia_weave` (tessitura identity by mean MIDI). A HOLD is an inner-voice note
whose notated duration is at least a quarter while BOTH outer voices attack strictly inside it --
one voice holds while two weave (nvoice_weave_grammar.md sec 2.2). A note sharing its onset with
another inner note (a keyboard chord) is not a hold: its line is ambiguous.

The three questions, each read straight off the notes:
  1. Does the held inner tone sit above the treble (the upper voice) -- how often, how far?
     And below the bass?
  2. Where does it sit in the inner voice's own register -- against the voice's movement-wide
     apex (its highest note), and against the register the line occupies within a bar of it?
  3. How far does the inner line move INTO a hold, OUT of it, and between successive holds?

Usage (from a worktree, pointing at the main checkout's corpus/):
  .venv\\Scripts\\python.exe tools\\research\\mine_sinfonia_dwell.py --db D:\\...\\serenda\\corpus\\canonical.db
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass

from analysis.io.corpus_reader import Row, open_ro
from mine_sinfonia_weave import SINFONIA_COUNT, load_sinfonia, pitch_at, quant, sinfonia_ids

_EPS: float = 1e-6
_HOLD_MINIMA: tuple[float, ...] = (0.25, 0.375, 0.5)   # quarter, dotted quarter, half (whole notes)
_SIXTEENTH: float = 0.0625                              # the sampling grid inside a hold
_NEIGHBOUR_REACH: float = 1.0                           # a 4/4 bar: the line's local window
_INTERVAL_EDGES: tuple[int, ...] = (0, 2, 4, 7, 12)     # unison, step, third, fifth, octave


@dataclass(frozen=True)
class Hold:
    movement_id: int
    bar: int
    pitch: int
    onset: float
    release: float
    index: int                      # position in the inner voice's onset-sorted notes
    above_treble_max: int | None    # largest (hold - treble) over sounding samples; None = no treble
    above_share: float              # share of treble-sounding samples with the hold strictly above
    below_bass_max: int | None      # largest (bass - hold) over sounding samples
    treble_gap_at_onset: int | None  # treble - hold at the hold's first sample
    bass_gap_at_onset: int | None    # hold - bass at the hold's first sample
    apex_distance: int              # the inner voice's movement-wide highest note - hold
    local_offset: float             # hold - median of the inner notes within a bar either side
    outside_local: bool             # the hold is above the local max or below the local min
    approach: int | None            # hold - previous inner note (within a bar), else None
    departure: int | None           # next inner note - hold (within a bar), else None


def _attacks_inside(voice: list[Row], t0: float, t1: float) -> bool:
    return any(t0 + _EPS < r.offset < t1 - _EPS for r in voice)


def samples(t0: float, t1: float) -> list[float]:
    """Mid-slot instants on the 16th grid inside [t0, t1)."""
    out: list[float] = []
    t: float = t0 + _SIXTEENTH / 2
    while t < t1 - _EPS:
        out.append(t)
        t += _SIXTEENTH
    return out


def is_chord_tone(inner: list[Row], i: int) -> bool:
    note: Row = inner[i]
    return any(abs(r.offset - note.offset) < _EPS for j, r in enumerate(inner) if j != i)


def _neighbour(inner: list[Row], i: int, step: int, t0: float, t1: float) -> Row | None:
    """The previous (step -1) or next (step +1) inner note within a bar of the hold."""
    j: int = i + step
    while 0 <= j < len(inner) and abs(inner[j].offset - inner[i].offset) < _EPS:
        j += step
    if not 0 <= j < len(inner):
        return None
    other: Row = inner[j]
    gap: float = t0 - (other.offset + other.duration) if step < 0 else other.offset - t1
    return other if gap <= _NEIGHBOUR_REACH + _EPS else None


def _hold(mid: int, voices: dict[str, list[Row]], i: int, apex: int) -> Hold:
    inner, treble, bass = voices["inner"], voices["treble"], voices["bass"]
    note: Row = inner[i]
    t0, t1 = note.offset, note.offset + note.duration
    above: list[int] = []
    below: list[int] = []
    for t in samples(t0, t1):
        tp, bp = pitch_at(treble, t), pitch_at(bass, t)
        if tp is not None:
            above.append(note.midi - tp)
        if bp is not None:
            below.append(bp - note.midi)
    first: float = t0 + _SIXTEENTH / 2
    tp0, bp0 = pitch_at(treble, first), pitch_at(bass, first)
    local: list[int] = sorted(r.midi for j, r in enumerate(inner) if j != i
                              and t0 - _NEIGHBOUR_REACH - _EPS <= r.offset < t1 + _NEIGHBOUR_REACH)
    assert local, f"movement {mid} bar {note.bar}: a hold with no inner neighbours in a bar"
    prev, nxt = _neighbour(inner, i, -1, t0, t1), _neighbour(inner, i, 1, t0, t1)
    return Hold(
        movement_id=mid, bar=note.bar, pitch=note.midi, onset=t0, release=t1, index=i,
        above_treble_max=max(above) if above else None,
        above_share=sum(1 for a in above if a > 0) / len(above) if above else 0.0,
        below_bass_max=max(below) if below else None,
        treble_gap_at_onset=None if tp0 is None else tp0 - note.midi,
        bass_gap_at_onset=None if bp0 is None else note.midi - bp0,
        apex_distance=apex - note.midi,
        local_offset=note.midi - local[len(local) // 2],
        outside_local=note.midi > local[-1] or note.midi < local[0],
        approach=None if prev is None else note.midi - prev.midi,
        departure=None if nxt is None else nxt.midi - note.midi)


def holds_of(mid: int, voices: dict[str, list[Row]], minimum: float) -> list[Hold]:
    """Every inner hold of at least ``minimum`` whole notes under two weaving outer voices."""
    inner: list[Row] = voices["inner"]
    apex: int = max(r.midi for r in inner)
    out: list[Hold] = []
    for i, note in enumerate(inner):
        if note.duration < minimum - _EPS or is_chord_tone(inner, i):
            continue
        t0, t1 = note.offset, note.offset + note.duration
        if _attacks_inside(voices["treble"], t0, t1) and _attacks_inside(voices["bass"], t0, t1):
            out.append(_hold(mid, voices, i, apex))
    return out


def successive_steps(holds: list[Hold]) -> list[tuple[int, bool]]:
    """(|interval|, adjacent-in-the-voice) between each hold and the next within a bar."""
    out: list[tuple[int, bool]] = []
    for a, b in zip(holds, holds[1:]):
        if a.movement_id != b.movement_id or b.onset - a.release > _NEIGHBOUR_REACH + _EPS:
            continue
        out.append((abs(b.pitch - a.pitch), b.index == a.index + 1))
    return out


def _shares(values: list[int]) -> str:
    n: int = len(values) or 1
    parts: list[str] = [f"<={e}: {sum(1 for v in values if v <= e) / n:.3f}" for e in _INTERVAL_EDGES]
    return "{" + ", ".join(parts) + f", >12: {sum(1 for v in values if v > 12) / n:.3f}" + "}"


def _q(values: list[float]) -> str:
    q: dict = quant([float(v) for v in values])
    if q["n"] != q["n"]:
        return "{n: 0}"
    return (f"{{n: {int(q['n'])}, median: {q['median']:.2f}, mean: {q['mean']:.2f}, "
            f"p10: {q['p10']:.2f}, p25: {q['p25']:.2f}, p75: {q['p75']:.2f}, "
            f"p90: {q['p90']:.2f}, min: {q['min']:.2f}, max: {q['max']:.2f}}}")


def report(minimum: float, holds: list[Hold]) -> None:
    movements: int = len({h.movement_id for h in holds})
    print(f"\nholds >= {minimum:g} whole notes: {len(holds)} in {movements} of "
          f"{SINFONIA_COUNT} sinfonias")
    crossing: list[Hold] = [h for h in holds if h.above_treble_max is not None
                            and h.above_treble_max > 0]
    print(f"  1. above the treble at some instant: {len(crossing)} holds "
          f"({len(crossing) / max(1, len(holds)):.3f}), in "
          f"{len({h.movement_id for h in crossing})} sinfonias")
    for h in crossing:
        print(f"       movement {h.movement_id} bar {h.bar}: MIDI {h.pitch} up to "
              f"+{h.above_treble_max} over the treble for {h.above_share:.2f} of the hold")
    under: list[Hold] = [h for h in holds if h.below_bass_max is not None and h.below_bass_max > 0]
    print(f"     below the bass at some instant: {len(under)} holds "
          f"({len(under) / max(1, len(holds)):.3f})")
    top_gaps: list[int] = [h.treble_gap_at_onset for h in holds if h.treble_gap_at_onset is not None]
    bass_gaps: list[int] = [h.bass_gap_at_onset for h in holds if h.bass_gap_at_onset is not None]
    print(f"     treble - hold at onset: {_q(top_gaps)}; above {sum(1 for g in top_gaps if g < 0)}, "
          f"unison {sum(1 for g in top_gaps if g == 0)}, a second {sum(1 for g in top_gaps if 0 < g <= 2)}")
    print(f"     hold - bass at onset:   {_q(bass_gaps)}; below {sum(1 for g in bass_gaps if g < 0)}, "
          f"unison {sum(1 for g in bass_gaps if g == 0)}")
    print(f"  2. inner apex - hold: {_q([h.apex_distance for h in holds])}")
    print(f"     holds AT the inner apex: {sum(1 for h in holds if h.apex_distance == 0)}; "
          f"within 2 semitones: {sum(1 for h in holds if h.apex_distance <= 2)}")
    print(f"     hold - local median (a bar either side): {_q([h.local_offset for h in holds])}")
    print(f"     outside the line's local range: {sum(1 for h in holds if h.outside_local)}")
    approach: list[int] = [abs(h.approach) for h in holds if h.approach is not None]
    departure: list[int] = [abs(h.departure) for h in holds if h.departure is not None]
    print(f"  3. |approach|:  {_q(approach)} {_shares(approach)}")
    print(f"     |departure|: {_q(departure)} {_shares(departure)}")
    steps: list[tuple[int, bool]] = successive_steps(holds)
    print(f"     |hold -> next hold| within a bar: {_q([s for s, _ in steps])} "
          f"{_shares([s for s, _ in steps])}; adjacent notes {sum(1 for _, a in steps if a)}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--db", required=True, help="the main checkout's corpus/canonical.db")
    args = parser.parse_args()
    conn = open_ro(args.db)
    ids: tuple[int, ...] = sinfonia_ids(conn, args.db)
    voices_by_id: dict[int, dict[str, list[Row]]] = {
        mid: load_sinfonia(conn, mid).voices for mid in ids}
    for minimum in _HOLD_MINIMA:
        holds: list[Hold] = [h for mid in ids
                             for h in holds_of(mid, voices_by_id[mid], minimum)]
        report(minimum, holds)


if __name__ == "__main__":
    main()
