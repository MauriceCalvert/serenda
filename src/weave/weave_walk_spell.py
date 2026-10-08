# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""The runs' per-line RAISES (docs/Tier3_Design/fortspinnung/design_fortspinnung.md S8.13.20 C6, S8.14.3): the
(slot start, input pitch class) of every run note ``spell_line`` raises over its own line, the only run notes the
cross-line suppression ever tests -- so a walk note sounding that pitch class in that slot would WITNESS a raise and
move a run note (``weave_ep_spelling.witnessed`` reads it into the bitsets).
"""
from collections.abc import Sequence
from fractions import Fraction

from theory.grid_harmony import slot_at, spell_line
from weave.weave_note import Placed
from weave.weave_walk_frame import Frame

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
