"""The LANDING fact of an Adagio's chordal body (docs/Tier3_Design/plan_execute.md S7.2, the first plausibility fact
the 24-seed measurement found: 14 of 24 capriccios died where a part ended a strike on a dissonance the next strike
offered no head to resolve -- the top's step lay outside its next line's reach, or an inner part's on the next bass's
key).

A part may end strike k on a dissonance only where strike k+1 offers it a head that resolves it by a step
(`chordal_suspend._resolves`: the top's first sounded note, an inner part's head), off the bass's key, in a set the
strike can play (`completes`: the keys and the hands), and that itself lands -- read backward from the body's last strike, memoised on the request: exact, no rendering, no checker
(plan_execute.md S6 decision 1). The walkers a strike offers live here too, for the fact reads them.
"""
from __future__ import annotations

from fractions import Fraction

from checker.piece_checker_sonority import struck_second
from checker.piece_checker_struck_second import unresolved_struck_second
from planner.chordal_clear import head_clear
from planner.chordal_figure import Notes, dissonant
from planner.chordal_heads import INNER, TOP, ChordalRequest, Step, options
from realizer.support_cost import as_notes
from planner.idea_plan import INNER_CARRIES

_STEP_SEMITONES: int = 2                        # a resolution moves this far at most


def walkers(r: ChordalRequest, k: int) -> tuple[int | None, ...]:
    """Strike *k*'s walker choices: either inner part or none where the cell has an inner line; either inner part ONLY
    where an inner part carries the half bar's idea (`idea_plan.INNER_CARRIES`, the arioso's sigh, toccata.md S6bb),
    as the top must play its line -- walking was a choice the search dropped wherever the sigh cost more than the one
    unit an unwalked line costs."""
    if r.roles[k].kind == INNER_CARRIES:
        return INNER
    return (None,) + INNER if r.walks(k) else (None,)


def last_note(r: ChordalRequest, *, k: int, i: int, head: int, walker: int | None) -> int:
    """Part *i*'s last sounding pitch over strike *k* from *head*: the top's line's, the walker's walk's, else the head."""
    if i == TOP:
        return r.top_line(k=k, head=head)[0][-1][2]
    walked = r.walk(k=k, head=head)[0] if i == walker else []
    return walked[-1][2] if walked else head


def lands(r: ChordalRequest, *, k: int, i: int, last: int) -> bool:
    """Whether part *i* may end strike *k* on *last* (module docstring)."""
    if k == len(r.strikes) - 1 or not dissonant(pitch=last, slot=r.slots[k]):
        return True
    key: tuple[int, int, int] = (k, i, last)
    if key not in r.memo:
        r.memo[key] = any(_resolves_to(r, k=k + 1, i=i, last=last, head=p)
                          for p in options(r, k=k + 1, i=i, toward=last))
    return r.memo[key]


def _resolves_to(r: ChordalRequest, *, k: int, i: int, last: int, head: int) -> bool:
    """Whether part *i*'s *head* at strike *k* resolves *last* by a step onto a consonance, off the bass's key, in a set
    the strike can play (`completes`) UNDER A WALKER that lets the part play the head -- walking it, or holding it --
    landing in turn (capriccio_work F/1018: a resolution an inner part could only hold was vouched for by sets in
    which it walked, and the strike had none)."""
    first: int = r.top_line(k=k, head=head)[0][0][2] if i == TOP else head
    if abs(first - last) > _STEP_SEMITONES or dissonant(pitch=first, slot=r.slots[k]) or head == r.strikes[k].bass:
        return False
    able: frozenset[int | None] = completes(r, k=k, i=i, head=head)
    if i == TOP:
        return bool(able) and lands(r, k=k, i=i, last=last_note(r, k=k, i=i, head=head, walker=None))
    return any(lands(r, k=k, i=i, last=last_note(r, k=k, i=i, head=head, walker=w))
               for w in walkers(r, k) if w in able
               and (r.walkable(k=k, i=i, head=head) if w == i else head_clear(r, k=k, head=head)))


def completes(r: ChordalRequest, *, k: int, i: int, head: int) -> frozenset[int | None]:
    """The walkers under which part *i*'s *head* at strike *k* belongs to a set the strike can play ALONE (`head_sets`
    with no context and nothing owed onward: the other parts' heads, one key each, the held-key rule, the hands over
    every onset, no 2nd left unresolved inside it), memoised. The joint fact is the executor's, on the set it takes:
    read here, it multiplied through every strike (capriccio_work Dm/1003 past 180 s in this recursion)."""
    from planner.chordal_suspend import head_sets  # function-level: head_sets reads `lands`
    key: tuple[int, int, int] = (k, i, head)
    if key not in r.fits:
        r.fits[key] = frozenset(s.walker for s in head_sets(r, k=k, held_from=(), fixed=(i, head), joint=False))
    return r.fits[key]


