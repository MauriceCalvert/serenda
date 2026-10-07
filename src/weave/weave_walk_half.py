# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""One HALF BAR of the walk: its lawful continuations from the pending seat, RANKED (docs/Tier3_Design/fortspinnung/
design_fortspinnung.md S8.13.3 with S8.13.9 R6), and the LEAD-IN before the first seat (S8.13.1).

A continuation is the seat and three connector quavers (a figure of ``weave_walk_reach``), with the next half bar's
seat chosen with them -- inside the reachable set -- or, in the episode's last half bar, an arrival at the AIM
(preferred by step or a fourth or fifth); before the foundation's own entry it plays only seat and one quaver (its W5
breath). Each passes the walk's HARD laws (``weave_walk_laws``) and is ordered by its estimated COST, then its
PREFERENCE breaches (``weave_walk_prefs``, spacing, the arrival -- S8.13.17-S8.13.18), then its RANK,
TIME-LEXICOGRAPHIC: a figure that LAPS the run's first half (the whole texture sequences, critique M3) first; the seat
table's member; the seat moving with the plan's root; the register line toward the aim; no step-step turn; no circle;
a family unlike the previous half bar's; the widest recent span (N5); Bach's order breaking every tie.
"""
from collections.abc import Iterator, Sequence
from fractions import Fraction

from common.domain import Note
from theory.grid_harmony import degree_of_pc
from weave.weave_walk_contour import circles, shape, step_turns
from weave.weave_walk_frame import Frame, fold
from weave.weave_walk_laws import estimate, hard_ok, own_cost
from weave.weave_walk_prefs import Base, base_of, half_breaches
from weave.weave_walk_reach import arrives, figures_for
from weave.weave_walk_seat import BassNote, pitch_of, preferred, seats

_BREATH_NOTES: int = 2          # before its own entry the foundation plays seat and one quaver, then rests
_RANK_REACH: int = 6            # the notes the turn and circle rank terms read
_SPAN_REACH: int = 16           # the notes N5's span reads (four half bars)
_PREV_FIGURE: int = 4

Option = tuple[tuple, list[BassNote], int | None, int, int]     # key, notes, next seat, own cost, preference breaches
Ranked = tuple[tuple, list[BassNote], list[BassNote], int | None, int]   # rank, notes, arrival, next seat, preferences


def register_target(fr: Frame, k: int, first: int) -> float:
    """The straight register line from the walk's first pitch to the aim, at half bar *k* (R6 "toward the aim")."""
    aim: int | None = fr.aim.get(fr.foundation)
    if aim is None:
        return float(first)
    return first + (aim - first) * k / max(1, len(fr.halves) - 1)  # lawcheck: L028 a pitch line interpolated over half bars, R6's register rank


def _rank(fr: Frame, k: int, bass: Sequence[BassNote], notes: list[BassNote], tail: list[BassNote], member: str,
          lapped: bool) -> tuple:
    direction: int = 0
    if tail and k + 1 < len(fr.slots):
        root_move: int = fold(degree_of_pc(pc=fr.slots[k + 1].root_pc, key=fr.cx.key)
                              - degree_of_pc(pc=fr.slots[k].root_pc, key=fr.cx.key))
        direction = 0 if root_move == 0 or root_move * (tail[0].pitch - notes[0].pitch) > 0 else 1
    line: list[BassNote] = list(bass) + notes + tail
    prev: str = shape([n.pos for n in bass[-_PREV_FIGURE:]]) if len(bass) >= _PREV_FIGURE else ""
    recent: list[int] = [n.pitch for n in line[-_SPAN_REACH:]]
    pref: str = preferred(fr, k + 1) if k + 1 < len(fr.slots) else member
    return (not lapped, member != pref, direction, len(step_turns([n.pos for n in line[-_RANK_REACH:]])),
            len(circles([n.pitch for n in line[-_RANK_REACH:]])), int(shape([n.pos for n in notes + tail]) == prev),
            -(max(recent) - min(recent)))


def _figure_notes(fr: Frame, k: int, seat: int, offs: Sequence[int], breath: bool) -> list[BassNote]:
    t: Fraction = fr.halves[k]
    pos: list[int] = [seat] + [seat + o for o in offs]
    notes = [BassNote(p, pitch_of(fr, p, t + i * fr.quaver), t + i * fr.quaver, fr.quaver) for i, p in enumerate(pos)]
    return notes[:_BREATH_NOTES] if breath else notes


def arrival(fr: Frame, k: int, nxt: int | None) -> list[BassNote]:
    """Half bar *k*'s ARRIVAL: the next half bar's seat *nxt* as its first quaver, or nothing in the last half bar."""
    if nxt is None:
        return []
    t: Fraction = fr.halves[k] + fr.half
    return [BassNote(nxt, pitch_of(fr, nxt, t), t, fr.quaver)]


