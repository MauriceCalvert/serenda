"""The GRIP PLAN draw: where each hand grips, per piece (G3d, `docs/Tier3_Design/scarlatti_grips/design.md` S6.4).

Every probability is the mined table's (`planner.grip_plan_load`), none authored. Per hand, on its own seeded stream
(A005; salts 923 right, 929 left, clear of the figure plan's 911/919, so the figure plan is bit-identical with or
without grips):

1. ROW: one measured sonata's habit (its stay and enter on the chain), so a piece has one sonata's density and
   passage lengths; the two hands' rows are independent draws (their densities do not correlate, c01).
2. CHAIN: the piece's body bars whose cell's eligible-onset signature was ever chorded (a non-empty `subsets` entry),
   walked in order -- the miner's chain, one definition (`analysis.keyboard_grips_chain`). The walk starts plain; a
   chain bar grips with P(stay) after a grip bar and P(enter) after a plain one; a bar off the chain is skipped and
   the state carries across it. A left-hand PASSAGE is CAPPED at the drawn row's own longest measured passage
   (G3d.2a, ruling G-1: the left hand only; `lower.rows_longest`): the stay / enter uniform is drawn as before and a
   capped bar is plain, so the stream is unchanged until a cap fires (counted, traced). CONDITIONED on at least one
   grip onset (ruling D1, 2026-10-09: the rows are
   chord-using sonatas, R3, so a piece of this genre uses chords): a walk that grips nowhere is redrawn, the row kept,
   on the next derived stream (deterministic in the seed), at most `_REDRAWS` times -- an assert, never a fallback or
   a forced entry. The redraw count is traced.
3. RESTATEMENT (right hand): a RESTATE bar after a grip bar copies that bar's gripped indices with the measured
   P(restate kept); otherwise step 2 decides it.
4. ONSETS: a grip bar draws its gripped positions from `subsets[signature]`, weighted by count.
5. CLASS (right hand): each passage's first bar draws third / sixth / octave from the row's passage counts; the
   class holds through the passage. The left hand has none: its shape follows the bass's register at the surface.
6. TARGETS (left hand; ruling D2, 2026-10-09): one uniform u in [0, 1) per planned left-hand grip onset, on its own
   stream (salt 937), which the surface maps through P(shape | band) to the shape its search prefers -- the
   randomness stays in the planner (A005).
8. BY PHRASE (P3, scarlatti_phrase_design.md S2.3): when the plan names the piece's phrases, step 2's chain walk is
   `planner.grip_plan_phrases.phrase_walk` -- per phrase, whether the hand chords, where it starts and how it persists,
   at the corpus's measured rates -- and the passage cap retires (the phrase bounds a passage); steps 1 (the row, for
   the class) and 3-7 are unchanged.
7. G3d.2 (left hand): one KEEP uniform per grip onset (`planner.grip_plan_lower`, salt 947) and a RESTRIKE flag per
   bar (none yet: every bar False until step C5); the style carries the role table and the class persistence
   (`planner.grip_plan_lower_load`).
"""
from __future__ import annotations

import random
from collections.abc import Iterable
from fractions import Fraction

from common.domain_figure_plan import FIGURE_RESTATE, FigurePlan
from common.domain_grip_plan import GripHabit, GripPlan, GripStyle
from common.domain_surface import GRIP_NONE, SurfaceRecipe
from common.grip_eligibility import cell_signature, eligible_indices
from planner.binary_phrases_load import HandTexture
from planner.grip_plan_load import GripRow, HandGrips, MetreGrips
from planner.grip_plan_habit import habit as _habit
from planner.grip_plan_phrases import phrase_walk
from planner.grip_plan_lower import keep_uniforms
from planner.grip_plan_lower_load import LowerTexture
from tracer import Tracer

_UPPER_SALT: int = 923
_LOWER_SALT: int = 929
_TARGET_SALT: int = 937    # the left hand's target uniforms (step 6)
_REDRAWS: int = 64         # the chain walk's redraw bound (step 2): P(no entry) per walk is ~0.3 at the worst row seen
_CLASSES: tuple[str, ...] = ("third", "sixth", "octave")   # a row's passage-class columns, in order


