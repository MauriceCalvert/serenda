"""Dominant-preparation override (harmonic grid item 4).

Episode/figuration bars immediately before a full cadence are overridden to a
V prolongation: the final close gets V/V then V, intermediate PACs one bar of
V. Hoisted out of harmonic_planner (M008); the per-cadence zone selection and
the stamping are split into keyword-only helpers so each stays under the M008
function cap.
"""

from dataclasses import replace
from fractions import Fraction

from common.constants import (
    CADENCE_TEMPLATES_SELF_PREPARED,
    DOMINANT_PREP_BARS_FINAL,
    DOMINANT_PREP_BARS_INTERMEDIATE,
)
from common.domain import CadenceSpec
from planner.harmonic_planner_proto import _Proto, _bar_window
from planner.key_planner import dominant, key_at_bar
from tracer import NULL_TRACER, Tracer


def _prep_zone(
    *,
    cadence: CadenceSpec,
    is_final: bool,
    owner: dict[int, tuple[str, object]],
    tracer: Tracer,
) -> list[int]:
    """The earliest-first bars this cadence's dominant prep should stamp.

    Empty when the cadence is self-prepared or no episode/figuration bar
    precedes it (both traced). The truncation of a final two-bar prep to a
    single bar (an entry owns the earlier bar) is also traced here."""
    c: CadenceSpec = cadence
    if c.template in CADENCE_TEMPLATES_SELF_PREPARED:
        # #0053: this cadence's own first bar opens on its pre-dominant
        # (composta, doppia), so a stamped dominant prep would feed
        # V -> IV (V/V -> IV for the final), the very retrogression
        # #0048 documents. The cadence supplies its own approach; leave
        # the lead-in episode bar(s) as planned. cadenza_trillata is not
        # self-prepared and still takes the prep below.
        tracer.trace_decision(
            f"L2h Harmony: {c.cadence_type} at bar {c.bar} is "
            f"self-prepared ({c.template}) -- dominant prep skipped "
            f"(would deflate V -> IV, #0053)"
        )
        return []
    prep_n: int = (
        DOMINANT_PREP_BARS_FINAL if is_final
        else DOMINANT_PREP_BARS_INTERMEDIATE
    )
    zone: list[int] = []
    b: int = c.bar - c.bars
    while len(zone) < prep_n and b >= 1 and owner[b][0] in ("episode", "figuration"):
        zone.append(b)
        b -= 1
    if not zone:
        tracer.trace_decision(
            f"L2h Harmony: no episode bar before {c.cadence_type} at "
            f"bar {c.bar} -- dominant prep skipped"
        )
        return []
    if is_final and len(zone) < prep_n:
        # #0049: the final prep wants two bars (V/V then V) but an
        # entry owns the earlier bar, so the zone collapses to one.
        # The V/V is the FIRST prep bar by construction, so a naive
        # "two-bar only" rule drops exactly the secondary dominant --
        # the piece's only chromatic colour. Keep the V/V on the
        # single bar (it resolves into the cadence's own V); trace the
        # truncation so the decision is visible (D003).
        tracer.trace_decision(
            f"L2h Harmony: final dominant prep at bar {c.bar} collapsed "
            f"to {len(zone)} bar ({prep_n} wanted, entry owns the "
            f"earlier prep zone) -- single prep bar carries V/V"
        )
    zone.reverse()
    return zone


def _prep_stamps(
    *,
    zone: list[int],
    protos: list[_Proto],
    by_window: dict[tuple[Fraction, Fraction], int],
    cadence: CadenceSpec,
    is_final: bool,
    bl: Fraction,
) -> list[tuple[int, _Proto]]:
    """(index, replacement) pairs stamping *zone* to the V prolongation.

    The final cadence's earliest prep bar carries the V/V (#0049); it
    resolves into the following V (the second prep bar, or the cadence
    approach's dominant when the zone is one bar). Intermediate cadences
    stay diatonic -- plain V only."""
    c: CadenceSpec = cadence
    stamps: list[tuple[int, _Proto]] = []
    for j, bar in enumerate(zone):
        window: tuple[Fraction, Fraction] = _bar_window(bar=bar, bl=bl)
        assert window in by_window, (
            f"dominant prep bar {bar} has no whole-bar proto "
            f"(episode bars are whole-bar slots)"
        )
        idx: int = by_window[window]
        is_vv: bool = is_final and j == 0
        if is_vv:
            stamps.append((idx, replace(
                protos[idx],
                local_key=c.local_key,
                root_degree=5,
                force_dominant=False,
                secondary_target=dominant(key=c.local_key),
                numeral_override="V/V",
                is_dominant_prep=True,
            )))
        else:
            stamps.append((idx, replace(
                protos[idx],
                local_key=c.local_key,
                root_degree=5,
                force_dominant=True,
                secondary_target=None,
                numeral_override=None,
                is_dominant_prep=True,
            )))
    return stamps


