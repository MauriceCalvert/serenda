# Degree convention: 1-based (tonic=1, leading tone=7)

"""The SIMULTANEOUS false relation of a subject library pair (#0463): two voices sounding one letter in two
spellings at the same moment -- a raised 6th or 7th against its natural, a diminished or augmented octave.

Bach, over the 54 P1 exposition windows of #0436's countersubject mine (canonical.db): the countersubject and the
answer spell one letter two ways within a bar in 8 of 23 minor windows (35%, his ordinary practice, never refused
here), but SOUNDING TOGETHER in 1 of 23 minor and 1 of 31 major, each a deliberately chromatic fugue (BWV 869, 873).
So the pair gates refuse the same-moment clash only. Grid-free: a library pair realises in one key, so the letter is
the realised note's diatonic degree and the spelling its pitch class. The piece checker's `cross_relation` judges a
composed surface against its grid and stays a warning there.
"""
from common.domain import Note

FAULT_KIND: str = "simultaneous_false_relation"
_OCTAVE_SEMITONES: int = 12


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
