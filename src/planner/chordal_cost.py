"""The COSTS of a chordal body's choice at a strike (docs/Tier3_Design/toccata.md S6h.3, S6i.3, S6f), one unit each, read
by the search (`planner.chordal_search`) beside every checker warning the lines carry. Split out of
`planner.chordal_heads` at the M008 gate.

- a crossing, and each beat a head sounds under the bass; an inner note (the walker's every note, the other's head) at
  or under the bass line, and each top-line note sounding at or under an inner note with it (S6l.19);
- a cell's inner line nobody walks, or walked by the part that walked the half bar before (S6j.5);
- each walk note doubling the top line in a unison or octave as both move (S6l.4);
- each part a tritone from a suspended note (S6l.6);
- each consecutive parallel fifth or octave between the top line and the bass line (S6l.8), and between any two parts,
  the bass included, from their last notes into the strike's heads (S6l.20);
- (an attack on a key another part sounds is HARD since S6l.14: `planner.chordal_keys`);
- a pitch class struck three times or more, and a doubled leading tone (S6l.13);
- a head off the triad (a seventh); an inner part on a raised natural (the leading tone is the top's or the bass's); a
  false relation into the next slot; the chord's third (raised or not) sounding nowhere;
- an inner part moving beyond a fourth from what it sounded last (Bach's inner parts: 44/47 within);
- the top's head more than a third from its line's last note, or ON it (a re-strike: the stammer Bob named on D/1004 and
  Gm/1005, S6i.5): the next head CONTINUES the line (S6i.3, the critique's
  F2);
- from the request's `vary_from` (the arioso, toccata.md S6u), the top's line sounding the half bar before it AGAIN, the
  same pitches in the same rhythm (Bob's "rocks back and forth on two notes", Gm/1005 b16; Bach's ariosos 0-3 such
  half bars in 36-44);
- every note of the top's line, and of the walker's walk, reached or left by a skip that is no chord tone
  (`planner.chordal_figure`);
- a suspension whose resolution another part already sounds (the bass excepted: 9-8).
"""
from __future__ import annotations

from common.constants_sweep import CHORD_THIRD_INTERVALS as _THIRD
from common.constants_sweep import CHORD_TONE_INTERVALS as _TRIAD
from common.constants_sweep import INNER_LEAP_MAX as _LEAP
from planner.chordal_bass import relative
from planner.chordal_figure import Notes
from planner.chordal_heads import INNER, TOP, ChordalRequest, Step
from planner.chordal_lines import strike_notes
from theory.harmony import parse_key

_PITCH_CLASSES: int = 12
_CONTINUES: int = 4                             # the top's next head lies within a third of its line's last note
_TRITONE: int = 6                               # the augmented fourth, the diminished fifth
_PERFECT: frozenset[int] = frozenset({0, 7})     # the unison, octave and fifth, any compound, as pitch classes
_LEADING: int = 11                              # the leading tone above the tonic, in semitones
_TRIPLED: int = 3                               # a pitch class this often at one strike is hollow


def _between_lines(r: ChordalRequest, *, k: int, step: Step) -> int:
    """One unit for each inner NOTE at or under the bass line's highest note over strike *k*, and one for each pair of
    a top-line note and an inner note SOUNDING TOGETHER with the top at or under it (S6i.3, after the first compose: the
    heads were ordered against the strike alone, so the bass's cell line climbed into the tenor and the top's descended
    through the alto). The notes are the lines' own (`chordal_lines.strike_notes`): the walker's walk, the other's
    head, a suspension's resolution (S6j.5, F1). Per pair, not per inner note against the top's lowest note: a dive
    under a held alto costs by how long it stays there (S6l.19, Bob's FLAW on every read)."""
    s = r.strikes[k]
    bass_hi: int = max(m for o, _d, m in r.bass_notes if s.onset <= o < s.onset + s.duration)
    top: Notes = strike_notes(r, k=k, i=TOP, step=step)
    inner: Notes = [n for i in INNER for n in strike_notes(r, k=k, i=i, step=step)]
    return sum(1 for _o, _d, p in inner if p <= bass_hi) + sum(
        1 for to, td, m in top for io, idur, p in inner if m <= p and to < io + idur and io < to + td)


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


def _hollow(*, slot_key: str, sounding: list[int]) -> int:
    """One unit for each pitch class the strike sounds three times or more, and one for a doubled leading tone (S6l.13:
    Bob's recurring FLAW on 3/4 reads -- *"a tripled third"*, *"F-sharp in three octaves"*, *"the leading tone
    doubled in the outer voices"*)."""
    pcs = [p % _PITCH_CLASSES for p in sounding]  # lawcheck: L028 pc
    leading: int = (parse_key(slot_key)[0] + _LEADING) % _PITCH_CLASSES  # lawcheck: L028 pc
    return sum(1 for pc in set(pcs) if pcs.count(pc) >= _TRIPLED) + (1 if pcs.count(leading) >= 2 else 0)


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


def _joins(r: ChordalRequest, *, k: int, step: Step, prev: tuple[int, ...] | None) -> int:
    """One unit for each pair of parts, the bass included, moving the same way from their last notes (*prev*, the
    bass's before strike *k*) into their heads at strike *k* from one perfect fifth or octave (any compound) into the
    same (S6l.20, Bob's FLAW on three seeds: parallels where the chord changes). A held part does not move."""
    s = r.strikes[k]
    before = [m for o, _d, m in r.bass_notes if o < s.onset]
    if prev is None or not before:
        return 0
    moves = [(before[-1], s.bass)] + [(a, b) for i, (a, b) in enumerate(zip(prev, step.heads)) if i not in step.held]
    gap = [[(b - d) % _PITCH_CLASSES for _c, d in moves] for _a, b in moves]  # lawcheck: L028 pc
    was = [[(a - c) % _PITCH_CLASSES for c, _d in moves] for a, _b in moves]  # lawcheck: L028 pc
    return sum(1 for j, (a, b) in enumerate(moves) for n, (c, d) in enumerate(moves) if n > j
               and was[j][n] == gap[j][n] and gap[j][n] in _PERFECT and (b - a) * (d - c) > 0)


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


def _returns(r: ChordalRequest, *, k: int, step: Step, before: Step | None) -> int:
    """One unit where the top's line at strike *k* sounds the half bar before it again (module docstring)."""
    if r.vary_from is None or r.strikes[k].onset < r.vary_from or before is None or TOP in step.held | before.held:
        return 0
    now = relative(r.top_line(k=k, head=step.heads[TOP])[0], r.strikes[k].onset)
    return 1 if len(now) > 1 and now == relative(r.top_line(k=k - 1, head=before.heads[TOP])[0],
                                                 r.strikes[k - 1].onset) else 0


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
            + _outer_parallels(r, k=k, step=step) + _joins(r, k=k, step=step, prev=prev)
            + _hollow(slot_key=slot.local_key, sounding=sounding) + _returns(r, k=k, step=step, before=before))
