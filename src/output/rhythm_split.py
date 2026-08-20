"""Beat-revealing duration splitting (notation_output.md S7).

Notated values, ties, and beams must SHOW the beat. A sound is split at every
beat boundary it crosses -- except the handful of spans engraving convention
keeps whole (the metre-keyed tables below, A003 rules-as-data): the whole-bar
note, the half-bar values of 4/4, the dotted half from beat 1, and the
ATTACKED syncopated half (an attack may syncopate; a tied continuation never
hides the mid-bar -- the spec's own worked example splits it). Each split
piece is a single engravable symbol (type + dots); a piece that is not is
split greedily within its beat.

Rests are stricter: no syncopated spans, and dotted rests only in compound
metres (simple-metre urtext splits a dotted span into plain rests).

This is deliberately NOT `theory.metre.split_to_valid`: that helper serves
the composition grid (VALID_DURATIONS, no whole/dotted-half symbols) and
falls back to the NEAREST duration on failure -- a quantisation this layer
must never perform (D008). Here every split is exact or asserts.
"""

from fractions import Fraction

# Engravable symbols, value -> (MusicXML type name, dots), largest first.
SYMBOLS: tuple[tuple[Fraction, str, int], ...] = (
    (Fraction(3, 2), "whole", 1),
    (Fraction(1, 1), "whole", 0),
    (Fraction(3, 4), "half", 1),
    (Fraction(1, 2), "half", 0),
    (Fraction(3, 8), "quarter", 1),
    (Fraction(1, 4), "quarter", 0),
    (Fraction(3, 16), "eighth", 1),
    (Fraction(1, 8), "eighth", 0),
    (Fraction(3, 32), "16th", 1),
    (Fraction(1, 16), "16th", 0),
    (Fraction(1, 32), "32nd", 0),
)

# Beam flag count per symbol type (0 = unbeamable).
FLAGS: dict[str, int] = {
    "whole": 0, "half": 0, "quarter": 0, "eighth": 1, "16th": 2, "32nd": 3,
}

# Multi-beat spans a NOTE may keep whole, per metre: (offset-in-bar, duration).
# "Attacked" spans are legal only on an attack (deliberate syncopation), never
# on a tied continuation. The whole-bar span is always allowed where the bar
# length is itself a symbol.
_NOTE_SPANS: dict[tuple[int, int], frozenset[tuple[Fraction, Fraction]]] = {
    (4, 4): frozenset({
        (Fraction(0), Fraction(3, 4)), (Fraction(0), Fraction(1, 2)),
        (Fraction(1, 2), Fraction(1, 2)),
    }),
    (3, 4): frozenset({(Fraction(0), Fraction(1, 2))}),
    # 3/2 is 3/4's metric type with the beat doubled (half-note beat), so its
    # rows are 3/4's scaled by two: a whole note on beats 1-2, and the attacked
    # syncopation from beat 2 to the barline.
    (3, 2): frozenset({(Fraction(0), Fraction(1))}),
    (2, 2): frozenset({(Fraction(0), Fraction(3, 4))}),
    (2, 4): frozenset(),
    # 3/8 is one dotted-quarter beat to the bar (is_compound), so no note spans
    # multiple beats within it; the whole-bar dotted quarter is the always-allowed
    # whole-bar symbol. A seed-drawn prelude metre (prelude_arch draws it).
    (3, 8): frozenset(),
    (6, 8): frozenset(),
    (9, 8): frozenset(),
    (12, 8): frozenset(),
}
_NOTE_SPANS_ATTACKED: dict[tuple[int, int], frozenset[tuple[Fraction, Fraction]]] = {
    (4, 4): frozenset({(Fraction(1, 4), Fraction(1, 2))}),
    (3, 4): frozenset({(Fraction(1, 4), Fraction(1, 2))}),
    (3, 2): frozenset({(Fraction(1, 2), Fraction(1))}),
    (2, 2): frozenset({(Fraction(1, 4), Fraction(1, 2))}),
}

