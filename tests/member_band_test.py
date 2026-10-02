"""KB3.8a.3 (`output/nvoice_parts/kb3/design_kb38a3.md`, decision item 225): each part's member band is the
POPULATION's -- the lowest low and the highest high any movement states for its row -- never one movement's habit (the
dominant movement's p05/p95 was a hard row stricter than Bach's own edge; KB3.5's precedent). Hand-stated fixtures:
the dominant-movement reading and any band narrower than the union fail; a 2-row artefact states no band.
"""
from planner.register_companion_floors import population_bands
from planner.register_frame_load import load_register_frame
from planner.register_rank_rows import RegisterMovement, VoiceParams


def _movement(number: str, bands: dict[str, tuple[float, float] | None]) -> RegisterMovement:
    def params(band: tuple[float, float] | None) -> VoiceParams:
        return VoiceParams(home=60.0, home_sd=3.0, shape="flat", apex_h=10.0, apex_frac=0.5, opening=0.0,
                           gather=0.0, half_delta=None, imputed=frozenset(), member_band=band)
    return RegisterMovement(movement_id=None, movement=("BWV", number, 1), work=f"BWV {number}", bars=20,
                            params={row: params(b) for row, b in bands.items()}, gap_q={})


def check_the_band_is_the_union_of_the_movements_edges() -> None:
    """MUST REJECT the dominant movement's band (-4, 5) and every band narrower than the union (-6, 7)."""
    movements = [_movement("1", {"upper": (-4.0, 5.0), "middle": (-3.0, 3.0)}),
                 _movement("2", {"upper": (-6.0, 2.0), "middle": (-5.0, 1.0)}),
                 _movement("3", {"upper": (-1.0, 7.0), "middle": (-2.0, 6.0)})]
    bands = population_bands(movements=movements, rows=("upper", "middle"))
    assert bands == {"upper": (-6.0, 7.0), "middle": (-5.0, 6.0)}
    assert bands["upper"] != movements[0].params["upper"].member_band


def check_an_artefact_stating_no_band_yields_none() -> None:
    """The 2-row artefacts state no band (the miner writes one from three rows), so no row has a population band."""
    two = load_register_frame(slice_name="preludes")
    assert population_bands(movements=two.movements, rows=two.rows) == {row: None for row in two.rows}
