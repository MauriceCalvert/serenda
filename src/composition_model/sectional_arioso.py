"""The ARIOSO body's plan pieces (docs/Tier3_Design/toccata/toccata_implement.md S4f): the sectional Form's `arioso`
idiom is the chordal body (`composition_model.sectional_chordal`) with these two parts its own.

- **Its ideas** (`arioso_ideas`): the stretches of one sigh (`planner.arioso_plan`), each half bar's role made playable
  over its slot -- its cell (the sigh at its stretch's rate, `planner.sigh_rates`), else its cell unornamented, else the
  sigh plain at the eighth in its carrier (YIELDED), each read by
  `chordal_figure.playable_top` and `ornament_devices.clean` (no augmented second into or out of a 32nd), and, where
  the sigh sounds in the BASS, by `chordal_bass.bass_plays` (the test the bass is realised by). Where none plays, the
  role stands and the search holds the chord (S6i.4).
- **Its carriers** (S4f's composed result, his "fix the bass carrier"): a stretch drawn for the bass keeps the sigh
  there only where EVERY one of its half bars plays so; otherwise it carries the sigh in the top, traced. Gm/1005's
  916/2 sigh, handed to the bass blind, held its root at 14 of 32 strikes and stalled 6 half bars.
- **Its struck entry** (`arioso_entry`, the critique's M5): at the arioso's first strike -- where the opening's runner
  lands, or after a FAST section where that ends (`fast_arioso`, toccata.md S6s.2 item 4) -- the bass is struck in
  octaves (`planner.arioso_struck`): Bach's thick chord at a join (913/3 b1, 911/1 b30, 913/1 b15), not at every key
  area (inside an arioso he strikes 3-4 notes).
- **Its bars** run from `Layout.arioso_start` (the body's first, or the fast section's end) to the approach.
"""
from __future__ import annotations

from dataclasses import dataclass, replace
from fractions import Fraction

from common.domain import HarmonicSlot, ResolvedBrief, Scoring
from common.domain_chordal import ChordalPlan, ChordalStrike
from common.section_parts import SectionParts
from composition_model.sectional_layout import Layout
from planner.arioso_plan import BASS, INNER, TOP, Stretch, arioso_roles, plan_arioso
from planner.arioso_struck import struck_arrivals
from planner.chordal_bass import bass_plays
from planner.chordal_figure import playable_top
from planner.idea_plan import INNER_CARRIES, Idea, Role
from planner.ornament_devices import clean
from playability.playability_hand_reach import reach_bodies
from realizer.line_steps import hand_range
from tracer import Tracer

_PITCH_CLASSES: int = 12
_THIRTY_SECOND: Fraction = Fraction(1, 32)
_SIXTEENTH: Fraction = Fraction(1, 16)


@dataclass(frozen=True)
class BassRoom:
    floor: int                  # the bass's planning window (`sectional_chordal.BassWindow`)
    ceiling: int
    compass: tuple[int, int]    # the bass part's range


@dataclass(frozen=True)
class Strikes:
    strikes: tuple[ChordalStrike, ...]
    slots: tuple[HarmonicSlot, ...]
    bass: BassRoom


def plays(role: Role, *, k: int, at: Strikes, carrier: str, quick: Fraction = _THIRTY_SECOND,
          by_step: bool = False) -> Role | None:
    """Half bar *k*'s role as it plays (module docstring): itself, a yielded alternate, or None. *quick* and *by_step*:
    how `clean` reads an augmented second -- the arioso's 16ths too, by the interval (toccata.md S6t.2, S6t.4); the
    fast section's 32nds alone, by three semitones, as it was approved (S6t.6)."""
    s, slot = at.strikes[k], at.slots[k]
    after = at.slots[k + 1] if k + 1 < len(at.slots) else None
    nxt = at.strikes[k + 1].bass % _PITCH_CLASSES if k + 1 < len(at.strikes) else None  # lawcheck: L028 pc
    for c in (role.cell,) + role.alternates:
        if (playable_top(line=c.top, onset=s.onset, slot=slot, after=after)
                and clean(line=c.top, onset=s.onset, slot=slot, quick=quick, by_step=by_step)
                and clean(line=c.bass, onset=s.onset, slot=slot, quick=quick, by_step=by_step)
                and (carrier != BASS or bass_plays(line=c.bass, strike=s, slot=slot, nxt=nxt, floor=at.bass.floor,
                                                   ceiling=at.bass.ceiling, compass=at.bass.compass))
                and (carrier != INNER or playable_top(line=c.inner, onset=s.onset, slot=slot, after=after)
                     and clean(line=c.inner, onset=s.onset, slot=slot, quick=quick, by_step=by_step))):
            # An inner part's sigh yielded is still the inner part's: its walker must walk it (S6bb).
            return role if c == role.cell else Role(c, INNER_CARRIES if carrier == INNER else "yielded")
    return None


