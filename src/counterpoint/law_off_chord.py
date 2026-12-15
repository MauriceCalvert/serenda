"""A countersubject SOUNDING OFF THE CHORD ON A BEAT, priced on the countersubject solve.

An off-chord beat is a beat cell where the solved line sounds a pitch class that is not a tone of the chord the
frame's harmonic skeleton plans there (`HarmonicSlot.chord_pcs`), whether it strikes the note there or holds it into
the beat. The one exemption is a SUSPENSION: a note held, not struck, across the line where the skeleton changes
chord, that was a tone of the chord it came from. A suspension holds for one beat; held on, it counts.

Why (a listener's fault, 2026-12-15, publish 025 Invention F bar 2): the subject held its tonic while the countersubject
sounded degree 6 against it on every beat of the bar -- a sixth each time, which the duet objective rewards as an
imperfect consonance -- so the pair sounded IV6/4 where the frame planned I, "pounded out for three beats", and the
subject's leap to its 5th landed a ninth against the held 6. Nothing in the solve read the frame's chord except the
spelling and the close: the counterpoint was clean and the harmony it implied was not the frame's. A first cut counted
only STRUCK notes, and the re-solve then held the same 6 across beats 2 and 3 from a weak sixteenth: the same dyad.

PRICED, never forbidden (out of the rut, 2026-10-07: a listener's rule is a cost): the library solve minimises it
lexicographically after the metric class and shadowing (`solve_class`), keeping today's countersubject where no draw
sounds fewer. The frozen subject is never counted: its own notes are composed, and the price shapes only the line the
solve is free to choose. The library's CHOICE among solved countersubjects reads the same rule off the stored lines
(`subject_generator.subject_dcp_off_chord`).
"""

from ortools.sat.python import cp_model

from common.domain_model_parts import PITCH_CLASSES
from counterpoint.extract import SolvedPair
from counterpoint.frame import SolveFrame
from counterpoint.geometry import CellGeometry, cell_geometry
from counterpoint.model_grid import GridModel


def _beat_cells(geom: CellGeometry) -> list[int]:
    """The beat cells: where the sounding note is heard as the bar's harmony (`CellGeometry.beat`)."""
    return [c for c in range(geom.n_cells) if geom.beat[c]]


def _chord(frame: SolveFrame, geom: CellGeometry, c: int) -> frozenset[int]:
    pcs: frozenset[int] = frozenset(frame.slots[geom.slot_ix[c]].chord_pcs)
    assert pcs, f"cell {c} falls in a slot with no chord tones; the frame's skeleton is malformed"
    return pcs


def _changes_chord(geom: CellGeometry, c: int) -> bool:
    """Cell *c* opens a new skeleton slot: a note held into it from cell c-1 may be a suspension."""
    return c > 0 and geom.slot_ix[c] != geom.slot_ix[c - 1]


def _member(m: cp_model.CpModel, pc: cp_model.IntVar, chord: frozenset[int], name: str) -> cp_model.IntVar:
    """A bool that is true exactly when *pc* is a tone of *chord*."""
    inside: cp_model.IntVar = m.new_bool_var(name)
    table: list[tuple[int]] = [(p,) for p in sorted(chord)]
    m.add_allowed_assignments([pc], table).only_enforce_if(inside)
    m.add_forbidden_assignments([pc], table).only_enforce_if(inside.negated())
    return inside


def off_chord_terms(*, gm: GridModel, v: int, tag: str) -> list[cp_model.IntVar]:
    """One reified bool per beat cell: voice *v* sounds there a pitch class outside the cell's slot chord, and is
    not a suspension held across the change from a chord that held it."""
    m: cp_model.CpModel = gm.model
    out: list[cp_model.IntVar] = []
    for c in _beat_cells(gm.geom):
        pc: cp_model.IntVar = m.new_int_var(0, PITCH_CLASSES - 1, f"ocpc_{tag}_{c}")
        m.add_modulo_equality(pc, gm.midi[v][c], PITCH_CLASSES)
        inside: cp_model.IntVar = _member(m, pc, _chord(gm.frame, gm.geom, c), f"ocin_{tag}_{c}")
        excused: list[cp_model.IntVar] = []
        if _changes_chord(gm.geom, c):
            came: cp_model.IntVar = _member(m, pc, _chord(gm.frame, gm.geom, c - 1), f"ocwas_{tag}_{c}")
            held: cp_model.IntVar = m.new_bool_var(f"ocsus_{tag}_{c}")
            m.add_bool_and([gm.attack[v][c].negated(), came]).only_enforce_if(held)
            m.add_bool_or([gm.attack[v][c], came.negated()]).only_enforce_if(held.negated())
            excused.append(held)
        off: cp_model.IntVar = m.new_bool_var(f"off_{tag}_{c}")
        m.add_bool_and([inside.negated(), *(e.negated() for e in excused)]).only_enforce_if(off)
        m.add_bool_or([inside, *excused]).only_enforce_if(off.negated())
        out.append(off)
    return out


def _is_off(frame: SolveFrame, geom: CellGeometry, c: int, pitch: int, struck: bool) -> bool:
    """The terms' own reading of one beat cell from realised values."""
    pc: int = pitch % PITCH_CLASSES
    if pc in _chord(frame, geom, c):
        return False
    return struck or not _changes_chord(geom, c) or pc not in _chord(frame, geom, c - 1)


def off_chord_count(*, frame: SolveFrame, geom: CellGeometry, midi: list[list[int]], attack: list[list[int]],
                    v: int) -> int:
    """The off-chord beats of a SOLVED voice *v*, from its per-cell MIDI and attack values."""
    return sum(1 for c in _beat_cells(geom) if _is_off(frame, geom, c, midi[v][c], bool(attack[v][c])))


def pair_off_chord(pair: SolvedPair, v: int) -> int:
    """The off-chord beats of voice *v* of a solved pair, read from its voice line on the pair's own frame."""
    frame: SolveFrame = pair.frame
    assert isinstance(frame, SolveFrame), f"a solved pair carries its SolveFrame, got {type(frame).__name__}"
    geom: CellGeometry = cell_geometry(frame=frame)
    line = pair.voices[v]
    cells: list[int] = []
    for onset in line.onsets:
        cell = onset / geom.unit
        assert cell.denominator == 1, f"voice {v} onset {onset} is off the frame's grid unit {geom.unit}"
        cells.append(int(cell))
    assert cells and cells[0] == 0, f"voice {v} does not sound from the frame's first cell"
    count: int = 0
    for c in _beat_cells(geom):
        ix: int = max(i for i, start in enumerate(cells) if start <= c)
        count += _is_off(frame, geom, c, line.midis[ix], cells[ix] == c)
    return count
