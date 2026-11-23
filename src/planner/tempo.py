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

from common.constants import DEFAULT_TEMPO_BPM
from planner.tempo_terms import TempoTerms, load_tempo_terms, tempo_term_names
from theory.tempo_notation import felt_beat_length, metronome_per_minute, metronome_unit

# Each tempo WORD's speed, the reference density it is quoted at and the alla-breve half-beat floor
# are ear-set musical data: data/rhetoric/tempo_terms.yaml (planner.tempo_terms), which carries each
# value's history. A word's value is its quarter-note bpm at that reference density -- the context
# below moves the realised bpm off it, so two pieces sharing a word but differing in metre/density do
# NOT land on the same number (the flat-table failure the finding rejects). The density read is the
# piece's ACTUAL prevailing note value (its `base_subdivision` grain over the counted span), NOT the
# affect's generic character density -- that was the #0065 bug: a running-sixteenth Allegro invention
# inherited a quarter-motion Allegro's bpm (134) and sounded frantic. A DENSER surface takes the beat
# slower, to keep the surface articulable, and a sparser one faster.

# The density pull is MULTIPLICATIVE off the term's base and GENTLE -- sqrt(reference / npb) -- so
# a term keeps its identity through the scaling (a dense bar shades a bpm, it does not cross into
# the next word). sqrt, not linear, and unclamped, because the honest range is wide: the same
# Allegro is quarter=132 over a quarter-motion bar and ~81 over a sixteenth-motion one, which the
# old +/-16 clamp could not span. The metre lives in `npb` (base_subdivision x the span counted), so
# a separate compound-metre shift would double-count and is gone.

# The span the density is counted over. A simple metre counts its whole BAR (ear-approved: 4/4 Andante
# 16ths at quarter=51, 3/4 at 59, 2/4 at 73). A COMPOUND /8 metre counts ONE dotted-quarter BEAT: its
# bar is a row of those beats, and counting the whole bar slowed every beat as the bar gained beats --
# Andante 16ths beat dotted-quarter=56 in 3/8, 40 in 6/8, 32 in 9/8, 28 in 12/8. The operator heard the
# 6/8 and 9/8 as "half speed" against the 4/4 (2026-09-17, flac renders). Counted per beat, every
# compound metre takes the one-beat 3/8's ear-approved pace (2026-08-25: Andante quarter=84, dotted
# quarter=56, "brisk"), which is the 4/4 Andante's felt beat (quarter=51) in a dotted unit. 3/8 and
# every simple metre are unchanged.


# Floor/ceiling so a derived bpm is always a playable, MIDI-valid quarter-note pulse.
_MIN_DERIVED_BPM: int = 20
_MAX_DERIVED_BPM: int = 240

# Alla breve (a /2 metre) is CUT TIME -- felt in fast half-note beats -- so a slow half-note beat
# defeats the notation, and the per-bar density derivation can leave the HALF dragging. The half beat
# is floored for /2 metres ONLY (the ear-set floor and why it is proportional below its word: the data
# file's `alla_breve_floor`), so a slow word in a /4 metre (a 4/4 Grave) keeps its slow beat -- there
# the drag is the word's intent, not an artefact of a long beat.
_QUARTERS_PER_HALF: int = 2
# A quarter note's length in whole notes -- the span a SIMPLE metre's density is counted
# over since 2026-09-21 (#0486). The bar it replaced was notation, not time.
_QUARTER_WHOLE: float = 0.25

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
    ("eighth", 1): "dotted eighth",
    ("half", 0): "half",
}


def _beat_unit_name(metre: tuple[int, int] | None) -> str:
    """The metronome beat-unit word for *metre* (None = the quarter)."""
    if metre is None:
        return _UNIT_NAMES[("quarter", 0)]
    return _UNIT_NAMES[metronome_unit(metre)]


def _counted_density(
    base_subdivision: int, metre: tuple[int, int],
) -> tuple[float, float]:
    """`(notes counted, the reference they are quoted against)` for this metre's own span.

    The surface's fastest running value -- what limits how fast the beat can be taken and stay
    articulable -- read from the GENRE grain (`base_subdivision`, notes per whole note), not from
    the affect's generic character density. Two spans, each with its own reference, because a
    density is meaningless apart from the span it was counted over:

    * a SIMPLE metre counts per QUARTER NOTE -- sixteenths give 4.0 in 4/4, 3/4, 2/4 and 2/2 alike;
    * a COMPOUND /8 metre counts per DOTTED-QUARTER BEAT, unchanged -- sixteenths give 6.0.

    THE SIMPLE SPAN WAS THE WHOLE BAR UNTIL 2026-09-21 (operator ruling, #0486), and a bar is a unit
    of NOTATION, not of time. The same running-sixteenth surface counted 16 in 4/4, 12 in 3/4 and 8
    in 2/4, so the engine read a LONG bar as a DENSE one and slowed it: identical music played up to
    41% apart purely by where the barlines fell. The operator heard it unprompted on three cello
    preludes -- 3/4 at 59 *"tempo is perfect"*, 4/4 at 51 *"awfully plodding ... simply because the
    tempo is slower"*.

    THE COMPOUND SPAN IS DELIBERATELY UNTOUCHED, and that is the narrow half of the ruling. Counting
    per quarter EVERYWHERE was considered and REFUSED: it takes a 6/8 Andante of sixteenths to
    dotted-quarter 39, and the operator rejected 40 as *"half speed"* on 2026-09-17 while approving
    *"brisk"* at 56 on 2026-08-25. Compound was already fixed, by his ear, before this finding
    existed; the bug was only ever in the simple metres, and so is the fix. Do not unify the two
    references -- `tests/tempo_term_test.py` rejects it."""
    table: TempoTerms = load_tempo_terms()
    if metronome_unit(metre)[1]:
        return base_subdivision * float(felt_beat_length(metre)), table.reference_notes_per_compound_beat
    return base_subdivision * _QUARTER_WHOLE, table.reference_notes_per_quarter


def derive_tempo_bpm(
    tempo_term: str | None,
    metre: tuple[int, int],
    base_subdivision: int,
) -> int:
    """Realised quarter-note bpm for a tempo term in its metre/surface-density context.

    Deterministic (A005): no RNG; the tempo-word table is data, read once. ``tempo_term is None`` (an unmarked piece)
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
    table: TempoTerms = load_tempo_terms()
    assert tempo_term in tempo_term_names(), (
        f"tempo_term {tempo_term!r} has no speed; it must be one of {sorted(tempo_term_names())} -- "
        f"add it to data/rhetoric/tempo_terms.yaml or fix the affect's tempo_term"
    )
    base: int = table.bpm(tempo_term)
    counted, reference = _counted_density(base_subdivision, metre)
    assert counted > 0, f"counted density must be positive, got {counted} for metre {metre!r}"
    _, dots = metronome_unit(metre)
    beat_ratio = float(felt_beat_length(metre) / felt_beat_length((6, 8))) if dots else 1.0
    bpm: int = round(base * math.sqrt(reference / counted) * beat_ratio)
    if metre[1] == 2:                       # alla breve: floor the half-note beat (see above)
        ear_base: int = table.bpm(table.alla_breve_term)
        bpm = max(bpm, round(
            table.alla_breve_half_bpm * _QUARTERS_PER_HALF * min(base, ear_base) / ear_base))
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
    assert tempo_term in tempo_term_names(), (
        f"tempo_term {tempo_term!r} is not a tempo word of data/rhetoric/tempo_terms.yaml "
        f"{sorted(tempo_term_names())}"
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
