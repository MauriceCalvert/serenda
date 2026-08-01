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

# Figure families the applied-dominant sequence pass must SKIP: a held pedal (a V/V under a dominant
# pedal is not the descending-fifths idiom), and the carrier-swap DIALOGUE (its moving peer cannot keep
# OFF the raised leading tone the way a held support / the auto-upgraded sequence can, so a V/V there
# would false-relate). Every other spun family either keeps off the leading tone (gesture/suspension) or
# is auto-upgraded to one that does (parallel -> suspension, device_schedule_texture.auto_texture_
# sequences). Named here (not imported from device_schedule) to keep the planner below the composition-
# model layer (A009); the strings are the data values figure_family uses (base_recipes.yaml).
_PEDAL_FAMILY: str = "pedal"
_APPLIED_DOMINANT_SKIP_FAMILIES: frozenset[str] = frozenset({_PEDAL_FAMILY, "spun_dialogue"})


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


def _apply_sequence_applied_dominants(
    protos: list[_Proto],
    owner: dict[int, tuple[str, object]],
    total_bars: int,
    bl: Fraction,
    tracer: Tracer = NULL_TRACER,
) -> list[_Proto]:
    """Bloom the descending-fifths SEQUENCE's approach into its LOCAL DOMINANT as a secondary
    dominant V/V -- the corpus-authentic enrichment of a spun 2-voice fifths chain (elaboration_
    rhetoric.md #2; corpus 2026-07-20: BWV999/925/779 spin the chain DIATONICALLY and add ONE
    applied dominant into the dominant per cycle -- NOT a full chromatic A7-D7-G7 chain, which
    the corpus reserves for a bounded development).

    A step whose root is the supertonic (degree 2) resolving down a fifth into the dominant
    (degree 5) is re-stamped a secondary dominant of the dominant key: the raised third (the
    leading tone of degree 5) is what the spun figure then spins. This REUSES the secondary_target
    proto branch (harmonic_planner_resolve._resolve_chord): the applied dominant of the next chord
    shares the CURRENT diatonic step's root (degree 2's pc IS the V/V root), so root_pc -- hence the
    figure's register seat (_root_degree_in_frame) -- is UNCHANGED, and local_key stays from_key, so
    the spun figure's from_key spelling does not clash (unlike _apply_seam_tonicisation, which re-keys
    local_key and threw the '5 semitones off' spelling clash). Opt-in (device_schedule sets it): every
    other genre keeps applied_dominants=False and is byte-identical."""
    by_window: dict[tuple[Fraction, Fraction], int] = {
        (p.start, p.end): i for i, p in enumerate(protos)
    }
    out: list[_Proto] = list(protos)
    for b in range(1, total_bars):                      # need bar b+1 as the resolution target
        if owner[b][0] != "figuration" or owner[b + 1][0] != "figuration":
            continue
        # Skip families whose second voice cannot carry the raised leading tone (pedal drone, dialogue
        # peer); the sequence's parallel-6th default is fired here and auto-upgraded to a held support
        # downstream. (pedal_degree is NOT the discriminator -- it defaults to 1 on EVERY spec.)
        if getattr(owner[b][1], "figure_family", None) in _APPLIED_DOMINANT_SKIP_FAMILIES:
            continue
        idx: int = by_window[_bar_window(bar=b, bl=bl)]
        nxt: _Proto = out[by_window[_bar_window(bar=b + 1, bl=bl)]]
        pb: _Proto = out[idx]
        if pb.local_key != nxt.local_key:               # a key change owns its own tonicisation (the seam)
            continue
        if pb.root_degree != 2 or nxt.root_degree != 5:  # the V/V location in the (1,4,7,3,6,2,5) cycle
            continue
        if pb.is_dominant_prep or pb.force_dominant or pb.secondary_target is not None:
            continue                                    # already a functioning dominant (the cadence's prep)
        out[idx] = replace(
            pb, secondary_target=dominant(key=pb.local_key), numeral_override="V/V",
        )
        tracer.trace_decision(
            f"L2h Harmony: sequence bar {b} blooms V/V of {pb.local_key} "
            f"(applied dominant into the dominant, corpus-sparse)"
        )
    return out
