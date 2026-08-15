"""The planned harmonic-journey SPINE for the device-schedule prelude (opt-in,
`brief.use_journey_spine`; design docs/Tier3_Design/harmonic_journey_spine.md S4).

Held apart from device_schedule_model / _geometry so the spine additions do not grow those
modules (M008): the model's `plan_spine` and `build_spans` each call ONE function here. When
the flag is off nothing imports through to the journey planner and the composer is byte-identical.

The spine draws a planned journey over the MINED key-area alphabet, scales its phase boundaries to
the piece, forces a block seam at each (so every planned area is realisable as a key change), and
places the key journey across those seams. Deterministic in the seed, so `plan_spine` and
`build_spans` derive the same boundaries and their two tilings stay in lock-step (A005).
"""
from __future__ import annotations

from pathlib import Path

from common.domain import CadenceSpec, ResolvedBrief
from composition_model.device_schedule_geometry import _dedup_journey, tiled_blocks
from planner.journey_plan import as_key_journey
from planner.journey_planner import plan_journey
from planner.journey_vocabulary import load_journey_vocabulary

# The mined prelude-journey vocabulary (the planned-spine alphabet). Path built from this file's
# location -- composition_model must not import analysis (A009), which owns data/ generation.
_JOURNEY_VOCAB: Path = (
    Path(__file__).resolve().parents[2] / "data" / "mined" / "preludes" / "prelude_journey.yaml"
)


def spine_phase_keys(*, brief: ResolvedBrief, home: str, total_bars: int) -> list[tuple[int, str]]:
    """The planned journey's `(bar, key)` arrivals, scaled to this piece's length. Pure and
    DETERMINISTIC in the seed (A005). `alphabet` mode (the mine's recommendation, S6): compose from
    the dwell alphabet so iv/vi/III visit at their measured rate, not the I->V->I backbones."""
    planned = plan_journey(
        vocabulary=load_journey_vocabulary(_JOURNEY_VOCAB),
        seed=brief.seed, home_key=home, mode="alphabet",
    )
    jt: int = planned.total_bars
    return [
        (max(1, round((b - 1) * total_bars / jt) + 1), k)  # lawcheck: L028 rescale a bar index from journey length to piece length
        for b, k in as_key_journey(planned)
    ]


def spine_required_boundaries(*, brief: ResolvedBrief, home: str, total_bars: int) -> frozenset[int]:
    """The block-seam bars the spine forces (the planned phase boundaries) -- `build_spans` tiles
    with these so its blocks match `plan_spine`'s."""
    return frozenset(b for b, _k in spine_phase_keys(brief=brief, home=home, total_bars=total_bars))


def spine_key_journey(
    *, brief: ResolvedBrief, home: str, cadences: list[CadenceSpec],
    total_bars: int, cadence_bars: set[int],
) -> list[tuple[int, str]]:
    """The full spine key journey: draw the planned phases, force their boundaries as block seams,
    and place the keys across those seams. `plan_spine` calls this in one line when the flag is on."""
    phase_keys = spine_phase_keys(brief=brief, home=home, total_bars=total_bars)
    blocks = tiled_blocks(
        brief=brief, total_bars=total_bars, cadence_bars=cadence_bars,
        required_boundaries=frozenset(b for b, _k in phase_keys),
    )
    return key_journey_over_seams(
        blocks=blocks, home=home, cadences=cadences, phase_keys=phase_keys,
    )


def key_journey_over_seams(
    *, blocks: list[tuple[int, int, str]], home: str, cadences: list[CadenceSpec],
    phase_keys: list[tuple[int, str]],
) -> list[tuple[int, str]]:
    """Place the planned phase keys on the block seams: each block takes the key of the latest
    planned arrival at or before its start bar. A phase whose window contains no block start is not
    realised (the block-alignment limit -- the spine forces the seams so this rarely bites). Always
    returns home for the final cadence."""
    def key_at(bar: int) -> str:
        chosen: str = home
        for arrival_bar, key in phase_keys:
            if arrival_bar > bar:
                break
            chosen = key
        return chosen

    out: list[tuple[int, str]] = [(1, home)]
    for start, _bars, _dev in blocks:
        key: str = key_at(start)
        if key != out[-1][1]:
            out.append((start, key))
    if out[-1][1] != home and cadences:
        out.append((min(c.bar - c.bars + 1 for c in cadences), home))
    return _dedup_journey(out)
