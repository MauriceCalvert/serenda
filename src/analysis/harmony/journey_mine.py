"""The HARMONIC JOURNEY vocabulary of a prelude -- the pure core.

Feeds the "planned harmonic journey" spine (`docs/Tier3_Design/harmonic_journey_spine.md`
S6.1/S6.2): the itinerary the planner will compose from, mined -- not sampled -- out of the
prelude slice of `canonical.db`. Two itineraries per prelude, aggregated into a vocabulary:

  (a) the KEY-AREA itinerary -- the ordered tonicized key areas (`tKeyArea`) rendered as
      HOME-RELATIVE roman tokens ("I", "V", "vi", "bVII"...), consecutive duplicates
      run-length-collapsed with the bars summed. The home key is the FIRST key area (the
      opening tonic); every token is that area's degree in the home key, cased by the area's
      OWN mode so a relative minor reads "vi" not "VI".

  (b) the FUNCTIONAL-STATION itinerary -- the ordered run-length-encoding of `tHarmony.function`
      (tonic / predominant / dominant / tonicisation / other), the whole-note `span` summed per
      run, and the home-key... no: the LOCAL-key degree of the root that OPENS each run, so a
      "dominant" station can be verified to sit on degree 5.

This module is pure over tuples the thin DB reader (`tools/research/mine_prelude_journey.py`) has already
pulled; it imports only the corpus's own pitch functions (`decorate_music.degree`/`name_to_pc`),
never a hand-rolled `(root - tonic) % 12` -- that folds the chromatic degrees onto their diatonic
neighbours and is the exact mistake `mine_chord_quality.py` documents at length.

The corpus traps this mine steps around:

  * `tKeyArea.key` / `tHarmony.local_key` spell the key in FULL ("F minor", ASCII-sharp "A#
    major"), never the internal `Fm` convention, so the split is on the LAST space and the mode
    is taken verbatim. Testing for a trailing "m" would label every movement major.
  * `function` is a CLOSED set of five; an unknown value is refused, never pooled into "other".
  * the key-area SHAPE is the run-length-collapsed token sequence, not the raw `tKeyArea` rows:
    a prelude that oscillates C-G-C-G scores one token per change, and two preludes with the same
    backbone must not be split apart by how many times the corpus happened to re-segment a dwell.
  * span/onset are whole-note, movement-relative; a "bar-proportion" is a fraction of total
    harmonic time and needs no metre -- the bar length is constant within a movement, so the
    fraction of whole-notes IS the fraction of bars.
"""
from __future__ import annotations

from corpus.tools.canonical.decorate_music import degree, name_to_pc

# The closed function set, in prolongational reading order. An unknown value is refused: the
# corpus and this mine must agree on the vocabulary, and a silent fold into "other" would hide a
# schema drift under the one bucket that means "none of the above".
STATIONS: tuple[str, ...] = ("tonic", "predominant", "dominant", "tonicisation", "other")

# Roman degree glyphs, index = degree-1. Case is applied by the area/chord's own mode.
_NUMERALS: tuple[str, ...] = ("I", "II", "III", "IV", "V", "VI", "VII")


def parse_key(*, key: str) -> tuple[int, str]:
    """`"A# major"` -> (10, "major"). Split on the LAST space: the mode is one word, the root
    may not be, and an assumption about the root is the one that breaks silently. External data,
    so both halves are checked."""
    assert " " in key, (
        f"key {key!r} is not '<root> <mode>'; tKeyArea/tHarmony spell the key in full "
        f"('F minor'), never the internal 'Fm' convention")
    root, _, mode = key.rpartition(" ")
    assert mode in ("major", "minor"), (
        f"key {key!r} has mode {mode!r}; expected major or minor")
    return (name_to_pc(root), mode)


def roman(*, root_pc: int, tonic_pc: int, tonic_mode: str, token_mode: str) -> str:
    """The home-relative roman token for a root: degree in the home key, cased by the AREA's own
    mode, chromatic inflection carried as a leading accidental.

    `tonic_mode` decides the diatonic frame (the degree numbers); `token_mode` decides the case,
    so a minor area on degree 6 of a major home reads "vi", a major dominant reads "V".
    """
    deg, inflection = degree(root_pc, tonic_pc, tonic_mode)
    glyph: str = _NUMERALS[deg - 1]
    if token_mode == "minor":
        glyph = glyph.lower()
    if inflection == 0:
        return glyph
    return f"{'#' if inflection > 0 else 'b'}{glyph}"