def grip_body_bars(*, recipe: SurfaceRecipe | None, figurations: Iterable) -> frozenset[int]:
    """The 0-based piece bars a grip may be planned on: every bar of a body (figuration) span when the genre's
    surface grips; empty when it declares no surface or `grip: none` (nothing is drawn)."""
    if recipe is None or recipe.grip == GRIP_NONE:
        return frozenset()
    return frozenset(b for fg in figurations for b in range(fg.start_bar - 1, fg.start_bar - 1 + fg.bars))


def _weighted(rng: random.Random, options: tuple[tuple[object, int], ...]) -> object:
    return rng.choices([o for o, _n in options], weights=[n for _o, n in options], k=1)[0]


def _walk(*, rng: random.Random, row: GripRow, hand: HandGrips, cells: tuple[tuple[Fraction, ...], ...],
          bars: list[int], table: MetreGrips, restate: tuple[str, ...] | None, longest: int | None,
          ) -> tuple[list[tuple[int, ...]], list[str], list[int], int]:
    """One hand's gripped indices and (upper) class per piece bar, its chain bars, and how many times the passage cap
    (*longest* chain bars; None: no cap) turned a drawn grip bar plain (module docstring 2-5)."""
    out: list[tuple[int, ...]] = [()] * len(cells)
    classes: list[str] = [""] * len(cells)
    chain: list[int] = []
    state, current, run, capped = False, "", 0, 0
    for b in bars:
        sig: tuple[Fraction, ...] = cell_signature(cells[b], grid=table.grid, shortest=table.shortest)
        assert not sig or sig in hand.subsets, f"bar {b}: signature {sig} has no subsets entry (the loader's coverage)"
        if not sig or not hand.subsets[sig]:
            continue
        chain.append(b)
        if restate is not None and restate[b] == FIGURE_RESTATE and b and out[b - 1] and table.restate.n and rng.random() < table.restate.p:
            out[b] = out[b - 1]
        elif rng.random() < (row.stay.p if state else row.enter.p):
            if longest is not None and run >= longest:
                capped += 1
            else:
                legal: tuple[int, ...] = eligible_indices(cells[b], grid=table.grid, shortest=table.shortest)
                out[b] = tuple(legal[p] for p in _weighted(rng, hand.subsets[sig]))
        if out[b] and restate is not None:
            current = current if state else _weighted(rng, tuple(zip(_CLASSES, row.classes)))
            classes[b] = current
        state = bool(out[b])
        run = run + 1 if state else 0
    return out, classes, chain, capped


def _gripping_walk(*, rng: random.Random, seed: int, salt: int, row: GripRow, hand: HandGrips,
                   cells: tuple[tuple[Fraction, ...], ...], bars: list[int], table: MetreGrips,
                   restate: tuple[str, ...] | None, longest: int | None,
                   phrases: tuple[tuple[int, int], ...] = (), texture: HandTexture | None = None,
                   ) -> tuple[list[tuple[int, ...]], list[str], list[int], int, int]:
    """`_walk` -- or, with *phrases*, the phrase walk (step 8) -- conditioned on at least one grip onset (step 2):
    redrawn, the row kept, on the derived stream of each redraw until it grips; also returns the redraw count and the
    kept walk's cap count."""
    def walk(r: random.Random):
        if phrases:
            assert texture is not None, "a phrase walk reads the hand's measured texture (planner.binary_phrases_load)"
            return phrase_walk(rng=r, row=row, hand=hand, cells=cells, phrases=phrases, texture=texture, table=table,
                               restate=restate)
        return _walk(rng=r, row=row, hand=hand, cells=cells, bars=bars, table=table, restate=restate, longest=longest)
    gripped, classes, chain, capped = walk(rng)
    redraws: int = 0
    while not any(gripped) and redraws < _REDRAWS:
        redraws += 1
        gripped, classes, chain, capped = walk(random.Random(f"grip-redraw:{seed}:{salt}:{redraws}"))
    assert any(gripped), (
        f"grip plan (salt {salt}, seed {seed}): the drawn row (stay {row.stay.p:.2f}, enter {row.enter.p:.2f}) gripped "
        f"nowhere on {len(chain)} chain bars in {_REDRAWS + 1} walks -- a piece of this genre uses chords (ruling "
        f"D1); a chain that short or a row that sparse is a planner/table fault, never forced")
    return gripped, classes, chain, redraws, capped


