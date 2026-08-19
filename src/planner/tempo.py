"""Affect-sourced tempo: term -> bpm derivation and engraved marking.

Finding #0065. Tempo *intent* is an Italian tempo character owned by affect
(``ResolvedBrief.tempo_term``), not a flat constant reverse-engineered from a
bpm at the writer. This module turns that intent into the two faces each
output medium needs:

- ``derive_tempo_bpm`` -- the realised quarter-note bpm the MIDI/humanisation
  layer consumes. Pure and deterministic (A005): no RNG. The same term sits
  at a *different* bpm under a different metre / note-density context, so the
  mapping is term x context -> bpm, never a flat term->bpm table.
- ``engraved_tempo_marking`` -- the string an engraver prints. When a term is
  present it is the WORD, optionally with a metronome mark
  ``"Andante (quarter = 96)"`` -- term and number together, never the number
  alone. When the term is ``None`` (an unmarked urtext invention) it returns
  ``None`` and the engraver prints no tempo marking at all.

``tempo_term is None`` is first-class: an unmarked piece still gets a playable
bpm (the historical default), but no word is fabricated for the page.
"""

import math

from common.constants import DEFAULT_TEMPO_BPM, VALID_TEMPO_TERMS
from theory.tempo_notation import metronome_per_minute, metronome_unit

# Base quarter-note bpm for each Italian tempo term: the term's "home" speed
# at the reference context (a simple-quadruple metre with a moderate note
# density). The context adjustments below move the realised bpm off this base,
# so two pieces sharing a term but differing in metre/density do NOT land on
# the same number (that is the flat-table failure the finding rejects). Values
# sit at the centre of the conventional Affektenlehre band for each word.
_TERM_BASE_BPM: dict[str, int] = {
    "Grave":      36,
    "Largo":      48,
    "Larghetto":  58,
    "Adagio":     68,
    "Andante":    84,
    "Maestoso":   88,
    "Moderato":  104,
    "Allegretto": 116,
    "Allegro":   132,
    "Vivace":    160,
    "Presto":    184,
}

# The term's base bpm is quoted at a REFERENCE surface density: a bar of ~6 prevailing notes
# (an eighth-ish running line in a simple metre). The realised bpm scales off that base with the
# piece's ACTUAL prevailing note value -- its `base_subdivision` grain, scaled by the bar's
# whole-note fraction -- NOT the affect's generic character density. That generic density was the
# #0065 bug this corrects: it read the affect's [4,7] for every genre, so a running-sixteenth
# Allegro invention (~16 notes/bar) inherited a quarter-motion Allegro's bpm (134) and sounded
# frantic. Now a DENSER surface reads faster at the same notated beat, so the beat is taken slower
# to keep the surface articulable, and a sparser one faster.
_REFERENCE_NPB: float = 6.0

# The density pull is MULTIPLICATIVE off the term's base and GENTLE -- sqrt(reference / npb) -- so
# a term keeps its identity through the scaling (a dense bar shades a bpm, it does not cross into
# the next word). sqrt, not linear, and unclamped, because the honest range is wide: the same
# Allegro is quarter=132 over a quarter-motion bar and ~81 over a sixteenth-motion one, which the
# old +/-16 clamp could not span. The metre lives in `npb` (base_subdivision x num/den), so a
# separate compound-metre shift would double-count and is gone.

# Floor/ceiling so a derived bpm is always a playable, MIDI-valid quarter-note pulse.
_MIN_DERIVED_BPM: int = 20
_MAX_DERIVED_BPM: int = 240

# Alla breve (a /2 metre) is CUT TIME -- felt in fast half-note beats -- so a slow half-note beat
# defeats the notation. The per-bar density derivation can leave the QUARTER looking moderate while
# the HALF drags: a 2/2 Zaertlichkeit derives quarter=51, i.e. half=25/min, a dirge (operator ear
# 2026-08-19, which set it to ~quarter=64, half=32). Floor the half-note beat for /2 metres ONLY,
# so a slow TERM in a /4 metre (a 4/4 Grave) keeps its slow beat -- there the drag is the term's
# intent, not an artefact of a long beat. Operator-eartuned, like the term base values above.
_ALLA_BREVE_MIN_HALF_BPM: int = 32
_QUARTERS_PER_HALF: int = 2

# Metronome beat-unit names. The beat unit and its rate DEPEND ON THE METRE
# (notation_output.md section 10.4, fixing the inherited #0065 bug): a simple
# metre beats in quarters, a compound /8 metre in DOTTED quarters (at 2/3 of
# the quarter rate), an alla breve /2 metre in halves. Hard-coding the
# quarter printed "quarter = N" on every 6/8 piece -- wrong for every
# compound-metre piece. The unit/rate arithmetic is theory.tempo_notation
# (one authority shared with the notation writers, A007); the display string
# spells the unit as a WORD (L019 ASCII; the note-glyph rendering belongs to
# the notation backends, which build real metronome elements, not text).
_UNIT_NAMES: dict[tuple[str, int], str] = {
    ("quarter", 0): "quarter",
    ("quarter", 1): "dotted quarter",
    ("half", 0): "half",
}


