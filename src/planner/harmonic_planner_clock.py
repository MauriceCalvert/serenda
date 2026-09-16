"""The HALF-BAR CLOCK pass of the harmonic grid (prelude_break_plan.md S5.3 B3).

On a `half_bar` piece a plain figuration bar is SPLIT at its half: its planned root X keeps the
first half and a second chord Y, drawn here, takes the second. Three corpus facts shape it
(`data/mined/_corpus/half_bar_clock.yaml`):

  * WHERE: at the midpoint of a bar whose beats divide into two equal groups (4/4 beat 3, 2/4 beat 2,
    6/8 the second dotted beat). A triple bar has no half, and the brief narrows its clock to `bar`
    before a grid is ever built (`theory.metre.has_half_bar`); the pass refuses one anyway.
  * WHICH bars HOLD one chord: a bar whose root FALLS A FIFTH into the next downbeat -- the dominant
    held into its resolution, one chord in 0.60 of such bars against 0.21 of every other bar. And a
    bar that already carries an AUTHORED whole-bar function keeps it: the cadence's dominant prep,
    an applied V/V, a seam pivot, a Picardy tonic -- those passes run first and this one only reads
    their marks. A pedal bar holds too (the VM's pedal render is bar-based).
  * WHAT Y is: drawn among the local key's diatonic degrees, never X (no change) and never the next
    downbeat's root Z (a chord held over the barline re-seats the figure onto the chord it just
    left), each weighted by the mined within-bar move X->Y times the mined landing Y->Z. The landing
    is what makes the second chord usually the next downbeat's dominant (0.38 of the corpus's moves)
    without a rule that it must be.

It runs AFTER every functional pass and BEFORE resolve, so the bar-level walk, the phrase closes and
the authored dominants are exactly what they were; only a plain bar's second half is new.
"""
from __future__ import annotations

from dataclasses import replace
from fractions import Fraction

from planner.half_bar_clock import ClockContext, move_class
from planner.harmonic_grammar_sampler import _fold
from planner.harmonic_planner_proto import Proto
from theory.grid_harmony import natural_scale_pcs
from theory.harmony import parse_key
from theory.metre import bar_length, has_half_bar

# The figure family the VM renders bar by bar from `slot_at(bar_start)` (realize_span's pedal path).
# Named here, not imported, to keep the planner below the realizer (A009) -- the same value
# `harmonic_planner_dominant._PEDAL_FAMILY` names.
_PEDAL_FAMILY: str = "pedal"
# A signed fold of +5: the root rises a fourth, i.e. falls a fifth into the next downbeat.
_FALLS_A_FIFTH: int = 5
_DOMINANT_ABOVE_TONIC: int = 7
_DEGREES: int = 7
_PCS: int = 12


def proto_root_pc(*, proto: Proto) -> int:
    """The pitch class the resolve pass roots *proto* on: a secondary dominant's root is its
    target's dominant, every other proto roots on its degree in its local key (a forced dominant's
    degree is 5, whose root that already is)."""
    if proto.secondary_target is not None:
        return (parse_key(key=proto.secondary_target)[0] + _DOMINANT_ABOVE_TONIC) % _PCS  # lawcheck: L028 pitch-class wrap
    return natural_scale_pcs(key=proto.local_key)[proto.root_degree - 1]


def _splits(*, proto: Proto, owner: tuple[str, object], bl: Fraction) -> bool:
    """A plain whole-bar figuration proto no functional pass has authored."""
    kind, spec = owner
    return (kind == "figuration" and getattr(spec, "figure_family", None) != _PEDAL_FAMILY
            and proto.end - proto.start == bl
            and not proto.is_dominant_prep and not proto.force_dominant
            and proto.secondary_target is None and proto.numeral_override is None
            and not proto.picardy_third)


def second_degree(*, proto: Proto, landing_pc: int, clock: ClockContext) -> int:
    """The second half's root degree in the bar's local key: every diatonic degree but the bar's
    own root and the next downbeat's, weighted by the mined within-bar move times the mined landing,
    one draw off the clock's stream."""
    x_pc: int = proto_root_pc(proto=proto)
    pcs: tuple[int, ...] = natural_scale_pcs(key=proto.local_key)
    options: list[tuple[int, int]] = [
        (d, clock.table.within.get(move_class(fold=_fold(pcs[d - 1] - x_pc)), 0)
         * clock.table.landing.get(move_class(fold=_fold(landing_pc - pcs[d - 1])), 0))
        for d in range(1, _DEGREES + 1) if pcs[d - 1] not in (x_pc, landing_pc)]
    total: int = sum(w for _d, w in options)
    assert total > 0, (
        f"no second chord is reachable in {proto.local_key} from root pc {x_pc} into pc "
        f"{landing_pc}: every candidate's within-bar or landing count is zero ({options}). The "
        f"pooled tables are dense by construction -- re-mine data/mined/_corpus/half_bar_clock.yaml")
    ticket: float = clock.rng.random() * total
    seen: int = 0
    for degree, weight in options:
        seen += weight
        if ticket < seen:
            return degree
    return options[-1][0]


def apply_half_bar_clock(
    *, protos: list[Proto], owner: dict[int, tuple[str, object]], metre: tuple[int, int],
    clock: ClockContext,
) -> list[Proto]:
    """The protos with every plain figuration bar split at its half (module docstring)."""
    assert has_half_bar(metre=metre), (
        f"a half_bar clock reached a {metre[0]}/{metre[1]} grid, whose bar has no half beat; the "
        f"brief resolver narrows such a metre to `bar` (theory.metre.has_half_bar) -- fix the brief")
    bl: Fraction = bar_length(metre=metre)
    out: list[Proto] = []
    for i, proto in enumerate(protos):
        bar: int = int(proto.start / bl) + 1
        if i + 1 >= len(protos) or not _splits(proto=proto, owner=owner[bar], bl=bl):
            out.append(proto)
            continue
        z_pc: int = proto_root_pc(proto=protos[i + 1])
        if _fold(z_pc - proto_root_pc(proto=proto)) == _FALLS_A_FIFTH:
            out.append(proto)
            continue
        mid: Fraction = proto.start + bl / 2
        out.extend((replace(proto, end=mid), replace(
            proto, start=mid,
            root_degree=second_degree(proto=proto, landing_pc=z_pc, clock=clock))))
    return out
