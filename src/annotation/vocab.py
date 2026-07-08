"""Canonical surface forms and the ASCII->glyph upgrade (annotation.md S6).

The annotator stores the ASCII-safe canonical token (`D#m`, `Eb`); a text sink
upgrades an accidental to its Unicode glyph. The upgrade is scoped to a note
letter followed by an accidental (`[A-G][#b]`), so ordinary words -- `bass`,
`subject`, `Freude` -- are never touched, and the source stays ASCII (L019): the
glyphs are produced from their code points, never written literally.
"""

import re

# The engraved accidental glyphs (definitions.md S9): produced from code points,
# never the literal glyph in source (L019). U+266F/266D/266E.
_SHARP:   str = "\u266f"   # MUSIC SHARP SIGN
_FLAT:    str = "\u266d"   # MUSIC FLAT SIGN
_NATURAL: str = "\u266e"   # MUSIC NATURAL SIGN

_ACCIDENTAL_RE: re.Pattern[str] = re.compile(r"([A-G])([#b])")
_GLYPH_FOR: dict[str, str] = {"#": _SHARP, "b": _FLAT}

# Chromatic pitch-class names, sharp default (definitions.md S9): the register
# indicator names, not a harmonic respelling.
_PC_NAMES: tuple[str, ...] = (
    "C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B",
)

# The two engraved voices (definitions.md S10): voice 0 upper, voice 1 lower.
_VOICE_SHORT: dict[int, str] = {0: "sopr", 1: "bass"}
_VOICE_FULL:  dict[int, str] = {0: "soprano", 1: "bass"}

# The scores dashboard glosses, verbatim from the design (S4) / the PieceScores
# field docstrings. smoothness_v* is derived per voice below. U+2264 = "less than
# or equal to" (kept ASCII in source, L019).
SCORE_GLOSS: dict[str, str] = {
    "hard_fault_count": "contrapuntal faults the checker could not excuse",
    "smoothness":       "fraction of melodic moves \u2264 a step (Huron)",
    "mean_interval_st": "mean absolute melodic interval, semitones",
    "harmonic_quality": "consonance quality weighted by metric position",
    "key_correlation":  "Krumhansl profile correlation vs the home key",
}

# Textural treatment (Layer 6): which Voice-Expansion treatments earn a surface
# label, and its form. A plain `statement` / `imitation` is the unmarked default
# and gets no textural span (definitions.md S"Voice Expansion").
TREATMENT_SURFACE: dict[str, str] = {
    "inversion":       "inversion",
    "dialogue_invert": "inversion",
    "augmentation":    "augmentation",
    "diminution":      "diminution",
    "fragmentation":   "fragmentation",
    "head_sequence":   "fragmentation",
    "stretto":         "stretto",
    "retrograde":      "retrograde",
    "voice_exchange":  "voice exchange",
}


def to_glyphs(text: str) -> str:
    """Upgrade ASCII accidentals in note tokens to their Unicode glyphs."""
    return _ACCIDENTAL_RE.sub(lambda m: m.group(1) + _GLYPH_FOR[m.group(2)], text)


def is_minor(key: str) -> bool:
    """The serenda key-string minor test (uppercase root = major)."""
    return key.endswith("m") and len(key) > 1


def key_words(key: str) -> str:
    """A key string as words: 'G' -> 'G major', 'Am' -> 'A minor', 'Eb' ->
    'Eb major' (the sink upgrades the accidental)."""
    root: str = key[:-1] if is_minor(key) else key
    return f"{root} {'minor' if is_minor(key) else 'major'}"


def pitch_name(midi: int) -> str:
    """Concert MIDI -> scientific pitch name, sharp default (L025: C4 = 60)."""
    return f"{_PC_NAMES[midi % 12]}{midi // 12 - 1}"


def voice_short(voice: int) -> str:
    """The short voice tag for a span suffix ('sopr' / 'bass')."""
    return _VOICE_SHORT.get(voice, f"v{voice}")


def voice_full(voice: int) -> str:
    """The full voice name for the smoothness_v* gloss ('soprano' / 'bass')."""
    return _VOICE_FULL.get(voice, f"voice {voice}")
