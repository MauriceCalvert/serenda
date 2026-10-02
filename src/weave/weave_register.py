# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""The register adapter: a resolved ``Scoring`` -> the weave's per-part (compass, band, centre).

The weave is a register CONSUMER (design nvoice_weave_realizer, weave_realizer_wiring S4.1): it
reads register as the per-part dicts on ``WeaveComplex`` (``compass``/``bands``/``centres``; the
``apex`` added by the weaver). This module is the one seam that fills them from the resolved
consort ``Scoring`` -- for the sinfonia, the stepped wind trio's instrument compasses, NOT a
register authority (``src/weave/*`` imports neither ``arc_planner`` nor ``RegisterFrame``) -- and
``complex_from_scoring`` resolves the parts' vertical order (``weave_parts``) onto
``WeaveComplex.parts``, which every side and stretto read takes.

The accessor is a per-bar ``window(scoring, voice, bar)`` so a future per-bar ``RegisterFrame``
(register_authority.md S4.4 render contract) drops in by editing this one function: today the
register is a fixed instrument compass, constant per bar; a frame would vary it by ``bar``.
"""
from common.domain import GeneratedSubjectPair, Scoring
from weave.weave_complex import Band, WeaveComplex, from_pair
from weave.weave_parts import WeaveParts, weave_parts
from weave.weave_veto import weave_veto


def window(*, scoring: Scoring, voice: int, bar: int) -> tuple[Band, Band, int]:
    """The ``(compass, band, centre)`` for ``voice`` at ``bar``. ``compass`` is the hard sounding
    range the gate reads; ``band`` the soft planning window the seat search honours; ``centre`` the
    seating target -- the planning-band midpoint, which is the instrument's tessitura median when
    one is declared (``planning_low/high`` already collapse to it). Constant per bar today (the
    wind trio's register is a fixed instrument compass); ``bar`` is accepted now so a per-bar
    ``RegisterFrame`` needs no new signature."""
    assert bar >= 0, f"bar is 0-based non-negative, got {bar}"
    compass: Band = scoring.voice_compass()[voice]
    band: Band = scoring.voice_planning_band()[voice]
    centre: int = (band[0] + band[1]) // 2
    return compass, band, centre


def register_dicts(
    *, scoring: Scoring, voices: tuple[int, ...],
) -> tuple[dict[int, Band], dict[int, Band], dict[int, int]]:
    """The bar-0 snapshot of ``window`` over ``voices`` as the three dicts ``from_pair`` takes.
    The voices are PART indices; which is on top is ``weave_parts``'s."""
    compass: dict[int, Band] = {}
    bands: dict[int, Band] = {}
    centres: dict[int, int] = {}
    for voice in voices:
        compass[voice], bands[voice], centres[voice] = window(scoring=scoring, voice=voice, bar=0)
    return compass, bands, centres


def planned_apex(*, cx: WeaveComplex, register_apex: dict[int, int]) -> dict[int, int]:
    """The per-voice register apex clamped to the compass ceiling -- the top note the dramaturgic
    arch reaches in each voice, never above what the instrument can sound. The seat honours it
    (``weave_place.seat_to_apex``) and the perforation check reads it (``weave_register_check``); the
    two share this one definition so they never drift."""
    return {v: min(register_apex[v], cx.compass[v][1]) for v in range(len(cx.lines))}


def complex_from_scoring(*, pair: GeneratedSubjectPair, scoring: Scoring) -> WeaveComplex:
    """Build the ``WeaveComplex`` for a cs2-bearing triple ``pair`` (design S8 dep-a) seated in
    ``scoring``'s consort register (S4.1 adapter). The voices are the scoring's parts;
    ``weave_parts`` places them top to bottom (``WeaveComplex.parts``)."""
    voices: tuple[int, ...] = tuple(sorted(scoring.assignments))
    compass, bands, centres = register_dicts(scoring=scoring, voices=voices)
    parts: WeaveParts = weave_parts(scoring)
    return from_pair(pair=pair, compass=compass, bands=bands, centres=centres, parts=parts,
                     veto=weave_veto(scoring))
