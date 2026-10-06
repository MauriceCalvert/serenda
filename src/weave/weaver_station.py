# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""Entry stations: the staggered exposition and the full development-entry candidate progression.

A development entry is a full-complex statement seated in the register, at the key-journey level, the
subject in its lead voice. Its CANDIDATES are the certified coordinates walked in the Step-3 fixed
order -- SEAT (an orbit permutation, optionally a Displacement-table dovetail) inner, BREATH (a
grammar-legal subset) middle, TABLE ENTRY (the transposition level with its tonal-answer repair)
outer -- at a device station the plan's device (stretto / inversion / mirror stretto) ALONE: one that will not
certify leaves the station no candidate, the weave refuses and the driver redraws the subject (his R1, 2026-10-05:
a plain statement is never the device's substitute). Every candidate is a
gate-certified image of the complex, carries a coordinate for the novelty rule, and is yielded lazily
so the backtracking takes the first that keeps the whole surface clean.
"""
from collections.abc import Iterator
from dataclasses import replace
from fractions import Fraction
from typing import NamedTuple

from common.domain import EntrySpec
from weave.weave_complex import FREE, WeaveComplex, home_order
from weave.weave_displace import displacements
from weave.weave_entry import entry_notes, level_feasible, tonal_answer_ficta
from weave.weave_free import fewest_unisons_first, free_support
from weave.weave_line import inverted
from weave.weave_note import Placed
from weave.weave_place import can_seat, seatable
from weave.weave_stretto import stretto_entries, stretto_notes, stretto_parts
from weave.weaver_key import entry_breaths, level_for_key
from weave.weaver_tables import orbit_for_lead

_SUBSTITUTE_DELTAS: tuple[int, ...] = (0, 1, -1, 2, -2, 3, -3)   # table-entry (level) fixed order
_INVERSION_AXES: tuple[int, ...] = (0, 1, 2, 3, 4, 5, 6)         # inversion mirror axes, fixed order
Ficta = dict[int, dict[int, int]]
Displace = dict[int, Fraction]


class StrettoCoord(NamedTuple):
    """A deployed stretto's novelty coordinate, and the one record of which parts it sounded: the
    contract between ``stretto_candidates``, which yields it, and ``weaver_search_steps.recorded``,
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
    (design point 2), each counterpoint-clean or one-note (tonal-answer) repairable."""
    return [want + d for d in _SUBSTITUTE_DELTAS if level_feasible(cx, want + d)]


def statement_candidates(*, cx: WeaveComplex, entry: EntrySpec, onset: Fraction, used: frozenset,
                         last: dict[int, int]) -> Iterator[tuple[list[Placed], tuple]]:
    """The plain full-complex statement in the Step-3 fixed order (seat -> breath -> table entry) with
    the tonal-answer ficta per level -- the default treatment, never a device's substitute (R1). A FREE part (a
    four-part weave's) is supported from ``last``, its own last pitch (``weave_free``)."""
    lead: int = entry.lead_voice
    home: tuple[int, ...] = home_order(cx)
    for prefer_novel in (True, False):   # novel coordinate first (the novelty rule as a preference),
        for level in _levels(cx, level_for_key(cx.key, entry.local_key)):   # then a repeat as backstop
            ficta: Ficta = tonal_answer_ficta(cx, level)
            order0: tuple[int, ...] = next(iter(orbit_for_lead(cx, lead)), home)
            for breaths in entry_breaths(order0, lead):
                seats = [(order, displace, coord) for order, displace in _seat_candidates(cx, lead, level)
                         if ((coord := ("stmt", level, order, _bkey(breaths), _dkey(displace))) in used) != prefer_novel]
                for order, displace, coord, block in fewest_unisons_first(cx, [(*s, entry_notes(   # W-9
                        cx=cx, order=s[0], level=level, onset=onset, prov=f"e.b{entry.bar}", ficta_by_line=ficta or None,
                        breaths=breaths, displace=s[1], last=last)) for s in seats]):
                    yield supported(cx=cx, block=block, order=order, onset=onset, last=last,
                                    prov=f"e.b{entry.bar}"), coord


def stretto_candidates(*, cx: WeaveComplex, entry: EntrySpec, onset: Fraction, used: frozenset,
                       last: dict[int, int]) -> Iterator[tuple[list[Placed], StrettoCoord]]:
    """The stretto device at the key-journey level: every certified follower delay (the Stretto
    table), the foundation leading, the first part following, the part between them dwelling
    (``weave_stretto.stretto_parts``) -- deployed if the complex strettos, else nothing (the station then has no
    candidate and the weave refuses the subject: his R1).

    ``last`` is each voice's last sounding pitch on the surface in front of the entry: the dwell is
    drawn nearest the dwell voice's own previous note and within an octave of it (#0430). The table
    certifies the delay under the UNBOUNDED reach (``prev=None``), so with a ``last`` the deployment
    asks the strictly narrower question and a tabled delay whose lane holds no tone within reach of
    the line is simply not a stretto HERE -- skipped (no statement replaces it: R1). With no ``last`` the
    two questions coincide, and a tabled delay that then fails to
    deploy is a real disagreement the assert names.

    The coordinate CARRIES the parts, a ``StrettoCoord("stretto", level, delay, lead, follower)``, so
    the search records what it deployed from the candidate it accepted (``weaver_search_steps.recorded``,
    docs/Tier3_Design/nvoice_parts.md S10.6 item 150). The lead and follower are fixed per complex,
    so the novelty set's membership is exactly the three-part coordinate's."""
    lead_v, follow_v, dwell_v = stretto_parts(cx.parts)
    prev: int | None = last.get(dwell_v)
    for level in _levels(cx, level_for_key(cx.key, entry.local_key)):
        if not (seatable(line=cx.lines[0], key=cx.key, level=level, band=cx.bands[lead_v])
                and seatable(line=cx.lines[0], key=cx.key, level=level, band=cx.bands[follow_v])):
            continue
        for delta in stretto_entries(cx, level):
            coord: StrettoCoord = StrettoCoord("stretto", level, delta, lead_v, follow_v)
            if coord in used:
                continue
            block = stretto_notes(cx=cx, delta=delta, lead_voice=lead_v, follow_voice=follow_v,
                                  dwell_voice=dwell_v, level=level, onset=onset,
                                  prov=f"st.b{entry.bar}", prev=prev, last=last)
            assert prev is not None or block is not None, (
                f"bar {entry.bar}: the stretto table certified delay {delta} at level {level:+d}, "
                f"but its deployment holds no lawful dwell -- the table and the deployment disagree")
            if block is None:
                continue   # the reach into this voice's own line leaves the lane no lawful tone
            yield block, coord


def inversion_candidates(*, cx: WeaveComplex, entry: EntrySpec, onset: Fraction, used: frozenset,
                         last: dict[int, int]) -> Iterator[tuple[list[Placed], tuple]]:
    """The inversion device: the subject mirrored about each certified axis (the fixed axis order),
    seated in its lead position against the plain countersubjects -- deployed if an axis seats and
    certifies, else nothing (the weave refuses the subject: R1)."""
    lead: int = entry.lead_voice
    for level in _levels(cx, level_for_key(cx.key, entry.local_key)):
        for axis in _INVERSION_AXES:
            inv_cx: WeaveComplex = replace(cx, lines=(inverted(cx.lines[0], axis),) + cx.lines[1:])
            for order, displace in _seat_candidates(inv_cx, lead, level):
                coord: tuple = ("inv", level, axis, order, _dkey(displace))
                if coord in used:
                    continue
                yield supported(cx=inv_cx, block=entry_notes(
                    cx=inv_cx, order=order, level=level, onset=onset, prov=f"inv{axis}.b{entry.bar}",
                    displace=displace, last=last), order=order, onset=onset, last=last, prov=f"inv{axis}.b{entry.bar}"), coord


def entry_candidates(*, cx: WeaveComplex, entry: EntrySpec, onset: Fraction, used: frozenset,
                     last: dict[int, int]) -> Iterator[tuple[list[Placed], tuple]]:
    """The full ordered candidate stream for a development station: at a DEVICE station (stretto / inversion /
    mirror stretto) the device's candidates and nothing else -- never a plain statement as its substitute (his R1,
    2026-10-05: refuse and redraw the subject; DEVICE_SUBSTITUTED unlawful) -- elsewhere the plain statement
    progression. Yielded lazily; the backtracking keeps the first that leaves the surface clean.

    ``last`` (each voice's last sounding pitch before the entry) reaches the stretto's DWELL (#0430) and a
    four-part weave's FREE part (``weave_free``), whose support never refuses (it rests where no tone is lawful),
    and a home-apex part's SEAT, which joins its own last pitch (``weave_place.home_seat``, W-6). Neither decides
    whether a statement is yielded -- only its octaves -- so a station's novelty-blind ``Unplaceable`` probe, which
    passes an EMPTY ``last``, yields a candidate exactly when any prefix's stream does."""
    if entry.treatment == "stretto":
        yield from stretto_candidates(cx=cx, entry=entry, onset=onset, used=used, last=last)
        return
    if entry.treatment == "inversion":
        yield from inversion_candidates(cx=cx, entry=entry, onset=onset, used=used, last=last)
        return
    if entry.treatment == "mirror_stretto":
        from weave.weaver_station_mirror import mirror_candidates   # its own module (M008); it reads this one's table
        yield from mirror_candidates(cx=cx, entry=entry, onset=onset, used=used, last=last)
        return
    yield from statement_candidates(cx=cx, entry=entry, onset=onset, used=used, last=last)


