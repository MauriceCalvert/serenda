"""The HEADS of an Adagio's chordal body (docs/Tier3_Design/toccata.md S6h.3, S6i.3): at every strike -- one each half
bar -- each part, the top (the formation's lead) and the inner parts top first, sounds a head, struck with the bass.
Inside the half bar the parts then move as the half bar's CELL says (`planner.idea_plan.Role`): the top plays the
cell's top line from its head; ONE inner part, the WALKER (a choice at the strike, or none), plays the cell's inner
line from its head; the other holds (`planner.chordal_lines`; S6j.5).

- **A head** is a tone of the slot's chord within `NEAR` of its part's home: the inner parts' drawn homes, and for the
  top a BODY-WIDE ARCH (`ChordalRequest.arch`). No two parts take one key, nor the bass's. The top's line and the
  walker's walk from it must hold no WRONG NOTE (`chordal_figure.unresolved`, hard: S6i.5), end on a note that can
  resolve, and stay inside the part's range (the checker's `range` is an ERROR).
- **A suspension** (Bach's durezze, S6h.1 rule 4). At the first strike of a slot a part that MOVES NOT in that half bar
  (`free`: the top on a single struck note, an inner part that does not walk) may HOLD the pitch it sounded last, where
  that pitch was a consonance where it sounded (PREPARED, S6j.5), is no tone of the new chord and a chord tone lies a
  scale step below it (`suspension_option`). It is re-struck on the beat before (916's re-prepared syncope, so the
  tied note is a half at most, L006), held one beat over the strike and resolved down by the step. Never at a span's
  seam (a key area's first strike): a held note crossing a span's end is R016's ERROR.
- **Costs:** `planner.chordal_cost.head_cost`.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from fractions import Fraction

from common.domain import HarmonicSlot
from common.domain_chordal import ChordalStrike, Line
from planner.cell_rows import Line as CellLine
from planner.chordal_figure import Notes, line_notes, loops_alone, resolvable, unresolved
from planner.idea_plan import Role
from playability.playability_hand_reach import ReachBody
from realizer.sweep_contour import anchor
from planner.chordal_clear import clear, in_body, resolves_over_bass

_PITCH_CLASSES: int = 12
NEAR: int = 12                                  # a head lies within an octave of its part's home
_RESOLVE_REACH: int = 4                         # ... or within a third of the dissonance it resolves (`options`)
TOP: int = 0                                    # the top part's index in `ChordalRequest.parts`
INNER: tuple[int, int] = (1, 2)                 # the two inner parts' indices: either may WALK (S6j.5, F2)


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
    inner_ranges: tuple[tuple[int, int], ...]   # each inner part's compass: every note of its walk inside it (S6j.5)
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
    vary_from: Fraction | None = None         # the arioso's first strike: its own rules read from it (S6u, S6v, S6x)
    returns_from: Fraction | None = None      # the body's first strike in the arioso idioms: a literal return costs from
                                              # it, the fast section included (S6u, S6cc)
    start: Fraction = field(init=False)
    memo: dict[tuple[int, int, int], bool] = field(init=False, default_factory=dict, compare=False, repr=False)
    fits: dict[tuple[int, int, int], frozenset[int | None]] = field(init=False, default_factory=dict, compare=False, repr=False)
    joint: dict[tuple[object, ...], bool] = field(init=False, default_factory=dict, compare=False, repr=False)
    sets: dict[tuple[object, ...], tuple['Step', ...]] = field(init=False, default_factory=dict, compare=False,
                                                            repr=False)
    steps: dict[tuple[object, ...], bool] = field(init=False, default_factory=dict, compare=False, repr=False)

    def __post_init__(self) -> None:
        assert len(self.slots) == len(self.strikes) == len(self.roles) and len(self.homes) == len(self.parts) - 1 == \
            len(self.rates) - 1, f"chordal request {self.witness}: one slot and one role a strike, one home an inner part"
        assert len(self.parts) == 1 + len(INNER) == 1 + len(self.inner_ranges), (
            f"chordal request {self.witness}: the body is four parts, the top and two inner over the bass (S6j.5), got "
            f"parts {self.parts} and inner ranges {self.inner_ranges}")
        object.__setattr__(self, "start", self.strikes[0].onset)

    def after(self, k: int) -> HarmonicSlot | None:
        return self.following if k == len(self.strikes) - 1 else self.slots[k + 1]

    def home(self, *, k: int, i: int) -> float:
        """Part *i*'s home at strike *k*: the arch for the top, the drawn home for an inner part. The arch spans the
        body, or from `vary_from` the arioso alone: after a fast section it would otherwise give the arioso only its
        falling tail (toccata.md S6dd)."""
        if i != TOP:
            return float(self.homes[i - 1])
        end: Fraction = self.strikes[-1].onset + self.strikes[-1].duration
        onset: Fraction = self.strikes[k].onset
        start: Fraction = self.vary_from if self.vary_from is not None and onset >= self.vary_from else self.start
        return anchor(self.arch, float((onset - start) / (end - start)))

    def top_line(self, *, k: int, head: int) -> tuple[Notes, int]:
        """The top's notes over strike *k* from *head*, and their price (`planner.chordal_figure`)."""
        return line_notes(line=self.roles[k].cell.top, onset=self.strikes[k].onset, head=head, slot=self.slots[k])

    def walks(self, k: int) -> bool:
        """Whether strike *k*'s cell has an inner line to WALK: an inner attack after the half bar's start."""
        return any(o > 0 for o in self.roles[k].cell.inner.onsets)

    def walk(self, *, k: int, head: int) -> tuple[Notes, int]:
        """An inner part's WALK over strike *k* from *head* (S6j.5, M2): the cell's inner line by its exact intervals
        (`planner.chordal_figure`), its onsets after the start -- the head is the walker's note at the strike."""
        inner = self.roles[k].cell.inner
        moving = [(o, s) for o, s in zip(inner.onsets, inner.steps) if o > 0]
        line = CellLine(tuple(o for o, _s in moving), tuple(s for _o, s in moving))
        return line_notes(line=line, onset=self.strikes[k].onset, head=head, slot=self.slots[k])

    def walkable(self, *, k: int, i: int, head: int) -> bool:
        """Whether inner part *i* may walk from *head* at strike *k*: every note in its range, no wrong note, and a
        last note that can resolve (S6i.5's hard rules, the top line's); in the arioso, every note CLEAR of the bass
        sounding with it by more than a whole step (S6oo: Gm/1005 b25's walker ran C3 A2 B-flat2 a second over the bass,
        Bob's BLOCKER, *"a minor second in the low register"*)."""
        notes, _price = self.walk(k=k, head=head)
        lo, hi = self.inner_ranges[i - 1]
        return (all(lo <= p <= hi for _o, _d, p in notes) and not unresolved(notes=notes, head=head, slot=self.slots[k])
                and resolvable(last=notes[-1][2], slot=self.slots[k], after=self.after(k))
                and (not in_body(self, k) or clear(self, notes)))


