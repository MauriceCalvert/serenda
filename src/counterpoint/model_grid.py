# lawcheck: L022 the model accumulator is mutable by design (mirrors solver BuildState)

"""The fixed-cell-grid CP-SAT core: both voices' variables and the structural
constraints (design S5).

Per voice v per cell c: attack[v][c] (Bool -- a note starts here), pos[v][c] (signed
diatonic staff position -- the degree sounding, attacked or sustained), midi[v][c]
(realised concert MIDI). On sustain (not attack) pos and midi carry from the previous
cell -- so a held note keeps the spelling of the slot it was attacked in. At an attack
cell the (pos, midi) pair is bound to the cell's warrant-aware spelling table.

Durations are DECISION VARIABLES: the attack pattern is free, its only structural law
the corpus-grounded gap cap (no note longer than the window's longest). Neither voice
carries a floor, cap, or density rule -- rhythm is a relation both voices draw from
freely (design S1.1/S3).
"""

from dataclasses import dataclass, field

from ortools.sat.python import cp_model

from counterpoint.frame import SolveFrame
from counterpoint.geometry import CellGeometry, cell_geometry
from counterpoint.counterpoint_spelling import _POS_SCAN_HI, _POS_SCAN_LO, cell_pos_midi_table


@dataclass  # L022-exempt: the model accumulator, mutated in place (mirrors solver BuildState)
class GridModel:
    """The CP-SAT model plus the grid variables, threaded through the law modules."""
    frame: SolveFrame
    geom: CellGeometry
    model: cp_model.CpModel
    attack: list[list[cp_model.IntVar]] = field(default_factory=list)  # [v][c] Bool
    pos: list[list[cp_model.IntVar]] = field(default_factory=list)     # [v][c] diatonic
    midi: list[list[cp_model.IntVar]] = field(default_factory=list)    # [v][c] MIDI

    @property
    def n_voices(self) -> int:
        return self.frame.n_voices

    @property
    def n_cells(self) -> int:
        return self.geom.n_cells


def build_grid(frame: SolveFrame) -> GridModel:
    """Create the model, the grid variables, and the structural constraints."""
    geom: CellGeometry = cell_geometry(frame=frame)
    model: cp_model.CpModel = cp_model.CpModel()
    gm: GridModel = GridModel(frame=frame, geom=geom, model=model)
    for v in range(frame.n_voices):
        lo, hi = frame.voice_ranges[v]
        gm.attack.append([model.new_bool_var(f"atk_{v}_{c}") for c in range(geom.n_cells)])
        gm.pos.append([model.new_int_var(_POS_SCAN_LO, _POS_SCAN_HI, f"pos_{v}_{c}")
                       for c in range(geom.n_cells)])
        gm.midi.append([model.new_int_var(lo, hi, f"mid_{v}_{c}")
                        for c in range(geom.n_cells)])
    _bind_spelling(gm=gm)
    _cap_gaps(gm=gm)
    return gm


def _bind_spelling(gm: GridModel) -> None:
    """Attack cells bind (pos, midi) to the slot's warrant-aware table; sustain cells
    carry pos and midi from the previous cell. Every voice attacks at cell 0."""
    m: cp_model.CpModel = gm.model
    for v in range(gm.n_voices):
        lo, hi = gm.frame.voice_ranges[v]
        m.add(gm.attack[v][0] == 1)
        for c in range(gm.n_cells):
            slot = gm.frame.slots[gm.geom.slot_ix[c]]
            table = cell_pos_midi_table(
                slot=slot, key=slot.local_key, lo=lo, hi=hi,
            )
            m.add_allowed_assignments(
                [gm.pos[v][c], gm.midi[v][c]], table,
            ).only_enforce_if(gm.attack[v][c])
            if c > 0:
                m.add(gm.pos[v][c] == gm.pos[v][c - 1]).only_enforce_if(gm.attack[v][c].negated())
                m.add(gm.midi[v][c] == gm.midi[v][c - 1]).only_enforce_if(gm.attack[v][c].negated())


def _cap_gaps(gm: GridModel) -> None:
    """The one rhythm law: no note longer than the voice's cell ceiling. A gap of g cells
    is an attack then g-1 sustains; legal g in 1..cap (contiguous), so the cap is 'no window
    of `cap` consecutive cells is attack-free'. The ceiling is PER VOICE (frame.cap_cells):
    the countersubject may hold longer notes than the subject window allows (bass minims)."""
    m: cp_model.CpModel = gm.model
    for v in range(gm.n_voices):
        span: int = gm.frame.cap_cells(v)
        for c in range(gm.n_cells - span + 1):
            m.add_bool_or([gm.attack[v][c + i] for i in range(span)])
