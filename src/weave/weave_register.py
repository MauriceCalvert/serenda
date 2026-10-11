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
from common.constants_formation import HOME_KINDS_DRAWN
from common.domain import GeneratedSubjectPair, Scoring
from common.domain_part_homes import PartHomes
from weave.weave_complex import Band, WeaveComplex, from_pair
from weave.weave_parts import WeaveParts, weave_parts
from weave.weave_veto import weave_veto


def window(*, scoring: Scoring, voice: int, bar: int, homes: PartHomes | None) -> tuple[Band, Band, int]:
    """The ``(compass, band, centre)`` for ``voice`` at ``bar``. ``compass`` is the hard sounding
    range the gate reads; ``band`` the soft planning window the seat search honours; ``centre`` the
    seating target -- the part's DRAWN home where its formation home kind is drawn (``bound`` /
    ``mined``: ``homes``, drawn once per piece by ``planner.part_home_draw``, T1d.1), else the
    planning-band midpoint, which is the instrument's tessitura median when one is declared
    (``planning_low/high`` already collapse to it; ``band_centre`` restates it). A drawn-kind part
    with no ``homes`` is refused: the midpoint never stands in for a drawn home. Constant per bar
    today; ``bar`` is accepted now so a per-bar ``RegisterFrame`` needs no new signature."""
    assert bar >= 0, f"bar is 0-based non-negative, got {bar}"
    compass: Band = scoring.voice_compass()[voice]
    band: Band = scoring.voice_planning_band()[voice]
    formation = scoring.formation
    if formation is None or formation.parts[voice].home.kind not in HOME_KINDS_DRAWN:
        return compass, band, (band[0] + band[1]) // 2
    assert homes is not None, (
        f"formation {formation.name!r} part {voice} draws its home ({formation.parts[voice].home.kind}); "
        f"the weave window needs the piece's PartHomes (planner.part_home_draw), never the band midpoint")
    return compass, band, homes.centre(voice)


def register_dicts(
    *, scoring: Scoring, voices: tuple[int, ...], homes: PartHomes | None,
) -> tuple[dict[int, Band], dict[int, Band], dict[int, int]]:
    """The bar-0 snapshot of ``window`` over ``voices`` as the three dicts ``from_pair`` takes.
    The voices are PART indices; which is on top is ``weave_parts``'s."""
    compass: dict[int, Band] = {}
    bands: dict[int, Band] = {}
    centres: dict[int, int] = {}
    for voice in voices:
        compass[voice], bands[voice], centres[voice] = window(scoring=scoring, voice=voice, bar=0, homes=homes)
    return compass, bands, centres


def planned_apex(*, cx: WeaveComplex, register_apex: dict[int, int]) -> dict[int, int]:
    """The per-voice register apex clamped to the compass ceiling -- the top note the dramaturgic
    arch reaches in each voice, never above what the instrument can sound -- and, for a part whose formation states
    `apex_above`, never above its drawn home plus that (``WeaveComplex.home_apex``, fugue4 W-3). The seat honours it
    (``weave_place.seat_to_apex``) and the perforation check reads it (``weave_register_check``); the
    two share this one definition so they never drift."""
    return {v: min(register_apex[v], cx.compass[v][1], cx.home_apex.get(v, cx.compass[v][1]))
            for v in cx.parts.order}


def complex_from_scoring(
    *, pair: GeneratedSubjectPair, scoring: Scoring, homes: PartHomes | None,
) -> WeaveComplex:
    """Build the ``WeaveComplex`` for a cs2-bearing triple ``pair`` (design S8 dep-a) seated in
    ``scoring``'s consort register (S4.1 adapter) and the piece's drawn ``homes``. The voices are the
    scoring's parts; ``weave_parts`` places them top to bottom (``WeaveComplex.parts``)."""
    voices: tuple[int, ...] = tuple(sorted(scoring.assignments))
    compass, bands, centres = register_dicts(scoring=scoring, voices=voices, homes=homes)
    parts: WeaveParts = weave_parts(scoring)
    paced = {} if scoring.formation is None else {
        i: p.pace for i, p in enumerate(scoring.formation.parts) if p.pace is not None and i in voices}
    # A part's home apex (fugue4 W-3): its drawn home -- the centre `window` read -- plus its `apex_above`.
    home_apex = {} if scoring.formation is None else {
        i: centres[i] + p.apex_above for i, p in enumerate(scoring.formation.parts)
        if p.apex_above is not None and i in voices}
    windows = {} if homes is None else {h.part: h.window for h in homes.homes if h.part in voices}
    return from_pair(pair=pair, compass=compass, bands=bands, centres=centres, parts=parts,
                     veto=weave_veto(scoring), pace=paced, home_apex=home_apex, home_windows=windows)
