"""Per-entry register derivation and per-line register fitting.

Splits out of entry_planner.py under the M008 size law. Turns the arc's
register targets into concrete per-voice windows (with the S10 non-overlap
and S11 proximity rules) and widens a window until a given degree line
fits on the instrument.
"""

import logging

from common.domain import DramaturgicArc, Scoring
from common.imitative_parts import vertical_order
from common.constants_formation import PAIR_SHARED
from planner import arc_planner
from planner.entry_planner_octaves import register_fits
from planner.entry_register_separation import separate_arc_targets

_logger: logging.Logger = logging.getLogger(__name__)

S10_MIN_SEPARATION: int = 3
S11_MAX_GAP: int = 16
MIN_REGISTER_WIDTH: int = arc_planner.MIN_REGISTER_WIDTH


def _registers_for_entry(
    voices: list[int],
    bar: int,
    arc: DramaturgicArc,
    scoring: Scoring,
    total_bars: int,
) -> dict[int, tuple[int, int]]:
    """Arc-derived registers for the active voices, with the S10
    separation check and S11 proximity compression over each pair of voices adjacent top to bottom
    WITHIN one body -- the formation's vertical order (`common.imitative_parts.vertical_order`: part order under
    `Formation.partner_side`'s interim), its distinct-body pairs skipped (stage M4, nvoice_parts.md S10.6 item 121:
    between two players no order or proximity is planned here; their homes are T1's)."""
    register: dict[int, tuple[int, int]] = {
        v: arc_planner.register_target(
            arc=arc, voice=v, bar=bar, scoring=scoring, total_bars=total_bars,
        )
        for v in voices
    }
    ordered: list[int] = list(vertical_order(scoring.formation, register))
    formation = scoring.formation
    assert formation is not None  # vertical_order refused a formation-less scoring by name above
    # A pair whose parts BOTH declare a home apex (`PartSpec.apex_above`: the woven Form seats each at its drawn home,
    # weave_place.home_seat, W-5/W-6) is the homes', as a distinct-body pair is: one keyboard body's hand-sharing
    # parts ride one actuator's range, so the arc gives them identical targets S10 would refuse (lane C 2026-10-03,
    # keyboard_4_hands). Every other formation declaring apex_above is multi-body: those pairs were skipped already.
    homed: set[int] = {v for v in ordered if formation.parts[v].apex_above is not None}
    pairs = [(a, b) for a, b in zip(ordered, ordered[1:])
             if formation.pair_class(a, b) == PAIR_SHARED and not {a, b} <= homed]
    separate_arc_targets(register, scoring, pairs, S10_MIN_SEPARATION)
    for hi_v, lo_v in pairs:
        # S10: non-overlap.
        if register[hi_v][0] - register[lo_v][0] < S10_MIN_SEPARATION:
            raise ValueError(
                f"S10: registers overlap at bar {bar}: voice {hi_v} "
                f"{register[hi_v]} vs voice {lo_v} {register[lo_v]}"
            )
        # S11: proximity; compress in 1-semitone steps if too far apart.
        gap: int = register[hi_v][0] - register[lo_v][1]
        while gap > S11_MAX_GAP:
            new_lo: tuple[int, int] = (register[lo_v][0], register[lo_v][1] + 1)
            new_hi: tuple[int, int] = (register[hi_v][0] - 1, register[hi_v][1])
            if (
                new_lo[1] - new_lo[0] < MIN_REGISTER_WIDTH
                or new_hi[1] - new_hi[0] < MIN_REGISTER_WIDTH
                or new_hi[0] - new_lo[0] < S10_MIN_SEPARATION
            ):
                raise ValueError(
                    f"S11: voices {hi_v}/{lo_v} at bar {bar} are {gap} "
                    f"semitones apart at closest approach and compression "
                    f"cannot close the gap: {register[hi_v]} vs {register[lo_v]}"
                )
            register[lo_v] = new_lo
            register[hi_v] = new_hi
            gap = register[hi_v][0] - register[lo_v][1]
    return register


def fit_register(
    degrees: list[int],
    key: str,
    register: tuple[int, int],
    instrument_range: tuple[int, int],
    voice: int,
    bar: int,
) -> tuple[int, int]:
    """Return a register the degree line fits.

    The arc register is a target, not a hard constraint (L003: soft
    hints only). Ladder: progressive symmetric widening (3, 6, 9, ...
    semitones, clamped to the instrument), then an octave shift either
    way, then the full instrument range. Raises only when the line
    cannot be placed anywhere on the instrument -- an inconsistent
    plan, not a routine musical situation."""
    if register_fits(degrees=degrees, key=key, register=register):
        return register
    lo, hi = register
    ilo, ihi = instrument_range
    for pad in range(3, (ihi - ilo) + 1, 3):
        widened: tuple[int, int] = (max(ilo, lo - pad), min(ihi, hi + pad))
        if register_fits(degrees=degrees, key=key, register=widened):
            _logger.debug(
                "register widened by %d for voice %d at bar %d: %s -> %s",
                pad, voice, bar, register, widened,
            )
            return widened
        if widened == (ilo, ihi):
            break
    for shift in (12, -12):
        shifted: tuple[int, int] = (
            max(ilo, lo + shift), min(ihi, hi + shift),
        )
        if shifted[1] - shifted[0] >= MIN_REGISTER_WIDTH and register_fits(
            degrees=degrees, key=key, register=shifted,
        ):
            return shifted
    if register_fits(degrees=degrees, key=key, register=instrument_range):
        return instrument_range
    raise ValueError(
        f"Subject cannot be placed: voice {voice}, key {key!r}, bar {bar}, "
        f"register {register}, instrument range {instrument_range}"
    )
