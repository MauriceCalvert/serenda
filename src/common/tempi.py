"""Map (genre, affekt, bpm) to a Baroque tempo word with qualifier.

Assumes bpm is referenced to the quarter note (LilyPond `\tempo 4 = N`).
For dances whose notated beat is not the quarter (gigue, gavotte, bourree),
convert to the quarter-note equivalent before calling.
Affekt may be given in English or German (Affektenlehre); see AFFEKT_WORDS.
If bpm contradicts the genre/affekt word by more than OVERRIDE_WIDTHS band-
widths, the bpm-derived word wins instead, so the marking never lies.
"""
import unicodedata

GRAVE = "Grave"
LARGO = "Largo"
LARGHETTO = "Larghetto"
ADAGIO = "Adagio"
ANDANTE = "Andante"
MODERATO = "Moderato"
ALLEGRETTO = "Allegretto"
ALLEGRO = "Allegro"
VIVACE = "Vivace"
PRESTO = "Presto"
PRESTISSIMO = "Prestissimo"

MORE = "molto"
MOST = "assai"
RESTRAIN = "ma non troppo"
CON_MOTO = "con moto"
SOSTENUTO = "sostenuto"

MIN_BPM = 10
MAX_BPM = 400
NEAR_FRACTION = 0.2
STRONG_FRACTION = 1.0
OVERRIDE_WIDTHS = 1.0

WORD_BANDS = {
    GRAVE: (20, 40),
    LARGO: (40, 54),
    LARGHETTO: (54, 63),
    ADAGIO: (63, 76),
    ANDANTE: (76, 98),
    MODERATO: (98, 112),
    ALLEGRETTO: (112, 120),
    ALLEGRO: (120, 152),
    VIVACE: (152, 176),
    PRESTO: (176, 200),
    PRESTISSIMO: (200, 400),
}
WORD_LADDER = (GRAVE, LARGO, LARGHETTO, ADAGIO, ANDANTE, MODERATO,
               ALLEGRETTO, ALLEGRO, VIVACE, PRESTO, PRESTISSIMO)
SLOW_WORDS = (GRAVE, LARGO, LARGHETTO, ADAGIO)
FAST_WORDS = (ALLEGRO, VIVACE, PRESTO, PRESTISSIMO)

DANCE_WORDS = {
    "sarabande": ADAGIO,
    "siciliano": LARGHETTO,
    "siciliana": LARGHETTO,
    "loure": ANDANTE,
    "allemande": ANDANTE,
    "chaconne": ANDANTE,
    "passacaglia": ANDANTE,
    "courante": ANDANTE,
    "minuet": MODERATO,
    "menuet": MODERATO,
    "polonaise": MODERATO,
    "gavotte": ALLEGRETTO,
    "forlane": ALLEGRETTO,
    "bourree": ALLEGRO,
    "passepied": ALLEGRO,
    "rigaudon": ALLEGRO,
    "hornpipe": ALLEGRO,
    "corrente": ALLEGRO,
    "gigue": VIVACE,
}

AFFEKT_WORDS = {
    "solemn": GRAVE,
    "grave": GRAVE,
    "mournful": ADAGIO,
    "sorrowful": ADAGIO,
    "grief": ADAGIO,
    "devout": LARGO,
    "tender": LARGHETTO,
    "melancholy": LARGHETTO,
    "serene": ANDANTE,
    "calm": ANDANTE,
    "pastoral": ANDANTE,
    "noble": ANDANTE,
    "majestic": MODERATO,
    "dignified": MODERATO,
    "playful": ALLEGRETTO,
    "light": ALLEGRETTO,
    "cheerful": ALLEGRO,
    "happy": ALLEGRO,
    "confident": ALLEGRO,
    "joyful": VIVACE,
    "exuberant": VIVACE,
    "triumphant": VIVACE,
    "agitated": PRESTO,
    "restless": PRESTO,
    "urgent": PRESTO,
    "furious": PRESTO,
    # German (Affektenlehre); keys pre-folded: umlauts stripped, eszett -> ss.
    "ernst": GRAVE,
    "feierlich": GRAVE,
    "andachtig": LARGO,
    "traurig": ADAGIO,
    "klagend": ADAGIO,
    "schmerzlich": ADAGIO,
    "zartlich": LARGHETTO,
    "sanft": LARGHETTO,
    "wehmutig": LARGHETTO,
    "ruhig": ANDANTE,
    "gelassen": ANDANTE,
    "landlich": ANDANTE,
    "edel": ANDANTE,
    "wurdevoll": MODERATO,
    "prachtig": MODERATO,
    "majestatisch": MODERATO,
    "grossartig": MODERATO,
    "verspielt": ALLEGRETTO,
    "leicht": ALLEGRETTO,
    "munter": ALLEGRETTO,
    "anmutig": ALLEGRETTO,
    "frohlich": ALLEGRO,
    "heiter": ALLEGRO,
    "freudig": ALLEGRO,
    "lebhaft": VIVACE,
    "lustig": VIVACE,
    "jubelnd": VIVACE,
    "triumphierend": VIVACE,
    "feurig": VIVACE,
    "erregt": PRESTO,
    "unruhig": PRESTO,
    "heftig": PRESTO,
    "wutend": PRESTO,
    "sturmisch": PRESTO,
}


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
    folded = text.lower().replace("ß", "ss")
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