# Multi-beat spans a REST may keep whole (half-bar rests in simple duple /
# quadruple metres only; triple-metre rests split per beat).
_REST_SPANS: dict[tuple[int, int], frozenset[tuple[Fraction, Fraction]]] = {
    (4, 4): frozenset({
        (Fraction(0), Fraction(1, 2)), (Fraction(1, 2), Fraction(1, 2)),
    }),
    (2, 2): frozenset({
        (Fraction(0), Fraction(1, 2)), (Fraction(1, 2), Fraction(1, 2)),
    }),
}


def is_compound(metre: tuple[int, int]) -> bool:
    """Compound metre: /8 with a numerator divisible by three."""
    return metre[1] == 8 and metre[0] % 3 == 0


def beat_length(metre: tuple[int, int]) -> Fraction:
    """The beat in whole-note units: 1/denominator; dotted quarter compound."""
    assert metre in _NOTE_SPANS, (
        f"metre {metre} has no beat-split table -- add it to "
        f"rhythm_split._NOTE_SPANS (A003)"
    )
    if is_compound(metre):
        return Fraction(3, 8)
    return Fraction(1, metre[1])


def symbol_for(duration: Fraction) -> tuple[str, int]:
    """(type, dots) of a single engravable symbol; asserts it is one."""
    for value, name, dots in SYMBOLS:
        if value == duration:
            return name, dots
    assert False, (
        f"duration {duration} is not a single engravable symbol -- split it "
        f"with split_symbols/split_span before emission"
    )


def split_symbols(duration: Fraction, *, dotted_ok: bool = True) -> list[Fraction]:
    """Greedy largest-first exact split into symbol values (never quantises)."""
    assert duration > 0, f"cannot split non-positive duration {duration}"
    out: list[Fraction] = []
    left: Fraction = duration
    while left > 0:
        fit: Fraction | None = next(
            (v for v, _n, dots in SYMBOLS if v <= left and (dotted_ok or dots == 0)),
            None,
        )
        assert fit is not None, (
            f"duration {duration} is not a sum of engravable symbols -- the "
            f"composed surface left the 1/32 grid (upstream fault)"
        )
        out.append(fit)
        left -= fit
    return out


def split_span(
    *,
    offset_in_bar: Fraction,
    duration: Fraction,
    metre: tuple[int, int],
    attacked: bool,
    is_rest: bool,
) -> list[Fraction]:
    """Beat-revealing split of one within-bar span into symbol values.

    The caller has already split at barlines (bar_geometry); this never
    crosses one. Pure, exact, deterministic."""
    bar: Fraction = Fraction(metre[0], metre[1])
    assert Fraction(0) <= offset_in_bar < bar and offset_in_bar + duration <= bar, (
        f"span (offset {offset_in_bar}, duration {duration}) leaves the "
        f"{metre[0]}/{metre[1]} bar -- split at barlines first"
    )
    dotted_ok: bool = not is_rest or is_compound(metre)
    # Resolved BEFORE the span tables are read: beat_length carries the named
    # refusal for a metre with no table, and indexing _NOTE_SPANS first would
    # raise a bare KeyError past it (A003).
    beat: Fraction = beat_length(metre)
    spans: frozenset[tuple[Fraction, Fraction]]
    if is_rest:
        spans = _REST_SPANS.get(metre, frozenset())
    else:
        spans = _NOTE_SPANS[metre] | (
            _NOTE_SPANS_ATTACKED.get(metre, frozenset()) if attacked else frozenset()
        )
    if offset_in_bar == 0 and duration == bar and duration in {v for v, _n, _d in SYMBOLS}:
        return [duration]  # the whole-bar value is always a single symbol
    if (offset_in_bar, duration) in spans:
        return [duration]
    cell_end: Fraction = (offset_in_bar // beat + 1) * beat
    if offset_in_bar + duration <= cell_end:
        return split_symbols(duration, dotted_ok=dotted_ok)
    head: Fraction = cell_end - offset_in_bar
    return split_symbols(head, dotted_ok=dotted_ok) + split_span(
        offset_in_bar=cell_end, duration=duration - head, metre=metre,
        attacked=False, is_rest=is_rest,
    )
