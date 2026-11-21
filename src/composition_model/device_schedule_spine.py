"""The planned harmonic-journey SPINE for the device-schedule prelude (design
docs/Tier3_Design/harmonic_journey_spine.md S4).

Held apart from device_schedule_model / _geometry so the spine additions do not grow those
modules (M008): the model's `plan_spine` and `build_spans` each call ONE function here. A
schedule_type that ships no mined journey artifact never imports through to the journey planner
and the composer is byte-identical to the always-dominant walk (`has_journey_spine` below).

The spine draws a planned journey over the MINED key-area alphabet, scales its phase boundaries to
the piece, forces a block seam at each (so every planned area is realisable as a key change), and
places the key journey across those seams. Deterministic in the seed, so `plan_spine` and
`build_spans` derive the same boundaries and their two tilings stay in lock-step (A005).
"""
from __future__ import annotations
from common.constants import DOMINANT_PREP_BARS_FINAL, MINED_DIR

from collections.abc import Sequence
from pathlib import Path

from close.close_append import piece_total_bars
from common.domain import CadenceSpec, ResolvedBrief
from composition_model.device_schedule_geometry import _dedup_journey, tiled_blocks
# Aliased: the DERIVATION keeps a distinct name from the journey it returns (device_schedule_model).
from composition_model.device_schedule_geometry import key_journey as derive_key_journey
from planner.harmonic_planner_dominant import takes_dominant_prep
from planner.journey_plan import as_key_journey
from planner.journey_planner import plan_journey
from planner.journey_vocabulary import load_journey_vocabulary

# The mined journey-vocabulary root (the planned-spine alphabet), keyed by schedule_type. Path
# built from this file's location -- composition_model must not import analysis (A009), which owns
# data/ generation. A schedule_type ships its journey at data/mined/<schedule_type>/*_journey.yaml.
_MINED_ROOT: Path = MINED_DIR


def journey_vocab_path(*, schedule_type: str) -> "Path | None":
    """The mined journey artifact for a schedule_type, or None if the slice ships none. The spine
    fires exactly when this exists -- there is no per-brief flag (operator ruling 2026-08-15,
    retiring `use_journey_spine`): the prelude ships data/mined/motion_preludes/prelude_journey.yaml
    and always plans a journey. (Corrected 2026-09-15: this said "the invention ships none" --
    data/mined/inventions/invention_journey.yaml exists, but no genre declares
    `schedule_type: inventions`; the imitative invention reads that file through
    imitative.imitative_journey, never through this gate.)"""
    candidates: list[Path] = sorted((_MINED_ROOT / schedule_type).glob("*_journey.yaml"))
    assert len(candidates) <= 1, (
        f"schedule_type {schedule_type!r} carries {len(candidates)} *_journey.yaml artifacts under "
        f"{_MINED_ROOT / schedule_type}; expected at most one -- remove the duplicate."
    )
    return candidates[0] if candidates else None


def has_journey_spine(*, brief: ResolvedBrief) -> bool:
    """The spine gate: True iff this brief's schedule_type ships a mined journey artifact. Replaces
    the retired `use_journey_spine` flag -- the spine is on wherever a journey is mined, off (the
    byte-identical dominant walk) wherever it is not."""
    return journey_vocab_path(schedule_type=brief.schedule_type) is not None


def spine_phase_keys(
    *, brief: ResolvedBrief, home: str, total_bars: int, cadences: Sequence[CadenceSpec],
) -> list[tuple[int, str]]:
    """The planned journey's `(bar, key)` arrivals, scaled to this piece's length. Pure and
    DETERMINISTIC in the seed (A005). `alphabet` mode (the mine's recommendation, S6): compose from
    the dwell alphabet so iv/vi/III visit at their measured rate, not the I->V->I backbones."""
    vocab_path: "Path | None" = journey_vocab_path(schedule_type=brief.schedule_type)
    assert vocab_path is not None, (
        f"spine_phase_keys reached for schedule_type {brief.schedule_type!r} with no mined journey "
        f"artifact; `has_journey_spine` must gate every call into the spine."
    )
    planned = plan_journey(
        vocabulary=load_journey_vocabulary(vocab_path),
        seed=brief.seed, home_key=home, mode="alphabet",
    )
    jt: int = planned.total_bars
    phases = [
        (max(1, round((b - 1) * total_bars / jt) + 1), k)  # lawcheck: L028 rescale a bar index from journey length to piece length
        for b, k in as_key_journey(planned)
    ]
    final = max(cadences, key=lambda cadence: cadence.bar)
    if not takes_dominant_prep(cadence=final):
        return phases
    # The prep's V/V and V already speak in the final key. A short time
    # budget must not push the last foreign area into those two bars.
    prep_start = final.bar - final.bars - DOMINANT_PREP_BARS_FINAL + 1
    before_prep = [(bar, key) for bar, key in phases if bar < prep_start]
    return _dedup_journey([*before_prep, (prep_start, final.local_key)])


def spine_required_boundaries(
    *, brief: ResolvedBrief, home: str, total_bars: int, cadences: Sequence[CadenceSpec],
) -> frozenset[int]:
    """The block-seam bars the spine forces (the planned phase boundaries) -- `build_spans` tiles
    with these so its blocks match `plan_spine`'s."""
    return frozenset(b for b, _k in spine_phase_keys(brief=brief, home=home, total_bars=total_bars, cadences=cadences))


def spine_key_journey(
    *, brief: ResolvedBrief, home: str, cadences: list[CadenceSpec],
    total_bars: int, cadence_bars: set[int],
) -> list[tuple[int, str]]:
    """The full spine key journey: draw the planned phases, force their boundaries as block seams,
    and place the keys across those seams. `plan_spine` calls this in one line when the flag is on."""
    phase_keys = spine_phase_keys(brief=brief, home=home, total_bars=total_bars, cadences=cadences)
    blocks = tiled_blocks(
        brief=brief, total_bars=total_bars, cadence_bars=cadence_bars,
        required_boundaries=frozenset(b for b, _k in phase_keys),
    )
    return key_journey_over_seams(
        blocks=blocks, home=home, cadences=cadences, phase_keys=phase_keys,
    )


def schedule_key_journey(
    *, brief: ResolvedBrief, body_bars: int, cadences: list[CadenceSpec],
) -> list[tuple[int, str]]:
    """The device-schedule spine's key journey, which `plan_spine` takes in one line. Spine on: a
    planned journey over the mined key-area alphabet, its phase boundaries forced as block seams.
    Off: the always-dominant walk journey. The gate is data-driven -- the spine fires wherever the
    schedule_type ships a mined journey -- never a per-brief flag. Tiled over the PIECE total (the
    body plus the appended close), exactly as `build_spans` tiles, so the two tilings stay in
    lock-step (A005, L017). Lifted verbatim out of `DeviceScheduleModel.plan_spine`, which sits on the
    M008 cap (#0346)."""
    total_bars: int = piece_total_bars(body_bars=body_bars, cadences=cadences)
    cadence_bars: set[int] = {b for c in cadences for b in range(c.bar - c.bars + 1, c.bar + 1)}
    if has_journey_spine(brief=brief):
        return spine_key_journey(brief=brief, home=brief.home_key, cadences=cadences,
                                 total_bars=total_bars, cadence_bars=cadence_bars)
    return derive_key_journey(
        blocks=tiled_blocks(brief=brief, total_bars=total_bars, cadence_bars=cadence_bars),
        home=brief.home_key, cadences=cadences)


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
