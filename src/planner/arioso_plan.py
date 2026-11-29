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
  S6k.1 rule 2), never across a key area's seam. Each has a CARRIER, the top, the bass and an INNER part in turn from
  the top (913/3: the motif changes part about every bar or two; 913/1's tenor and 910/1's alto carry it too,
  toccata.md S6bb), and its own RATE (`planner.sigh_rates`: the sigh's fall at the
  quarter, the sigh at the eighth, the sigh divided in 16ths), never the stretch before's, so the surface rate changes
  at every stretch as 910/1's does (toccata.md S6t.2; S4f's devices alone re-timed the same four eighths, S6t.1 cause
  A). A stretch at the EIGHTH draws its rhythmic DEVICE (`planner.rhythm_devices`), never the eighth stretch before's
  and only one that keeps every attack of the sigh and of its answer (a dropped attack is often the fall itself);
  BROADENED re-times the stretch's last half bar alone. Every half bar plays the sigh in its carrier at its rate: never
  fragmented (Bach sighs in every bar).
- **The ornaments** (`planner.ornament_devices`). A stretch is ORNAMENTED at `ORNAMENTED_SHARE`, the bars of Bach's
  chordal ariosos carrying a 32nd figure (`tools/research/toccata_arioso_study.py`: 30 of 61, 910/1, 913/1 and 916/2): every
  half bar's sigh, in its carrier, takes its trill or turn where one applies.
- **The accompaniment** (`planner.arioso_accompaniment`, toccata.md S6v): where the sigh's own inner line is none an
  inner part plays, each stretch's half bars carry an inner line drawn from Bach's, which the walker plays.
- **One idea when a half bar cannot play.** A half bar's alternates are its own cell unornamented, then the sigh plain
  at the eighth in its carrier (`composition_model.sectional_arioso`): never another cell; the held chord stays the
  last resort.

A pure function of the draw (A005).
"""
from __future__ import annotations

import random
from dataclasses import dataclass, replace
from fractions import Fraction

from planner.arioso_accompaniment import accompaniments
from planner.cell_rows import CellRow, Line
from planner.idea_plan import INNER_CARRIES, Idea, Role
from planner.ornament_devices import ornamented
from planner.rhythm_devices import BROADENED, DEVICES, PLAIN, apply
from planner.sigh_rates import EIGHTH, QUARTER, RATES, at_rate

ARIOSO: str = "arioso"                      # the stretches' kind, for the trace
TOP: str = "top"
BASS: str = "bass"
INNER: str = "inner"
CARRIERS: tuple[str, ...] = (TOP, BASS, INNER)   # the sigh's carriers in turn (module docstring)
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
    carrier: str                            # TOP, BASS or INNER: the part the sigh sounds in
    ornamented: bool
    rate: str = EIGHTH                      # `planner.sigh_rates.RATES`: the sigh's speed in this stretch
    inner: Line | None = None               # the drawn accompaniment, where the sigh's own inner line does not play


def sighs(cells: tuple[CellRow, ...]) -> tuple[CellRow, ...]:
    """The vocabulary's SIGH cells (module docstring)."""
    return tuple(c for c in cells if c.speed == _SIGH_SPEED and len(c.top.steps) >= 2
                 and _SIGH_FALL[0] <= -c.top.steps[-1] <= _SIGH_FALL[1] and c.top.lengths[-2] >= _SIGH_NOTE
                 and all(abs(s) <= _SIGH_LEAP for s in c.top.steps[1:]))


def carried(sigh: CellRow, carrier: str) -> CellRow:
    """The sigh in its carrier: as mined in the top; its ANSWER in the bass, the top HOLDING its head there (toccata.md
    S6y). The answer handed the top the sigh's own mined bass line, 916/2's a held note and a semitone up; over a chord
    held across the bar the next head was the same note, and the top rocked on two notes (Gm/1005 b18, 22, 28: 31% of its
    beats; Bach's ariosos 0). Where the motif is in the bass, the bass leads and the top sustains (913/3, 910/1 b24).
    In an INNER part the sigh is the cell's inner line, which the walker plays from its head (`planner.chordal_heads`),
    the top holding and the bass on the sigh's own bass line (S6bb: Bob's "the inner parts never lead" on every read)."""
    if carrier == TOP:
        return sigh
    if carrier == INNER:
        return replace(sigh, top=Line((), ()), inner=sigh.top)
    return replace(sigh.answered(inverted=False), top=Line((), ()))


