"""The COSTS of a chordal body's choice at a strike (docs/Tier3_Design/toccata.md S6h.3, S6i.3, S6f), one unit each, read
by the search (`planner.chordal_search`) beside every checker warning the lines carry. Split out of
`planner.chordal_heads` at the M008 gate.

- a crossing, and each beat a head sounds under the bass; an inner note (the walker's every note, the other's head) not
  between the bass line and the top line;
- a cell's inner line nobody walks, or walked by the part that walked the half bar before (S6j.5);
- each walk note doubling the top line in a unison or octave as both move (S6l.4);
- each part a tritone from a suspended note (S6l.6);
- each consecutive parallel fifth or octave between the top line and the bass line (S6l.8);
- each attack after the strike on a key another part is sounding (S6l.9);
- a head off the triad (a seventh); an inner part on a raised natural (the leading tone is the top's or the bass's); a
  false relation into the next slot; the chord's third (raised or not) sounding nowhere;
- an inner part moving beyond a fourth from what it sounded last (Bach's inner parts: 44/47 within);
- the top's head more than a third from its line's last note, or ON it (a re-strike: the stammer Bob named on D/1004 and
  Gm/1005, S6i.5): the next head CONTINUES the line (S6i.3, the critique's
  F2);
- every note of the top's line, and of the walker's walk, reached or left by a skip that is no chord tone
  (`planner.chordal_figure`);
- a suspension whose resolution another part already sounds (the bass excepted: 9-8).
"""
from __future__ import annotations

from planner.chordal_figure import Notes
from planner.chordal_heads import INNER, TOP, ChordalRequest, Step

_PITCH_CLASSES: int = 12
_TRIAD: frozenset[int] = frozenset({0, 3, 4, 6, 7, 8})
_THIRD: frozenset[int] = frozenset({3, 4})
_LEAP: int = 5                                  # an inner part's move beyond a fourth costs one
_CONTINUES: int = 4                             # the top's next head lies within a third of its line's last note
_TRITONE: int = 6                               # the augmented fourth, the diminished fifth
_PERFECT: frozenset[int] = frozenset({0, 7})     # the unison, octave and fifth, any compound, as pitch classes


def _between_lines(r: ChordalRequest, *, k: int, step: Step) -> int:
    """One unit for each inner NOTE not strictly between the LINES around it over strike *k*: the bass line's highest
    note and the top line's lowest (S6i.3, after the first compose: the heads were ordered against the strike alone, so
    the bass's cell line climbed into the tenor and the top's descended through the alto -- 16 crossings and unisons,
    and every hand-reach warning, two parts on one key). The inner notes are the walker's every note and the other's
    head (S6j.5, F1)."""
    s = r.strikes[k]
    bass_hi: int = max(m for o, _d, m in r.bass_notes if s.onset <= o < s.onset + s.duration)
    top_lo: int = (step.heads[TOP] if TOP in step.held
                   else min(m for _o, _d, m in r.top_line(k=k, head=step.heads[TOP])[0]))
    inner: list[int] = [p for i in INNER for p in (
        [m for _o, _d, m in r.walk(k=k, head=step.heads[i])[0]] if i == step.walker else [step.heads[i]])]
    return sum(1 for p in inner if not bass_hi < p < top_lo)


def _doubling(r: ChordalRequest, *, k: int, step: Step) -> int:
    """One unit for each walk note after the strike that attacks WITH a top-line note on its pitch class: the walker
    doubling the moving line in unisons or octaves (S6l.4, Bob's BLOCKER on C/1000 b12 -- a passing B-flat doubled in
    octaves against a held A -- and his hollow octave chords of b17-23). The ranking sees it, as it sees a crossing."""
    if step.walker is None or TOP in step.held:
        return 0
    s = r.strikes[k]
    top = {o: m % _PITCH_CLASSES for o, _d, m in r.top_line(k=k, head=step.heads[TOP])[0]}  # lawcheck: L028 pc
    return sum(1 for o, _d, m in r.walk(k=k, head=step.heads[step.walker])[0]
               if o > s.onset and top.get(o) == m % _PITCH_CLASSES)  # lawcheck: L028 pc


