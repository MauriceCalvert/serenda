"""Spelling, duration tokens and section labels for the subject-demo score.

A subject has only a MODE, so the demonstration is engraved in the accidental-free
canonical key of its mode -- C major or A minor. Its notes are the seven naturals of that
key plus, in minor, the melodic raise `theory.leading_tone` warrants and the demo SOUNDS
(subject_demo_timeline): degree 7, and the degree 6 stepping up into it -- F# and G# in A
minor. A raised degree spells SHARP (definitions.md sec 9), so the speller stays
unambiguous: the pitch class decides the spelling, no chromatic choice is made here. Also
the LilyPond duration/pitch tokens, the barline+beat note splitter (reusing the engine's
rhythm_split), and the 'what you hear' label parse.
"""
from fractions import Fraction

from common.constants import NATURAL_PC
from output.bar_geometry import BarGeometry
from output.pitch_letters import octave_for
from output.rhythm_split import split_span, symbol_for
from output.score_types import NotatedNote
from theory.leading_tone import LEADING_TONE_DEGREE, RAISED, SUBMEDIANT_DEGREE

# The letter of each natural pitch class, inverted from the one letter <-> pitch
# authority (common.constants.NATURAL_PC) rather than restated here.
_LETTER_OF_PC: dict[int, str] = {pc: letter for letter, pc in NATURAL_PC.items()}
# The degree each natural pitch class holds in the canonical key. Both canonical keys are
# accidental-free; only the tonic degree differs. major -> C (tonic C), minor -> A (tonic A).
_DEGREE: dict[str, dict[int, int]] = {
    "major": {0: 1, 2: 2, 4: 3, 5: 4, 7: 5, 9: 6, 11: 7},
    "minor": {9: 1, 11: 2, 0: 3, 2: 4, 4: 5, 5: 6, 7: 7},
}
_MINOR: str = "minor"
# The only degrees a demo line may sound RAISED: the minor leading tone and the
# melodic-minor submediant stepping up into it (theory.leading_tone). A major line carries
# no alteration at all, so ANY non-natural pitch class in a major demo is a fault.
_RAISABLE_DEGREES: frozenset[int] = frozenset({SUBMEDIANT_DEGREE, LEADING_TONE_DEGREE})
KEY_ROOT: dict[str, str] = {"major": "c", "minor": "a"}
_TYPE_LY: dict[str, str] = {"whole": "1", "half": "2", "quarter": "4", "eighth": "8",
                            "16th": "16", "32nd": "32"}
_LY_ALTER: dict[int, str] = {0: "", RAISED: "is"}   # LilyPond spells a raised letter 'is'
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


def spell(midi: int, mode: str) -> tuple[str, int, int]:
    """The (letter, alter, 1-based degree) of *midi* in the canonical key of *mode*.

    A natural pitch class is its own degree; a raised one is the natural a semitone below,
    carrying RAISED -- and only where that degree is one the melodic rule may raise."""
    pc: int = midi % 12
    natural: dict[int, int] = _DEGREE[mode]
    if pc in natural:
        return _LETTER_OF_PC[pc], 0, natural[pc]
    lowered: int = (pc - RAISED) % 12
    assert mode == _MINOR and natural.get(lowered, 0) in _RAISABLE_DEGREES, (
        f"pitch class {pc} (midi {midi}) is neither a natural degree of the canonical "
        f"{mode} key nor one of its raisable degrees {sorted(_RAISABLE_DEGREES)}: the demo "
        f"sounds the melodic raise (theory.leading_tone) and nothing else, so an unexpected "
        f"accidental means its pitches were built by some other rule"
    )
    return _LETTER_OF_PC[lowered], RAISED, natural[lowered]


def ly_pitch(midi: int, mode: str) -> str:
    """LilyPond absolute pitch for a demo MIDI in the canonical key."""
    letter, alter, _degree = spell(midi, mode)
    octave: int = octave_for(midi, letter, alter)      # MIDI 60 -> C4
    ticks: str = "'" * (octave - 3) if octave >= 3 else "," * (3 - octave)
    return f"{letter.lower()}{_LY_ALTER[alter]}{ticks}"


def split_note(onset: Fraction, dur: Fraction, midi: int, voice: int,
               geo: BarGeometry, mode: str) -> list[NotatedNote]:
    """One sound -> tied, beat-revealing NotatedNotes (barline + beat split)."""
    letter, alter, degree = spell(midi, mode)
    octave: int = octave_for(midi, letter, alter)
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
        letter=letter, alter=alter, octave=octave, tie_start=i < len(pieces) - 1,
        tie_stop=i > 0, degree=degree) for i, (on, value, bar) in enumerate(pieces)]
