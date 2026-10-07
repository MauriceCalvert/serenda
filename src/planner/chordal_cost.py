"""The COSTS of a chordal body's choice at a strike (docs/Tier3_Design/toccata.md S6h.3, S6i.3, S6f), one unit each, read
by the search (`planner.chordal_search`) beside every checker warning the lines carry. Split out of
`planner.chordal_heads` at the M008 gate.

- a crossing, and each beat a head sounds under the bass; an inner head not between the bass line and the top line;
- a head off the triad (a seventh); an inner part on a raised natural (the leading tone is the top's or the bass's); a
  false relation into the next slot; the chord's third (raised or not) sounding nowhere;
- an inner part moving beyond a fourth from what it sounded last (Bach's inner parts: 44/47 within);
- the top's head more than a third from its line's last note, or ON it (a re-strike: the stammer Bob named on D/1004 and
  Gm/1005, S6i.5): the next head CONTINUES the line (S6i.3, the critique's
  F2);
- every note of the top's line reached or left by a skip that is no chord tone (`planner.chordal_figure`);
- a suspension whose resolution another part already sounds (the bass excepted: 9-8).
"""
from __future__ import annotations

from planner.chordal_heads import TOP, ChordalRequest, Step

_PITCH_CLASSES: int = 12
_TRIAD: frozenset[int] = frozenset({0, 3, 4, 6, 7, 8})
_THIRD: frozenset[int] = frozenset({3, 4})
_LEAP: int = 5                                  # an inner part's move beyond a fourth costs one
_CONTINUES: int = 4                             # the top's next head lies within a third of its line's last note


def _between_lines(r: ChordalRequest, *, k: int, step: Step) -> int:
    """One unit for each inner head not strictly between the LINES around it over strike *k*: the bass line's highest
    note and the top line's lowest (S6i.3, after the first compose: the heads were ordered against the strike alone, so
    the bass's cell line climbed into the tenor and the top's descended through the alto -- 16 crossings and unisons,
    and every hand-reach warning, two parts on one key)."""
    s = r.strikes[k]
    bass_hi: int = max(m for o, _d, m in r.bass_notes if s.onset <= o < s.onset + s.duration)
    top_lo: int = (step.heads[TOP] if TOP in step.held
                   else min(m for _o, _d, m in r.top_line(k=k, head=step.heads[TOP])[0]))
    return sum(1 for i, p in enumerate(step.heads) if i != TOP and not bass_hi < p < top_lo)


def head_cost(r: ChordalRequest, *, k: int, step: Step, prev: tuple[int, ...] | None) -> int:
    """The units *step* costs at strike *k* (module docstring); *prev* is each part's last sounding pitch before it."""
    slot, nxt = r.slots[k], r.after(k)
    raised = frozenset((pc + 1) % _PITCH_CLASSES for pc in slot.raised_natural_pcs)  # lawcheck: L028 pc
    clash: frozenset[int] = frozenset() if nxt is None else nxt.raised_natural_pcs - slot.raised_natural_pcs
    plain: list[tuple[int, int]] = [(i, p) for i, p in enumerate(step.heads) if i not in step.held]
    off: int = sum(1 for i, p in plain if (p - slot.root_pc) % _PITCH_CLASSES not in _TRIAD  # lawcheck: L028 pc
                   or p % _PITCH_CLASSES in clash or (i != TOP and p % _PITCH_CLASSES in raised))  # lawcheck: L028 pc
    third = frozenset(pc for pc in slot.chord_pcs if (pc - slot.root_pc) % _PITCH_CLASSES in _THIRD)  # lawcheck: L028
    sounding: list[int] = [r.strikes[k].bass] + [p for _i, p in plain] + [m for _i, m in step.resolves]
    missing: int = 1 if third and not any(p % _PITCH_CLASSES in third for p in sounding) else 0  # lawcheck: L028 pc
    order: tuple[int, ...] = (r.strikes[k].bass,) + tuple(reversed(step.heads))
    beats: int = max(1, int(r.strikes[k].duration / r.beat))
    crossed: int = sum(1 for a, b in zip(order[1:], order[2:]) if a >= b) + beats * sum(
        1 for p in step.heads if p <= r.strikes[k].bass)
    moves: int = 0 if prev is None else sum(
        1 for i, (a, b) in enumerate(zip(step.heads, prev)) if abs(a - b) > (_CONTINUES if i == TOP else _LEAP)) + (
        1 if prev is not None and TOP not in step.held and step.heads[TOP] == prev[TOP] else 0)
    line: int = 0 if TOP in step.held else r.top_line(k=k, head=step.heads[TOP])[1]
    crossed += _between_lines(r, k=k, step=step)
    doubled: int = sum(1 for _i, m in step.resolves for j, p in plain
                       if p % _PITCH_CLASSES == m % _PITCH_CLASSES)  # lawcheck: L028 pc
    return off + missing + crossed + moves + line + doubled
