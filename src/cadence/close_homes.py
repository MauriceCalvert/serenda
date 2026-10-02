"""Where a retrieved final's per-line close seats each part: its DRAWN home (O.1c, output/nvoice_parts/o/design.md).

Two parts on one instrument share one band (the organ's two manuals), so a close seated on the band's middle puts both
lines on middle C. A formation that draws homes says where each part lives; the close reads that.
"""
from common.constants_formation import HOME_KINDS_DRAWN
from common.domain import Scoring
from common.domain_part_homes import PartHomes


def close_home_centres(*, scoring: Scoring, homes: PartHomes) -> dict[int, int]:
    """Each drawn part's home centre; refused when the scoring's formation draws homes that *homes* does not carry
    (the renderer's empty default handed to a piece that draws them)."""
    drawn: dict[int, int] = {h.part: h.centre for h in homes.homes}
    owed: list[int] = [] if scoring.formation is None else [
        i for i, p in enumerate(scoring.formation.parts) if p.home.kind in HOME_KINDS_DRAWN]
    assert all(i in drawn for i in owed), (
        f"formation {scoring.formation.name if scoring.formation else None!r} draws homes for parts {owed} but the "
        f"close was handed {sorted(drawn)}: pass `draw_part_homes(scoring=..., seed=brief.seed)` to render_cadence "
        f"(O.1c), never the empty default, or its close seats on the band's middle")
    return drawn
