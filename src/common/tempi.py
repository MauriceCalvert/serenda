"""Map (genre, affekt, bpm) to a Baroque tempo word with qualifier.

Assumes bpm is referenced to the quarter note (LilyPond `\tempo 4 = N`).
For dances whose notated beat is not the quarter (gigue, gavotte, bourree),
convert to the quarter-note equivalent before calling.
Affekt may be given in English or German (Affektenlehre); see AFFEKT_WORDS.
If bpm contradicts the genre/affekt word by more than OVERRIDE_WIDTHS band-
widths, the bpm-derived word wins instead, so the marking never lies.

Facade (M008 split): the tempo words, numeric thresholds, and lookup tables
live in common.tempi_vocabulary and are re-exported here so
`from common.tempi import <name>` resolves unchanged for every caller.
"""
import unicodedata

from common.tempi_vocabulary import (
    ADAGIO,
    AFFEKT_WORDS,
    ALLEGRETTO,
    ALLEGRO,
    ANDANTE,
    CON_MOTO,
    DANCE_WORDS,
    FAST_WORDS,
    GRAVE,
    LARGHETTO,
    LARGO,
    MAX_BPM,
    MIN_BPM,
    MODERATO,
    MORE,
    MOST,
    NEAR_FRACTION,
    OVERRIDE_WIDTHS,
    PRESTISSIMO,
    PRESTO,
    RESTRAIN,
    SLOW_WORDS,
    SOSTENUTO,
    STRONG_FRACTION,
    VIVACE,
    WORD_BANDS,
    WORD_LADDER,
)


def _base_word(
    genre: str,
    affekt: str,
    bpm: float,
) -> str:
    "Pick the word from genre, then affekt, deferring to bpm when bpm contradicts it."
    candidate = DANCE_WORDS.get(_normalise(genre))
    if candidate is None:
        candidate = AFFEKT_WORDS.get(_normalise(affekt))
    if candidate is None:
        return _word_for_bpm(bpm)
    if _bpm_contradicts(candidate, bpm):
        return _word_for_bpm(bpm)  # number overrides a grossly mismatched word
    return candidate


def _bpm_contradicts(
    word: str,
    bpm: float,
) -> bool:
    "True if bpm lies more than OVERRIDE_WIDTHS band-widths outside the word's band."
    lo, hi = WORD_BANDS[word]
    width = hi - lo
    assert width > 0
    if bpm > hi:
        return (bpm - hi) / width > OVERRIDE_WIDTHS
    if bpm < lo:
        return (lo - bpm) / width > OVERRIDE_WIDTHS
    return False


def _normalise(text: str) -> str:
    "Lower-case, fold eszett to ss, and strip diacritics for an ASCII lookup key."
    folded = text.lower().replace("\u00df", "ss")
    decomposed = unicodedata.normalize("NFKD", folded)
    stripped = "".join(ch for ch in decomposed if not unicodedata.combining(ch))
    return stripped.strip()


def _qualifier(
    word: str,
    bpm: float,
) -> str:
    "Return a qualifier describing bpm relative to the chosen word's band."
    lo, hi = WORD_BANDS[word]
    width = hi - lo
    assert width > 0
    if lo <= bpm <= hi:
        return ""
    if bpm > hi:
        over = (bpm - hi) / width
        if over < NEAR_FRACTION:
            return ""
        if word in SLOW_WORDS:
            return RESTRAIN
        if word in FAST_WORDS:
            return MORE if over <= STRONG_FRACTION else MOST
        return CON_MOTO
    under = (lo - bpm) / width
    if under < NEAR_FRACTION:
        return ""
    if word in FAST_WORDS:
        return RESTRAIN
    if word in SLOW_WORDS:
        return MORE if under <= STRONG_FRACTION else MOST
    return SOSTENUTO


def _word_for_bpm(bpm: float) -> str:
    "Return the ladder word whose band contains bpm, clamped to the extremes."
    for word in WORD_LADDER:
        lo, hi = WORD_BANDS[word]
        if bpm < hi:
            return word
    return PRESTISSIMO


def tempo_words(
    genre: str,
    affekt: str,
    bpm: float,
) -> str:
    "Return a Baroque tempo marking (word plus optional qualifier) for the inputs."
    assert isinstance(genre, str)
    assert isinstance(affekt, str)
    assert isinstance(bpm, (int, float))
    assert MIN_BPM <= bpm <= MAX_BPM
    word = _base_word(genre, affekt, float(bpm))
    qualifier = _qualifier(word, float(bpm))
    return word if not qualifier else word + " " + qualifier
