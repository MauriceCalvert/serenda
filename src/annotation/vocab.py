"""Canonical surface forms and the ASCII->glyph upgrade (annotation.md S6).

The annotator stores the ASCII-safe canonical token (`D#m`, `Eb`); a text sink
upgrades an accidental to its Unicode glyph. The upgrade is scoped to a note
letter followed by an accidental (`[A-G][#b]`), so ordinary words -- `bass`,
`subject`, `Freude` -- are never touched, and the source stays ASCII (L019): the
glyphs are produced from their code points, never written literally.
"""

import re

from common.constants import PITCH_CLASS_NAMES
from theory.chord_spelling import QUALITIES, identify_quality

# The engraved accidental glyphs (definitions.md S9): produced from code points,
# never the literal glyph in source (L019). U+266F/266D/266E.
_SHARP:   str = "\u266f"   # MUSIC SHARP SIGN
_FLAT:    str = "\u266d"   # MUSIC FLAT SIGN
_NATURAL: str = "\u266e"   # MUSIC NATURAL SIGN

_ACCIDENTAL_RE: re.Pattern[str] = re.compile(r"([A-G])([#b])")
_GLYPH_FOR: dict[str, str] = {"#": _SHARP, "b": _FLAT}

# A voice's name is its RANK among the present voices, by their count, top to bottom
# (prelude_voices.md S4.10, S1.0 C19, RQ6): the two-voice table (definitions.md S10: voice 0 upper, voice 1
# lower) was HEAD's at every count, so the middle of three voices read "bass" and the bottom "voice 2". Past
# four voices there are no part names: a voice reads `voice N`, by index, as HEAD printed it -- the corpus
# checker hands the checker Bach movements of five to seventeen actuators. This is the naming of a report that
# names by rank (the checker's PAIR_DEFAULT and the episode gates' scope, checker.pair_scope, items 85, 126);
# where a report names by the formation a part is named by its label (`Formation.label_of`, nvoice_parts.md
# S10.6 item 87), the same words at every shipped formation.
_VOICE_NAMES: dict[int, tuple[str, ...]] = {
    1: ("soprano",),
    2: ("soprano", "bass"),
    3: ("soprano", "alto", "bass"),
    4: ("soprano", "alto", "tenor", "bass"),
}

# How each chord quality is SPELT on the page. `theory.chord_spelling` owns what a
# quality IS (its pitch classes); this is only its surface form, so the two cannot
# drift -- every key here is a QUALITY_TEMPLATES name and the assert below says so.
# A major triad is the unmarked case and takes no suffix.
_QUALITY_SUFFIX: dict[str, str] = {
    "major":      "",
    "minor":      "m",
    "diminished": "dim",
    "augmented":  "aug",
    "dom7":       "7",
    "minor7":     "m7",
    "major7":     "maj7",
    "halfdim7":   "m7b5",
    "dim7":       "dim7",
}
# What a chord matching NO template prints. The cadence and dominant-prep paths build
# chords that are not plain templates (`identify_quality` returns None and says so is a
# real answer), and a wrong name on the page is worse than an admitted gap.
_UNNAMED_SUFFIX: str = "?"

# The scores dashboard glosses, verbatim from the design (S4) / the PieceScores
# field docstrings. smoothness_v* is derived per voice below. U+2264 = "less than
# or equal to" (kept ASCII in source, L019).
SCORE_GLOSS: dict[str, str] = {
    "hard_fault_count": "contrapuntal faults the checker could not excuse",
    "smoothness":       "fraction of melodic moves \u2264 a step (Huron)",
    "mean_interval_st": "mean absolute melodic interval, semitones",
    "harmonic_quality": "consonance quality weighted by metric position",
    "key_correlation":  "Krumhansl profile correlation vs the home key",
    "tension_dtw":      "tension shape distance, realised vs the planned arc (lower = closer)",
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
    "mirror_stretto":  "mirror stretto",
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


def pc_name(pc: int) -> str:
    """A chromatic pitch class as a note name, sharp default (definitions.md S9)."""
    assert 0 <= pc <= 11, f"pc {pc} is not a pitch class"
    return PITCH_CLASS_NAMES[pc]


def chord_name(*, root_pc: int, pcs: frozenset[int]) -> str:
    """A chord as an ASCII name -- `C`, `Am`, `G7`, `F#m7b5` (S5a).

    The quality is RECOVERED from the pitch classes rather than restated: the
    `HarmonicSlot` stores pcs and no quality name, so this is the same read the
    S18 quality checkers make. Never a Roman numeral -- the band is read against
    what is sounding, and only an absolute name can be checked by ear."""
    quality: str | None = identify_quality(root_pc=root_pc, pcs=pcs)
    suffix: str = _UNNAMED_SUFFIX if quality is None else _QUALITY_SUFFIX[quality]
    return pc_name(root_pc) + suffix


def pitch_name(midi: int) -> str:
    """Concert MIDI -> scientific pitch name, sharp default (L025: C4 = 60)."""
    return f"{pc_name(midi % 12)}{midi // 12 - 1}"


def voice_full(voice: int, present: tuple[int, ...]) -> str:
    """The full name of *voice* among the *present* voices, ascending ('soprano' / 'alto' / 'tenor' / 'bass'): its
    rank among them, by their count; past four voices `voice N` (no part names). A voice not present has no name
    (HEAD printed `voice N` for it too)."""
    assert list(present) == sorted(set(present)), (
        f"the present voices are named ascending and unique, got {present!r}")
    assert voice in present, (
        f"voice {voice} is not among the present voices {present}: name a voice by the voices it sounds with")
    if len(present) not in _VOICE_NAMES:
        return f"voice {voice}"
    return _VOICE_NAMES[len(present)][present.index(voice)]


# The spelling table must cover the quality vocabulary exactly: a quality added to
# `theory.chord_spelling` with no surface form here would raise a KeyError deep in the
# engraver, at write time, on one unlucky chord.
assert set(_QUALITY_SUFFIX) == QUALITIES, (
    f"chord-quality spelling table is out of sync with theory.chord_spelling: "
    f"missing {sorted(QUALITIES - set(_QUALITY_SUFFIX))}, "
    f"extra {sorted(set(_QUALITY_SUFFIX) - QUALITIES)}"
)
