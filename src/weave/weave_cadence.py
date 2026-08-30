# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""Cadence: the clausula that makes the piece ARRIVE (design nvoice_weave_realizer, Step 2).

A perfect authentic close in the home key: a dominant bar (5-7-2, the leading tone raised by ficta
in minor -- a musical choice, not a checker repair) resolving to a tonic bar (7^->1^ up a step,
2^->3^, bass 5^->1^). Authored as clausula tones and validated by the same full-surface gate; the
piece stops mid-figure without it (the LOOP failure), so every itinerary ends here.
"""
from fractions import Fraction

from weave.weave_complex import WeaveComplex
from weave.weave_line import WeaveLine
from weave.weave_note import Placed
from weave.weave_place import realize_line, seat_octave_for

# (register position, dominant-bar degree, tonic-bar degree): treble 7^->1^ (the leading tone
# resolving up), inner 2^->3^, bass 5^->1^ -- a textbook three-voice authentic clausula.
_CLAUSULA: tuple[tuple[int, int, int], ...] = ((0, 7, 1), (1, 2, 3), (2, 5, 1))
_LEADING_TONE_DEGREE: int = 7


def cadence_notes(
    *, cx: WeaveComplex, onset: Fraction, level: int = 0, bar: Fraction | None = None,
) -> list[Placed]:
    """A two-bar V-i authentic cadence at ``onset``, tonicising the degree ``level`` steps above
    the home tonic (``level`` 0 = the home cadence; +2 = a cadence in the mediant / III). The home
    minor cadence raises its leading tone by ficta (a musical choice); a secondary cadence is
    realised diatonically (the gate confirms it). Each tone is seated to its position's centre."""
    span: Fraction = bar if bar is not None else Fraction(cx.metre[0], cx.metre[1])
    minor: bool = cx.key.endswith("m")
    out: list[Placed] = []
    for voice, dom_deg, ton_deg in _CLAUSULA:
        for phase, (deg, at) in enumerate(((dom_deg, onset), (ton_deg, onset + span))):
            line = WeaveLine((deg,), (span,), (0,), "clausula")
            seat: int = seat_octave_for(
                line=line, key=cx.key, level=level, band=cx.bands[voice], centre=cx.centres[voice])
            raise_lt: bool = minor and level == 0 and phase == 0 and deg == _LEADING_TONE_DEGREE
            out += realize_line(
                line=line, key=cx.key, seat_octave=seat, level=level, voice=voice, onset=at,
                role="clausula", prov=f"cad{level:+d}.{'V' if phase == 0 else 'i'}",
                ficta={0: 1} if raise_lt else None)
    return out
