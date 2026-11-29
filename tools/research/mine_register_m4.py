# lawcheck: M008 analysis tool
"""M4 -- seam-by-type (register-frame mine, S0).

At each barline seam, the per-voice register move (per-bar centre delta), classified into
the five events -- continuation / entry / sequence_walk / exchange / gather -- using
register-FREE observables ONLY (thematic-match onsets, per-bar cell rhythm+contour, cadence
from tHarmony; NEVER the register move itself). The per-type reach bounds (p50/p95/p99)
become the ledger's reach bounds; the UNCLASSIFIED rate -- continuation moves beyond a Tukey
outlier fence, a move the vocabulary cannot motivate -- gates the S1 event-enum freeze.
Pre-registration: `planner_authority_measurements.md` sec 11.4.

`gather` is the into-a-cadence seam (design sec 8's 'into-cadence' = the frozen enum's
`gather`). The `entry` class is gated on the movement being imitative -- in a sequential
prelude the subject-head interval string recurs as figuration, not as a thematic entry.
"""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field
from statistics import median

from mine_register_common import Row, TwoVoice, per_bar_centres, quantiles
from mine_register_m2 import measure as entries_of

_MIN_CELL_IV = 2          # a per-bar interval string this long before it can carry a sequence
_MIN_CELL_NOTES = 3       # a rhythm+contour cell needs at least this many notes

EVENTS = ("continuation", "entry", "sequence_walk", "exchange", "gather")


def _bar_notes(rows: list[Row]) -> dict[int, list[Row]]:
    out: dict[int, list[Row]] = defaultdict(list)
    for r in rows:
        out[r.bar].append(r)
    for v in out.values():
        v.sort(key=lambda r: r.offset)
    return out


def _bar_intervals(notes: list[Row]) -> list[int]:
    return [b.midi - a.midi for a, b in zip(notes, notes[1:])]


def _cell(notes: list[Row]) -> tuple:
    """A register-free cell signature: (onset rhythm relative to the bar's first note,
    interval contour signs). Two bars sharing it are the same figure at (possibly) a new
    pitch level -- the tonal-sequence case the exact-interval test misses."""
    if len(notes) < _MIN_CELL_NOTES:
        return ()
    base = notes[0].offset
    rhythm = tuple(round(n.offset - base, 4) for n in notes)
    contour = tuple((1 if iv > 0 else -1 if iv < 0 else 0) for iv in _bar_intervals(notes))
    return (rhythm, contour)


def _sequence_step(prev: list[Row], cur: list[Row],
                   prev_root: int | None, cur_root: int | None) -> bool:
    """A harmonic-sequence step: cur restates prev's melodic cell at a new pitch level AND
    the HARMONY transposed by the same pitch-class interval (a real sequence moves melody
    and harmony together -- the register-free signal that tells a sequence from figuration
    over static or unrelated harmony, which the melody-only detector conflated)."""
    if not prev or not cur or cur[0].midi == prev[0].midi:
        return False
    pi, ci = _bar_intervals(prev), _bar_intervals(cur)
    cell_repeat = (len(ci) >= _MIN_CELL_IV and pi == ci) or (bool(_cell(prev))
                                                             and _cell(prev) == _cell(cur))
    if not cell_repeat or prev_root is None or cur_root is None:
        return False
    mel_shift = (cur[0].midi - prev[0].midi) % 12
    root_shift = (cur_root - prev_root) % 12
    return root_shift != 0 and root_shift == mel_shift


def _exchanged(ub, lb, up, lp) -> bool:
    """The two voices swapped material across the barline (upper<->lower interval strings)."""
    if min(len(ub), len(lb), len(up), len(lp)) < _MIN_CELL_IV:
        return False
    return (_bar_intervals(ub) == _bar_intervals(lp)
            and _bar_intervals(lb) == _bar_intervals(up))


@dataclass  # L022-exempt: mutable accumulator, folded across movements by measure()
class SeamTally:
    moves: dict[str, list[float]] = field(default_factory=lambda: {e: [] for e in EVENTS})
    counts: dict[str, int] = field(default_factory=lambda: {e: 0 for e in EVENTS})
    cont_seams: list[tuple[int, int, float]] = field(default_factory=list)  # (mvt, bar, move)


def _classify(bar: int, cadence_bars: set[int], entry_bars: set[int],
              root_by_bar: dict[int, int], ub, lb, up, lp) -> str:
    if bar in cadence_bars:
        return "gather"
    if bar in entry_bars:
        return "entry"
    if _exchanged(ub, lb, up, lp):
        return "exchange"
    pr, cr = root_by_bar.get(bar - 1), root_by_bar.get(bar)
    if _sequence_step(up, ub, pr, cr) or _sequence_step(lp, lb, pr, cr):
        return "sequence_walk"
    return "continuation"


def measure(tv: TwoVoice, cadence_bars: set[int], root_by_bar: dict[int, int],
            tally: SeamTally, *, imitative: bool) -> None:
    """Fold one movement's barline seams into the running tally. `entry` fires only when the
    movement is imitative (else a figuration repeat is mislabelled an entry, sec 11.4); a
    sequence_walk needs harmonic root motion (`root_by_bar`, register-free)."""
    uc, lc = per_bar_centres(tv.upper), per_bar_centres(tv.lower)
    ub_notes, lb_notes = _bar_notes(tv.upper), _bar_notes(tv.lower)
    entry_bars: set[int] = set()
    if imitative:
        entry_bars = {tv.upper[e.note_index].bar if e.voice == "upper"
                      else tv.lower[e.note_index].bar for e in entries_of(tv)}
    for bar in range(2, tv.total_bars + 1):
        kind = _classify(bar, cadence_bars, entry_bars, root_by_bar,
                         ub_notes.get(bar, []), lb_notes.get(bar, []),
                         ub_notes.get(bar - 1, []), lb_notes.get(bar - 1, []))
        tally.counts[kind] += 1
        for centres in (uc, lc):
            if bar in centres and (bar - 1) in centres:
                move = centres[bar] - centres[bar - 1]
                tally.moves[kind].append(move)
                if kind == "continuation":
                    tally.cont_seams.append((tv.movement_id, bar, round(move, 1)))


def unclassified_fence(tally: SeamTally) -> tuple[float, list[tuple[int, int, float]]]:
    """A move the 5-event vocabulary cannot motivate = a continuation |move| beyond the
    Tukey fence Q3 + 1.5*IQR of the continuation distribution (an outlier relative to the
    walked bulk, NOT a fixed threshold sitting at continuation p99). Returns (fence, SEAMS)
    deduped by (movement, bar) -- one SEAM per unmotivated barline, whichever voice exceeds --
    so the driver's `/ total_seams` is unit-consistent (both are seams, not voice-moves)."""
    absmv = [abs(m) for _, _, m in tally.cont_seams]
    if len(absmv) < 4:
        return (float("nan"), [])
    q1, q3 = quantiles(absmv, (0.25, 0.75))
    fence = q3 + 1.5 * (q3 - q1)
    beyond: dict[tuple[int, int], float] = {}
    for mid, bar, m in tally.cont_seams:
        if abs(m) > fence and abs(m) > abs(beyond.get((mid, bar), 0.0)):
            beyond[(mid, bar)] = m
    return (fence, [(mid, bar, round(m, 1)) for (mid, bar), m in beyond.items()])
