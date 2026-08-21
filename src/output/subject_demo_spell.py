"""Spelling, duration tokens and section labels for the subject-demo score.

A subject has only a MODE, so the demonstration is engraved in the accidental-free
canonical key of its mode -- C major or A minor -- and every note is a white note; the
speller here is unambiguous. Also the LilyPond duration/pitch tokens, the barline+beat
note splitter (reusing the engine's rhythm_split), and the 'what you hear' label parse.
"""
from fractions import Fraction

from output.bar_geometry import BarGeometry
from output.rhythm_split import split_span, symbol_for
from output.score_types import NotatedNote

# White-note spelling (letter, alter=0, degree). Both canonical keys are accidental-free;
# only the tonic degree differs. major -> C (tonic C), minor -> A minor (tonic A).
_LETTER: dict[int, str] = {0: "c", 2: "d", 4: "e", 5: "f", 7: "g", 9: "a", 11: "b"}
_DEGREE: dict[str, dict[int, int]] = {
    "major": {0: 1, 2: 2, 4: 3, 5: 4, 7: 5, 9: 6, 11: 7},
    "minor": {9: 1, 11: 2, 0: 3, 2: 4, 4: 5, 5: 6, 7: 7},
}
KEY_ROOT: dict[str, str] = {"major": "c", "minor": "a"}
_TYPE_LY: dict[str, str] = {"whole": "1", "half": "2", "quarter": "4", "eighth": "8",
                            "16th": "16", "32nd": "32"}
_ORD: dict[str, str] = {"8": "8ve", "10": "10th", "12": "12th"}


def mode_of(home_key: str) -> str:
    return "minor" if str(home_key).endswith("m") else "major"


def label_parts(lab: str) -> tuple[str, str]:
    """(headline, subtitle) for a section, parsed from build_demo's terse marker."""
    num, rest = lab.split(". ", 1)
    if rest.startswith("Invertible @ "):
        iv = rest[len("Invertible @ "):].split(" (")[0].strip()
        return f"{num}. Invertible at the {_ORD.get(iv, iv)}", "CS over S"
    if rest.startswith("Direct stretto @ "):
        off = rest[len("Direct stretto @ "):].split(" (")[0]
        return f"{num}. Direct stretto", f"S vs delayed S  ({off})"
    if rest.startswith("Mirror stretto @ "):
        off = rest[len("Mirror stretto @ "):].split(" (")[0]
        return f"{num}. Mirror stretto", f"S vs its inversion  ({off})"
    if rest.startswith("Upright"):
        return f"{num}. Upright", "S over CS"
    if rest.startswith("Subject inverted"):
        return f"{num}. Subject inverted", "the theme upside-down"
    return f"{num}. {rest}", ""


def ly_dur(dur: Fraction) -> str:
    name, dots = symbol_for(dur)
    return _TYPE_LY[name] + "." * dots


def ly_pitch(midi: int, mode: str) -> str:
    """LilyPond absolute pitch for a white-note MIDI in the canonical key."""
    pc: int = midi % 12
    assert pc in _LETTER, f"non-white-note pc {pc} (midi {midi}) in {mode} render"
    octave: int = midi // 12 - 1                 # MIDI 60 -> C4
    ticks: str = "'" * (octave - 3) if octave >= 3 else "," * (3 - octave)
    return f"{_LETTER[pc]}{ticks}"


def split_note(onset: Fraction, dur: Fraction, midi: int, voice: int,
               geo: BarGeometry, mode: str) -> list[NotatedNote]:
    """One sound -> tied, beat-revealing NotatedNotes (barline + beat split)."""
    pc: int = midi % 12
    assert pc in _LETTER, f"non-white-note pc {pc} (midi {midi})"
    letter: str = _LETTER[pc].upper()
    degree: int = _DEGREE[mode][pc]
    octave: int = midi // 12 - 1
    pieces: list[tuple[Fraction, Fraction, int]] = []
    cursor, remaining, first = onset, dur, True
    while remaining > 0:
        bar: int = geo.bar_of(cursor)
        bar_end: Fraction = geo.bar_start(bar) + geo.bar_length_of(bar)
        chunk: Fraction = min(remaining, bar_end - cursor)
        for value in split_span(offset_in_bar=geo.offset_in_bar(cursor),
                                duration=chunk, metre=geo.metre,
                                attacked=first, is_rest=False):
            pieces.append((cursor, value, bar))
            cursor += value
            first = False
        remaining -= chunk
    return [NotatedNote(
        onset=on, duration=value, bar=bar, voice=voice, is_rest=False, midi=midi,
        letter=letter, alter=0, octave=octave, tie_start=i < len(pieces) - 1,
        tie_stop=i > 0, degree=degree) for i, (on, value, bar) in enumerate(pieces)]
