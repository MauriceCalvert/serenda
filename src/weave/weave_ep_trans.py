# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""Pass 1's TRANSITION: what a content adds when it follows another (docs/Tier3_Design/fortspinnung/
design_fortspinnung.md S8.14.3-S8.14.4) -- its preference breaches (``weave_ep_events``), its rank, and the state it
leaves: the spread laws' running summary (``weave_ep_events.Run``) and the literal-repeat counters -- or None where it
completes a LITERAL REPEAT (``checker.repetition``'s hard rule: one cell of more than two pitches three times in a row,
an ERROR; read here for cells of three and four quavers, the ones two contents can hold).

The VECTOR is (cost, preferences, then the rank terms in order): not lapped (the second half bar's figure is not the
first's), the seat off the seat table's member, the seat moving against the root, the arrival's distance from the
register line (the foundation's last pitch to its aim), a figure family like the previous half bar's, Bach's figure
order. Each is a per-term SUM over the walk, compared lexicographically (S8.14.4). The cost is pass 1's own
(``weave_ep_walk``): this module adds none.
"""
from collections.abc import Sequence
from dataclasses import dataclass

from theory.grid_harmony import degree_of_pc
from weave.weave_ep_content import Content
from weave.weave_ep_events import Run, detected, first_other, gs3_pair, n2, spread_charge
from weave.weave_walk_contour import circles, shape
from weave.weave_walk_frame import Frame, fold
from weave.weave_walk_half import register_target
from weave.weave_walk_reach import arrives
from weave.weave_walk_seat import BassNote, preferred
from weave.weave_walk_somewhere import gs2, half_of

Vec = tuple[int, ...]
WIDTH: int = 8                  # cost, preferences, six rank terms
_PERIODS: tuple[int, ...] = (3, 4)
_OSCILLATION: int = 2           # a cell of two pitches only is spared (``repetition_scan``'s hard rule)
_COPIES_AFTER_FIRST: int = 2    # a third copy: two cells' worth of matches after the first
PITCH_BITS: int = 7            # a MIDI pitch
BAR_QUAVERS: int = 8           # a full walked bar: two half bars of four quavers


@dataclass(frozen=True)
class State:
    run: Run                    # the spread laws' summary at the content's half bar
    matches: tuple[int, ...]    # per period of ``_PERIODS``, the trailing notes equal to the note a period back


def _pending(fr: Frame, c: Content) -> list[int]:
    """The spread events closing at *c*'s arrival, which belong to the next half bar."""
    if not c.arrival:
        return [0, 0, 0]
    return detected(fr, list(c.notes + c.arrival), len(c.notes)).get(c.k + 1, [0, 0, 0])


def _repeats(history: Sequence[BassNote], new: Sequence[BassNote], matches: Sequence[int]) -> tuple[int, ...] | None:
    seq: list[tuple[int, object]] = [(n.pitch, n.duration) for n in list(history) + list(new)]
    out: list[int] = list(matches)
    for i in range(len(history), len(seq)):
        for j, q in enumerate(_PERIODS):
            out[j] = out[j] + 1 if i >= q and seq[i] == seq[i - q] else 0
            if out[j] >= _COPIES_AFTER_FIRST * q and len({p for p, _d in seq[i - q + 1:i + 1]}) > _OSCILLATION:
                return None
    return tuple(out)


def rank_of(fr: Frame, p: Content | None, c: Content, first: int, lapped: int) -> Vec:
    direction = drift = family = 0
    if c.arrival and c.k + 1 < len(fr.slots):
        move: int = fold(degree_of_pc(pc=fr.slots[c.k + 1].root_pc, key=fr.cx.key)
                         - degree_of_pc(pc=fr.slots[c.k].root_pc, key=fr.cx.key))
        direction = int(move != 0 and move * (c.arrival[0].pitch - c.notes[0].pitch) <= 0)
        drift = round(abs(c.arrival[0].pitch - register_target(fr, c.k + 1, first)))
    if p is not None:       # the previous half bar's figure family against this one's, interval for interval
        prev: tuple[BassNote, ...] = p.notes + c.notes[:1] if c.arrival else p.notes
        family = int(shape([n.pos for n in prev]) == shape([n.pos for n in c.notes + c.arrival]))
    return lapped, int(c.member != preferred(fr, c.k)), direction, drift, family, c.order


def arrival_pref(fr: Frame, c: Content) -> int:
    """The cadential arrival into the aim, in the last half bar (a preference)."""
    if c.arrival or c.k != len(fr.halves) - 1 or fr.own_entry_next or fr.foundation not in fr.aim:
        return 0
    return int(not arrives(abs(fr.aim[fr.foundation] - c.notes[-1].pitch)))


def bar_code(pitches: Sequence[int]) -> int:
    """A walked bar's eight pitches as one integer (seven bits a MIDI pitch): the walk's memory (S8.14.12)."""
    return sum(p << (PITCH_BITS * i) for i, p in enumerate(pitches))


def first(fr: Frame, c: Content, before: Sequence[BassNote], first_pitch: int) -> tuple[Vec, State] | None:
    """The first walking content's vector and state; *before* the foundation's note before the walk (or nothing)."""
    matches = _repeats(list(before[-1:]), c.lead + c.notes, (0,) * len(_PERIODS))
    if matches is None:
        return None
    line: list[BassNote] = list(before[-1:]) + list(c.line)
    found = detected(fr, line, len(before[-1:]))
    halves = sorted({h for h in found if h <= c.k} | {c.k})
    spread, run = spread_charge(fr, None, [(h, tuple(found.get(h, [0, 0, 0]))) for h in halves])
    assert run is not None, f"walk half bar {c.k}: the spread summary was not started"
    prefs: int = spread + n2(line, len(before[-1:])) + first_other(fr, line, c.k) + arrival_pref(fr, c)
    lapped: int = int(c.k > 0 and fr.bar_index(fr.halves[c.k - 1]) == fr.bar_index(fr.halves[c.k]))
    return (0, prefs) + rank_of(fr, None, c, first_pitch, lapped), State(run, matches)


def step(fr: Frame, p: Content, ps: State, c: Content, first_pitch: int, walked: frozenset[int] = frozenset()
         ) -> tuple[Vec, State] | None:
    """*c* after *p* (in state *ps*): its vector and state, or None (a literal repeat). *walked*: the bars earlier
    episodes walked -- a full bar repeating one is a breach (S8.14.12, his "memory must be implemented")."""
    matches = _repeats(list(p.lead + p.notes)[-max(_PERIODS):], c.notes, ps.matches)
    if matches is None:
        return None
    line: list[BassNote] = list(p.lead + p.notes + c.notes + c.arrival)
    new_from: int = len(p.lead + p.notes) + 1
    counts = tuple(a + b for a, b in zip(_pending(fr, p), detected(fr, line, new_from).get(c.k, [0, 0, 0])))
    spread, run = spread_charge(fr, ps.run, [(c.k, counts)])
    assert run is not None, f"walk half bar {c.k}: the spread summary was lost"
    same_bar: bool = fr.bar_index(fr.halves[p.k]) == fr.bar_index(fr.halves[c.k])
    lapped: bool = same_bar and c.offs == p.offs
    prefs: int = spread + n2(line, new_from) + gs3_pair(fr, line, c.k) + arrival_pref(fr, c)
    prefs += int(len(p.notes) == len(c.notes) and [n.pitch for n in p.notes] == [n.pitch for n in c.notes])
    if c.arrival:
        prefs += int(len({n.pitch for n in c.notes + c.arrival}) < len(c.notes) + 1)
        prefs += gs2(fr, [p.notes[0], c.arrival[0]])
    bar_notes: list[int] = [n.pitch for n in p.notes + c.notes]
    prefs += int(same_bar and len(bar_notes) == BAR_QUAVERS and bar_code(bar_notes) in walked)
    if lapped:
        prefs += sum(1 for j in circles([n.pitch for n in line]) if half_of(fr, line[j]) == c.k)
    return (0, prefs) + rank_of(fr, p, c, first_pitch, int(same_bar and not lapped)), State(run, matches)


def add(a: Vec, b: Vec) -> Vec:
    return tuple(x + y for x, y in zip(a, b))
