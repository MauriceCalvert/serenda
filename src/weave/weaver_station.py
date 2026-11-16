# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""Entry stations: the staggered exposition and the full development-entry candidate progression.

A development entry is a full-complex statement seated in the register, at the key-journey level, the
subject in its lead voice. Its CANDIDATES are the certified coordinates walked in the Step-3 fixed
order -- SEAT (an orbit permutation, optionally a Displacement-table dovetail) inner, BREATH (a
grammar-legal subset) middle, TABLE ENTRY (the transposition level with its tonal-answer repair)
outer -- at a device station the plan's device (stretto / inversion / mirror stretto) ALONE: one that will not
certify leaves the station no candidate, the weave refuses and the driver redraws the subject (his R1, 2026-10-05:
a plain statement is never the device's substitute); a planned stretto is built on the plan's lead, delay and
whole follower (``weaver_station_stretto``, his R19 / R2 / R3). Every candidate is a
gate-certified image of the complex, carries a coordinate for the novelty rule, and is yielded lazily
so the backtracking takes the first that keeps the whole surface clean.
"""
from collections.abc import Iterator
from dataclasses import replace
from fractions import Fraction
from typing import TYPE_CHECKING, NamedTuple

from common.domain import EntrySpec
from weave.weave_complex import FREE, WeaveComplex, home_order
from weave.weave_displace import displacements
from weave.weave_entry import entry_notes, level_feasible, level_tier
from weave.weave_gate import cheapest_first
from weave.weave_free import fewest_collisions_first, free_support
from weave.weave_line import inverted, relevelled
from weave.weave_note import Placed
from weave.weave_variant_rank import deployed_first
from weave.weave_seat_novelty import seated_by
from weave.weave_place import can_seat
from weave.weaver_key import clashing_heads, entry_breaths, level_for_key
from weave.weaver_tables import orbit_for_lead

if TYPE_CHECKING:   # the stretto station reads this module back (its StrettoCoord, _levels)
    from weave.weaver_station_stretto import StrettoRoom

_SUBSTITUTE_DELTAS: tuple[int, ...] = (0, 1, -1, 2, -2, 3, -3)   # table-entry (level) fixed order
_INVERSION_AXES: tuple[int, ...] = (0, 1, 2, 3, 4, 5, 6)         # inversion mirror axes, fixed order
VARIED_TAG: str = "var"         # a varied statement's coordinate tag, followed by its variant's rank
_VARIANTS_OFFERED: int = 4      # the screen-clean variants a station offers before the plain complex (a search breadth)
Displace = dict[int, Fraction]


class StrettoCoord(NamedTuple):
    """A deployed stretto's novelty coordinate, and the one record of which parts it sounded: the
    contract between ``weaver_station_stretto.planned_stretto_candidates``, which yields it, and
    ``weaver_search_steps.recorded``,
    which reads it by name (docs/Tier3_Design/nvoice_parts.md S10.6 item 150). A NamedTuple compares
    and hashes as the plain ``("stretto", level, delay, lead, follower)`` tuple, so the novelty set's
    membership is the tuple's."""
    kind: str        # "stretto" / "mirror_stretto": the entry's treatment, distinct from every other station's
    level: int       # the transposition level (the table entry)
    delay: Fraction  # the follower's delay, whole notes
    lead: int        # the part that sounds the subject first
    follower: int    # the part that answers it ``delay`` later


def _seatable_order(cx: WeaveComplex, order: tuple[int, ...], level: int) -> bool:
    return all(can_seat(cx=cx, line=cx.lines[order[v]], voice=v, level=level)
               for v in range(len(order)) if order[v] != FREE)


def supported(*, cx: WeaveComplex, block: list[Placed], order: tuple[int, ...], onset: Fraction,
              last: dict[int, int], prov: str) -> list[Placed]:
    """*block* with every FREE part of *order* supported over the statement's span (``weave_free``); the block
    itself when the order leaves no part free (every complex but a four-part weave's)."""
    span: Fraction = cx.lines[0].total
    out: list[Placed] = list(block)
    for voice in (v for v in range(len(order)) if order[v] == FREE):
        out += free_support(cx=cx, block=out, voice=voice, onset=onset, span=span, prev=last.get(voice), prov=prov)
    return out


def _dkey(displace: Displace | None) -> tuple:
    return () if displace is None else tuple(sorted(displace.items()))


def _bkey(breaths: dict) -> tuple:
    return tuple(sorted((v, h, t) for v, (h, t) in breaths.items()))


def _seat_candidates(cx: WeaveComplex, lead_voice: int, level: int
                     ) -> Iterator[tuple[tuple[int, ...], Displace | None]]:
    """The SEAT coordinates for a lead voice at ``level``, fixed order: each certified orbit
    permutation plain first, then each dovetailed by a Displacement-table single-voice shift. Only
    orderings that seat in the consort bands are yielded.

    **The SUBJECT voice is never dovetailed** -- ``weaver_key.entry_breaths``'s rule, *"the subject
    voice is never breathed: it must sing whole"*, applied to the path that bypassed it. A displaced
    voice breathes at the bar (``weave_entry.entry_notes``, ``breathe_tail``), so a 3/4 shift on the
    lead left the subject sounding its first FOUR notes of eleven and dropping the other seven --
    a head-fragment where the plan scheduled a statement. The breath path excluded the lead voice
    from the start; only this one did not."""
    orders = tuple(o for o in orbit_for_lead(cx, lead_voice) if _seatable_order(cx, o, level))
    for order in orders:
        yield order, None
    shifts = tuple((v, d) for v, d in displacements(cx) if v != lead_voice)
    for order in orders:
        for voice, delta in shifts:
            yield order, {voice: delta}


def _levels(cx: WeaveComplex, want: int) -> list[int]:
    """The TABLE-ENTRY progression: the key-journey level first, then the nearest feasible substitutes
    (design point 2), each counterpoint-clean as written (S4gg: no one-note repair makes a level), CHEAPEST tier
    first (``weave_gate.cheapest_first``: every strict-clean level before any relaxed-only, plan_execute.md S7.3.4)."""
    return cheapest_first([(want + d, level_tier(cx, want + d)) for d in _SUBSTITUTE_DELTAS])


def statement_candidates(*, cx: WeaveComplex, entry: EntrySpec, onset: Fraction, used: frozenset,
                         last: dict[int, int]) -> Iterator[tuple[list[Placed], tuple]]:
    """The full-complex statement: a VARIED entry's variants first, in their rank (``EntrySpec.varied``, drawn at plan
    time: toccata_implement.md S4a V, S4c item 0), each line ``relevelled``, then the plain complex -- a ranked
    stream, the varied statements preferred and the plain one the search's next-best where no varied seat gates clean
    (a statement stated whole is Bach's in 141 of 275 restatements). A variant sounds at the STATION's own level only:
    it is the planned statement re-pitched, and the level substitutes are the plain complex's. Variant *k*'s
    coordinates carry ``(VARIED_TAG, k)`` so the novelty rule tells them apart and the record names the one that
    sounded (``weave_record_entry``). Of the variants that pass the complex's own counterpoint screen at that level
    (``level_feasible``: its lines against each other, clean as written, S4c remedy (a), S4ff, S4gg), the
    ``_VARIANTS_OFFERED`` with the fewest
    WARNINGS in their first DEPLOYED statement are offered (``block_warnings``, then the rank: toccata_implement.md S4s,
    S4s.1): a variant whose own lines clash yields no seat, and costs the search nothing."""
    want: int = level_for_key(cx.key, entry.local_key)
    clean: list[tuple[int, WeaveComplex]] = []
    for k, variant in enumerate(entry.varied or ()):
        assert len(variant) == len(cx.lines), (
            f"bar {entry.bar}: {len(variant)} varied lines for a {len(cx.lines)}-line complex")
        varied = replace(cx, lines=tuple(relevelled(ln, lv) for ln, lv in zip(cx.lines, variant)))
        if level_feasible(varied, want):
            clean.append((k, varied))
    # The screen-clean variants by the warnings their FIRST DEPLOYED statement carries (a cost, never a veto:
    # toccata_implement.md S4s, S4s.1 -- read where the station seats it, not on the certified seating), then by rank.
    yield from deployed_first(clean, lambda k, varied: _statement(
        cx=varied, entry=entry, onset=onset, used=used, last=last, tag=(VARIED_TAG, k)), _VARIANTS_OFFERED)
    yield from _statement(cx=cx, entry=entry, onset=onset, used=used, last=last, tag=())


def _statement(*, cx: WeaveComplex, entry: EntrySpec, onset: Fraction, used: frozenset, last: dict[int, int],
               tag: tuple[str, ...]) -> Iterator[tuple[list[Placed], tuple]]:
    """One complex's statement in the Step-3 fixed order (seat -> breath -> table entry), each level stated as
    written -- the default treatment, never a device's substitute (R1). A FREE part (a
    four-part weave's) is supported from ``last``, its own last pitch (``weave_free``)."""
    lead: int = entry.lead_voice
    home: tuple[int, ...] = home_order(cx)
    want: int = level_for_key(cx.key, entry.local_key)
    seated: frozenset = seated_by(used)
    for prefer_novel in (True, False):   # novel coordinate first (the novelty rule as a preference),
        for level in (lv for lv in _levels(cx, want) if lv == want or not tag):   # then a repeat as backstop
            order0: tuple[int, ...] = next(iter(orbit_for_lead(cx, lead)), home)
            for breaths in entry_breaths(order0, lead, heads_clash=bool(clashing_heads(cx.lines))):
                seats = [(order, displace, coord) for order, displace in _seat_candidates(cx, lead, level)
                         if ((coord := ("stmt", level, order, _bkey(breaths), _dkey(displace)) + tag) not in used
                             and (level, order) not in seated) == prefer_novel]
                for order, displace, coord, block in fewest_collisions_first(cx, [(*s, entry_notes(   # W-9
                        cx=cx, order=s[0], level=level, onset=onset, prov=f"e.b{entry.bar}",
                        breaths=breaths, displace=s[1], last=last)) for s in seats]):
                    yield supported(cx=cx, block=block, order=order, onset=onset, last=last,
                                    prov=f"e.b{entry.bar}"), coord


def inversion_candidates(*, cx: WeaveComplex, entry: EntrySpec, onset: Fraction, used: frozenset,
                         last: dict[int, int]) -> Iterator[tuple[list[Placed], tuple]]:
    """The inversion device: the subject mirrored about each certified axis (the fixed axis order), seated in its lead
    position -- deployed if an axis seats and certifies, else nothing (the weave refuses the subject: R1). The PLAIN
    countersubjects and each VARIED set (``EntrySpec.varied``, the subject kept plain: toccata_implement.md S4aa) are
    ranked together by the warnings of their first deployed block (``deployed_first``), the plain first on a tie; a
    varied set sounds at the station's own level only. Only the ``_VARIANTS_OFFERED`` least-departing variants are
    deployed to be ranked, as a statement offers (S4aa.1: deploying all of up to 24 on every return to the station
    took a woven fugue from 170 s past 900 s)."""
    ranked = [(-1, cx)] + [(k, replace(cx, lines=tuple(relevelled(ln, lv) for ln, lv in zip(cx.lines, variant))))
                           for k, variant in enumerate((entry.varied or ())[:_VARIANTS_OFFERED])]
    yield from deployed_first(ranked, lambda k, vcx: _inversion(
        cx=vcx, entry=entry, onset=onset, used=used, last=last, tag=() if k < 0 else (VARIED_TAG, k)), len(ranked))


def _inversion(*, cx: WeaveComplex, entry: EntrySpec, onset: Fraction, used: frozenset, last: dict[int, int],
               tag: tuple) -> Iterator[tuple[list[Placed], tuple]]:
    """One complex's inversion, each axis's seats tried fewest COLLISIONS first (``fewest_collisions_first``, W-9:
    struck unisons, then struck seconds; toccata_implement.md S4w); a varied complex at the station's level only."""
    lead: int = entry.lead_voice
    want: int = level_for_key(cx.key, entry.local_key)
    for level in (lv for lv in _levels(cx, want) if lv == want or not tag):
        for axis in _INVERSION_AXES:
            inv_cx: WeaveComplex = replace(cx, lines=(inverted(cx.lines[0], axis),) + cx.lines[1:])
            prov: str = f"inv{axis}.b{entry.bar}"
            seats = [(order, coord, entry_notes(cx=inv_cx, order=order, level=level, onset=onset, prov=prov,
                                                displace=displace, last=last))
                     for order, displace in _seat_candidates(inv_cx, lead, level)
                     if (coord := ("inv", level, axis, order, _dkey(displace)) + tag) not in used]
            for order, coord, block in fewest_collisions_first(inv_cx, seats):
                yield supported(cx=inv_cx, block=block, order=order, onset=onset, last=last, prov=prov), coord


def entry_candidates(*, cx: WeaveComplex, entry: EntrySpec, onset: Fraction, used: frozenset,
                     last: dict[int, int], room: 'StrettoRoom | None' = None) -> Iterator[tuple[list[Placed], tuple]]:
    """The full ordered candidate stream for a development station: at a DEVICE station (stretto / inversion /
    mirror stretto) the device's candidates and nothing else -- never a plain statement as its substitute (his R1,
    2026-10-05: refuse and redraw the subject; DEVICE_SUBSTITUTED unlawful) -- elsewhere the plain statement
    progression. Yielded lazily; the executor commits the first that leaves the surface clean.

    ``last`` (each voice's last sounding pitch before the entry) reaches the stretto's DWELL (#0430) and a
    four-part weave's FREE part (``weave_free``), whose support never refuses (it rests where no tone is lawful),
    and a home-apex part's SEAT, which joins its own last pitch (``weave_place.home_seat``, W-6). Neither decides
    whether a statement is yielded -- only its octaves -- so the subject certificate's novelty-blind read
    (``weave_certificate``), which passes an EMPTY ``last``, yields a candidate exactly when any prefix's stream does.

    ``room`` (``weaver_station_stretto.StrettoRoom``, the executor's) is where a planned stretto's whole follower must
    have ended for the next stations; every other kind ends by its bar and ignores it."""
    if entry.treatment in ("stretto", "mirror_stretto"):
        from weave.weaver_station_stretto import planned_stretto_candidates   # its own module (M008): it reads this one
        yield from planned_stretto_candidates(cx=cx, entry=entry, onset=onset, used=used, last=last, room=room)
        return
    if entry.treatment == "inversion":
        yield from inversion_candidates(cx=cx, entry=entry, onset=onset, used=used, last=last)
        return
    yield from statement_candidates(cx=cx, entry=entry, onset=onset, used=used, last=last)