def _candidates(fr: Frame, k: int, bass: Sequence[BassNote], seat: int, uppers: Sequence[Note], lap: tuple | None,
                reach: dict[int, set[int]], first_pitch: int, lead: Sequence[BassNote], pending: bool) -> list[Ranked]:
    """Half bar *k*'s candidates from *seat* inside the compass, each with its rank and its preference breaches, in
    enumeration order (``half_options`` sorts them); the preference count's base is read once for all of them
    (``weave_walk_prefs.base_of``, S8.13.20 C1)."""
    last: bool = k == len(fr.halves) - 1
    breath: bool = last and fr.own_entry_next
    nexts = [("aim", None)] if last else [(m, n) for m, n in seats(fr, k + 1) if n in reach.get(k + 1, set())]
    lo, hi = fr.cx.compass[fr.foundation]
    t: Fraction = fr.halves[k]
    base: Base = base_of(fr, k, bass, lead, BassNote(seat, pitch_of(fr, seat, t), t, fr.quaver), pending, uppers)
    ranked: list[Ranked] = []
    for member, nxt in nexts:
        for offs in figures_for(fr, k, 0 if nxt is None else nxt - seat):
            notes: list[BassNote] = _figure_notes(fr, k, seat, offs, breath)
            if any(not lo <= n.pitch <= hi for n in notes):
                continue
            tail: list[BassNote] = arrival(fr, k, nxt)
            arriving: bool = nxt is not None or fr.foundation not in fr.aim or breath or arrives(
                abs(fr.aim[fr.foundation] - notes[-1].pitch))
            lapped: bool = lap is not None and tuple(offs) == lap
            rank: tuple = _rank(fr, k, list(bass) + list(lead), notes, tail, member, lapped)
            if tail:
                rank = rank[:3] + (round(abs(tail[0].pitch - register_target(fr, k + 1, first_pitch))),) + rank[3:]
            ranked.append((rank, notes, tail, nxt, half_breaches(fr, base, notes, tail, lapped, arriving)))
    return ranked


def half_options(fr: Frame, k: int, bass: Sequence[BassNote], seat: int, uppers: Sequence[Note], lap: tuple | None,
                 reach: dict[int, set[int]], first_pitch: int, lead: Sequence[BassNote] = (),
                 pending: bool = False) -> Iterator[Option]:
    """Half bar *k*'s continuations from *seat* that pass the HARD laws, in the search's ORDER (S8.13.18): (its key,
    its notes, the next seat's pos or None, its own cost, its preference breaches). The key is lexicographic -- the
    estimated cost (``weave_walk_laws.estimate`` plus its own cost), the preferences, the rank. *lead* is the lead-in
    before the seat: new notes to every law, as the half bar's own are. The preferences and the rank are read for every
    candidate (``_candidates``); the hard laws and the estimate only as the search draws (S8.13.16 F3): candidates
    estimated at no cost are yielded at once in (preferences, rank) order, the others deferred and yielded after, by
    their key."""
    ranked: list[Ranked] = sorted(_candidates(fr, k, bass, seat, uppers, lap, reach, first_pitch, lead, pending),
                                  key=lambda o: (o[4], o[0]))
    deferred: list[Option] = []
    for rank, notes, tail, nxt, prefs in ranked:
        if not hard_ok(fr, bass, list(lead) + notes + tail, uppers):
            continue
        own: int = own_cost(fr, list(lead) + notes, uppers)
        est: int = own + estimate(fr, bass, list(lead) + notes + tail, uppers)
        if est == 0:
            yield (0, prefs, rank), notes, nxt, own, prefs
            continue
        deferred.append(((est, prefs, rank), notes, nxt, own, prefs))
    yield from sorted(deferred, key=lambda o: o[0])


def lead_in(fr: Frame, k_first: int, seat: int) -> list[list[BassNote]]:
    """The partial half bar before the first seat: quavers from the foundation's own end stepping into the seat from
    above, then from below (F1's scale); nothing where it ends on the seat's line."""
    t_seat: Fraction = fr.halves[k_first]
    t0: Fraction = -(-fr.free_at[fr.foundation] // fr.quaver) * fr.quaver
    count: int = int((t_seat - t0) / fr.quaver)
    if count <= 0:
        return [[]]
    out: list[list[BassNote]] = []
    for direction in (1, -1):
        pos: list[int] = [seat + direction * (count - i) for i in range(count)]
        out.append([BassNote(p, pitch_of(fr, p, t0 + i * fr.quaver), t0 + i * fr.quaver, fr.quaver)
                    for i, p in enumerate(pos)])
    return out
