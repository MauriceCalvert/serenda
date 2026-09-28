"""Dominant-preparation override (harmonic grid item 4).

Episode/figuration bars immediately before a full cadence are overridden to a
V prolongation: the final close gets V/V then V, intermediate PACs one bar of
V -- never a bar the caller marks `authored` (the device schedule's gather, whose
arc is its own approach, #0527). Hoisted out of harmonic_planner (M008); the
per-cadence zone selection and the stamping are split into keyword-only helpers
so each stays under the M008 function cap.
"""

from dataclasses import replace
from fractions import Fraction

from common.constants import (
    CADENCE_TEMPLATES_SELF_PREPARED,
    DOMINANT_PREP_BARS_FINAL,
    DOMINANT_PREP_BARS_INTERMEDIATE,
)
from common.constants import FIGURE_FAMILY_DIALOGUE, FIGURE_FAMILY_PEDAL
from common.domain import CadenceSpec
from planner.harmonic_planner_proto import Proto, _bar_window
from planner.key_planner import dominant
from theory.grid_harmony import natural_scale_pcs
from theory.harmony import parse_key
from tracer import NULL_TRACER, Tracer

# Figure families the applied-dominant sequence pass must SKIP: a held pedal (a V/V under a dominant
# pedal is not the descending-fifths idiom), and the carrier-swap DIALOGUE (its moving peer cannot keep
# OFF the raised leading tone the way a held support / the auto-upgraded sequence can, so a V/V there
# would false-relate). Every other spun family either keeps off the leading tone (gesture/suspension) or
# is auto-upgraded to one that does (parallel -> suspension, device_schedule_texture.auto_texture_
# sequences). The names are common's (constants_figuration): the data values figure_family uses.
_APPLIED_DOMINANT_SKIP_FAMILIES: frozenset[str] = frozenset({FIGURE_FAMILY_PEDAL, FIGURE_FAMILY_DIALOGUE})
_FIFTH_ABOVE = 7
_PITCH_CLASSES = 12


def takes_dominant_prep(*, cadence: CadenceSpec) -> bool:
    """Whether *cadence* takes the dominant prep: a two-bar cadence that does not prepare itself (a
    self-prepared template -- composta, doppia -- opens on its own pre-dominant, #0053). The one
    predicate the prep pass reads and the device schedule's body planner reads to know which bars the
    prep will sound (#0527)."""
    return cadence.bars == 2 and cadence.template not in CADENCE_TEMPLATES_SELF_PREPARED


def _prep_zone(
    *,
    cadence: CadenceSpec,
    is_final: bool,
    owner: dict[int, tuple[str, object]],
    authored: frozenset[int],
    tracer: Tracer,
) -> list[int]:
    """The earliest-first bars this cadence's dominant prep should stamp.

    Empty when the cadence is self-prepared, when the bar before it is AUTHORED (its harmony is an arc
    the composition model writes itself -- the device schedule's pre-cadence gather, whose V7 ... I over
    the pedal IS the approach; a prep there was never heard and only misled the passes that read it,
    #0527), or when no episode/figuration bar precedes it (all traced). The truncation of a final
    two-bar prep to a single bar (an entry owns the earlier bar) is also traced here."""
    c: CadenceSpec = cadence
    if not takes_dominant_prep(cadence=c):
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
    while (len(zone) < prep_n and b >= 1 and owner[b][0] in ("episode", "figuration")
           and b not in authored):
        zone.append(b)
        b -= 1
    if not zone:
        tracer.trace_decision(
            f"L2h Harmony: no episode bar before {c.cadence_type} at "
            f"bar {c.bar} (or an authored arc owns it, #0527) -- dominant prep skipped"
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
    protos: list[Proto],
    cadence: CadenceSpec,
    is_final: bool,
    bl: Fraction,
) -> list[tuple[int, Proto]]:
    """(index, replacement) pairs stamping *zone* to the V prolongation.

    The final cadence's earliest prep bar carries the V/V (#0049); it resolves into the
    following V (the second prep bar, or the cadence approach's dominant when the zone is one
    bar). Intermediate cadences stay diatonic -- plain V only.

    A prep bar owned by an episode now holds TWO half-bar protos (its moving-bass progression);
    EVERY proto within the bar is stamped to the one dominant function, so the cadence approach
    is a dominant prolongation exactly as before the episode split (a figuration prep bar still
    has its single whole-bar proto -- one index)."""
    c: CadenceSpec = cadence
    stamps: list[tuple[int, Proto]] = []
    for j, bar in enumerate(zone):
        lo, hi = _bar_window(bar=bar, bl=bl)
        idxs: list[int] = [i for i, p in enumerate(protos) if lo <= p.start < hi]
        assert idxs, f"dominant prep bar {bar} has no proto covering it"
        vv: bool = is_final and j == 0
        for idx in idxs:
            stamps.append((idx, replace(
                protos[idx], local_key=c.local_key, root_degree=5,
                force_dominant=not vv,
                secondary_target=dominant(key=c.local_key) if vv else None,
                numeral_override="V/V" if vv else None,
                is_dominant_prep=True,
            )))
    return stamps