def _apply_dominant_prep(
    protos: list[_Proto],
    cadences: list[CadenceSpec],
    owner: dict[int, tuple[str, object]],
    total_bars: int,
    bl: Fraction,
    tracer: Tracer = NULL_TRACER,
) -> list[_Proto]:
    """Override episode bars before full cadences with a V prolongation.

    Final close: V/V then V (2 bars). Intermediate full cadences: one
    bar of V. Bars owned by entries are never overridden (the subject
    statement takes precedence); a cadence with no episode bar before
    it gets no prep, and the skip is traced."""
    by_window: dict[tuple[Fraction, Fraction], int] = {
        (p.start, p.end): i for i, p in enumerate(protos)
    }
    out: list[_Proto] = list(protos)
    for c in sorted(cadences, key=lambda c: c.bar):
        if c.bars != 2:
            continue  # HC arrives on V already
        is_final: bool = c.bar == total_bars
        zone: list[int] = _prep_zone(
            cadence=c, is_final=is_final, owner=owner, tracer=tracer,
        )
        stamps: list[tuple[int, _Proto]] = _prep_stamps(
            zone=zone, protos=protos, by_window=by_window,
            cadence=c, is_final=is_final, bl=bl,
        )
        for idx, proto in stamps:
            out[idx] = proto
    return out


def _apply_seam_tonicisation(
    protos: list[_Proto],
    key_journey: list[tuple[int, str]],
    owner: dict[int, tuple[str, object]],
    total_bars: int,
    bl: Fraction,
    tracer: Tracer = NULL_TRACER,
) -> list[_Proto]:
    """Turn each key-area SEAM into a subtle authentic cadence into the new key
    (operator 2026-07-08: "a subtle cadence when switching keys, without losing
    rhythm"). At every figuration->figuration key change, the LAST bar of the
    outgoing area is re-keyed to the INCOMING key as its DOMINANT (V), so the
    boundary downbeat (the incoming area's tonic) is a real V -> I arrival. The
    gait renderer keys every bar to its slot's local key, so this alone slips the
    tune into the new key a bar early on its dominant -- an audible cadence at
    each modulation with NO change to the rhythm (the bar keeps its gait cell).

    Descending fifths makes this free: the outgoing tonic already IS the incoming
    dominant, so only the frame and the leading tone change. force_dominant raises
    that leading tone (dominant_triad_pcs of the incoming key) -- in minor it is
    the harmonic-minor raised third, the strong tell. Fires only between two
    figuration bars: a cadence owns its own approach, so a seam abutting one is
    left alone."""
    by_window: dict[tuple[Fraction, Fraction], int] = {
        (p.start, p.end): i for i, p in enumerate(protos)
    }
    out: list[_Proto] = list(protos)
    for b in range(2, total_bars + 1):
        incoming: str = key_at_bar(key_journey=key_journey, bar=b)
        if incoming == key_at_bar(key_journey=key_journey, bar=b - 1):
            continue
        if owner[b][0] != "figuration" or owner[b - 1][0] != "figuration":
            continue
        window: tuple[Fraction, Fraction] = _bar_window(bar=b - 1, bl=bl)
        assert window in by_window, (
            f"seam bar {b - 1} has no whole-bar proto (figuration bars are "
            f"whole-bar slots)"
        )
        idx: int = by_window[window]
        out[idx] = replace(
            out[idx], local_key=incoming, root_degree=5,
            force_dominant=True, secondary_target=None, numeral_override=None,
            is_dominant_prep=False,
        )
        tracer.trace_decision(
            f"L2h Harmony: seam bar {b - 1} tonicises {incoming} "
            f"(V -> I into the new key at bar {b})"
        )
    return out
