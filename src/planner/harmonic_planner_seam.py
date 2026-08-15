"""The elided harmonic pivot at interior key seams (harmonic_journey_spine.md).

Split out of harmonic_planner_dominant (M008). Voices each interior key change as a secondary
dominant of the incoming key on the last outgoing bar -- an elided V/incoming -> I carried by the
running figure, no cadence, no rhythm change. Reuses the clash-free `secondary_target` branch of
`_resolve_chord` (local_key stays the outgoing key), NOT the re-keying `_apply_seam_tonicisation`.
"""
from __future__ import annotations

from dataclasses import replace
from fractions import Fraction

from planner.harmonic_planner_dominant import _APPLIED_DOMINANT_SKIP_FAMILIES
from planner.harmonic_planner_proto import _Proto, _bar_window
from planner.key_planner import dominant, key_at_bar
from tracer import NULL_TRACER, Tracer


def _apply_seam_applied_dominant(
    protos: list[_Proto],
    key_journey: list[tuple[int, str]],
    owner: dict[int, tuple[str, object]],
    total_bars: int,
    bl: Fraction,
    tracer: Tracer = NULL_TRACER,
) -> list[_Proto]:
    """Voice each interior key SEAM as an ELIDED harmonic pivot, carried by the running figure with
    no cadence and no change of rhythm (operator 2026-07-08: "a subtle cadence when switching keys,
    without losing rhythm"; 2026-08-14: an elided pivot carried by the surface -- Bach never states a
    blunt interior cadence, and neither do we).

    At every figuration->figuration key change the LAST outgoing bar is re-stamped a secondary
    dominant OF THE INCOMING KEY (V/incoming), so the boundary downbeat -- the incoming area's tonic
    -- is a real V/incoming -> I arrival, but ELIDED: no CadenceSpec, no landing bar, the next block's
    spin launches straight off it. `local_key` stays the OUTGOING key so the spun figure's seat and
    spelling stay in frame; `_resolve_chord`'s secondary branch computes the chord and its root pc
    from `secondary_target`, so the only chromatic note is the incoming key's raised leading tone,
    which the figure spins. NOT `_apply_seam_tonicisation`, which re-keys `local_key` and threw the
    "5 semitones off" spelling clash.

    Dialogue peer / held pedal seams are left un-voiced (they would false-relate on the leading tone
    -- the same skip the sequence bloom takes); a seam abutting a cadence is left alone; a non-fifth
    arrival is traced and skipped (secondary_target=incoming only names the right V/x for a fifth-up)."""
    by_window: dict[tuple[Fraction, Fraction], int] = {
        (p.start, p.end): i for i, p in enumerate(protos)
    }
    out: list[_Proto] = list(protos)
    for b in range(2, total_bars + 1):
        incoming: str = key_at_bar(key_journey=key_journey, bar=b)
        from_key: str = key_at_bar(key_journey=key_journey, bar=b - 1)
        if incoming == from_key:
            continue
        if owner[b][0] != "figuration" or owner[b - 1][0] != "figuration":
            continue                                    # a cadence owns its own approach
        if getattr(owner[b - 1][1], "figure_family", None) in _APPLIED_DOMINANT_SKIP_FAMILIES:
            continue                                    # dialogue/pedal would false-relate on the leading tone
        if dominant(key=from_key) != incoming:
            tracer.trace_decision(
                f"L2h Harmony: seam bar {b - 1} {from_key} -> {incoming} is not a fifth-up "
                f"modulation -- elided pivot needs the applied-dominant root recomputed, left un-voiced"
            )
            continue
        window: tuple[Fraction, Fraction] = _bar_window(bar=b - 1, bl=bl)
        assert window in by_window, (
            f"seam bar {b - 1} has no whole-bar proto (figuration bars are whole-bar slots)"
        )
        idx: int = by_window[window]
        pb: _Proto = out[idx]
        if pb.is_dominant_prep or pb.force_dominant or pb.secondary_target is not None:
            continue                                    # already a functioning dominant (a cadence's prep abuts)
        out[idx] = replace(pb, secondary_target=incoming, numeral_override="V/V")
        tracer.trace_decision(
            f"L2h Harmony: seam bar {b - 1} elides a pivot into {incoming} "
            f"(V/{incoming} -> I at bar {b}, carried by the figure, no cadence)"
        )
    return out
