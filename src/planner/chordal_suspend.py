"""The SUSPENSIONS of an Adagio's chordal body and the choices at a strike (docs/Tier3_Design/toccata.md S6h.3, S6i.3),
split out of `planner.chordal_heads` at the M008 gate; the rules are stated there.
"""
from __future__ import annotations

from collections.abc import Iterator
from fractions import Fraction
from itertools import product

from common.domain import HarmonicSlot
from planner.chordal_clear import head_clear, inner_order
from planner.chordal_figure import dissonant, leans
from planner.chordal_heads import TOP, ChordalRequest, Step
from planner.chordal_options import options
from planner.chordal_keys import strike_holds, struck_held
from planner.chordal_lands import lands, last_note, strike_clean, walkers
from theory.grid_harmony import natural_scale_pcs
from theory.metre import VALID_DURATIONS

_PITCH_CLASSES: int = 12
_STEP: frozenset[int] = frozenset({1, 2})       # a scale step down, in semitones
_STEP_SEMITONES: int = 2                        # a resolution moves this far at most


def free(r: ChordalRequest, *, k: int, i: int, walker: int | None) -> bool:
    """Whether part *i* MOVES NOT over strike *k* (module docstring), so it may suspend there: the top on a single
    struck note, an inner part that is not the *walker* (S6j.5); never after a DETACHED half bar, whose notes fall
    silent before the strike and so have nothing to tie (S6k.6)."""
    if k and r.roles[k - 1].cell.detached is not None:
        return False
    if i == TOP:
        return r.roles[k].cell.top.onsets in ((), (Fraction(0),))
    return i != walker


def _diatonic(*, pitch: int, slot: HarmonicSlot) -> bool:
    """Whether *pitch* is a degree of the slot's key or a natural it raises: a scale step, not a chromatic one."""
    scale: frozenset[int] = frozenset(natural_scale_pcs(slot.local_key))
    raised = frozenset((pc + 1) % _PITCH_CLASSES for pc in slot.raised_natural_pcs)  # lawcheck: L028 pc
    return pitch % _PITCH_CLASSES in (scale - slot.raised_natural_pcs) | raised  # lawcheck: L028 pc


def suspension_option(r: ChordalRequest, *, k: int, i: int, prev: int, prev_len: Fraction) -> int | None:
    """The resolution of holding *prev* (sounded *prev_len* before strike *k*, re-struck on the beat before where
    longer) over strike *k*'s first beat (module docstring), or None where the strike cannot carry a suspension: among
    others where *prev* was itself a dissonance over the slot before, unprepared (S6j.5, F2), and where its
    resolution would fall outside part *i*'s range: born in compass at the source (toccata.md S6hh, Bb/1104's top held
    F3, the right hand's lowest key, and resolved to E3 under it)."""
    s, slot = r.strikes[k], r.slots[k]
    if k == 0 or not s.opens_slot or s.onset in r.seams or prev % _PITCH_CLASSES in slot.chord_pcs:  # lawcheck: L028
        return None
    if dissonant(pitch=prev, slot=r.slots[k - 1]):
        return None                             # PREPARED: the held note was a consonance where it sounded (S6j.5, F2)
    if s.duration <= r.beat or min(prev_len, r.beat) + r.beat not in VALID_DURATIONS:
        return None
    if not _diatonic(pitch=prev, slot=slot):
        return None
    lo, hi = r.top_range if i == TOP else r.inner_ranges[i - 1]
    below = [prev - d for d in sorted(_STEP) if (prev - d) % _PITCH_CLASSES in slot.chord_pcs  # lawcheck: L028 pc
             and _diatonic(pitch=prev - d, slot=slot) and lo <= prev - d <= hi]
    return below[0] if below else None


def _resolves(r: ChordalRequest, *, k: int, i: int, head: int, held_from: tuple[tuple[int, Fraction], ...]) -> bool:
    """Whether part *i*'s *head* at strike *k* resolves its last note before it, where that note is a dissonance over its
    slot: by a step (S6i.5, Bob's BLOCKER on D/1004 b12-13, a seventh left by a leap; S6j.5: every part, the walker's
    walk ending off the chord among them). Hard, by S6f.2's ruling on passing-tone treatment. Read on the part's FIRST
    SOUNDED note: a top line attacking at the strike sounds its first step from the head, never the head (S6n.5, Bob's
    BLOCKER on C/1000 b17-18: the head E5 "resolved" a held E5 while B4 sounded, a fourth below it) -- and it must
    land on a CONSONANCE of the new slot (Bob's BLOCKER on D/1016 b19-20: A5 over E "resolved" to G#5 struck over A,
    a major seventh left by a ninth)."""
    if not held_from or k == 0:
        return True
    last: int = held_from[i][0]
    first: int = r.top_line(k=k, head=head)[0][0][2] if i == TOP else head
    return not dissonant(pitch=last, slot=r.slots[k - 1]) or (abs(first - last) <= _STEP_SEMITONES
                                                              and not dissonant(pitch=first, slot=r.slots[k]))


