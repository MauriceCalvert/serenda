"""The LINES of an Adagio's chordal body (docs/Tier3_Design/toccata.md S6i.3): the parts' notes from the strikes, each
half bar's cell and the heads chosen so far (`planner.chordal_heads.Step`).

- **The struck chord.** Every part sounds its head at the half bar's start.
- **Then the cell** (S6i.3, the critique's M3): the top plays the cell's top line from its head
  (`planner.chordal_figure`); the alto re-strikes its head at the cell's inner onsets; the tenor holds; the bass is its
  planned line (`planner.chordal_bass`).
- **A suspension** re-strikes the part's previous note on the beat before the strike where that note is longer (the
  PREPARATION: 916's re-prepared syncope, so the tied note is a half at most, L006), extends it one beat over the strike
  -- tied, across the bar line where the strike is a downbeat -- and the resolution sounds out the half bar.
"""
from __future__ import annotations

from fractions import Fraction

from planner.chordal_figure import Notes
from planner.chordal_heads import ALTO, TOP, ChordalRequest, Step


def _suspend(r: ChordalRequest, line: Notes, *, k: int, i: int, step: Step) -> None:
    """Part *i*'s line held over strike *k* (module docstring), in place."""
    s = r.strikes[k]
    on, d, m = line[-1]
    assert m == step.heads[i] and on + d == s.onset, (
        f"chordal {r.witness}: part {r.parts[i]} holds {step.heads[i]} over strike {k} but sounds {m} up to it")
    if d > r.beat:
        line[-1] = (on, d - r.beat, m)
        line.append((on + d - r.beat, r.beat, m))
        on, d = on + d - r.beat, r.beat
    line[-1] = (on, d + r.beat, m)
    line.append((s.onset + r.beat, s.duration - r.beat, step.resolution(i)))


def _restrikes(*, onset: Fraction, duration: Fraction, head: int, at: tuple[Fraction, ...]) -> Notes:
    """*head* struck at the half bar's start and again at each of *at*, each held to the next."""
    times: list[Fraction] = sorted({Fraction(0)} | {o for o in at if o < duration})
    return [(onset + a, b - a, head) for a, b in zip(times, times[1:] + [duration])]


def part_line(r: ChordalRequest, steps: list[Step], *, i: int) -> Notes:
    """Part *i*'s notes over the strikes *steps* covers (module docstring)."""
    line: Notes = []
    for k, step in enumerate(steps):
        s = r.strikes[k]
        if i in step.held:
            _suspend(r, line, k=k, i=i, step=step)
        elif i == TOP:
            line += r.top_line(k=k, head=step.heads[i])[0]
        elif i == ALTO:
            line += _restrikes(onset=s.onset, duration=s.duration, head=step.heads[i], at=r.roles[k].cell.inner)
        else:
            line.append((s.onset, s.duration, step.heads[i]))
    return line


def build_lines(r: ChordalRequest, steps: list[Step]) -> dict[int, Notes]:
    """Every part's notes, the bass's included, over the strikes *steps* covers."""
    end: Fraction = r.strikes[len(steps) - 1].onset + r.strikes[len(steps) - 1].duration if steps else r.start
    out: dict[int, Notes] = {r.bass_part: [n for n in r.bass_notes if n[0] < end]}
    for i, part in enumerate(r.parts):
        out[part] = part_line(r, steps, i=i)
    return out


def held_from(r: ChordalRequest, steps: list[Step], lines: dict[int, Notes]) -> tuple[tuple[int, Fraction], ...]:
    """Each part's last sounding pitch and its length so far: what a suspension would hold."""
    if not steps:
        return ()
    return tuple((lines[part][-1][2], lines[part][-1][1]) for part in r.parts)
