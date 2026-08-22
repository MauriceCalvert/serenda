# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""Set-equality: the CP-SAT feasible set EQUALS the detector-clean set (design S6).

Over a TINY bounded window, brute-force every (subject, CS) pair on the duration
lattice, run the REAL check_piece detectors on each, and assert the CP-SAT feasible set
equals the clean subset exactly. Pinned-fixture feasibility proves non-over-rejection,
never equality; this is the test that makes "feasible = legal" checkable.

The window is chosen so the two unmodelled dissonance exemptions (pedal, arpeggiated
tritone) and voice-crossing provably cannot fire: the subject register ({C5,D5,E5}) sits
wholly above the CS register ({G4,A4,B4}) so the voices never cross and never form a
tritone, and no pitch is repeated adjacently so no bar-long pedal exists. On that
subspace the model's feasible set must equal check_piece's clean set with no residue.
"""

from fractions import Fraction

from common.domain import Note
from counterpoint.duration_window import DurationWindow
from counterpoint.laws import build_legal_model
from counterpoint.solve import enumerate_model
from tests.counterpoint.support import SUBJECT_HARD_KINDS, make_frame, tonic_slot
from counterpoint.counterpoint_spelling import cell_pos_midi_table

_METRE: tuple[int, int] = (2, 4)
_WINDOW: DurationWindow = DurationWindow(longest=Fraction(1, 4), ratiospan=Fraction(1, 2))
_N_BARS: int = 1
_SUBJ_RANGE: tuple[int, int] = (72, 76)   # C5,D5,E5
_CS_RANGE: tuple[int, int] = (67, 71)     # G4,A4,B4
_MAX_LEAP: dict[int, int] = {0: 12, 1: 12}


def _frame():
    slots = (tonic_slot("C", 0, Fraction(0), Fraction(1, 2)),)
    return make_frame(key="C", metre=_METRE, window=_WINDOW, slots=slots, n_bars=_N_BARS,
                      ranges={0: _SUBJ_RANGE, 1: _CS_RANGE}, max_leap=_MAX_LEAP)


def _pitches(lo: int, hi: int) -> list[int]:
    slot = tonic_slot("C", 0, Fraction(0), Fraction(1, 2))
    return sorted({midi for _pos, midi in cell_pos_midi_table(slot, "C", lo, hi)})


def _cell_sequences(pitches: list[int], n_cells: int, max_cells: int) -> list[tuple[int, ...]]:
    """Every length-n_cells sounding-midi sequence with no constant run > max_cells
    (a run is a note; runs are maximal, so adjacent notes differ) -- exactly the model's
    per-voice rhythm x pitch space under the no-repeat restriction."""
    out: list[tuple[int, ...]] = []

    def rec(seq: list[int]) -> None:
        if len(seq) == n_cells:
            out.append(tuple(seq))
            return
        for p in pitches:
            run = 1
            i = len(seq) - 1
            while i >= 0 and seq[i] == p:
                run += 1
                i -= 1
            if run > max_cells:
                continue
            rec(seq + [p])

    rec([])
    return out


def _notes_from_cells(seq: tuple[int, ...], voice: int, unit: Fraction) -> list[Note]:
    notes: list[Note] = []
    c = 0
    while c < len(seq):
        e = c
        while e + 1 < len(seq) and seq[e + 1] == seq[c]:
            e += 1
        notes.append(Note(pitch=seq[c], onset=unit * c, duration=unit * (e - c + 1),
                          voice=voice, degree=1))
        c = e + 1
    return notes


def _detector_clean_set() -> set:
    from checker.piece_checker import check_piece
    unit = _WINDOW.unit
    n_cells = int((Fraction(_METRE[0], _METRE[1]) * _N_BARS) / unit)
    subj_seqs = _cell_sequences(_pitches(*_SUBJ_RANGE), n_cells, _WINDOW.max_cells)
    cs_seqs = _cell_sequences(_pitches(*_CS_RANGE), n_cells, _WINDOW.max_cells)
    clean: set = set()
    for s in subj_seqs:
        s_notes = _notes_from_cells(s, 0, unit)
        for cs in cs_seqs:
            notes = s_notes + _notes_from_cells(cs, 1, unit)
            faults = check_piece(notes, metre=_METRE,
                                 voice_ranges={0: _SUBJ_RANGE, 1: _CS_RANGE},
                                 voice_max_leap=_MAX_LEAP)
            if not any(f.kind in SUBJECT_HARD_KINDS for f in faults):
                clean.add((s, cs))
    return clean


def _cp_sat_set() -> set:
    frame = _frame()
    gm, _vt, _md = build_legal_model(frame=frame)
    for v in range(2):
        for c in range(1, gm.n_cells):
            gm.model.add(gm.midi[v][c] != gm.midi[v][c - 1]).only_enforce_if(gm.attack[v][c])
    pairs = enumerate_model(gm=gm, limit=100000)
    unit = gm.geom.unit
    out: set = set()
    for pair in pairs:
        keys = []
        for line in pair.voices:
            cells: list[int] = []
            for dur, midi in zip(line.durations, line.midis):
                cells.extend([midi] * int(dur / unit))
            keys.append(tuple(cells))
        out.add((keys[0], keys[1]))
    return out


def check_feasible_set_equals_the_detector_clean_set() -> None:
    detector = _detector_clean_set()
    cp_sat = _cp_sat_set()
    assert cp_sat == detector, (
        f"feasible != legal: CP-SAT has {len(cp_sat)}, detector-clean {len(detector)}; "
        f"only in CP-SAT (unclean admitted): {sorted(cp_sat - detector)[:3]}; "
        f"only in detector (clean excluded): {sorted(detector - cp_sat)[:3]}"
    )
    assert detector, "the window is vacuous -- no clean pairs to compare"