@dataclass(frozen=True)
class Step:
    """One strike's choice: each part's sounding pitch at the strike (a suspended part's is its HELD note), the parts
    suspending, where each resolves, and the inner part that WALKS (None: both hold)."""
    heads: tuple[int, ...]
    held: frozenset[int] = frozenset()
    resolves: tuple[tuple[int, int], ...] = ()  # (part index, resolution MIDI)
    walker: int | None = None

    def resolution(self, i: int) -> int | None:
        return next((m for j, m in self.resolves if j == i), None)


def options(r: ChordalRequest, *, k: int, i: int, toward: int | None = None) -> list[int]:
    """Part *i*'s plain heads at strike *k*: the chord tones near its home, and those within a third of *toward* (the
    part's last note where it must RESOLVE: the resolution is law, the home a preference -- toccata_implement.md S4f.2,
    C/1000's falling top ended on B3 and its resolution B-flat3 lay under the window); the top's whose line stays in
    range and is no literal loop on its own (`loops_alone`), an inner part's inside its range."""
    home: float = r.home(k=k, i=i)
    near: set[int] = set(range(int(home) - NEAR, int(home) + NEAR + 1))
    if toward is not None:
        lo, hi = r.top_range if i == TOP else r.inner_ranges[i - 1]
        near |= {p for p in range(toward - _RESOLVE_REACH, toward + _RESOLVE_REACH + 1) if lo <= p <= hi}
    heads = sorted(p for p in near if p % _PITCH_CLASSES in r.slots[k].chord_pcs)  # lawcheck: L028 pc
    if i != TOP:
        return heads
    lo, hi = r.top_range
    lines = [(h, r.top_line(k=k, head=h)[0]) for h in heads]
    # The body's LAST strike has no strike after it to hold the next head to a resolution (`chordal_suspend._resolves`);
    # the approach's runner draws its own first head inside a Bach-mined window and need not take the step, so the top's
    # line ends there on a consonance (toccata_implement.md S4x: Dm/1000 b23, E6 held over F and left by a tritone).
    after = None if k == len(r.strikes) - 1 else r.after(k)
    return [h for h, ns in lines if all(lo <= p <= hi for _o, _d, p in ns)
            and not unresolved(notes=ns, head=h, slot=r.slots[k])
            and resolvable(last=ns[-1][2], slot=r.slots[k], after=after) and resolves_over_bass(r, k=k, notes=ns)
            and not loops_alone(ns, r.metre)]