def draw_grip_plan(*, table: MetreGrips, texture: LowerTexture, plan: FigurePlan, bars: frozenset[int],
                   seed: int, phrases: tuple[tuple[int, int], ...] = (),
                   textures: dict[str, HandTexture] | None = None) -> GripPlan:
    """The piece's grip plan over the body *bars* (0-based) of *plan* (module docstring); with *phrases* (0-based bar
    ranges of each phrase's music) and the hands' measured *textures*, by phrase (step 8)."""
    assert bars and max(bars) < len(plan.cells), f"grip bars {sorted(bars)[-1:]} outside the {len(plan.cells)}-bar plan"
    order: list[int] = sorted(bars)
    habits: list[GripHabit] = []
    drawn: list[tuple[list[tuple[int, ...]], list[str]]] = []
    for hand, cells, salt, roles, name in ((table.upper, plan.cells, _UPPER_SALT, plan.roles, "upper"),
                                           (table.lower, plan.lower_cells, _LOWER_SALT, None, "lower")):
        rng: random.Random = random.Random(seed + salt)
        i: int = rng.choice(range(len(hand.rows)))      # the same draw as choice(rows) on the same stream
        longest: int | None = None if roles is not None or phrases else texture.rows_longest[i]
        gripped, classes, chain, redraws, capped = _gripping_walk(
            rng=rng, seed=seed, salt=salt, row=hand.rows[i], hand=hand, cells=cells, bars=order, table=table,
            restate=roles, longest=longest, phrases=tuple((lo, hi) for lo, hi in phrases if lo in bars),
            texture=textures[name] if textures is not None else None)
        drawn.append((gripped, classes))
        habits.append(_habit(row=hand.rows[i], gripped=gripped, chain_bars=chain, redraws=redraws, longest=longest,
                             capped=capped))
    targets: random.Random = random.Random(seed + _TARGET_SALT)
    lower_u = tuple(tuple(targets.random() for _k in g) for g in drawn[1][0])
    return GripPlan(upper=tuple(drawn[0][0]), lower=tuple(drawn[1][0]), upper_class=tuple(drawn[0][1]),
                    lower_u=lower_u, lower_keep=keep_uniforms(lower=tuple(drawn[1][0]), seed=seed),
                    lower_restrike=(False,) * len(plan.cells), upper_habit=habits[0], lower_habit=habits[1],
                    grid=table.grid, shortest=table.shortest, style=_style(table, texture))


def _style(table: MetreGrips, texture: LowerTexture) -> GripStyle:
    """The tables' style facts, carried to the surface on the plan (it reads no table itself)."""
    return GripStyle(
        interval_by_role=tuple((r, c, n) for r, row in table.interval_by_role.items() for c, n in row.items()),
        shape_by_band=tuple((b, s, n) for b, row in table.shape_by_band.items() for s, n in row.items()),
        upper_kept=table.upper.class_kept.p, lower_kept=table.lower.class_kept.p,
        shape_by_role_band=tuple((r, b, s, n) for r, bands in texture.shape_by_role_band.items()
                                 for b, row in bands.items() for s, n in row.items()),
        class_keep=tuple(texture.class_keep.items()))


def _hand_line(name: str, habit: GripHabit) -> str:
    cap: str = "" if habit.longest is None else f", longest {habit.longest} (capped {habit.capped}x)"
    return (f"{name} row (stay {habit.stay:.2f}, enter {habit.enter:.2f}, share {habit.rate:.2f}) -> {habit.onsets} "
            f"grip onsets in {habit.passages} passages over {habit.chain_bars} chain bars, {habit.redraws} redraws{cap}")


def trace_grip_plan(*, tracer: Tracer, plan: FigurePlan | None) -> None:
    """`L1 Grips` (D003), once per piece; nothing when no grip was planned (`grip: none`, or no figure plan)."""
    if plan is None or plan.grips is None:
        return
    g: GripPlan = plan.grips
    counts: str = " ".join(f"{c} {sum(1 for x in g.upper_class if x == c)}" for c in _CLASSES)
    tracer.trace_decision(f"L1 Grips: {_hand_line('RH', g.upper_habit)} (class bars: {counts}); "
                          f"{_hand_line('LH', g.lower_habit)}")