def keeps(device: str, cell: CellRow) -> bool:
    """Whether *device* applies to *cell* and keeps every attack of both its outer lines."""
    done = apply(device, cell)
    return done is not None and len(done.top.onsets) >= len(cell.top.onsets) and len(done.bass.onsets) >= len(
        cell.bass.onsets)


def _device(sigh: CellRow, *, before: str | None, rng: random.Random) -> str:
    pool = [d for d in DEVICES if d != before and all(keeps(d, carried(sigh, c)) for c in (TOP, BASS))]
    return rng.choice(pool or [PLAIN])


def rates(sigh: CellRow) -> tuple[str, ...]:
    """The rates that apply to *sigh* in both its carriers (`planner.sigh_rates`); the eighth always does."""
    return tuple(r for r in RATES if all(at_rate(carried(sigh, c), r, part=c) is not None for c in (TOP, BASS)))


def _rate(pool: tuple[str, ...], *, before: str | None, rng: random.Random) -> str:
    """A rate other than the stretch before's, uniform over the rest (Bach's rates fall about equally slow, middle and
    fast: toccata.md S6t.1)."""
    return rng.choice([r for r in pool if r != before])


def plan_arioso(*, cells: tuple[CellRow, ...], start: int, bars: int, area_starts: tuple[int, ...],
                seed: int) -> tuple[Stretch, ...]:
    """The arioso's stretches over bars *start*.. (module docstring)."""
    pool = sighs(cells)
    assert pool and bars >= 1, (
        f"the arioso's {bars} bars need one or more, and the vocabulary a sigh cell at {_SIGH_SPEED}: {len(cells)} "
        f"cells hold none (module docstring: the sigh's shape)")
    rng = random.Random(seed + _SALT)
    sigh: CellRow = rng.choices(pool, weights=[c.count for c in pool])[0]
    applies: tuple[str, ...] = rates(sigh)
    assert len(applies) >= 2, f"the sigh {sigh.top} takes the rates {applies}: two or more renew it (S6t.2)"
    out: list[Stretch] = []
    at: int = start
    for seam in sorted({a for a in area_starts if start < a < start + bars} | {start + bars}):
        while at < seam:
            n: int = min(seam - at, rng.choice(_STRETCH_BARS))
            carrier: str = CARRIERS[len(out) % len(CARRIERS)]  # lawcheck: L028 in turn
            # The walker plays an inner line from its head, after it: a quarter appoggiatura's struck first note would
            # be lost there, so an inner stretch takes the eighth or the 16ths (S6bb).
            pool: tuple[str, ...] = applies if carrier != INNER else tuple(r for r in applies if r != QUARTER)
            rate: str = _rate(pool, before=out[-1].rate if out else None, rng=rng)
            eighths = [s for s in out if s.rate == EIGHTH]
            device: str = _device(sigh, before=eighths[-1].idea.device if eighths else None,
                                  rng=rng) if rate == EIGHTH else PLAIN
            out.append(Stretch(idea=Idea(start_bar=at, bars=n, kind=ARIOSO, device=device, cell=sigh, variant=sigh,
                                         pool=(sigh,)), carrier=carrier,
                               ornamented=rng.random() < ORNAMENTED_SHARE, rate=rate))
            at += n
    inner = accompaniments(sigh, cells=cells, stretches=len(out), seed=seed)
    return tuple(replace(s, inner=line) for s, line in zip(out, inner))


def _half_bar(s: Stretch, *, last: bool) -> Role:
    """One half bar of stretch *s*: the sigh in its carrier at its rate, under the device at the eighth, ornamented
    where the stretch is."""
    plain: CellRow = carried(s.idea.cell, s.carrier)
    plain = plain if s.inner is None or s.carrier == INNER else replace(plain, inner=s.inner)
    kind: str = "cell" if s.carrier == TOP else INNER_CARRIES if s.carrier == INNER else "answer"
    device: str = s.idea.device if s.idea.device != BROADENED or last else PLAIN
    rated = at_rate(plain, s.rate, part=s.carrier)
    assert rated is not None, f"stretch b{s.idea.start_bar} drew the rate {s.rate}, which its sigh does not take"
    cell: CellRow = apply(device, rated) or rated
    done = ornamented(cell, part=s.carrier) if s.ornamented and s.carrier != INNER else None
    if done is None:
        return Role(cell, kind, alternates=(plain,))
    return Role(done[0], kind, alternates=(cell, plain))


def arioso_roles(stretches: tuple[Stretch, ...]) -> tuple[Role, ...]:
    """One role a half bar over the stretches (module docstring)."""
    return tuple(_half_bar(s, last=j == 2 * s.idea.bars - 1) for s in stretches for j in range(2 * s.idea.bars))
