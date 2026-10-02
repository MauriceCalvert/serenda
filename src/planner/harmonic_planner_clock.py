"""The HALF-BAR CLOCK pass of the harmonic grid (prelude_break_plan.md S5.3 B3).

On a `half_bar` piece a plain figuration bar is SPLIT at its half: its planned root X keeps the
first half and a second chord Y, drawn here, takes the second. Four corpus facts shape it
(`data/mined/_corpus/half_bar_clock.yaml`; the fourth, prelude_break_plan.md S5.3 B3 refit):

  * WHERE: at the midpoint of a bar whose beats divide into two equal groups (4/4 beat 3, 2/4 beat 2,
    6/8 the second dotted beat). A triple bar has no half, and the brief narrows its clock to `bar`
    before a grid is ever built (`theory.metre.has_half_bar`); the pass refuses one anyway.
  * WHICH bars HOLD one chord: a bar whose root FALLS A FIFTH into the next downbeat -- the dominant
    held into its resolution, one chord in 0.60 of such bars against 0.21 of every other bar. And a
    bar that already carries an AUTHORED whole-bar function keeps it: the cadence's dominant prep,
    an applied V/V, a seam pivot, a Picardy tonic -- those passes run first and this one only reads
    their marks. A pedal bar holds too (the VM's pedal render is bar-based). And a bar the figure is
    planned to WALK -- a co-run's C bar (A3b, `planner.texture_corun.planned_walk_bars`) -- holds: Bach's
    breath slows the harmony with it (his 218 relief bars carry 217 chord windows, against about two a
    running bar; `relief_schedule`, measurements S10.4), and the walk's doubled cell cannot attack a
    second chord at the half (prelude 1022 b20: a 2/4 dotted cell walked strikes only 0 and 1/8). Its
    ticket is still thrown, so every later bar draws exactly the chord it drew before.
  * WHAT Y is: drawn among the local key's diatonic degrees, never one whose ROOT SET meets X's (no
    change) or the next downbeat's Z's (a chord held over the barline re-seats the figure onto the
    chord it just left) -- the set, not the natural pc, because the quality draw may raise a minor 6
    or 7 a semitone (#0360, `fixed_roots.root_set`, #0527) -- each weighted by the mined within-bar
    move X->Y times the mined landing Y->Z. The landing is what makes the second chord usually the
    next downbeat's dominant (0.38 of the corpus's moves) without a rule that it must be.
  * WHICH Y the context ADMITS (the B3 refit, design (g)). At a KEY SEAM -- the next downbeat in
    another local key -- Y is a PIVOT, its triad inside the incoming key too: Bach's bar before a key
    change splits as often as any bar, and its second chord is diatonic to both keys in 0.59 of them
    (swap dialogue 0.54), to neither in 0.03; an outgoing-key-only Y slid a semitone into the new key
    (preludes3 Bb_4 b12, A minor into A-flat). And Y never REPEATS the second chord of the bar just
    split: 0.13 of Bach's consecutive split bars (0.06), 0.17 of preludes3's. The ticket is thrown over
    every option as before; an admitted draw stands where it fell, an excluded one is re-mapped onto
    the admitted mass (`half_bar_clock.drawn_admitted`), and a bar with no admitted second chord holds.
    Before the final prep's V/V (#0527) Y is only a chord the final approach admits
    (`fixed_roots.final_approach`: never home V or vii, the V/V's root, or a chord holding the natural
    of a pitch the V/V raises) -- the walk plans that bar's downbeat under the same law.

It runs AFTER every functional pass and BEFORE resolve, so the bar-level walk, the phrase closes and
the authored dominants are exactly what they were; only a plain bar's second half is new.
"""
from __future__ import annotations

from dataclasses import replace
from fractions import Fraction

from common.constants import FIGURE_FAMILY_PEDAL
from planner.fixed_roots import approach_admits, final_approach, root_set
from planner.half_bar_clock import ClockContext, drawn_admitted, move_class
from planner.harmonic_grammar_sampler import _fold
from planner.harmonic_planner_proto import Proto
from theory.grid_harmony import natural_scale_pcs, triad_pcs
from theory.harmony import MAJOR_SCALE_ST, parse_key
from theory.metre import bar_length, has_half_bar

# The figure family the VM renders bar by bar from `slot_at(bar_start)` (realize_span's pedal path).
# Named once in common (constants_figuration), which every layer may read (A009).
# A signed fold of +5: the root rises a fourth, i.e. falls a fifth into the next downbeat.
_FALLS_A_FIFTH: int = 5
_DOMINANT_ABOVE_TONIC: int = 7
_DEGREES: int = 7
_PCS: int = 12
# The degrees a minor key RAISES for its own chords (the melodic sixth, the harmonic leading tone), which
# sit at the major scale's distance from the tonic.
_MINOR_RAISED_DEGREES: tuple[int, ...] = (6, 7)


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
    return (kind == "figuration" and getattr(spec, "figure_family", None) != FIGURE_FAMILY_PEDAL
            and proto.end - proto.start == bl
            and not proto.is_dominant_prep and not proto.force_dominant
            and proto.secondary_target is None and proto.numeral_override is None
            and not proto.picardy_third)


