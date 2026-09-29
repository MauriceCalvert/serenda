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
from theory.harmony_scale import MINOR_SCALE_ST, parse_key
from theory.leading_tone import leading_tone_alterations

_METRE: tuple[int, int] = (2, 4)
_WINDOW: DurationWindow = DurationWindow(longest=Fraction(1, 4), ratiospan=Fraction(1, 2))
_N_BARS: int = 1
_SUBJ_RANGE: tuple[int, int] = (72, 76)   # C5,D5,E5
_CS_RANGE: tuple[int, int] = (67, 71)     # G4,A4,B4


def _frame():
    slots = (tonic_slot("C", 0, Fraction(0), Fraction(1, 2)),)
    return make_frame(key="C", metre=_METRE, window=_WINDOW, slots=slots, n_bars=_N_BARS,
                      ranges={0: _SUBJ_RANGE, 1: _CS_RANGE})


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
    from checker.pair_scope import PAIR_DEFAULT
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
                                 voice_ranges={0: _SUBJ_RANGE, 1: _CS_RANGE}, pairs=PAIR_DEFAULT)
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


# --- Stage E: the same equality on a MINOR window with a degree-7 cell ------------------
# The leading-tone law adds a SPELLING constraint check_piece does not model (a natural 7 rising
# to the tonic is diatonic-clean but the wrong spelling), so on a minor degree-7 window the CP
# feasible set is the detector-clean set SPELLED BY THE RULE, not the raw detector-clean set. The
# oracle here is check_piece's hard set INTERSECTED with the rule (theory.leading_tone), an
# INDEPENDENT reimplementation of the spelling the solver's law encodes -- so the two agreeing is
# the conformance claim. Subject sits wholly above the CS (no crossing); the subject window
# {G4,G#4,A4,B4} carries degree 7 in both spellings and no degree 6, so every degree 7 here rises
# to the tonic or leaps (never a descending step) and must be the raised leading tone.
_MINOR_KEY: str = "Am"
_MINOR_SUBJ_RANGE: tuple[int, int] = (67, 71)   # G4(7) G#4(7#) A4(1) B4(2)
_MINOR_CS_RANGE: tuple[int, int] = (60, 64)      # C4(3) D4(4) E4(5) -- all natural, no degree 7


def _minor_frame():
    slot = tonic_slot("Am", 9, Fraction(0), Fraction(1, 2))
    return make_frame(key="Am", metre=_METRE, window=_WINDOW, slots=(slot,), n_bars=_N_BARS,
                      ranges={0: _MINOR_SUBJ_RANGE, 1: _MINOR_CS_RANGE})


def _minor_pitches(lo: int, hi: int) -> list[int]:
    """The sounding pitches available in the Am tonic slot -- BOTH spellings of degree 7 (and 6,
    if any) within [lo, hi], so the brute force sees the raised leading tone the law can pick."""
    slot = tonic_slot("Am", 9, Fraction(0), Fraction(1, 2))
    return sorted({midi for _pos, midi in cell_pos_midi_table(slot, "Am", lo, hi)})


def _decode(sounding_midi: int) -> tuple[int, int, int]:
    """(1-based degree, diatonic staff position, chromatic alteration) of a sounding MIDI in Am.
    A pc outside the natural minor scale is a raised degree (its natural is a semitone below)."""
    root_pc, _ = parse_key(_MINOR_KEY)
    natural: set[int] = {(root_pc + s) % 12 for s in MINOR_SCALE_ST}
    alteration: int = 0 if sounding_midi % 12 in natural else 1
    nat_midi: int = sounding_midi - alteration
    pc: int = nat_midi % 12
    deg_idx: int = MINOR_SCALE_ST.index((pc - root_pc) % 12)
    octave: int = nat_midi // 12 - (2 if pc < root_pc else 1)
    pos: int = octave * 7 + deg_idx
    return deg_idx + 1, pos, alteration


def _spelling_conforms(note_midis: tuple[int, ...]) -> bool:
    """True iff a single voice's sounding line is spelled exactly as theory.leading_tone would
    spell its degree contour -- the independent reference the solver's law must reproduce."""
    decoded = [_decode(m) for m in note_midis]
    degrees = [d for d, _p, _a in decoded]
    positions = [p for _d, p, _a in decoded]
    actual = [a for _d, _p, a in decoded]
    pitch_levels = [p - positions[0] for p in positions]
    return actual == leading_tone_alterations(degrees, pitch_levels, _MINOR_KEY)


def _note_midis(seq: tuple[int, ...]) -> tuple[int, ...]:
    """The per-NOTE sounding pitches of a per-CELL sequence (maximal equal-pitch runs)."""
    return tuple(n.pitch for n in _notes_from_cells(seq, 0, _WINDOW.unit))


def _minor_detector_clean_set() -> set:
    from checker.pair_scope import PAIR_DEFAULT
    from checker.piece_checker import check_piece
    unit = _WINDOW.unit
    n_cells = int((Fraction(_METRE[0], _METRE[1]) * _N_BARS) / unit)
    subj_seqs = _cell_sequences(_minor_pitches(*_MINOR_SUBJ_RANGE), n_cells, _WINDOW.max_cells)
    cs_seqs = _cell_sequences(_minor_pitches(*_MINOR_CS_RANGE), n_cells, _WINDOW.max_cells)
    clean: set = set()
    for s in subj_seqs:
        if not _spelling_conforms(_note_midis(s)):
            continue
        s_notes = _notes_from_cells(s, 0, unit)
        for cs in cs_seqs:
            if not _spelling_conforms(_note_midis(cs)):
                continue
            notes = s_notes + _notes_from_cells(cs, 1, unit)
            faults = check_piece(notes, metre=_METRE,
                                 voice_ranges={0: _MINOR_SUBJ_RANGE, 1: _MINOR_CS_RANGE}, pairs=PAIR_DEFAULT)
            if not any(f.kind in SUBJECT_HARD_KINDS for f in faults):
                clean.add((s, cs))
    return clean


def _minor_cp_sat_set() -> set:
    frame = _minor_frame()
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


def check_minor_feasible_set_equals_the_spelled_detector_clean_set() -> None:
    detector = _minor_detector_clean_set()
    cp_sat = _minor_cp_sat_set()
    assert cp_sat == detector, (
        f"minor feasible != legal-spelled: CP-SAT has {len(cp_sat)}, detector-clean-spelled "
        f"{len(detector)}; only in CP-SAT: {sorted(cp_sat - detector)[:3]}; "
        f"only in detector: {sorted(detector - cp_sat)[:3]}"
    )
    assert detector, "the minor window is vacuous -- no clean pairs to compare"
    # The window must actually exercise the raised leading tone (else it proves nothing).
    raised_seen = any(68 in s for s, _cs in cp_sat)   # G#4, the raised 7
    assert raised_seen, "the minor window never reached the raised leading tone"
