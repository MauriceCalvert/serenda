"""The elided harmonic pivot at interior key seams (harmonic_journey_spine.md).

Split out of harmonic_planner_dominant (M008). Voices each interior key change as a secondary
dominant of the incoming key on the last outgoing bar -- an elided V/incoming -> I carried by the
running figure, no cadence, no rhythm change. Reuses the clash-free `secondary_target` branch of
`_resolve_chord` (local_key stays the outgoing key), NOT a re-keying of `local_key` -- the seam
tonicisation pass that did that threw a spelling clash and was deleted 2026-09-15.
"""
from __future__ import annotations

from dataclasses import replace
from fractions import Fraction

from planner.harmonic_planner_dominant import _APPLIED_DOMINANT_SKIP_FAMILIES
from planner.harmonic_planner_proto import Proto, _bar_window
from planner.key_planner import dominant, is_major, key_at_bar, tonic_midi_class
from tracer import NULL_TRACER, Tracer

# The home-relative roman glyph per semitone above the outgoing tonic -- the applied-dominant
# label V/x for ANY incoming key (V/V, V/vi, V/ii, ...). Annotation only (L026 romans permitted,
# ASCII in source): the chord and its leading tone come from `secondary_target` in `_resolve_chord`.
_ROMAN_BY_SEMITONE: tuple[str, ...] = (
    "I", "bII", "II", "bIII", "III", "IV", "#IV", "V", "bVI", "VI", "bVII", "VII",
)


def _applied_dominant_numeral(*, from_key: str, incoming: str) -> str:
    """The secondary-dominant label `V/x`: x = the incoming key's degree in the OUTGOING key,
    cased by the incoming mode (a fifth-up arrival reads V/V, the relative minor V/vi)."""
    glyph: str = _ROMAN_BY_SEMITONE[(tonic_midi_class(incoming) - tonic_midi_class(from_key)) % 12]
    return f"V/{glyph if is_major(incoming) else glyph.lower()}"


def _apply_seam_applied_dominant(
    protos: list[Proto],
    key_journey: list[tuple[int, str]],
    owner: dict[int, tuple[str, object]],
    total_bars: int,
    bl: Fraction,
    tracer: Tracer = NULL_TRACER,
) -> list[Proto]:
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
    which the figure spins. NOT the seam tonicisation pass (deleted 2026-09-15), which re-keyed
    `local_key` and threw the "5 semitones off" spelling clash.

    Dialogue peer / held pedal seams are left un-voiced (they would false-relate on the leading tone
    -- the same skip the sequence bloom takes); a seam abutting a cadence is left alone; a non-fifth
    arrival is traced and skipped (secondary_target=incoming only names the right V/x for a fifth-up)."""
    by_window: dict[tuple[Fraction, Fraction], int] = {
        (p.start, p.end): i for i, p in enumerate(protos)
    }
    out: list[Proto] = list(protos)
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
        pb: Proto = out[idx]
        if pb.is_dominant_prep or pb.force_dominant or pb.secondary_target is not None:
            continue                                    # already a functioning dominant (a cadence's prep abuts)
        out[idx] = replace(pb, secondary_target=incoming, numeral_override="V/V")
        tracer.trace_decision(
            f"L2h Harmony: seam bar {b - 1} elides a pivot into {incoming} "
            f"(V/{incoming} -> I at bar {b}, carried by the figure, no cadence)"
        )
    return out


def _apply_seam_applied_dominant_imitative(
    protos: list[Proto],
    key_journey: list[tuple[int, str]],
    owner: dict[int, tuple[str, object]],
    total_bars: int,
    bl: Fraction,
    tracer: Tracer = NULL_TRACER,
) -> list[Proto]:
    """The elided pivot for the IMITATIVE model, whose modulating span before an arrival is an
    EPISODE (half-bar protos), not the device schedule's whole-bar figuration. Sibling of
    `_apply_seam_applied_dominant`: each no-ops on the OTHER model's owners (this one needs an
    episode approach, that one needs figuration bars), so calling both is model-agnostic and the
    device-schedule path stays byte-identical.

    The LAST half-bar proto of the outgoing episode bar is re-stamped a secondary dominant OF THE
    INCOMING KEY (V/incoming), so the arrival downbeat -- the incoming entry's tonic -- is a real
    V/incoming -> I, ELIDED: no CadenceSpec, no rhythm change, the entry's subject launches straight
    off it (D017 elided, axes.md S7). `local_key` stays the OUTGOING key so the episode figure's
    spelling frame holds; the only chromatic note is the incoming key's raised leading tone.

    EVERY interior seam is voiced (not only fifth-up): the incoming key's applied dominant and its
    correct `V/x` label are computed for any degree (`_applied_dominant_numeral`), so a return to the
    relative or a move to the supertonic is announced too. `secondary_target` builds the right chord
    for any key (`_resolve_chord`), so this is the numeral, not the harmony, that generalises."""
    by_window: dict[tuple[Fraction, Fraction], int] = {
        (p.start, p.end): i for i, p in enumerate(protos)
    }
    out: list[Proto] = list(protos)
    for b in range(2, total_bars + 1):
        incoming: str = key_at_bar(key_journey=key_journey, bar=b)
        from_key: str = key_at_bar(key_journey=key_journey, bar=b - 1)
        if incoming == from_key:
            continue
        # A cadence owns its approach; a tonally-stable entry is re-keyed whole-bar, never pivoted
        # mid-statement (harmonic_planner._bar_protos entry note). The approach must be an episode.
        if owner[b - 1][0] != "episode" or owner[b][0] == "cadence":
            continue
        if getattr(owner[b - 1][1], "figure_family", None) in _APPLIED_DOMINANT_SKIP_FAMILIES:
            continue                    # dialogue/pedal would false-relate on the leading tone
        bar_start, bar_end = _bar_window(bar=b - 1, bl=bl)
        window: tuple[Fraction, Fraction] = (bar_start + bl / 2, bar_end)
        if window not in by_window:
            tracer.trace_decision(
                f"L2h Harmony: imitative seam bar {b - 1} has no second half-bar proto -- skipped")
            continue
        pb: Proto = out[by_window[window]]
        if pb.secondary_target is not None or pb.force_dominant or pb.is_dominant_prep:
            continue                    # already a functioning dominant
        numeral: str = _applied_dominant_numeral(from_key=from_key, incoming=incoming)
        out[by_window[window]] = replace(pb, secondary_target=incoming, numeral_override=numeral)
        tracer.trace_decision(
            f"L2h Harmony: imitative seam bar {b - 1} elides a pivot into {incoming} "
            f"({numeral} -> I at bar {b}, carried by the episode figure, no cadence)")
    return out
