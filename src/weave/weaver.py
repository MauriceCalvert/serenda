# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""The plan-driven imitative weave engine (design docs/Tier4_Specs/weaver_implementation_plan).

``weave`` reads the FORM from the ``FormalPlan`` and the MATERIAL from the complex's own certified
tables, generalising the ear-approved Example-A itinerary to any seed by certification transport
(weave_solution_from_fable.md sec 2). The plan gives the entry schedule (bar, key, lead voice,
treatment) and the body length; episodes are the GAPS between consecutive entries; the material --
seats, dwells, cells, ficta, stretto delays, dovetail displacements -- comes from the complex's
Step-1 tables (weaver_tables / weave_displace / weave_entry / weave_stretto / weaver_episode), never
from the plan's inert episode skeletons (nvoice_weave_grammar.md sec 3.3).

The itinerary is the acyclic station sequence -- the staggered fugal EXPOSITION, the DEVELOPMENT
ENTRIES at their key-journey levels, and the voice-exchanged cell EPISODES that fill the gaps between
them CONTINUOUSLY (chained marches, end-anchored so no bar falls silent) -- with NO final cadence
(a separate close engine adds the PAC, design point 6). It is realised by Step 3's GLOBAL gate-repair
as a backtracking first-fit: assemble left to right, gate the WHOLE surface, and on any fault advance
the OFFENDING block to its next certified candidate in the fixed order (seat -> breath -> table entry
for entries; dwell -> seat -> model for episodes), every candidate a certified image, no privileged
fallback and no coordinate repeated (the novelty rule). Deterministic (L025). ``weave`` adapts a
``FormalPlan``; ``weave_itinerary`` is the same engine driven by a bare entry list.
"""
from dataclasses import replace
from fractions import Fraction

from common.domain import EntrySpec, FormalPlan
from weave.weave_complex import WeaveComplex
from weave.weave_gate import gate_faults
from weave.weave_note import Placed, surface_sorted, to_notes
from weave.weave_register import planned_apex
from weave.weaver_episode import march_candidates
from weave.weaver_exposition import exposition_candidates
from weave.weaver_station import entry_candidates

_NODE_CAP: int = 20000            # backtracking-search node budget; exhaustion refuses the piece
_MAX_MARCH_COPIES: int = 4        # a stepped march leaves the register beyond this (the reference's ceiling)


def _end(placed: list[Placed]) -> Fraction:
    """The latest note-off in ``placed`` -- the real end of the material, which drives the next gap
    (a stretto/delayed treatment occupies MORE than one bar, a breath LESS, so the plan's bar count
    cannot be trusted for episode placement)."""
    return max((p.off for p in placed), default=Fraction(0))


_GATE_WINDOW_BARS: int = 6   # every hard fault is local (parallels/masked/range within a bar or two;
#                              literal-repeat over <=4 consecutive bars), so a block can only fault
#                              against the last few bars -- the full surface is gated once at the end.


def _clean_with(cx: WeaveComplex, prefix: list[Placed], block: list[Placed]) -> bool:
    """True iff ``block`` keeps the surface hard-fault clean at the DEPLOYMENT compass (counterpoint
    AND range -- the same gate ``weave_realise`` runs at the end). Gated over a local WINDOW: the new
    block against the last ``_GATE_WINDOW_BARS`` bars, since every hard fault is local (a block can
    only clash with nearby material). The full-surface gate at the end is the final authority."""
    if not block:
        return True
    bar: Fraction = Fraction(cx.metre[0], cx.metre[1])
    since: Fraction = min(p.onset for p in block) - _GATE_WINDOW_BARS * bar
    window: list[Placed] = [p for p in prefix if p.off > since] + block
    return not gate_faults(notes=to_notes(surface_sorted(window), cx.key), metre=cx.metre,
                           compass=cx.compass)


def _next_chunk(cursor: Fraction, target: Fraction, half: Fraction) -> tuple[Fraction, int] | None:
    """The next march chunk ``(onset, copies)`` filling toward ``target``, END-ANCHORED so the last
    chunk abuts ``target`` and any sub-half-bar remainder is a breath at the START (after the previous
    block), never a dead gap before the entry. ``None`` when under a half-bar-pair remains -- too
    small to march, so the caller places the entry (a breath at most a minim, absorbed by its seat)."""
    total: int = int((target - cursor) / half)
    if total < 2:
        return None
    onset: Fraction = target - total * half
    copies: int = min(_MAX_MARCH_COPIES, total)
    if total - copies == 1:
        copies -= 1
    return onset, copies


def _assemble(cx: WeaveComplex, entries: list[EntrySpec], body_bars: int, prefix: list[Placed],
              k: int, used: frozenset, budget: list[int]) -> list[Placed] | None:
    """Step-3 global gate-repair as a backtracking first-fit. ``k`` is the next development entry to
    place (the tail follows ``k == len(entries)``). At each step: fill the gap toward the next block
    with a MARCH (its whole certified model table, novelty-guarded), else place the ENTRY (its whole
    certified candidate progression). Keep the first candidate that leaves the surface clean AND lets
    the rest assemble; else advance it, and on exhaustion backtrack to the offending earlier block.
    ``None`` when no clean assembly exists within the node budget -- the honest refuse."""
    n: int = len(cx.lines)
    bar: Fraction = Fraction(cx.metre[0], cx.metre[1])
    half: Fraction = bar / 2
    if k < n:
        onset: Fraction = (entries[k].bar - 1) * bar
        stream = exposition_candidates(cx=cx, entries=entries, k=k, onset=onset, used=used)
        return _try(cx, entries, body_bars, prefix, k + 1, used, budget, stream)
    cursor: Fraction = _end(prefix)
    target: Fraction = (entries[k].bar - 1) * bar if k < len(entries) else body_bars * bar
    chunk = _next_chunk(cursor, target, half)
    if chunk is not None:
        onset, copies = chunk
        direction: int = -1 if int(onset / half) % 2 == 0 else 1  # lawcheck: L028 half-bar index parity, a plain count not a musical unit
        stream = march_candidates(cx=cx, onset=onset, copies=copies, direction=direction,
                                  seed=int(onset / half), used=used)
        return _try(cx, entries, body_bars, prefix, k, used, budget, stream)
    if k >= len(entries):
        return prefix
    stream = entry_candidates(cx=cx, entry=entries[k], onset=target, used=used)
    return _try(cx, entries, body_bars, prefix, k + 1, used, budget, stream)


def _try(cx: WeaveComplex, entries: list[EntrySpec], body_bars: int, prefix: list[Placed],
         next_k: int, used: frozenset, budget: list[int], stream) -> list[Placed] | None:
    """Take the first candidate ``(block, coord)`` from ``stream`` that keeps the surface clean and
    lets the rest assemble; else advance. Records the coordinate so the novelty rule holds."""
    for block, coord in stream:
        budget[0] -= 1
        if budget[0] < 0:
            return None
        if not _clean_with(cx, prefix, block):
            continue
        done = _assemble(cx, entries, body_bars, prefix + block, next_k, used | {coord}, budget)
        if done is not None:
            return done
    return None


def weave_itinerary(
    *, cx: WeaveComplex, entries: list[EntrySpec], body_bars: int,
) -> list[Placed] | None:
    """The woven body surface for a bare entry itinerary against ``cx`` (pre-fragmentation, pre-gate),
    assembled by the Step-3 global gate-repair. The engine core: ``weave`` adapts a ``FormalPlan`` onto
    it, and a concocted reference plan drives it directly. Returns ``None`` -- the HONEST REFUSE --
    when no gate-clean assembly exists in budget: the complex does not admit this itinerary. The
    driver then SUBSTITUTES the next pool subject (operator ruling 2026-08-31); the refuse was an
    assert until the substitution loop made it a control-flow signal."""
    n: int = len(cx.lines)
    assert len(entries) >= n, f"exposition needs >= {n} entries, itinerary has {len(entries)}"
    surface = _assemble(cx, entries, body_bars, [], 0, frozenset(), [_NODE_CAP])
    if surface is None:
        return None
    return surface_sorted(surface)


_MUDDY_FLOOR_MIDI: int = 40   # below E2 a bass note is muddy (a composed low-leap landing in the sub-
#                               bass); it rises an octave when that stays in compass and gate-clean.


def _demud(surface: list[Placed], cx: WeaveComplex) -> list[Placed]:
    """Raise any note below the muddy floor one octave, keeping only lifts that stay within the
    compass AND leave the surface gate-clean -- the deployment correction for a composed low-leap note
    that lands in the sub-bass (operator ruling 2026-08-31: B1 -> B2). Only the bass voice's compass
    reaches the floor, so nothing else is touched. PER-NOTE and POST-assembly: it never perturbs the
    backtracking search, so the surface is byte-identical except the lifted notes (no cadence-search
    ripple, no regression -- the honest local fix a whole-line reseat cannot be)."""
    out: list[Placed] = list(surface)
    for i, note in enumerate(out):
        if note.pitch >= _MUDDY_FLOOR_MIDI or note.pitch + 12 > cx.compass[note.voice][1]:
            continue
        trial: list[Placed] = out[:i] + [replace(note, pitch=note.pitch + 12)] + out[i + 1:]
        if not gate_faults(notes=to_notes(surface_sorted(trial), cx.key), metre=cx.metre,
                           compass=cx.compass):
            out = trial
    return out


def _register_planned(cx: WeaveComplex, plan: FormalPlan) -> WeaveComplex:
    """``cx`` carrying the plan's REGISTER PLAN -- each voice's dramaturgic APEX (``arc.register_apex``,
    the top note the arc reaches there), clamped to the compass. Entries and the exposition then seat
    to the apex (``weave_place.seat_to_apex``): a skewed line seats WITHIN the planned register instead
    of at the compass ceiling. The compass/bands are untouched, so episodes keep their consort seating
    and the final gate still runs the real ranges (apex <= compass keeps the surface range-clean)."""
    return replace(cx, apex=planned_apex(cx=cx, register_apex=plan.arc.register_apex))


def weave(*, cx: WeaveComplex, plan: FormalPlan) -> list[Placed] | None:
    """The woven body surface for ``plan`` against ``cx``: the staggered exposition, the development
    entries at their key-journey levels, the gaps woven by alternating voice-exchanged episodes, no
    final cadence, seated to the plan's register (arc apex). Deterministic; the caller breathes it
    (``grammar_rest_pass``) and gates it at the real compass. Returns ``None`` on the honest refuse
    (no gate-clean assembly in budget -- the complex does not admit this itinerary), which the driver
    answers by substituting the next pool subject."""
    assert plan.voice_count == len(cx.lines), (
        f"plan voice_count {plan.voice_count} != complex {len(cx.lines)} lines")
    surface: list[Placed] | None = weave_itinerary(
        cx=_register_planned(cx, plan), entries=plan.entries, body_bars=plan.body_bars)
    if surface is None:
        return None
    return _demud(surface, cx)
