# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""Episode marches: one voice-exchanged sequence-model march, offered as the WHOLE certified table.

An episode march is a certified sequence model marched by step over ``copies`` diatonic copies: two
voices weave the cells (voice-exchanged per copy) while the third holds a dwell (the dwell law),
the holding voice rotating per copy over the mined support shares (`weave_support`, #0411).
``march_candidates`` yields the ENTIRE certified sequence-model table for one march -- both
directions, seeded by the march's position so consecutive episodes weave DIFFERENT cells, every
table entry offered in a deterministic fixed order (no cap, no privileged fallback), each screened
against the novelty set so no two marches repeat a cell pair (the Step-2 novelty rule). The gate is
the sole authority: the backtracking takes the first candidate that keeps the whole surface clean.
"""
from fractions import Fraction

from weave.weave_complex import WeaveComplex
from weave.weave_episode import Model, sequence_models
from weave.weave_march import march_notes
from weave.weave_note import Placed
from weave.weave_support import SupportShares, load_support_shares, support_order

# A pure content-keyed memo of the deterministic sequence-model table (its O(cells^2) gate probe is
# the search's hot path, recomputed identically per candidate). Keyed on the complex's own material
# AND the seats the table reads -- the parts' order, their bands and centres (nvoice_parts.md S10.6
# item 146) -- so it never returns another complex's table (L025: memoisation, not state). The orbit,
# displacement and repair memos key on `certified_seating` because they read `certify_complex`'s
# cleared bands; this table reads the real ones.
_MODEL_MEMO: dict[tuple, list[Model]] = {}


def _models(cx: WeaveComplex, copies: int) -> list[Model]:
    key: tuple = (cx.key, cx.metre, copies,
                  tuple((ln.degrees, ln.durations, ln.pitch_levels) for ln in cx.lines),
                  cx.parts.order, tuple(sorted(cx.bands.items())), tuple(sorted(cx.centres.items())))
    if key not in _MODEL_MEMO:
        _MODEL_MEMO[key] = sequence_models(cx, copies=copies)
    return _MODEL_MEMO[key]


def ordered_models(cx: WeaveComplex, copies: int, direction: int) -> list[Model]:
    """The certified ``direction`` models for ``copies``, in the fixed order the first-fit walks: the
    S-tail-over-CS1-head figure (the reference's M1) first, then the other S-bearing pairs (the
    subject-tail still audible), then the rest. The complex admits many (measured 15-40 per
    direction); marching a different one per episode is the episodes' variety."""
    in_dir: list[Model] = [m for m in _models(cx, copies) if m[2] == direction]
    m1 = [m for m in in_dir if m[0].name.startswith("S[") and m[1].name.startswith("CS1[")]
    s_bearing = [m for m in in_dir
                 if m not in m1 and (m[0].name.startswith("S[") or m[1].name.startswith("S["))]
    rest = [m for m in in_dir if m not in m1 and m not in s_bearing]
    return m1 + s_bearing + rest


def march_candidates(*, cx: WeaveComplex, onset: Fraction, copies: int, direction: int, seed: int,
                     used: frozenset, last: dict[int, int]):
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

    WHICH voice supports is not fixed. Each copy offers the role in the mined preference order
    over the three tessitura roles (``weave_support.support_order`` over `support_role_identity`,
    ``weave_parts.TESSITURA_ROLES``: treble 30.1 / inner 47.5 / bass 22.4), each role taken by its
    part in the vertical order (``WeaveParts.tessitura``), keyed by the copy's own half-bar
    position, so the hold ROTATES across the three voices instead of the middle voice holding every
    copy of every episode (#0411)."""
    n: int = len(cx.lines)
    assert n == 3, (
        f"episode weave built for the 3-voice certified primitive (2 weave + 1 dwell); {n}-voice "
        "folds in later (2-voice both-weave, 4-voice two-dwell per weave_example_b)")
    half: Fraction = Fraction(cx.metre[0], cx.metre[1]) / 2   # a copy's stride: a half-bar cell
    shares: SupportShares = load_support_shares()
    role_parts: tuple[int, ...] = cx.parts.tessitura()   # the part taking each tessitura role
    # A rotation plan's owner of each copy's bar (T1d.2f): it never supports, and `march_notes` gives it the running cell.
    runners: tuple[int | None, ...] = tuple(
        cx.owners.get(int((onset + c * half) // (2 * half)) + 1) if cx.owners else None for c in range(copies))
    orders: tuple[tuple[int, ...], ...] = tuple(
        tuple(role_parts[r] for r in support_order(shares=shares, index=int(onset / half) + c)
              if role_parts[r] != runners[c])
        for c in range(copies))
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
                    prov=f"ep@{onset}.{d:+d}.{j}", last=last)
                if block is None:
                    continue
                yield block, coord