def _apply_dominant_prep(
    protos: list[Proto],
    cadences: list[CadenceSpec],
    owner: dict[int, tuple[str, object]],
    total_bars: int,
    bl: Fraction,
    tracer: Tracer = NULL_TRACER,
    authored: frozenset[int] = frozenset(),
) -> list[Proto]:
    """Override episode bars before full cadences with a V prolongation.

    Final close: V/V then V (2 bars). Intermediate full cadences: one
    bar of V. Bars owned by entries are never overridden (the subject
    statement takes precedence); a cadence with no episode bar before
    it gets no prep, and the skip is traced. A cadence whose preceding bar is
    *authored* (the device schedule's gather) takes none either (`_prep_zone`)."""
    out: list[Proto] = list(protos)
    for c in sorted(cadences, key=lambda c: c.bar):
        if c.bars != 2:
            continue  # HC arrives on V already
        is_final: bool = c.bar == total_bars
        zone: list[int] = _prep_zone(
            cadence=c, is_final=is_final, owner=owner, authored=authored, tracer=tracer,
        )
        stamps: list[tuple[int, Proto]] = _prep_stamps(
            zone=zone, protos=protos,
            cadence=c, is_final=is_final, bl=bl,
        )
        for idx, proto in stamps:
            out[idx] = proto
    return out


def _apply_sequence_applied_dominants(
    protos: list[Proto],
    owner: dict[int, tuple[str, object]],
    total_bars: int,
    bl: Fraction,
    tracer: Tracer = NULL_TRACER,
) -> list[Proto]:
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
    figure's register seat (root_degree_in_frame) -- is UNCHANGED, and local_key stays from_key, so
    the spun figure's from_key spelling does not clash (unlike the seam tonicisation pass, deleted
    2026-09-15, which re-keyed local_key and threw the '5 semitones off' spelling clash). Opt-in (device_schedule sets it): every
    other genre keeps applied_dominants=False and is byte-identical."""
    by_window: dict[tuple[Fraction, Fraction], int] = {
        (p.start, p.end): i for i, p in enumerate(protos)
    }
    out: list[Proto] = list(protos)
    for b in range(1, total_bars):                      # need bar b+1 as the resolution target
        if owner[b][0] != "figuration" or owner[b + 1][0] != "figuration":
            continue
        # Skip families whose second voice cannot carry the raised leading tone (pedal drone, dialogue
        # peer); the sequence's parallel-6th default is fired here and auto-upgraded to a held support
        # downstream. (pedal_degree is NOT the discriminator -- it defaults to 1 on EVERY spec.)
        if getattr(owner[b][1], "figure_family", None) in _APPLIED_DOMINANT_SKIP_FAMILIES:
            continue
        idx: int = by_window[_bar_window(bar=b, bl=bl)]
        nxt: Proto = out[by_window[_bar_window(bar=b + 1, bl=bl)]]
        pb: Proto = out[idx]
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


def apply_planned_secondaries(
    protos: list[Proto], planned: dict[int, tuple[str, str]], bl: Fraction, tracer: Tracer = NULL_TRACER,
) -> list[Proto]:
    """Stamp the applied dominants a Form PLACED up front, bar -> (the key whose dominant the bar is, its
    numeral) -- the solo line draws them after its walk (cello_prelude.md S8.12). The same secondary_target
    branch as the sequence bloom above: the bar's own root must already BE that key's dominant, so the chord
    keeps its root and only its third is raised. A bar whose root is not the target's dominant is a Form
    that planned an impossible chord, and refuses rather than re-rooting it."""
    by_window: dict[tuple[Fraction, Fraction], int] = {(p.start, p.end): i for i, p in enumerate(protos)}
    out: list[Proto] = list(protos)
    for bar, (target, numeral) in sorted(planned.items()):
        idx: int = by_window[_bar_window(bar=bar, bl=bl)]
        here: Proto = out[idx]
        root: int = natural_scale_pcs(key=here.local_key)[here.root_degree - 1]
        assert root == dominant_root(target=target), (
            f"bar {bar}: a planned {numeral} needs a root a fifth above {target}'s tonic, but the bar's "
            f"root is pitch class {root} (degree {here.root_degree} of {here.local_key})")
        out[idx] = replace(here, secondary_target=target, numeral_override=numeral)
        tracer.trace_decision(f"L2h Harmony: bar {bar} is {numeral}, the applied dominant of {target}")
    return out


def dominant_root(*, target: str) -> int:
    """The pitch class of the dominant of key `target`."""
    return (parse_key(target)[0] + _FIFTH_ABOVE) % _PITCH_CLASSES  # lawcheck: L028 pitch-class fold
