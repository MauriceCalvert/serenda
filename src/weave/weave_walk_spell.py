# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""The walk is INERT in the engine's spelling (docs/Tier3_Design/fortspinnung/design_fortspinnung.md S8.13.20 C6): a
cheap sufficient condition for ``weave_walk_step.unmoved``, whose full re-spell of the runs and the whole walk is the
long episode's per-node cost.

Walk notes enter the speller already spelled (``weave_walk_seat.pitch_of``), so ``spell_lines`` reads each as a natural
it did not raise. If ``spell_line``'s pass 1 raises no walk note (pass 2 then raises none either: it raises only before
a pass-1 raise), suppression and the augmented-second revert -- which touch raised notes only -- never move the walk
line; and if no walk note sounds, in a slot, the pitch class of a run note the per-line passes RAISE there
(``raised_runs``), the walk is never the cross-line WITNESS ``_sounds_natural`` reads -- so every run line is spelled as
the runs alone spell it. ``inert`` therefore implies ``unmoved``; anything else is answered by ``unmoved`` itself.

Pass 1's decision for a note reads only the note, its slot and the next note, so each note's verdict is read from the
engine's own ``spell_line`` over the PAIR (the note and its next), memoised on the frame (``WalkMemo.spelt``). Over a
pair, pass 2 can raise the first note only where pass 1 raised the second -- a raise the line itself may not make --
so a pair can over-report a raise (and the full check answers) but never hide one.
"""
from collections.abc import Sequence
from fractions import Fraction

from theory.grid_harmony import slot_at, spell_line
from weave.weave_note import Placed
from weave.weave_walk_frame import Frame
from weave.weave_walk_seat import BassNote

Raised = frozenset[tuple[Fraction, int]]


def raised_runs(fr: Frame, runs: Sequence[Placed]) -> Raised:
    """(slot start, input pitch class) of every run note ``spell_line`` raises over its voice's line alone (module
    docstring) -- the only run notes the cross-line suppression ever tests."""
    grid = fr.plan.harmonic_grid
    assert grid is not None, f"episode bar {fr.ep.start_bar}: a walking-bass episode reads the plan's harmonic grid"
    assert len({(p.voice, p.onset) for p in runs}) == len(runs), (
        f"episode bar {fr.ep.start_bar}: two run notes share a part and an onset -- ``unmoved`` keys the runs by both, "
        f"so the inert reading (S8.13.20 C6) and the full re-spell would disagree")
    out: set[tuple[Fraction, int]] = set()
    for voice in sorted({p.voice for p in runs}):
        line: list[Placed] = sorted((p for p in runs if p.voice == voice), key=lambda p: p.onset)
        midis, onsets = [p.pitch for p in line], [p.onset for p in line]
        out |= {(slot_at(grid=grid, onset=o).start, m % 12)  # lawcheck: L028 a pitch class
                for m, o, s in zip(midis, onsets, spell_line(midis=midis, onsets=onsets, grid=grid)) if s != m}
    return frozenset(out)


def _note(fr: Frame, n: BassNote, nxt: BassNote | None) -> tuple[bool, Fraction]:
    """Whether pass 1 leaves *n* as drawn before *nxt* (the pair's verdict), and its slot's start -- memoised."""
    key: tuple = (n.pitch, n.onset, None if nxt is None else nxt.pitch)
    got: tuple[bool, Fraction] | None = fr.memo.spelt.get(key)
    if got is None:
        pair: list[BassNote] = [n] if nxt is None else [n, nxt]
        grid = fr.plan.harmonic_grid
        kept: bool = spell_line(midis=[m.pitch for m in pair], onsets=[m.onset for m in pair], grid=grid)[0] == n.pitch
        got = fr.memo.spelt[key] = (kept, slot_at(grid=grid, onset=n.onset).start)
    return got


def inert(fr: Frame, line: Sequence[BassNote], raised: Raised) -> bool:
    """The walk *line* (in onset order, its note before the walk included) provably moves nothing in the spelling of
    itself plus runs whose per-line raises are *raised* (module docstring)."""
    for i, n in enumerate(line):
        kept, start = _note(fr, n, line[i + 1] if i + 1 < len(line) else None)
        if not kept or (start, n.pitch % 12) in raised:  # lawcheck: L028 a pitch class
            return False
    return True