def _beat_unit_name(metre: tuple[int, int] | None) -> str:
    """The metronome beat-unit word for *metre* (None = the quarter)."""
    if metre is None:
        return _UNIT_NAMES[("quarter", 0)]
    return _UNIT_NAMES[metronome_unit(metre)]


def _prevailing_notes_per_bar(base_subdivision: int, metre: tuple[int, int]) -> float:
    """The piece's PREVAILING notes per bar: its grain (`base_subdivision`, notes per whole note)
    times the bar's whole-note fraction. Sixteenths in 4/4 -> 16, in 3/4 -> 12, in 6/8 -> 12.

    This is the surface's fastest running value -- what limits how fast the beat can be taken and
    stay articulable -- read from the GENRE grain, not the affect's generic character density."""
    num, den = metre
    return base_subdivision * num / den


def derive_tempo_bpm(
    tempo_term: str | None,
    metre: tuple[int, int],
    base_subdivision: int,
) -> int:
    """Realised quarter-note bpm for a tempo term in its metre/surface-density context.

    Pure and deterministic (A005): no RNG, no I/O. ``tempo_term is None`` (an unmarked piece)
    yields the historical default bpm so the piece still plays. A present term rides its base bpm
    scaled by the piece's PREVAILING note value (`base_subdivision`): sqrt(reference / npb), so the
    SAME term lands slower over a denser surface (the finding's anti-flat-table requirement) --
    Allegro is quarter=132 over a quarter-motion bar and ~81 over a running-sixteenth invention."""
    assert isinstance(metre, tuple) and len(metre) == 2, (
        f"metre must be a (numerator, denominator) tuple, got {metre!r}"
    )
    assert isinstance(base_subdivision, int) and base_subdivision > 0, (
        f"base_subdivision must be a positive int (the genre grain), got {base_subdivision!r}"
    )
    if tempo_term is None:
        return DEFAULT_TEMPO_BPM
    assert tempo_term in _TERM_BASE_BPM, (
        f"tempo_term {tempo_term!r} has no base bpm; it must be one of "
        f"{sorted(_TERM_BASE_BPM)} -- add it to _TERM_BASE_BPM or fix the "
        f"affect's tempo_term"
    )
    base: int = _TERM_BASE_BPM[tempo_term]
    npb: float = _prevailing_notes_per_bar(base_subdivision, metre)
    assert npb > 0, f"prevailing notes-per-bar must be positive, got {npb} for metre {metre!r}"
    bpm: int = round(base * math.sqrt(_REFERENCE_NPB / npb))
    if metre[1] == 2:                       # alla breve: floor the half-note beat (see above)
        bpm = max(bpm, _ALLA_BREVE_MIN_HALF_BPM * _QUARTERS_PER_HALF)
    if bpm < _MIN_DERIVED_BPM:
        return _MIN_DERIVED_BPM
    if bpm > _MAX_DERIVED_BPM:
        return _MAX_DERIVED_BPM
    return bpm


def engraved_tempo_marking(
    tempo_term: str | None,
    tempo_bpm: int,
    metronome: bool = False,
    metre: tuple[int, int] | None = None,
) -> str | None:
    """The tempo marking an engraver prints, or ``None`` for no marking.

    ``None`` term -> ``None`` (an unmarked urtext invention: the page carries
    NO tempo word; a fabricated ``Allegro`` would be less authentic than
    nothing). A present term -> the WORD, and with ``metronome`` the word plus
    a metronome mark ``"Andante (quarter = 96)"``: term and number side by
    side, never the number alone (the finding's display contract). The beat
    unit follows the METRE (notation_output.md section 10.4): dotted quarter
    for a compound /8 metre, half for /2; ``metre=None`` keeps the quarter."""
    if tempo_term is None:
        return None
    assert tempo_term in VALID_TEMPO_TERMS, (
        f"tempo_term {tempo_term!r} not in VALID_TEMPO_TERMS "
        f"{sorted(VALID_TEMPO_TERMS)}"
    )
    if not metronome:
        return tempo_term
    assert tempo_bpm > 0, (
        f"a metronome mark needs a positive bpm, got {tempo_bpm}"
    )
    shown: int = (
        tempo_bpm if metre is None else metronome_per_minute(metre, tempo_bpm)
    )
    return f"{tempo_term} ({_beat_unit_name(metre)} = {shown})"
