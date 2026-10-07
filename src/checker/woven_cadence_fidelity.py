# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""The CADENCE family of the plan-fidelity checks (docs/Tier3_Design/fortspinnung/plan_fidelity_spec.md S6, rows C1-C3): does
each planned cadence sound where and as the cadence stage renders it?

The expected notes are the cadence stage's own rendering, recomputed independently of the weave
(``FidelityInput.cadences``, ``driver_pipeline.cadence_notes``) -- so C1 and C3 are SURVIVAL checks; the content
check from the CadenceSpec is C5 (``cadence_spec_fidelity``).

- **C1 interior_stamp_survives.** Each interior cadence (bar <= body_bars) has one ``StampRealisation`` whose seats
  name exactly the stamp's parts, each an octave shift; the seated stamp keeps its parts in order (each part's lowest
  note above the next part's highest); every stamp note sounds in its part at its onset, at its pitch plus its seat,
  for its duration -- or reaches what sounds through a recorded edit chain (``cadence_reading.edit_members``).
- **C2 stamp_chord_filled_by_type** (``woven_stamp_chord_fidelity``).
- **C3 final_fills_close.** The close [body_bars, total_bars) sounds exactly the final cadence's notes, at one octave
  seat per part (read off its first note); nothing else attacks there; no body note runs over the line; the last
  note-off is the piece's end; and every cadence's every onset carries ONE note of its part (a second stage rendering
  it would put a second note there).
"""
from collections import defaultdict
from fractions import Fraction

from checker.cadence_reading import note_breach, where
from checker.woven_fidelity_types import FidelityBreach, FidelityInput, classify
from checker.woven_stamp_chord_fidelity import stamp_chord_breaches
from common.domain import CadenceSpec, Note
from common.domain_realisation_entry import StampRealisation

At = dict[tuple[int, Fraction], list[Note]]
_OCTAVE: int = 12


def _seat_breaches(inp: FidelityInput, c: CadenceSpec, row: StampRealisation) -> list[FidelityBreach | None]:
    rendered: tuple[Note, ...] = inp.cadences[c.bar]
    parts: list[int] = sorted({n.voice for n in rendered})
    seats: dict[int, int] = dict(row.seats)
    if sorted(seats) != parts or any(s % _OCTAVE for s in seats.values()):
        return [classify(fact="C1", bar=c.bar, part=None, member=None,
                         detail=f"the recorded seats {row.seats} are not one octave shift per stamp part {parts}")]
    low = {v: min(n.pitch + seats[v] for n in rendered if n.voice == v) for v in parts}
    high = {v: max(n.pitch + seats[v] for n in rendered if n.voice == v) for v in parts}
    return [classify(fact="C1", bar=c.bar, part=v, member=None, detail=f"seated at {seats[v]}, part {v}'s lowest "
                     f"stamp note {low[v]} is not above part {w}'s highest {high[w]}")
            for v, w in zip(parts, parts[1:]) if low[v] <= high[w]]


def _stamp_breaches(inp: FidelityInput, c: CadenceSpec, at: At) -> list[FidelityBreach | None]:
    rows: list[StampRealisation] = [r for r in inp.record.stamps if r.bar == c.bar]
    if len(rows) != 1:
        return [classify(fact="C1", bar=c.bar, part=None, member=None,
                         detail=f"{len(rows)} stamp rows recorded for the interior cadence at bar {c.bar}")]
    seats: dict[int, int] = dict(rows[0].seats)
    seated = _seat_breaches(inp, c, rows[0])
    return seated or [note_breach(inp, fact="C1", bar=c.bar, key=(n.voice, n.onset), want=(n.pitch + seats[n.voice],
                      n.duration), sounding=at[(n.voice, n.onset)], thematic=True) for n in inp.cadences[c.bar]
                      ] + stamp_chord_breaches(inp, c, rows[0])


def _close_breaches(inp: FidelityInput, at: At) -> list[FidelityBreach | None]:
    line, end = inp.plan.body_bars * inp.bar, inp.plan.total_bars * inp.bar
    finals: list[CadenceSpec] = [c for c in inp.plan.cadences if c.bar > inp.plan.body_bars]
    out: list[FidelityBreach | None] = [classify(fact="C3", bar=inp.plan.total_bars, part=None, member=None,
                                                 detail=f"{len(finals)} final cadences past the body") for _ in
                                        [0] if len(finals) != 1]
    rendered: tuple[Note, ...] = () if len(finals) != 1 else inp.cadences[finals[0].bar]
    first: dict[int, Note] = {n.voice: n for n in sorted(rendered, key=lambda n: n.onset, reverse=True)}
    seat = {v: next((s.pitch - n.pitch for s in at[(v, n.onset)] if (s.pitch - n.pitch) % _OCTAVE == 0), 0)
            for v, n in first.items()}
    out += [note_breach(inp, fact="C3", bar=inp.plan.total_bars, key=(n.voice, n.onset), want=(n.pitch + seat[
        n.voice], n.duration), sounding=at[(n.voice, n.onset)], thematic=True) for n in rendered]
    keys = {(n.voice, n.onset) for n in rendered}
    out += [classify(fact="C3", bar=int(n.onset // inp.bar) + 1, part=n.voice, member=None, detail=(
        f"{where(n.onset, inp.bar)}: {'a body note runs over the close line' if n.onset < line else 'not the final'}"
        f" (pitch {n.pitch}, duration {n.duration})")) for n in inp.notes if line < n.onset + n.duration and
        (n.onset < line or (n.voice, n.onset) not in keys)]
    last: Fraction = max((n.onset + n.duration for n in inp.notes), default=Fraction(0))
    return out + [classify(fact="C3", bar=inp.plan.total_bars, part=None, member=None, detail=(
        f"the last note-off {last} is not the piece's end {end}")) for _ in [0] if last != end]


def _twice(inp: FidelityInput, at: At) -> list[FidelityBreach | None]:
    """Every cadence onset carrying more than one note of its part: the cadence rendered by two stages (C3)."""
    return [classify(fact="C3", bar=bar, part=v, member=None, detail=f"{where(t, inp.bar)}: {len(at[(v, t)])} notes "
                     f"of the cadence at bar {bar} ({sorted(n.pitch for n in at[(v, t)])}): rendered twice")
            for bar, notes in inp.cadences.items() for v, t in sorted({(n.voice, n.onset) for n in notes})
            if len(at[(v, t)]) > 1]


def cadence_breaches(inp: FidelityInput) -> list[FidelityBreach]:
    """Every C1-C3 breach of *inp* (module docstring)."""
    at: At = defaultdict(list)
    for n in inp.notes:
        at[(n.voice, n.onset)].append(n)
    interior: list[CadenceSpec] = [c for c in inp.plan.cadences if c.bar <= inp.plan.body_bars]
    stray: list[FidelityBreach | None] = [classify(fact="C1", bar=r.bar, part=None, member=None, detail=(
        f"a stamp row at bar {r.bar}, where the plan has no interior cadence")) for r in inp.record.stamps
        if r.bar not in {c.bar for c in interior}]
    found = stray + [b for c in interior for b in _stamp_breaches(inp, c, at)] + _close_breaches(inp, at)
    return [b for b in found + _twice(inp, at) if b is not None]
