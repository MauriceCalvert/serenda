"""Baroque tempo vocabulary: word names, qualifiers, thresholds, and lookup tables.

Data-only sibling of common.tempi (M008 split). The tempo words, the numeric
band thresholds, and the genre/affekt lookup maps live here; common.tempi
re-exports every public name and holds the mapping logic. Edit values here, not
in the facade. Assumes bpm is referenced to the quarter note (see common.tempi).
"""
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