def _per_part(r: ChordalRequest, *, k: int, walker: int | None,
              held_from: tuple[tuple[int, Fraction], ...]) -> list[list[tuple[int, int | None]]]:
    """Each part's choices at strike *k* with *walker* walking: (head, resolution where it suspends)."""
    out: list[list[tuple[int, int | None]]] = []
    for i in range(len(r.parts)):
        # A part whose last note is a dissonance is offered the heads that resolve it, wherever they lie (S4f.2); in the
        # arioso so is the top on a TENDENCY tone, offered and not bound (`chordal_cost_arioso.tendency`, S6gg).
        last: int | None = held_from[i][0] if held_from and k else None
        toward: int | None = (last if last is not None and (
            dissonant(pitch=last, slot=r.slots[k - 1]) or (i == TOP and r.vary_from is not None
                                                           and r.strikes[k].onset >= r.vary_from
                                                           and leans(pitch=last, slot=r.slots[k - 1]))) else None)
        plain: list[tuple[int, int | None]] = [
            (p, None) for p in options(r, k=k, i=i, toward=toward) if _resolves(r, k=k, i=i, head=p,
                                                                                held_from=held_from)
            and (r.walkable(k=k, i=i, head=p) if i == walker else i == TOP or head_clear(r, k=k, head=p))
            and lands(r, k=k, i=i, last=last_note(r, k=k, i=i, head=p, walker=walker))]
        held: int | None = None if not held_from or not free(r, k=k, i=i, walker=walker) else suspension_option(
            r, k=k, i=i, prev=held_from[i][0], prev_len=held_from[i][1])
        out.append(plain + ([(held_from[i][0], held)] if held is not None else []))
    return out


def head_sets(r: ChordalRequest, *, k: int, held_from: tuple[tuple[int, Fraction], ...],
              keys: bool = True, fixed: tuple[int, int] | None = None, joint: bool = True) -> list[Step]:
    """Every choice at strike *k*: the WALKER (either inner part where the cell has an inner line, or none: S6j.5), and
    each part a plain head or, where it is `free` and `suspension_option` allows, its held note; no two parts on one key,
    none on the bass's. *held_from* is each part's last sounding pitch and how long it has sounded; *keys* False skips
    the held-key rule (the trace's count of what it refuses, S6n.4). *fixed* (part, head) offers that part that head
    alone (`chordal_lands.completes`); *joint* False reads the strike alone, owing nothing to the next
    (`strike_clean`). No set the hands cannot hold over the strike is offered (`strike_holds`). Memoised on
    the request: the executor, the next strike's reading and the landing fact ask for the same sets again."""
    key = (k, held_from, keys, fixed, joint)
    if key not in r.sets:
        r.sets[key] = tuple(_head_sets(r, k=k, held_from=held_from, keys=keys, fixed=fixed, joint=joint))
    return list(r.sets[key])


def _head_sets(r: ChordalRequest, *, k: int, held_from: tuple[tuple[int, Fraction], ...], keys: bool,
               fixed: tuple[int, int] | None, joint: bool) -> list[Step]:
    """`head_sets`, built."""
    return [step for walker in walkers(r, k) for step in _sets(r, k=k, walker=walker, held_from=held_from, keys=keys,
                                                                fixed=fixed, joint=joint)]


def walkers_playing(r: ChordalRequest, *, k: int, fixed: tuple[int, int]) -> frozenset[int | None]:
    """The walkers under which strike *k*, alone (no context, nothing owed onward), has a playable set with part
    *fixed[0]* on head *fixed[1]* -- each read to its FIRST playable set (`chordal_lands.completes` asks only whether
    one exists: building them all took a capriccio_work arioso past 180 s)."""
    return frozenset(w for w in walkers(r, k)
                     if next(_sets(r, k=k, walker=w, held_from=(), keys=True, fixed=fixed, joint=False), None) is not None)


def _sets(r: ChordalRequest, *, k: int, walker: int | None, held_from: tuple[tuple[int, Fraction], ...], keys: bool,
          fixed: tuple[int, int] | None, joint: bool) -> Iterator[Step]:
    """Strike *k*'s playable sets with *walker* walking, lazily (`head_sets`)."""
    bass: int = r.strikes[k].bass
    per = _per_part(r, k=k, walker=walker, held_from=held_from)
    if fixed is not None:
        per[fixed[0]] = [(fixed[1], None)]
    for combo in product(*per):
        pitches: tuple[int, ...] = tuple(p for p, _res in combo)
        if len(set(pitches)) != len(pitches) or bass in pitches or not inner_order(r, k=k, heads=pitches,
                                                                                     walker=walker):
            continue
        step = Step(heads=pitches, held=frozenset(i for i, (_p, res) in enumerate(combo) if res is not None),
                    resolves=tuple((i, res) for i, (_p, res) in enumerate(combo) if res is not None), walker=walker)
        if _playable(r, k=k, step=step, keys=keys, joint=joint):
            yield step


def _playable(r: ChordalRequest, *, k: int, step: Step, keys: bool, joint: bool) -> bool:
    """Whether *step* at strike *k* is playable: never a key struck while held (S6l.14), held by the hands over every
    onset, no 2nd left unresolved (`strike_clean`) -- memoised on the request, a set recurring across contexts."""
    key = (k, step, keys, joint)
    if key not in r.steps:
        r.steps[key] = ((not keys or not struck_held(r, k=k, step=step)) and strike_holds(r, k=k, step=step)
                        and strike_clean(r, k=k, step=step, joint=joint))
    return r.steps[key]
