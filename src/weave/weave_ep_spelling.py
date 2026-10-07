# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""What the engine's SPELLING can do to a node's notes, read walk-blind (docs/Tier3_Design/fortspinnung/
design_fortspinnung.md S8.14.3, folds Y1 and S8.14.11): which pitch classes a neighbouring node's spelling can raise
(``respellable``), each note's possible pitches at a part's ends (``spellings``), the (slot, pitch class) a walk
note would WITNESS (``witnessed``, S8.13.20 C6), and the naturals of raised degrees the node sounds, which one mode a
slot forbids a walk note to raise beside it (``naturals``, R3).
"""
from fractions import Fraction

from common.domain import Note
from theory.grid_harmony import natural_scale_pcs
from weave.weave_note import Placed
from weave.weave_walk_frame import Frame
from weave.weave_walk_spell import raised_runs

EDGE: int = 2                   # the notes at each end of a part a neighbouring node can re-spell (Y1)
_SIXTH: int = 5                 # the natural scale's sixth degree, by index (the ascending sixth's raise)
_MINOR: str = "m"                # a minor key's name ends so (CLAUDE.md: Am, Bm ...)


def spellings(fr: Frame, n: Note, edge: bool) -> tuple[int, ...]:
    """*n*'s possible pitches: as spelled, and at a part's end (*edge*, Y1) the other form where its slot can sound
    it natural or raised (``respellable``)."""
    if not edge:
        return (n.pitch,)
    sensitive: frozenset[int] = respellable(fr.slot(n.onset))
    pc: int = n.pitch % 12  # lawcheck: L028 a pitch class
    return (n.pitch,) + ((n.pitch + 1,) if pc in sensitive else ()) + (
        (n.pitch - 1,) if (pc - 1) % 12 in sensitive else ())  # lawcheck: L028 the natural below


def naturals(fr: Frame, notes: list[Note]) -> frozenset[tuple[Fraction, int]]:
    """(slot start, pitch class) of every note sounding, in any of its spellings, the NATURAL form of a degree its
    slot raises: a walk note sounding the raise in that slot would put both modes in one slot, which the engine's
    spelling (one mode a slot) would not leave as drawn -- R3, S8.14.11 (Bob's G against G-sharp)."""
    out: set[tuple[Fraction, int]] = set()
    for v in fr.run_parts:
        line: list[Note] = sorted((n for n in notes if n.voice == v), key=lambda n: n.onset)
        for i, n in enumerate(line):
            slot = fr.slot(n.onset)
            out |= {(slot.start, q % 12) for q in spellings(fr, n, i < EDGE or i >= len(line) - EDGE)  # lawcheck: L028 a pitch class
                    if q % 12 in slot.raised_natural_pcs}  # lawcheck: L028 a pitch class
    return frozenset(out)


def respellable(slot) -> frozenset[int]:
    """The natural pitch classes a neighbouring node's spelling can raise in *slot* (Y1): the slot's raised naturals
    (``spell_line``'s pass 1 and its descent exception) and, in a MINOR key, the natural sixth (pass 2 raises it before
    a raised leading tone; in a major key the raised seventh is the tonic and the pass never fires)."""
    sixth: set[int] = {natural_scale_pcs(key=slot.local_key)[_SIXTH]} if slot.local_key.endswith(_MINOR) else set()
    return frozenset(slot.raised_natural_pcs) | sixth


def witnessed(fr: Frame, placed: list[Placed]) -> frozenset[tuple[Fraction, int]]:
    """The (slot start, pitch class) a walk note there would WITNESS (S8.13.20 C6): every run note the per-line
    spelling raises (``weave_walk_spell.raised_runs``), and -- pessimistically, Y1 -- every note at a part's ends whose
    pitch class its slot can raise, which a neighbouring node's spelling might."""
    out: set[tuple[Fraction, int]] = set(raised_runs(fr, placed))
    for v in fr.run_parts:
        line: list[Placed] = sorted((p for p in placed if p.voice == v), key=lambda p: p.onset)
        for p in line[:EDGE] + line[-EDGE:]:
            slot = fr.slot(p.onset)
            if p.pitch % 12 in respellable(slot):  # lawcheck: L028 a pitch class
                out.add((slot.start, p.pitch % 12))  # lawcheck: L028 a pitch class
    return frozenset(out)