Ends = tuple[tuple[int, Fraction], ...]
Owed = tuple[tuple[tuple[int, int], ...], ...]


def strike_clean(r: ChordalRequest, *, k: int, step: Step, joint: bool = True) -> bool:
    """Whether strike *k*'s notes, the bass's in its span included, strike no 2nd that neither part resolves INSIDE the
    strike (`unresolved_struck_second`, an ERROR kind, decided there: Bb/1012 and Eb/1014 died on it in the 24-seed
    measurement), and leave a joint ending strike k+1 can meet (`joint_lands`)."""
    notes = _strike_lines(r, k=k, step=step)
    if unresolved_struck_second([n for line in as_notes(notes).values() for n in line],
                                decided_from=r.strikes[k].onset):
        return False
    return not joint or joint_lands(r, k=k, step=step, notes=notes)


def _strike_lines(r: ChordalRequest, *, k: int, step: Step) -> dict[int, Notes]:
    from planner.chordal_lines import strike_notes  # function-level: chordal_lines reads chordal_heads, as this does
    s = r.strikes[k]
    lines: dict[int, Notes] = {r.bass_part: [n for n in r.bass_notes if s.onset <= n[0] < s.onset + s.duration]}
    lines.update({part: strike_notes(r, k=k, i=i, step=step) for i, part in enumerate(r.parts)})
    return lines


def joint_lands(r: ChordalRequest, *, k: int, step: Step, notes: dict[int, Notes]) -> bool:
    """Whether strike k+1 offers ONE set meeting every obligation *step* leaves at strike *k*'s end -- each dissonance
    resolved by step (two at once: A/1022, Am/1001 and D/1016 died where two parts' resolutions shared a key) and, of
    each 2nd two parts' last notes strike together, one part stepping on (`struck_second`). One obligation alone is
    `lands`' per part; memoised on the endings."""
    if k == len(r.strikes) - 1:
        return True
    ends: Ends = tuple((notes[part][-1][2], notes[part][-1][1]) for part in r.parts)
    owed: Owed = _owed(r, k=k, notes=notes)
    if sum(dissonant(pitch=m, slot=r.slots[k]) for m, _d in ends) < 2 and not owed:
        return True
    key = (k + 1, ends, owed)
    if key not in r.joint:
        from planner.chordal_suspend import head_sets  # function-level: head_sets reads `lands`
        nxt = r.strikes[k + 1]
        bass_first: int = next((m for o, _d, m in r.bass_notes if o == nxt.onset), nxt.bass)
        r.joint[key] = any(all(_meets(r, k=k + 1, s=s, bass_first=bass_first, ob=ob) for ob in owed)
                           for s in head_sets(r, k=k + 1, held_from=ends))
    return r.joint[key]


def _owed(r: ChordalRequest, *, k: int, notes: dict[int, Notes]) -> Owed:
    """The 2nds two parts strike together in strike *k* (the bass among them, index -1) that neither resolves inside the
    strike and one or both leave OPEN -- its note the part's last there, the step on decided at strike k+1: per clash,
    the (part, pitch) of each open side, one of which must step on (A/1022, Eb/1014: a clash struck mid-strike by a
    part whose note ran to the strike's end)."""
    lines = {(-1 if part == r.bass_part else r.parts.index(part)): line for part, line in notes.items() if line}
    out: list[tuple[tuple[int, int], ...]] = []
    for a in lines:
        for b in lines:
            for ia, (oa, _da, pa) in enumerate(lines[a]):
                ib = next((j for j, n in enumerate(lines[b]) if n[0] == oa), None)
                if a >= b or ib is None or not struck_second(pa, lines[b][ib][2]):
                    continue
                sides = ((a, pa, lines[a][ia + 1:]), (b, lines[b][ib][2], lines[b][ib + 1:]))
                if any(rest and 1 <= abs(rest[0][2] - p) <= _STEP_SEMITONES for _i, p, rest in sides):
                    continue
                open_ = tuple((i, p) for i, p, rest in sides if not rest)
                if open_:
                    out.append(open_)
    return tuple(sorted(set(out)))


def _meets(r: ChordalRequest, *, k: int, s: Step, bass_first: int, ob: tuple[tuple[int, int], ...]) -> bool:
    """Whether set *s* at strike *k* steps on from one open side of the clash *ob*."""
    def first(i: int) -> int:
        if i == -1:
            return bass_first
        return r.top_line(k=k, head=s.heads[i])[0][0][2] if i == TOP and i not in s.held else s.heads[i]
    return any(1 <= abs(first(i) - p) <= _STEP_SEMITONES for i, p in ob)