def _carried(s: Stretch, *, k: int, at: Strikes) -> Stretch:
    """*s*, its sigh kept in the bass only where every half bar plays so there AT ITS RATE (module docstring): the
    plain eighth is not tested, so a bass stretch never sounds another rate than the one drawn (toccata.md S6t.2, the
    critique's M1: a quarter fall in the bass lands where the next root lies a step below, about 38% of strikes)."""
    if s.carrier != BASS or all(plays(Role(r.cell, r.kind, alternates=r.alternates[:-1]), k=k + j, at=at, carrier=BASS,
                                     quick=_SIXTEENTH, by_step=True) is not None
                               for j, r in enumerate(arioso_roles((s,)))):
        return s
    return replace(s, carrier=TOP)


def arioso_ideas(*, layout: Layout, brief: ResolvedBrief, strikes: tuple[ChordalStrike, ...],
                 slots: tuple[HarmonicSlot, ...], bass: BassRoom,
                 tracer: Tracer) -> tuple[tuple[Idea, ...], tuple[Role, ...]]:
    """The arioso's stretches as ideas, and one playable role a half-bar strike (module docstring)."""
    drawn = plan_arioso(cells=layout.cells, start=layout.arioso_start, bars=layout.chordal_end - layout.arioso_start,
                        area_starts=tuple(a.start_bar for a in layout.areas), seed=brief.seed)
    at = Strikes(strikes=strikes, slots=slots, bass=bass)
    assert 2 * sum(s.idea.bars for s in drawn) == len(strikes) == len(slots), (
        f"{len(drawn)} arioso stretches for {len(strikes)} half-bar strikes")
    stretches: list[Stretch] = []
    roles: list[Role] = []
    for s in drawn:
        k: int = len(roles)
        s = _carried(s, k=k, at=at)
        stretches.append(s)
        roles.extend([plays(r, k=k + j, at=at, carrier=s.carrier, quick=_SIXTEENTH, by_step=True) or r
                      for j, r in enumerate(arioso_roles((s,)))])
    tracer.trace_decision("L2s arioso stretches: " + "; ".join(
        f"b{s.idea.start_bar}+{s.idea.bars} {s.carrier}{'' if s.carrier == d.carrier else f' (drawn {d.carrier})'} "
        f"{s.rate} {s.idea.device}{' ornamented' if s.ornamented else ''}"
        f"{'' if s.inner is None or s.carrier == INNER else f' inner {[str(o) for o in s.inner.onsets]} {list(s.inner.steps)}'}"
        for s, d in zip(stretches, drawn)))
    return tuple(s.idea for s in stretches), tuple(roles)


def arioso_entry(plan: ChordalPlan, *, layout: Layout, scoring: Scoring, roles: SectionParts, bar: Fraction,
                 tracer: Tracer) -> ChordalPlan:
    """The plan with its first strike's bass struck in octaves where the hands hold it (module docstring)."""
    struck, why = struck_arrivals(plan=plan, onsets=((layout.arioso_start - 1) * bar,), part=roles.foundation,
                                  floor=hand_range(scoring=scoring, voice=roles.foundation)[0],
                                  bodies=reach_bodies(scoring))
    tracer.trace_decision(f"L2s arioso entry struck in octaves: "
                          f"{[f'{o}: {m}' for o, _d, m in struck[roles.foundation]] or 'no'}; {'; '.join(why) or ''}")
    return replace(plan, struck=struck)
