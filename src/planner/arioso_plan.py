"""The ARIOSO's plan (docs/Tier3_Design/toccata/toccata_implement.md S4f; the operator, 2026-10-08: *"yes, do the
arioso"*): ONE SIGH carried through the whole body and passed between the top and the bass, its rhythm renewed every
stretch, ornamented in 32nds at Bach's share -- 910/1's arioso sighs on one repeated note falling a semitone in every
bar, passing between its parts, while it changes its surface rate 14 times in 15 stretches (toccata.md S6p.1 rules 1
and 4, S6k.1; R1's reading of 910/1 b19-40: "no theme is imitated ... sigh figures pass between parts").

- **The sigh.** One cell of the Adagio vocabulary (`t2.yaml` `cells`) by its SHAPE (the critique's F1): at the eighth,
  its top never leaping past a major third, its last step a FALL of one or two semitones from a note of an eighth or
  more -- Bach's arioso ideas (910/1's repeated note falling a semitone, 916/2's third up and steps down), five cells.
  Drawn by Bach's counts on its own salt; it is the whole body's idea.
- **The stretches.** The body is cut into stretches of `_STRETCH_BARS` (Bach's stretch of one texture and speed,
  S6k.1 rule 2), never across a key area's seam. Each has a CARRIER, the top and the bass in turn from the top (913/3:
  the motif changes part about every bar or two), and its own rhythmic DEVICE (`planner.rhythm_devices`), never the
  stretch before's and only one that keeps every attack of the sigh and of its answer (a dropped attack is often the
  fall itself); BROADENED re-times the stretch's last half bar alone. Every half bar plays the sigh in its carrier:
  never fragmented (Bach sighs in every bar).
- **The ornaments** (`planner.ornament_devices`). A stretch is ORNAMENTED at `ORNAMENTED_SHARE`, the bars of Bach's
  chordal ariosos carrying a 32nd figure (`tools/toccata_arioso_study.py`: 30 of 61, 910/1, 913/1 and 916/2): every
  half bar's sigh, in its carrier, takes its trill or turn where one applies.
- **One idea when a half bar cannot play.** A half bar's alternates are its own cell unornamented, then the sigh plain
  in its carrier (`composition_model.sectional_arioso`): never another cell; the held chord stays the last resort.

A pure function of the draw (A005).
"""
from __future__ import annotations

import random
from dataclasses import dataclass
from fractions import Fraction

from planner.cell_rows import CellRow
from planner.idea_plan import Idea, Role
from planner.ornament_devices import ornamented
from planner.rhythm_devices import BROADENED, DEVICES, PLAIN, apply

ARIOSO: str = "arioso"                      # the stretches' kind, for the trace
TOP: str = "top"
BASS: str = "bass"
ORNAMENTED_SHARE: Fraction = Fraction(30, 61)
_SALT: int = 0xA210                         # the arioso's stream (separate from every other plan draw)
_SIGH_SPEED: Fraction = Fraction(1, 8)      # the sigh is one of Bach's Adagio cells at the eighth (SLOW's speed)
_SIGH_FALL: tuple[int, int] = (1, 2)        # its top's last step falls this many semitones
_SIGH_LEAP: int = 4                         # its top never moves further than a major third
_SIGH_NOTE: Fraction = Fraction(1, 8)       # the note it falls from lasts at least this
_STRETCH_BARS: tuple[int, ...] = (1, 2)     # Bach's stretch of one texture and speed (S6k.1 rule 2)


@dataclass(frozen=True)
class Stretch:
    idea: Idea
    carrier: str                            # TOP or BASS: the part the sigh sounds in
    ornamented: bool


def sighs(cells: tuple[CellRow, ...]) -> tuple[CellRow, ...]:
    """The vocabulary's SIGH cells (module docstring)."""
    return tuple(c for c in cells if c.speed == _SIGH_SPEED and len(c.top.steps) >= 2
                 and _SIGH_FALL[0] <= -c.top.steps[-1] <= _SIGH_FALL[1] and c.top.lengths[-2] >= _SIGH_NOTE
                 and all(abs(s) <= _SIGH_LEAP for s in c.top.steps[1:]))


def carried(sigh: CellRow, carrier: str) -> CellRow:
    """The sigh in its carrier: as mined in the top, its ANSWER in the bass."""
    return sigh if carrier == TOP else sigh.answered(inverted=False)


def _keeps(device: str, cell: CellRow) -> bool:
    """Whether *device* applies to *cell* and keeps every attack of both its outer lines."""
    done = apply(device, cell)
    return done is not None and len(done.top.onsets) >= len(cell.top.onsets) and len(done.bass.onsets) >= len(
        cell.bass.onsets)


def _device(sigh: CellRow, *, before: str | None, rng: random.Random) -> str:
    pool = [d for d in DEVICES if d != before and all(_keeps(d, carried(sigh, c)) for c in (TOP, BASS))]
    return rng.choice(pool or [PLAIN])


def plan_arioso(*, cells: tuple[CellRow, ...], start: int, bars: int, area_starts: tuple[int, ...],
                seed: int) -> tuple[Stretch, ...]:
    """The arioso's stretches over bars *start*.. (module docstring)."""
    pool = sighs(cells)
    assert pool and bars >= 1, (
        f"the arioso's {bars} bars need one or more, and the vocabulary a sigh cell at {_SIGH_SPEED}: {len(cells)} "
        f"cells hold none (module docstring: the sigh's shape)")
    rng = random.Random(seed + _SALT)
    sigh: CellRow = rng.choices(pool, weights=[c.count for c in pool])[0]
    out: list[Stretch] = []
    at: int = start
    for seam in sorted({a for a in area_starts if start < a < start + bars} | {start + bars}):
        while at < seam:
            n: int = min(seam - at, rng.choice(_STRETCH_BARS))
            device: str = _device(sigh, before=out[-1].idea.device if out else None, rng=rng)
            out.append(Stretch(idea=Idea(start_bar=at, bars=n, kind=ARIOSO, device=device, cell=sigh, variant=sigh,
                                         pool=(sigh,)), carrier=(TOP, BASS)[len(out) % 2],  # lawcheck: L028 in turn
                               ornamented=rng.random() < ORNAMENTED_SHARE))
            at += n
    return tuple(out)


def _half_bar(s: Stretch, *, last: bool) -> Role:
    """One half bar of stretch *s*: the sigh in its carrier under the device, ornamented where the stretch is."""
    plain: CellRow = carried(s.idea.cell, s.carrier)
    kind: str = "cell" if s.carrier == TOP else "answer"
    device: str = s.idea.device if s.idea.device != BROADENED or last else PLAIN
    cell: CellRow = apply(device, plain) or plain
    done = ornamented(cell, part=s.carrier) if s.ornamented else None
    if done is None:
        return Role(cell, kind, alternates=(plain,))
    return Role(done[0], kind, alternates=(cell, plain))


def arioso_roles(stretches: tuple[Stretch, ...]) -> tuple[Role, ...]:
    """One role a half bar over the stretches (module docstring)."""
    return tuple(_half_bar(s, last=j == 2 * s.idea.bars - 1) for s in stretches for j in range(2 * s.idea.bars))