def _rle(*, tokens: list[str], weights: list[float]) -> list[tuple[str, float]]:
    """Run-length-collapse consecutive equal tokens, summing their weights. The shape of a
    journey is the sequence of CHANGES, not of segments."""
    assert len(tokens) == len(weights), "one weight per token"
    out: list[tuple[str, float]] = []
    for token, weight in zip(tokens, weights):
        if out and out[-1][0] == token:
            out[-1] = (token, out[-1][1] + weight)
        else:
            out.append((token, weight))
    return out


def key_area_itinerary(
    *, areas: list[tuple[int, int, str]],
) -> list[tuple[str, int]]:
    """The home-relative key-area itinerary: `[(token, bars), ...]`, consecutive duplicates
    collapsed.

    `areas` is `[(bar_lo, bar_hi, key), ...]` in bar order. The home key is the FIRST area (the
    opening tonic); every token is that area's degree in the home key, cased by the area's own
    mode. Bars per area = `bar_hi - bar_lo + 1`.
    """
    assert areas, "a movement with no key areas has no itinerary; the caller skips it"
    home_pc, home_mode = parse_key(key=areas[0][0 + 2])  # areas[0] = (lo, hi, key)
    tokens: list[str] = []
    bars: list[float] = []
    for bar_lo, bar_hi, key in areas:
        assert bar_hi >= bar_lo, (
            f"key area {key!r} has bar_hi {bar_hi} < bar_lo {bar_lo}")
        area_pc, area_mode = parse_key(key=key)
        tokens.append(roman(root_pc=area_pc, tonic_pc=home_pc,
                            tonic_mode=home_mode, token_mode=area_mode))
        bars.append(float(bar_hi - bar_lo + 1))
    return [(token, int(weight)) for token, weight in _rle(tokens=tokens, weights=bars)]


def backbone(*, itinerary: list[tuple[str, int]]) -> tuple[str, ...]:
    """The itinerary's excursion backbone: the token sequence with interior returns to "I"
    dropped, then re-collapsed. Preludes oscillate I-V-I-V-...; the backbone is what makes two
    preludes' journeys comparable as a SHAPE (which areas, in which order), independent of how
    many times the harmony touched home between excursions. Opening and closing "I" are kept."""
    tokens: list[str] = [token for token, _bars in itinerary]
    if not tokens:
        return ()
    kept: list[str] = [tokens[0]]
    for token in tokens[1:-1]:
        if token != "I":
            kept.append(token)
    if len(tokens) > 1:
        kept.append(tokens[-1])
    # Re-collapse: dropping interior I's can abut two equal excursion tokens.
    out: list[str] = []
    for token in kept:
        if not out or out[-1] != token:
            out.append(token)
    return tuple(out)


def station_itinerary(
    *, rows: list[tuple[float, float, str, int, str]],
) -> list[tuple[str, float, str]]:
    """The functional-station itinerary: `[(function, span, degree_token), ...]`, consecutive
    equal functions run-length-collapsed with `span` summed.

    `rows` is `[(onset, span, local_key, root_pc, function), ...]` in onset order. The degree
    token is the LOCAL-key degree of the root that OPENS the run (the chord that establishes the
    station), cased by the local mode -- so a "dominant" run can be read off as degree 5.
    """
    assert rows, "a movement with no harmony has no station itinerary; the caller skips it"
    out: list[tuple[str, float, str]] = []
    for onset, span, local_key, root_pc, function in rows:
        assert function in STATIONS, (
            f"function {function!r} at onset {onset} is outside the closed set {STATIONS}; "
            f"the corpus and this mine disagree about the vocabulary")
        assert span > 0, f"non-positive span {span} at onset {onset}"
        if out and out[-1][0] == function:
            prev_fn, prev_span, prev_deg = out[-1]
            out[-1] = (prev_fn, prev_span + float(span), prev_deg)
            continue
        local_pc, local_mode = parse_key(key=local_key)
        token: str = roman(root_pc=int(root_pc), tonic_pc=local_pc,
                           tonic_mode=local_mode, token_mode=local_mode)
        out.append((function, float(span), token))
    return out


def station_proportions(
    *, stations: list[tuple[str, float, str]],
) -> dict[str, float]:
    """The fraction of one movement's harmonic time (whole-note span) spent in each station-type.
    A fraction of total span is a bar-proportion: the bar length is constant within a movement.
    Every station in `STATIONS` is present, absent = 0.0."""
    assert stations, "no stations to proportion"
    total: float = sum(span for _fn, span, _deg in stations)
    assert total > 0, "a station itinerary with zero total span"
    acc: dict[str, float] = {station: 0.0 for station in STATIONS}
    for function, span, _deg in stations:
        acc[function] += span
    return {station: acc[station] / total for station in STATIONS}
