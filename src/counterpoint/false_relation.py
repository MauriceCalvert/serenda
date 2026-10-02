# Degree convention: 1-based (tonic=1, leading tone=7)

"""The SIMULTANEOUS false relation of a subject library pair (#0463): two voices sounding one letter in two
spellings at the same moment -- a raised 6th or 7th against its natural, a diminished or augmented octave.

Bach, over the 54 P1 exposition windows of #0436's countersubject mine (canonical.db): the countersubject and the
answer spell one letter two ways within a bar in 8 of 23 minor windows (35%, his ordinary practice, never refused
here), but SOUNDING TOGETHER in 1 of 23 minor and 1 of 31 major, each a deliberately chromatic fugue (BWV 869, 873).
So the pair gates refuse the same-moment clash only. Grid-free: a library pair realises in one key, so the letter is
the realised note's diatonic degree and the spelling its pitch class. The piece checker's `cross_relation` judges a
composed surface against its grid and stays a warning there.

The RAISED LEADING NOTE against its natural (M3c.3, output/nvoice_parts/m3/m3c3/design_v2.md S1 and STOP2.md; his
ruling (A) 2026-10-02: "widen the gate"): a raised 7th against the natural 7th in another voice with onsets at most
a beat apart, RESOLVING OR NOT. Bob refused it at altered entries in every piece of two reads -- resolving (the
countersubject's own chromatic descent against the answer's leading note) and not. Over the two-voice minor windows
of the inventions and duetti (19 movements, `tools/measure_cross_relation_shapes.py`) Bach sets the raised 6th
against its natural freely (62 pairs) but the raised 7th rarely at all (15), while a row carrying the shape sounds it
at every entry. So the library gates refuse it at every pairing a row is deployed in: the home statement
(`subject_dcp_statement_gate`), the answer (`certify.answer_profile`) and each invertible distance
(`certify._derived_faults`, which drops that distance). The false relations Bach writes that reach a piece by other
routes are judged at the ear against his corpus, never refused here.
"""
from fractions import Fraction

from common.domain import Note

FAULT_KIND: str = "simultaneous_false_relation"
LEADING_NOTE_KIND: str = "leading_note_relation"
_OCTAVE_SEMITONES: int = 12
_LEADING_DEGREE: int = 7


def simultaneous_false_relations(notes: list[Note]) -> list:
    """One PieceFault per pair of notes in different voices that overlap in time, share a diatonic degree and differ
    in pitch class."""
    from checker.piece_checker import PieceFault
    faults: list = []
    for i, a in enumerate(notes):
        for b in notes[i + 1:]:
            if a.voice == b.voice or a.degree != b.degree:
                continue
            if not (a.onset < b.onset + b.duration and b.onset < a.onset + a.duration):
                continue
            if (a.pitch - b.pitch) % _OCTAVE_SEMITONES == 0:  # lawcheck: L028 pitch-class wrap (an identity)
                continue
            # "Upper" is the LOWER index: a library pair is certified scoring-free, on the pair input PAIR_DEFAULT,
            # whose orientation is the index order (line 0 over line 1, the pair's own identity, nvoice_parts.md
            # S9.2 A31), so it names the fault as the pair gates' check_piece does (S10.6 item 85; S86).
            upper, lower = (a, b) if a.voice < b.voice else (b, a)
            faults.append(PieceFault(
                kind=FAULT_KIND, onset=max(a.onset, b.onset), voices=(upper.voice, lower.voice),
                detail=(f"simultaneous false relation: degree {a.degree} sounds as MIDI {upper.pitch} (v{upper.voice}) "
                        f"against MIDI {lower.pitch} (v{lower.voice}) at once -- Bach sounds a letter in two spellings "
                        f"together in 2 of 54 expositions, both deliberately chromatic (#0463)"),
            ))
    return faults


def leading_note_relations(notes: list[Note], beat: Fraction) -> list:
    """One PieceFault per raised leading note (degree 7) whose natural sounds in another voice with onsets at most
    *beat* apart, NOT together (that clash is `simultaneous_false_relations`'), resolving or not (module docstring)."""
    from checker.piece_checker import PieceFault
    assert beat > 0, f"a beat is positive, got {beat}"
    faults: list = []
    for raised in notes:
        if raised.degree != _LEADING_DEGREE:
            continue
        for other in notes:
            if other.voice == raised.voice or other.degree != _LEADING_DEGREE:
                continue
            if (raised.pitch - other.pitch) % _OCTAVE_SEMITONES != 1:  # lawcheck: L028 pitch-class wrap
                continue
            apart = abs(other.onset - raised.onset) <= beat
            together = raised.onset < other.onset + other.duration and other.onset < raised.onset + raised.duration
            if not apart or together:
                continue
            faults.append(PieceFault(
                kind=LEADING_NOTE_KIND, onset=max(raised.onset, other.onset),
                voices=(min(raised.voice, other.voice), max(raised.voice, other.voice)),
                detail=(f"raised leading note MIDI {raised.pitch} (v{raised.voice}) against its natural MIDI "
                        f"{other.pitch} (v{other.voice}) within a beat (M3c.3 (A): Bach sets the raised 7th against "
                        f"its natural 15 times in 19 two-voice minor movements)"),
            ))
    return faults
