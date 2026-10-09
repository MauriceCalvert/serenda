"""The BASS LINE of an Adagio's chordal body (docs/Tier3_Design/toccata.md S6i.3, the critique's M10): planned before the
heads, from the strikes and each half bar's cell.

At each strike the bass sounds the slot's root and plays its cell's bass line from it (`planner.chordal_figure`). Its
octave is the root's in [floor, ceiling] nearest the line's last note before it (the body's first, nearest the
opening's last bass) whose WHOLE line stays inside the bass part's range -- a note out of range is the checker's
`range`, an ERROR -- holds no wrong note, and resolves a last dissonance by a step into the next root (S6i.5, hard,
`_lands`). Where no octave does, the bass strikes the root nearest and holds it (the line's notes lost, traced by the
count the plan returns).

From *vary_from* (the arioso idioms' body, the fast section included: toccata.md S6u, S6cc) an octave whose line
sounds the half bar before it AGAIN --
the same pitches in the same rhythm -- ranks after every octave that does not: a falling sigh over one chord held
across the bar restarted on the same root and played its half bar twice (Gm/1005 b18, b22, b28; Bach's ariosos restate
0-3 half bars in 36-44 at the same pitch, ours 9-12).
"""
from __future__ import annotations

from dataclasses import replace
from fractions import Fraction

from common.domain import HarmonicSlot
from common.domain_chordal import ChordalStrike
from planner.cell_rows import Line
from planner.chordal_figure import Notes, dissonant, line_notes, unresolved
from planner.idea_plan import Role

_PITCH_CLASSES: int = 12
_STEP: int = 2                  # a dissonance resolves to a note this many semitones away at most
_FIGURE: int = 2                # a half bar's line of this many notes or more is a figure that can return


def _lands(*, last: int, slot: HarmonicSlot, nxt: int | None) -> bool:
    """Whether a bass line ending on *last* reaches the next strike's root: a consonance anyway, a dissonance only a step
    from it (S6i.5, Bob's BLOCKER on D/1004 b12-13: the seventh G3 left by a tritone to C#3)."""
    if not dissonant(pitch=last, slot=slot):
        return True
    return nxt is not None and min((last - nxt) % _PITCH_CLASSES, (nxt - last) % _PITCH_CLASSES) <= _STEP  # lawcheck: L028


def _octaves(s: ChordalStrike, *, floor: int, ceiling: int) -> list[int]:
    """The strike's root in every octave of the bass window."""
    pc: int = s.bass % _PITCH_CLASSES  # lawcheck: L028 pc
    options = list(range(floor + (pc - floor) % _PITCH_CLASSES, ceiling + 1, _PITCH_CLASSES))  # lawcheck: L028
    assert options, f"no pitch of class {pc} lies in the bass window {floor}-{ceiling}"
    return options


def _fits(*, line: Line, strike: ChordalStrike, slot: HarmonicSlot, options: list[int], compass: tuple[int, int],
          nxt: int | None) -> list[tuple[int, Notes]]:
    """The octaves of *options*, in order, from which *line* plays (module docstring), with its notes."""
    out = [(m, line_notes(line=line, onset=strike.onset, head=m, slot=slot)[0]) for m in options]
    return [(m, ns) for m, ns in out if all(compass[0] <= p <= compass[1] for _o, _d, p in ns)
            and not unresolved(notes=ns, head=m, slot=slot) and _lands(last=ns[-1][2], slot=slot, nxt=nxt)]


def bass_plays(*, line: Line, strike: ChordalStrike, slot: HarmonicSlot, nxt: int | None, floor: int, ceiling: int,
               compass: tuple[int, int]) -> bool:
    """Whether the bass can play *line* from the strike's root in SOME octave: the test `plan_bass` realises it by
    (the arioso asks it before it hands the sigh to the bass, toccata_implement.md S4f)."""
    return bool(_fits(line=line, strike=strike, slot=slot, options=_octaves(strike, floor=floor, ceiling=ceiling),
                      compass=compass, nxt=nxt))


def relative(notes: Notes, onset: Fraction) -> Notes:
    """*notes* timed from *onset*: two half bars compare as played (the same pitches in the same rhythm)."""
    return [(o - onset, d, m) for o, d, m in notes]


def plan_bass(*, strikes: tuple[ChordalStrike, ...], slots: tuple[HarmonicSlot, ...], roles: tuple[Role, ...],
              floor: int, ceiling: int, compass: tuple[int, int], near: int,
              vary_from: int | None = None) -> tuple[tuple[ChordalStrike, ...], Notes, int]:
    """The strikes with their bass, the bass's notes, and how many strikes had to hold (module docstring)."""
    assert len(strikes) == len(slots) == len(roles), "one slot and one role a strike"
    out: list[ChordalStrike] = []
    notes: Notes = []
    held: int = 0
    last: int = near
    before: Notes = []
    for k, (s, slot, role) in enumerate(zip(strikes, slots, roles)):
        options = sorted(_octaves(s, floor=floor, ceiling=ceiling), key=lambda m: (abs(m - last), m))
        nxt: int | None = strikes[k + 1].bass % _PITCH_CLASSES if k + 1 < len(strikes) else None  # lawcheck: L028 pc
        fits = _fits(line=role.cell.bass, strike=s, slot=slot, options=options, compass=compass, nxt=nxt)
        if vary_from is not None and k >= vary_from:
            # A FIGURE's literal return ranks last (stable); a struck root is no figure, held as it lies.
            fits.sort(key=lambda f: len(f[1]) >= _FIGURE and relative(f[1], s.onset) == before)
        if fits:
            bass, line = fits[0]
        else:
            bass, line, held = options[0], [(s.onset, s.duration, options[0])], held + 1
        out.append(replace(s, bass=bass))
        notes += line
        last = line[-1][2]
        before = relative(line, s.onset)
    return tuple(out), notes, held
