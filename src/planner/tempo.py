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

# The reference context the base bpm is quoted against. A piece whose metre /
# density matches this rides its term's base bpm exactly; departures from it
# scale the bpm (see derive_tempo_bpm). The reference denominator is the
# quarter (4); the reference density is the mid of a typical running figure.
_REFERENCE_METRE_DENOMINATOR: int = 4
_REFERENCE_NOTES_PER_BAR: int = 6

# Density pull: a denser bar (more notes per bar) reads faster at the same
# notated beat, so the engraved beat is taken a touch slower to keep the
# surface playable -- and a sparse bar a touch faster. A gentle linear pull
# around the reference density, clamped so it never inverts the term ladder.
_DENSITY_BPM_PER_NOTE: float = 2.5
_DENSITY_MAX_ABS_SHIFT: int = 16

# Compound-metre pull: an /8 metre notates the beat as a dotted value with a
# faster subdivision; at the same musical pace the quarter-note bpm reference
# rises. A /2 metre (alla breve) notates a slower-moving beat, lowering it.
# Keyed by metre denominator; absent denominators get no shift.
_METRE_DENOMINATOR_BPM_SHIFT: dict[int, int] = {
    2: -8,
    4:  0,
    8: +10,
}

# Floor/ceiling so a derived bpm is always a playable, MIDI-valid quarter-note
# pulse regardless of how the context adjustments stack.
_MIN_DERIVED_BPM: int = 20
_MAX_DERIVED_BPM: int = 240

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


def _density_shift(notes_per_bar_mid: int) -> int:
    """Signed bpm shift from note density, clamped to +/- the max abs shift.

    Denser than the reference -> negative (slower notated beat); sparser ->
    positive. Linear and deterministic."""
    raw: float = (
        _REFERENCE_NOTES_PER_BAR - notes_per_bar_mid
    ) * _DENSITY_BPM_PER_NOTE
    if raw > _DENSITY_MAX_ABS_SHIFT:
        return _DENSITY_MAX_ABS_SHIFT
    if raw < -_DENSITY_MAX_ABS_SHIFT:
        return -_DENSITY_MAX_ABS_SHIFT
    return int(round(raw))


def derive_tempo_bpm(
    tempo_term: str | None,
    metre: tuple[int, int],
    notes_per_bar: tuple[int, int],
) -> int:
    """Realised quarter-note bpm for a tempo term in its metre/density context.

    Pure and deterministic (A005): no RNG, no I/O. ``tempo_term is None`` (an
    unmarked piece) yields the historical default bpm so the piece still
    plays; a present term rides its base bpm shifted by the metre denominator
    and the note density, so the SAME term lands on a different bpm under a
    different context (the finding's anti-flat-table requirement)."""
    assert isinstance(metre, tuple) and len(metre) == 2, (
        f"metre must be a (numerator, denominator) tuple, got {metre!r}"
    )
    assert isinstance(notes_per_bar, tuple) and len(notes_per_bar) == 2, (
        f"notes_per_bar must be a (min, max) tuple, got {notes_per_bar!r}"
    )
    if tempo_term is None:
        return DEFAULT_TEMPO_BPM
    assert tempo_term in _TERM_BASE_BPM, (
        f"tempo_term {tempo_term!r} has no base bpm; it must be one of "
        f"{sorted(_TERM_BASE_BPM)} -- add it to _TERM_BASE_BPM or fix the "
        f"affect's tempo_term"
    )
    base: int = _TERM_BASE_BPM[tempo_term]
    denom_shift: int = _METRE_DENOMINATOR_BPM_SHIFT.get(int(metre[1]), 0)
    density_mid: int = (int(notes_per_bar[0]) + int(notes_per_bar[1])) // 2
    bpm: int = base + denom_shift + _density_shift(density_mid)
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
