"""The LINES of an Adagio's chordal body (docs/Tier3_Design/toccata.md S6i.3): the parts' notes from the strikes, each
half bar's cell and the heads chosen so far (`planner.chordal_heads.Step`).

- **The struck chord.** Every part sounds its head at the half bar's start.
- **Then the cell** (S6i.3, the critique's M3): the top plays the cell's top line from its head
  (`planner.chordal_figure`); the WALKER (`Step.walker`, either inner part or none) plays the cell's inner line from
  its head, by its exact intervals (S6j.5); the other inner part holds; the bass is its planned line
  (`planner.chordal_bass`). In a DETACHED cell (S6k.6) every upper part's note is cut to the cell's value, then silent.
- **A common tone held** (the arioso, toccata.md S6x): inside the bar, an inner part whose note at the half bar's second
  strike is the one it already sounds holds it over the strike, one note, rather than striking it again.
- **A suspension** re-strikes the part's previous note on the beat before the strike where that note is longer (the
  PREPARATION: 916's re-prepared syncope, so the tied note is a half at most, L006), extends it one beat over the strike
  -- tied, across the bar line where the strike is a downbeat -- and the resolution sounds out the half bar.
"""
from __future__ import annotations

from fractions import Fraction

from planner.chordal_figure import Notes, dissonant
from planner.chordal_heads import TOP, ChordalRequest, Step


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


def strike_notes(r: ChordalRequest, *, k: int, i: int, step: Step) -> Notes:
    """Part *i*'s notes from strike *k*'s onset (module docstring): a held part its head for the beat, then its
    resolution; the top its line, the walker its walk, the other inner part its head; a detached cell's cut."""
    s = r.strikes[k]
    if i in step.held:
        resolution = step.resolution(i)
        assert resolution is not None, f"chordal {r.witness}: part {r.parts[i]} holds over strike {k} unresolved"
        return [(s.onset, r.beat, step.heads[i]), (s.onset + r.beat, s.duration - r.beat, resolution)]
    if i == TOP:
        notes = r.top_line(k=k, head=step.heads[i])[0]
    elif i == step.walker:
        notes = r.walk(k=k, head=step.heads[i])[0]
    else:
        notes = [(s.onset, s.duration, step.heads[i])]
    cut = r.roles[k].cell.detached
    return notes if cut is None else [(o, min(d, cut), m) for o, d, m in notes]


def _holds_over(r: ChordalRequest, line: Notes, notes: Notes, *, k: int, i: int) -> bool:
    """Whether inner part *i* HOLDS its note over strike *k* rather than strike it again (toccata.md S6x): in the
    arioso (from `vary_from`), at a strike inside the bar (the half bar's second, never across a bar line or a span's
    seam), where the part's first note there is the pitch it sounds up to the strike. Bach's ariosos strike 2.6-3.2 parts
    at a half bar's start, ours struck every part every time (3.8-4.0): an inner part re-struck its common tone. The TOP
    too where it does not carry the half bar (its cell's top line empty: its head alone) and its note is no dissonance
    over the slot it sounded in: Bob on Cm/1210, *"the top line ... pecks at repeated C5 and Eb5"* (S6ii)."""
    s = r.strikes[k]
    top_free: bool = (not r.roles[k].cell.top.onsets and bool(line)
                      and not dissonant(pitch=line[-1][2], slot=r.slots[k - 1]))
    return ((i != TOP or top_free) and r.vary_from is not None and s.onset >= r.vary_from and s.onset % r.bar != 0
            and s.onset not in r.seams and bool(line) and bool(notes) and line[-1][2] == notes[0][2]
            and line[-1][0] + line[-1][1] == s.onset and notes[0][0] == s.onset)


def part_line(r: ChordalRequest, steps: list[Step], *, i: int) -> Notes:
    """Part *i*'s notes over the strikes *steps* covers (module docstring)."""
    line: Notes = []
    for k, step in enumerate(steps):
        if i in step.held:
            _suspend(r, line, k=k, i=i, step=step)
            continue
        notes = strike_notes(r, k=k, i=i, step=step)
        if _holds_over(r, line, notes, k=k, i=i):
            on, d, m = line[-1]
            line[-1] = (on, d + notes[0][1], m)
            notes = notes[1:]
        line += notes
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
