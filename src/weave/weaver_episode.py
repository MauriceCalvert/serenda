# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""Episode marches: one voice-exchanged sequence-model march, offered as the WHOLE certified table.

An episode march is a certified sequence model marched by step over ``copies`` diatonic copies: two
voices weave the cells (voice-exchanged per copy) while the rest hold dwells (the dwell law) -- the third part
at three parts, the other TWO at four (the N=4 fold, weave_example_b) -- the holding parts rotating per copy over
the mined support shares (`weave_support`, #0411; the 4-part pairs from `trusted4`).
``march_candidates`` yields the ENTIRE certified sequence-model table for one march -- both
directions, seeded by the march's position so consecutive episodes weave DIFFERENT cells, every
table entry offered in a deterministic fixed order (no cap, no privileged fallback), each screened
against the novelty set so no two marches repeat a cell pair (the Step-2 novelty rule). The gate is
the sole authority: the backtracking takes the first candidate that keeps the whole surface clean.
"""
import itertools
from fractions import Fraction

from weave.weave_complex import WeaveComplex
from weave.weave_episode import Model, sequence_models, sequence_models_at
from weave.weave_free import collision_cost
from weave.weave_march import march_notes
from weave.weave_note import Placed
from weave.weave_support import SupportShares, support_order, support_shares_for

# A pure content-keyed memo of the deterministic sequence-model table (its O(cells^2) gate probe is
# the search's hot path, recomputed identically per candidate). Keyed on the complex's own material
# AND the seats the table reads -- the parts' order, their bands and centres (nvoice_parts.md S10.6
# item 146) -- so it never returns another complex's table (L025: memoisation, not state). The orbit,
# displacement and repair memos key on `certified_seating` because they read `certify_complex`'s
# cleared bands; this table reads the real ones.
_MODEL_MEMO: dict[tuple, list[Model]] = {}
_PLANNED_MEMO: dict[tuple, list[Model]] = {}   # the same memo for a table certified at the plan's levels


def _models(cx: WeaveComplex, copies: int) -> list[Model]:
    key: tuple = (cx.key, cx.metre, copies,
                  tuple((ln.degrees, ln.durations, ln.pitch_levels) for ln in cx.lines),
                  cx.parts.order, tuple(sorted(cx.bands.items())), tuple(sorted(cx.centres.items())))
    if key not in _MODEL_MEMO:
        _MODEL_MEMO[key] = sequence_models(cx, copies=copies)
    return _MODEL_MEMO[key]


def _content_key(cx: WeaveComplex) -> tuple:
    """The complex's material and the seats its tables read (the memo key, item 146)."""
    return (cx.key, cx.metre, tuple((ln.degrees, ln.durations, ln.pitch_levels) for ln in cx.lines),
            cx.parts.order, tuple(sorted(cx.bands.items())), tuple(sorted(cx.centres.items())))


def _planned_marches(*, cx: WeaveComplex, onset: Fraction, levels: tuple[int, ...], seed: int, used: frozenset,
                     last: dict[int, int], orders: tuple, runners: tuple, busy: tuple):
    """Every model certified at the plan's copy *levels* (`weave_episode.sequence_models_at`), novel first, in the
    preference order, each realised at those levels -- the planned march, before the parity backstop."""
    key: tuple = (_content_key(cx), levels)
    if key not in _PLANNED_MEMO:
        _PLANNED_MEMO[key] = _preferred(sequence_models_at(cx, levels))
    planned: list[Model] = _PLANNED_MEMO[key]
    for prefer_novel in (True, False):
        for j in range(len(planned)):
            model: Model = planned[(seed + j) % len(planned)]  # lawcheck: L028 list-index rotation, a plain count not a musical unit
            coord: tuple = ("march", model[0].name, model[1].name, levels)
            if (coord in used) == prefer_novel:
                continue
            block: list[Placed] | None = march_notes(
                cx=cx, model=model, orders=orders, runners=runners, onset=onset, prov=f"ep@{onset}.plan.{j}",
                last=last, levels=levels, busy=busy)
            if block is not None:
                yield block, coord


def _preferred(models: list[Model]) -> list[Model]:
    """*models* in the first-fit's order: the S-tail-over-CS1-head figure first, then the other S-bearing pairs, then
    the rest (`ordered_models`' rule, any table)."""
    m1 = [m for m in models if m[0].name.startswith("S[") and m[1].name.startswith("CS1[")]
    s_bearing = [m for m in models if m not in m1 and (m[0].name.startswith("S[") or m[1].name.startswith("S["))]
    return m1 + s_bearing + [m for m in models if m not in m1 and m not in s_bearing]


def ordered_models(cx: WeaveComplex, copies: int, direction: int) -> list[Model]:
    """The certified ``direction`` models for ``copies``, in the fixed order the first-fit walks: the
    S-tail-over-CS1-head figure (the reference's M1) first, then the other S-bearing pairs (the
    subject-tail still audible), then the rest. The complex admits many (measured 15-40 per
    direction); marching a different one per episode is the episodes' variety."""
    return _preferred([m for m in _models(cx, copies) if m[2] == direction])


# How many march candidates are ranked together (S38): the stream is built lazily in its preference order (the plan's
# models, novel before repeated, a seeded rotation for variety), so each WINDOW of this many is ranked by collision
# cost and the preference order holds between windows -- a bounded look-ahead, never the whole table built.
_RANK_WINDOW: int = 6


def march_candidates(*, cx: WeaveComplex, onset: Fraction, copies: int, direction: int, seed: int,
                     used: frozenset, last: dict[int, int], levels: tuple[int, ...] | None = None,
                     busy: dict[int, Fraction] | None = None):
    """``_march_stream``'s candidates, each window of ``_RANK_WINDOW`` cheapest COLLISION cost first
    (``weave_free.collision_cost``: struck unisons, then struck seconds; plan_fidelity_spec.md S38) -- the equal upper
    parts knot in one register in the parity marches (trio sonata C 3 bars 15-18, Bob's BLOCKER), a cost the search
    ranks (ruling (b)), never a veto."""
    stream = _march_stream(cx=cx, onset=onset, copies=copies, direction=direction, seed=seed, used=used, last=last,
                           levels=levels, busy=busy)
    while window := list(itertools.islice(stream, _RANK_WINDOW)):
        yield from sorted(window, key=lambda candidate: collision_cost(candidate[0]))


def _march_stream(*, cx: WeaveComplex, onset: Fraction, copies: int, direction: int, seed: int,
                  used: frozenset, last: dict[int, int], levels: tuple[int, ...] | None = None,
                  busy: dict[int, Fraction] | None = None):
    """Yield every certified sequence-model march for one chunk at ``(onset, copies)`` as
    ``(block, coord)`` -- the alternating ``direction`` first then the other, each direction's whole
    table walked from a position-seeded start (variety), skipping any cell pair already in ``used``
    (novelty), and REFUSING a model whose copies at this chunk do not all hold a lawful dwell in
    SOME voice (``march_notes`` returns None: never a copy without its support). No cap, no fallback:
    the backtracking keeps the first that leaves the surface clean.

    ``last`` is each voice's last sounding pitch on the surface in front of this chunk
    (``weave_note.last_pitches``): the supporting voice's entry is what its FIRST dwell is drawn
    nearest and bounded an octave from, so the held line continues its own register rather than
    restarting at the lane's floor (#0430). An empty ``last`` is the lowest-first order.

    WHICH voices support is not fixed. Each copy offers the role in the mined preference order
    over the support sets (``weave_support.support_order``: at three parts the tessitura roles of
    `support_role_identity`, treble 30.1 / inner 47.5 / bass 22.4; at four the role PAIRS of
    `support_pair_identity`), each role taken by its part in the vertical order
    (``WeaveParts.tessitura``), keyed by the copy's own half-bar position, so the hold ROTATES
    across the voices instead of the middle voice holding every copy of every episode (#0411).
    The complex's LINES stay three at four parts (S, CS1, CS2: two cells weave, the fourth part completes the
    harmony); the part count is what reads the grammar.

    *levels* (a chunk inside one of the plan's sequenced episodes, `weave_march_plan.planned_levels`): the models
    certified at THOSE copy levels are offered first, novel then repeated, and the parity table after them as the
    ranked backstop -- so a chunk never has fewer candidates than the parity march alone.

    *busy* (``weaver_search_steps.overhang``): the single part still sounding past the others (a planned stretto's
    whole follower, or any one late part since S36), and until when.
    In every copy that starts before that, the part takes no march role -- its support sets are the only ones offered
    and it holds nothing (``weave_march.copy_notes``), its subject tail the copy's held voice -- and it joins the march
    at the first copy after its subject ends. Empty for every other chunk, which is unchanged."""
    half: Fraction = Fraction(cx.metre[0], cx.metre[1]) / 2   # a copy's stride: a half-bar cell
    shares: SupportShares = support_shares_for(len(cx.parts.order))
    role_parts: tuple[int, ...] = cx.parts.tessitura()   # the part taking each tessitura role
    # A rotation plan's owner of each copy's bar (T1d.2f): it never supports, and `march_notes` gives it the running cell.
    runners: tuple[int | None, ...] = tuple(
        cx.owners.get(int((onset + c * half) // (2 * half)) + 1) if cx.owners else None for c in range(copies))
    orders: tuple[tuple[tuple[int, ...], ...], ...] = tuple(
        tuple(held for s in support_order(shares=shares, index=int(onset / half) + c)
              if runners[c] not in (held := tuple(role_parts[r] for r in shares.role_sets[s])))
        for c in range(copies))
    held_by: tuple[int | None, ...] = tuple(
        next((v for v, until in (busy or {}).items() if until > onset + c * half), None) for c in range(copies))
    orders = tuple(order if held_by[c] is None else tuple(sups for sups in order if held_by[c] in sups)
                   for c, order in enumerate(orders))
    if levels is not None:
        yield from _planned_marches(cx=cx, onset=onset, levels=levels, seed=seed, used=used, last=last,
                                    orders=orders, runners=runners, busy=held_by)
    for prefer_novel in (True, False):   # novel cell pairs first (the novelty rule as a preference),
        for d in (direction, -direction):   # then repeats as a backstop -- never a hard refuse
            ordered: list[Model] = ordered_models(cx, copies, d)
            for j in range(len(ordered)):
                model: Model = ordered[(seed + j) % len(ordered)]  # lawcheck: L028 list-index rotation, a plain count not a musical unit
                coord: tuple = ("march", model[0].name, model[1].name, d)
                if (coord in used) == prefer_novel:
                    continue
                block: list[Placed] | None = march_notes(
                    cx=cx, model=model, orders=orders, runners=runners, onset=onset,
                    prov=f"ep@{onset}.{d:+d}.{j}", last=last, busy=held_by)
                if block is None:
                    continue
                yield block, coord