def _same_key(r: ChordalRequest, *, k: int, step: Step) -> int:
    """One unit for each attack after strike *k* on a key another part is sounding at that moment (S6l.9: Bob's
    recurring FLAW on every read since S6i.6, "one part strikes a key another part is still holding"; the checker's
    unison, which only `_price` saw)."""
    s = r.strikes[k]
    parts: list[Notes] = [[(o, d, m) for o, d, m in r.bass_notes if s.onset <= o < s.onset + s.duration]]
    for i, head in enumerate(step.heads):
        held = i in step.held
        notes = (r.top_line(k=k, head=head)[0] if i == TOP and not held else
                 r.walk(k=k, head=head)[0] if i == step.walker else [(s.onset, s.duration, head)])
        parts.append(notes)
    return sum(1 for a, line in enumerate(parts) for o, _d, m in line if o > s.onset
               and any(on <= o < on + d and p == m for b, other in enumerate(parts) if b != a for on, d, p in other))


def _outer_parallels(r: ChordalRequest, *, k: int, step: Step) -> int:
    """One unit for each consecutive perfect fifth or octave (any compound) between the top line and the bass line as
    both move the same way over strike *k* (S6l.8, Bob's BLOCKER on C/1000 b16-17: a doubled Recitativ run in twelfths).
    The checker prices it; the ranking now sees it, as it sees a crossing."""
    if TOP in step.held:
        return 0
    s = r.strikes[k]
    bass = {o: m for o, _d, m in r.bass_notes if s.onset <= o < s.onset + s.duration}
    both = [(m, bass[o]) for o, _d, m in r.top_line(k=k, head=step.heads[TOP])[0] if o in bass]
    return sum(1 for (a, b), (c, d) in zip(both, both[1:])
               if (a - b) % _PITCH_CLASSES in _PERFECT and (c - d) % _PITCH_CLASSES in _PERFECT  # lawcheck: L028 pc
               and (c - a) * (d - b) > 0)


def _tritone_held(r: ChordalRequest, *, k: int, step: Step) -> int:
    """One unit for each part whose head at strike *k* lies a tritone from a SUSPENDED note (S6l.6, Bob's BLOCKER on
    C/1000 b14-15: an alto E held as a 9-8 over D against the top's B-flat, sour for a beat and a half). The bass's
    strike counts too."""
    held = [step.heads[i] for i in step.held]
    others = [r.strikes[k].bass] + [p for i, p in enumerate(step.heads) if i not in step.held]
    return sum(1 for h in held for p in others if (h - p) % _PITCH_CLASSES == _TRITONE)  # lawcheck: L028 pc


def _turn(r: ChordalRequest, *, k: int, step: Step, before: Step | None) -> int:
    """One unit where the cell has an inner line and no part walks it, or the part that walked the half bar before
    walks again (S6j.5, F2: every part gets its turn)."""
    if not r.walks(k):
        return 0
    return 1 if step.walker is None or before is not None and step.walker == before.walker else 0


def head_cost(r: ChordalRequest, *, k: int, step: Step, prev: tuple[int, ...] | None,
              before: Step | None) -> int:
    """The units *step* costs at strike *k* (module docstring); *prev* is each part's last sounding pitch before it,
    *before* the step at the strike before (None at the first)."""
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
    line += 0 if step.walker is None else r.walk(k=k, head=step.heads[step.walker])[1]
    crossed += _between_lines(r, k=k, step=step)
    doubled: int = sum(1 for _i, m in step.resolves for j, p in plain
                       if p % _PITCH_CLASSES == m % _PITCH_CLASSES)  # lawcheck: L028 pc
    return (off + missing + crossed + moves + line + doubled + _turn(r, k=k, step=step, before=before)
            + _doubling(r, k=k, step=step) + _tritone_held(r, k=k, step=step)
            + _outer_parallels(r, k=k, step=step) + _same_key(r, k=k, step=step))