def second_degree(
    *, proto: Proto, landing: Proto, clock: ClockContext, before: "int | None" = None,
) -> "int | None":
    """The second half's root degree in the bar's local key, or None where the context admits none (the
    bar then holds). The options are every diatonic degree whose root set meets neither the bar's own
    roots nor the next downbeat's (*landing*'s, `_proto_roots`), weighted by the mined within-bar move
    times the mined landing; ONE ticket off the clock's stream is thrown over all of them, and `_admits`
    decides which the context admits (*before*: the root pc of the previous bar's second chord, None
    where that bar did not split)."""
    x_pc: int = proto_root_pc(proto=proto)
    z_pc: int = proto_root_pc(proto=landing)
    pcs: tuple[int, ...] = natural_scale_pcs(key=proto.local_key)
    taken: frozenset[int] = _proto_roots(proto=proto) | _proto_roots(proto=landing)
    options: list[tuple[int, int]] = [
        (d, clock.table.within.get(move_class(fold=_fold(pcs[d - 1] - x_pc)), 0)
         * clock.table.landing.get(move_class(fold=_fold(z_pc - pcs[d - 1])), 0))
        for d in range(1, _DEGREES + 1) if not root_set(key=proto.local_key, degree=d) & taken]
    total: int = sum(w for _d, w in options)
    assert total > 0, (
        f"no second chord is reachable in {proto.local_key} from root pc {x_pc} into pc "
        f"{z_pc}: every candidate's within-bar or landing count is zero ({options}). The "
        f"pooled tables are dense by construction -- re-mine data/mined/_corpus/half_bar_clock.yaml")
    ticket: float = clock.rng.random() * total
    admitted: frozenset[int] = frozenset(
        d for d, _w in options if _admits(degree=d, proto=proto, landing=landing, before=before))
    return drawn_admitted(options=options, admitted=admitted, ticket=ticket)


def _proto_roots(*, proto: Proto) -> frozenset[int]:
    """Every pitch class *proto* may be rooted on once resolved: an applied dominant's own root, else its
    degree's root set -- the quality draw may raise a minor 6 or 7 a semitone (#0360), so a second chord
    that avoids only the natural pc can still meet the next downbeat on one root (#0527)."""
    if proto.secondary_target is not None:
        return frozenset({proto_root_pc(proto=proto)})
    return root_set(key=proto.local_key, degree=proto.root_degree)


def _admits(*, degree: int, proto: Proto, landing: Proto, before: "int | None") -> bool:
    """Whether the context admits *degree* as the second chord: never the previous split bar's second
    chord again; before the final prep's V/V only a chord its approach law admits (the bar before the
    V/V sounds neither home V nor vii, nor the natural of a pitch the V/V raises -- `fixed_roots.
    final_approach`, #0527: the walk plans the downbeat, this is the half after it); and at a key seam
    only a PIVOT, its natural triad inside the incoming key's collection."""
    if natural_scale_pcs(key=proto.local_key)[degree - 1] == before:
        return False
    if landing.is_dominant_prep and landing.secondary_target is not None and not approach_admits(
            approach=final_approach(home=landing.local_key), key=proto.local_key, degree=degree):
        return False
    if landing.local_key == proto.local_key:
        return True
    return triad_pcs(key=proto.local_key, root_degree=degree) <= _collection(key=landing.local_key)


def _collection(*, key: str) -> frozenset[int]:
    """The pitch classes *key* builds its own chords from: its natural scale, and in minor its raised
    sixth and seventh too."""
    tonic, mode = parse_key(key=key)
    natural: frozenset[int] = frozenset(natural_scale_pcs(key=key))
    if mode != "minor":
        return natural
    return natural | frozenset(
        (tonic + MAJOR_SCALE_ST[d - 1]) % _PCS for d in _MINOR_RAISED_DEGREES)  # lawcheck: L028 pitch-class wrap


def apply_half_bar_clock(
    *, protos: list[Proto], owner: dict[int, tuple[str, object]], metre: tuple[int, int],
    clock: ClockContext, walked: frozenset[int] = frozenset(),
) -> list[Proto]:
    """The protos with every plain figuration bar split at its half, but the *walked* bars, which draw their
    ticket and hold (module docstring)."""
    assert has_half_bar(metre=metre), (
        f"a half_bar clock reached a {metre[0]}/{metre[1]} grid, whose bar has no half beat; the "
        f"brief resolver narrows such a metre to `bar` (theory.metre.has_half_bar) -- fix the brief")
    bl: Fraction = bar_length(metre=metre)
    out: list[Proto] = []
    # The root pc of the second chord of the bar just split -- None where that bar held.
    before: "int | None" = None
    for i, proto in enumerate(protos):
        bar: int = int(proto.start / bl) + 1
        if i + 1 >= len(protos) or not _splits(proto=proto, owner=owner[bar], bl=bl):
            out.append(proto)
            before = None
            continue
        if _fold(proto_root_pc(proto=protos[i + 1]) - proto_root_pc(proto=proto)) == _FALLS_A_FIFTH:
            out.append(proto)
            before = None
            continue
        degree: "int | None" = second_degree(
            proto=proto, landing=protos[i + 1], clock=clock, before=before)
        if degree is None or bar in walked:
            out.append(proto)
            before = None
            continue
        mid: Fraction = proto.start + bl / 2
        out.extend((replace(proto, end=mid), replace(proto, start=mid, root_degree=degree)))
        before = natural_scale_pcs(key=proto.local_key)[degree - 1]
    return out
