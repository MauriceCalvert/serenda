"""The HEADS of an Adagio's chordal body (docs/Tier3_Design/toccata.md S6h.3, S6i.3): at every strike -- one each half
bar -- each part, the top (the formation's lead) and the inner parts top first, sounds a head, struck with the bass.
Inside the half bar the parts then move as the half bar's CELL says (`planner.idea_plan.Role`): the top plays the
cell's top line from its head, the alto re-strikes at its inner onsets, the tenor holds (`planner.chordal_lines`).

- **A head** is a tone of the slot's chord within `NEAR` of its part's home: the inner parts' drawn homes, and for the
  top a BODY-WIDE ARCH (`ChordalRequest.arch`). No two parts take one key, nor the bass's. The top's line from it must
  hold no WRONG NOTE (`chordal_figure.unresolved`, hard: S6i.5) and
  stay inside the top's range (the checker's `range` is an ERROR).
- **A suspension** (Bach's durezze, S6h.1 rule 4). At the first strike of a slot a part that MOVES NOT in that half bar
  (`free`: the top on a single struck note, the alto with no inner onset past the start, the tenor) may HOLD the pitch
  it sounded last, where that pitch is no tone of the new chord and a chord tone lies a scale step below it
  (`suspension_option`). It is PREPARED by re-striking that pitch on the beat before (916's re-prepared syncope, so the
  tied note is a half at most, L006), held one beat over the strike and resolved down by the step. Never at a span's
  seam (a key area's first strike): a held note crossing a span's end is R016's ERROR.
- **Costs:** `planner.chordal_cost.head_cost`.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from fractions import Fraction

from common.domain import HarmonicSlot
from common.domain_chordal import ChordalStrike, Line
from planner.chordal_figure import Notes, line_notes, resolvable, unresolved
from planner.idea_plan import Role
from playability.playability_hand_reach import ReachBody
from realizer.sweep_contour import anchor

_PITCH_CLASSES: int = 12
NEAR: int = 12                                  # a head lies within an octave of its part's home
TOP: int = 0                                    # the top part's index in `ChordalRequest.parts`
ALTO: int = 1                                   # the inner part that re-strikes at the cell's inner onsets


@dataclass(frozen=True)
class ChordalRequest:
    strikes: tuple[ChordalStrike, ...]          # one a half bar, each with its planned bass (`planner.chordal_bass`)
    slots: tuple[HarmonicSlot, ...]             # one per strike
    roles: tuple[Role, ...]                     # one per strike: the half bar's cell
    bass_notes: Notes                           # the bass's line over every strike
    following: HarmonicSlot | None              # the slot after the body (the approach's or the close's)
    parts: tuple[int, ...]                      # the top, then the inner parts top first
    homes: tuple[int, ...]                      # the inner parts' drawn home centres, top first
    top_range: tuple[int, int]                  # the top part's compass: every note of its line inside it
    arch: tuple[tuple[float, float], ...]       # the top's home: (share of the body, MIDI) waypoints
    bass_part: int
    before: tuple[int, ...] | None              # each part's last pitch before the body (the seam), parts' order
    context: dict[int, Line]                    # notes before the body, priced and never emitted
    rates: tuple[float, ...]                    # each part's suspensions a bar (the row's, by place)
    bar: Fraction
    beat: Fraction
    metre: tuple[int, int]
    body: ReachBody
    witness: str
    seams: frozenset[Fraction] = frozenset()  # where a span ends inside the body: no note is held across one (R016)
    start: Fraction = field(init=False)

    def __post_init__(self) -> None:
        assert len(self.slots) == len(self.strikes) == len(self.roles) and len(self.homes) == len(self.parts) - 1 == \
            len(self.rates) - 1, f"chordal request {self.witness}: one slot and one role a strike, one home an inner part"
        object.__setattr__(self, "start", self.strikes[0].onset)

    def after(self, k: int) -> HarmonicSlot | None:
        return self.following if k == len(self.strikes) - 1 else self.slots[k + 1]

    def home(self, *, k: int, i: int) -> float:
        """Part *i*'s home at strike *k*: the arch for the top, the drawn home for an inner part."""
        if i != TOP:
            return float(self.homes[i - 1])
        end: Fraction = self.strikes[-1].onset + self.strikes[-1].duration
        return anchor(self.arch, float((self.strikes[k].onset - self.start) / (end - self.start)))

    def top_line(self, *, k: int, head: int) -> tuple[Notes, int]:
        """The top's notes over strike *k* from *head*, and their price (`planner.chordal_figure`)."""
        return line_notes(line=self.roles[k].cell.top, onset=self.strikes[k].onset, head=head, slot=self.slots[k])


@dataclass(frozen=True)
class Step:
    """One strike's choice: each part's sounding pitch at the strike (a suspended part's is its HELD note), the parts
    suspending, and where each resolves."""
    heads: tuple[int, ...]
    held: frozenset[int] = frozenset()
    resolves: tuple[tuple[int, int], ...] = ()  # (part index, resolution MIDI)

    def resolution(self, i: int) -> int | None:
        return next((m for j, m in self.resolves if j == i), None)


def options(r: ChordalRequest, *, k: int, i: int) -> list[int]:
    """Part *i*'s plain heads at strike *k*: the chord tones near its home, the top's whose line stays in range."""
    home: float = r.home(k=k, i=i)
    heads = [p for p in range(int(home) - NEAR, int(home) + NEAR + 1)
             if p % _PITCH_CLASSES in r.slots[k].chord_pcs]  # lawcheck: L028 pc
    if i != TOP:
        return heads
    lo, hi = r.top_range
    lines = [(h, r.top_line(k=k, head=h)[0]) for h in heads]
    return [h for h, ns in lines if all(lo <= p <= hi for _o, _d, p in ns)
            and not unresolved(notes=ns, head=h, slot=r.slots[k])
            and resolvable(last=ns[-1][2], slot=r.slots[k], after=r.after(k))]
