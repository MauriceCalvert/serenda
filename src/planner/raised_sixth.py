"""The minor key's RAISED SIXTH, drawn only where it rises (toccata.md S6l.11).

Minor's palette unions its three scale forms (#0360), so a drawn quality may sound the
melodic minor's raised sixth: the Dorian ii (E-G-B in D minor), the melodic IV (G-B-D) or
sharp-vi-diminished (B-D-F). Bach writes that sixth rising to the leading tone, inside an
approach to the dominant. Drawn anywhere, it lands between natural sixths, a false relation:
Bob's BLOCKER on the capriccio's Dm/1002 b22 (a B-natural downbeat between two bars of B-flat)
and his FLAW at b14-15. A slot whose NEXT slot is no dominant forbids every quality whose
chord would sound the raised sixth; the natural forms (ii-diminished, iv, VI) remain.
"""

from planner.harmonic_planner_proto import Proto
from theory.chord_spelling import QUALITY_OFFSETS, quality_pcs
from theory.grid_harmony import natural_scale_pcs
from theory.harmony import parse_key
from theory.locally_complete import unstatable_members

_MINOR: str = "minor"
_DOMINANT: str = "D"
_RAISED_SIXTH: int = 9          # the raised sixth above the tonic, in semitones
_PITCH_CLASSES: int = 12


def _next_is_dominant(*, protos: list[Proto], i: int, table: dict[str, dict[int, tuple[str, str]]]) -> bool:
    if i + 1 >= len(protos):
        return False
    nxt: Proto = protos[i + 1]
    return nxt.secondary_target is not None or table[parse_key(key=nxt.local_key)[1]][nxt.root_degree][1] == _DOMINANT


def raised_sixth_forbid(*, protos: list[Proto], i: int,
                        table: dict[str, dict[int, tuple[str, str]]]) -> frozenset[str]:
    """The qualities slot *i* may not draw (module docstring): empty in major, and before a dominant."""
    p: Proto = protos[i]
    tonic, mode = parse_key(key=p.local_key)
    if mode != _MINOR or _next_is_dominant(protos=protos, i=i, table=table):
        return frozenset()
    natural: int = natural_scale_pcs(key=p.local_key)[p.root_degree - 1]
    sixth: int = (tonic + _RAISED_SIXTH) % _PITCH_CLASSES  # lawcheck: L028 pitch class
    out: set[str] = set()
    for q in QUALITY_OFFSETS:
        root: int = (natural + 1) % _PITCH_CLASSES if unstatable_members(  # lawcheck: L028 pitch class
            mode=mode, degree=p.root_degree, quality=q) else natural
        if sixth in quality_pcs(root_pc=root, quality=q):
            out.add(q)
    return frozenset(out)
