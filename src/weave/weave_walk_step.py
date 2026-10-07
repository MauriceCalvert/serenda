# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""One STEP of the walk's search (docs/Tier3_Design/fortspinnung/design_fortspinnung.md S8.13.3 "the DP", S8.13.9 R3-R5).

- ``state_key``: the DP STATE -- what a later HARD law reads: the last notes (a half bar and its seat). The search
  memoises only HARD-dead states (no lawful completion at all, S8.13.18 C4): the preferences and costs never kill.
- ``checked``: a half bar's COST -- the verified list on the notes it touches (one bar back: every listed kind's
  reach), each fault hard or a cost by the checker's verdict (``weave_walk_faults``) -- or None where a fault is HARD
  or the engine's own spelling (``weave_alteration.sounded``) moves a note, the walk's or the runs' (R3).
- ``scored``: a drawn half bar's SCORE (cost, preferences) under the search's bound, or why it has none.
- ``prev_bass``: the foundation's last note before the episode, the line's context (the join reads it).
"""
from collections.abc import Sequence
from fractions import Fraction

from common.domain import Note
from theory.grid_harmony import degree_of_pc
from weave.weave_alteration import sounded
from weave.weave_note import Placed
from weave.weave_walk_faults import any_hard, cost_of
from weave.weave_walk_frame import Frame
from weave.weave_walk_seat import POSITIONS, BassNote, as_notes, pitch_of
from weave.weave_walk_spell import Raised, inert

_STATE_NOTES: int = 5
WALK_ROLE: str = "walk"
Score = tuple[int, int]                         # (cost, preference breaches), lexicographic (S8.13.18)
NEVER: Score = (1 << 30, 1 << 30)


def state_key(line: Sequence[BassNote]) -> tuple:
    """The DP state of *line* (module docstring)."""
    return tuple(n.pitch for n in line[-_STATE_NOTES:])


def as_placed(fr: Frame, line: Sequence[BassNote]) -> list[Placed]:
    return [Placed(pitch=n.pitch, onset=n.onset, duration=n.duration, voice=fr.foundation,
                   degree=degree_of_pc(pc=n.pitch % 12, key=fr.cx.key), role=WALK_ROLE, prov=f"walk.{i}",  # lawcheck: L028 a pitch class
                   local_key=fr.cx.key) for i, n in enumerate(line)]


def unmoved(fr: Frame, runs: list[Placed], line: Sequence[BassNote], uppers: Sequence[Note]) -> bool:
    """The engine's spelling of the runs and *line* together moves no note (R3): every walk note sounds where the walk
    put it and every run note as the runs alone sound it (*uppers*) -- the cross-voice suppression may not reach."""
    heard = sounded(block=runs + as_placed(fr, line), grid=fr.plan.harmonic_grid)
    if [p.pitch for p in heard if p.role == WALK_ROLE] != [n.pitch for n in line]:
        return False
    alone: dict[tuple[int, Fraction], int] = {(n.voice, n.onset): n.pitch for n in uppers}
    return all(alone[(p.voice, p.onset)] == p.pitch for p in heard if p.role != WALK_ROLE)


def checked(fr: Frame, bass: Sequence[BassNote], new: Sequence[BassNote], runs: list[Placed],
            uppers: Sequence[Note], arrival: Sequence[BassNote] = (), spell: bool = True,
            raised: Raised | None = None) -> int | None:
    """*new* after *bass*: its COST on the verified list over the notes it touches, or None where a fault is HARD or
    the spelling moves a note (module docstring).

    Read WITH its *arrival* (S8.13.16 F2), never the end of the walk-so-far read as the end of the line (a second
    "never resolved", a parallel paired across the unwalked hole with the next span): before the last half bar the
    arrival is the next half bar's seat and only the faults stamped before it count (the arrival's own are the next
    half bar's); in the last it is the next span's foundation notes, read whole, less the next span's own faults. The
    foundation's next-span notes are never CONTEXT: bridged to the walk-so-far across the hole they form phantom faults
    that mask the real one a later half bar adds at the same onset (sinfonia C 1 bar 14, the parallel into bar 15).
    *spell* False (the backjump's check) leaves the spelling unread: runs not yet placed could re-spell. *raised* the
    runs' per-line raises (``weave_walk_spell.raised_runs``): where the walk is INERT the spelling provably moves
    nothing and the full re-spell is skipped (S8.13.20 C6); None reads it whole."""
    lo: Fraction = new[0].onset - fr.bar
    onward: list[Note] = [n for n in fr.after if n.voice == fr.foundation]
    rest: list[Note] = [n for n in fr.after if n.voice != fr.foundation]
    window: list[Note] = [n for n in list(fr.before) + list(uppers) + rest if n.onset + n.duration > lo]
    hist: list[Note] = [n for n in as_notes(fr, bass) if n.onset + n.duration > lo]
    faults: frozenset
    if arrival:
        faults = fr.reader.added(as_notes(fr, list(new) + list(arrival)), window + hist, arrival[0].onset)
    else:
        faults = fr.reader.added(as_notes(fr, new) + onward, window + hist) - fr.reader.read(list(fr.after))
    line: list[BassNote] = list(bass) + list(new)
    if any_hard(faults) or spell and not (raised is not None and inert(fr, line, raised) or unmoved(fr, runs, line,
                                                                                                   uppers)):
        return None
    return cost_of(faults)


def scored(fr: Frame, bass: Sequence[BassNote], new: Sequence[BassNote], arrival: Sequence[BassNote], runs: list[Placed],
           uppers: Sequence[Note], known: Score, bound: Score, spell: bool,
           raised: Raised | None = None) -> tuple[Score | None, bool]:
    """A drawn half bar's SCORE -- its *known* part (own cost, preferences) plus the checker's cost (``checked``) --
    and whether it was CUT by the *bound* (S8.13.18; the checker unread where the known part already reaches it), or
    (None, False) where it is refused HARD: a cut subtree is not dead, a refused one is (the memo's soundness, C4)."""
    if known >= bound:
        return None, True
    cost: int | None = checked(fr, bass, new, runs, uppers, arrival, spell=spell, raised=raised)
    if cost is None:
        return None, False
    got: Score = (known[0] + cost, known[1])
    return (None, True) if got >= bound else (got, False)


def prev_bass(fr: Frame) -> list[BassNote]:
    """The foundation's last note before the episode as a walk note, or nothing where it is not on the scale."""
    prior: list[Note] = [n for n in fr.before if n.voice == fr.foundation]
    if not prior:
        return []
    n: Note = max(prior, key=lambda m: m.onset)
    pos: int | None = next((p for p in range(POSITIONS) if pitch_of(fr, p, n.onset) == n.pitch), None)
    return [] if pos is None else [BassNote(pos, n.pitch, n.onset, n.duration)]
