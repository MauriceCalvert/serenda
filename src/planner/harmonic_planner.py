"""HarmonicGrid planner -- per-bar/half-bar functional harmony.

v1_2_plan Phase H item 1: the planner produces a grid of harmonic
functions (T/PD/D plus secondary dominants) covering every bar. It is
constructed AFTER entries/episodes/cadences (it reads their bar
ownership) and consumed at render time: the episode solver takes
chord-tone context from it, the renderers take chromatic spelling
(OD-1/B2 leading tones) from it, and the piece checker takes the
chromatic warrant from it.

Slot assignment by bar owner:
- cadence bars: the cadence's planned harmonies (PD -> D -> T for a
  full cadence, vi for a DC; the dominant for an HC; harmonic-rhythm
  acceleration, item 5), each starting where the stamped template's
  bass arrives on it -- the template is the one authority for the
  cadence's harmonic rhythm (harmonic_planner_cadence, #0393).
- entry bars, when the plan is handed what the entries SOUND (`sounding`, the block-rendered
  invention and duetto): one chord per HARMONIC WINDOW (the half bar where the metre has one),
  chosen from every note the entry's lines sound there -- each non-figural chromatic must be a
  chord tone, a key-arrival bar opens on the tonic unless that excludes it, and the best duration
  fit wins (harmonic_planner_windows, #0462).
- entry bars of the WOVEN sinfonia (`pair`, no `sounding`): its weave lays the surface after the
  grid is planned, so nothing it sounds can be read here; each bar keeps one chord, the best fit of
  the subject's strong-beat degrees (harmonic_planner_lines, harmonic_planner_answer).
- figuration bars: the span's per-bar root, one whole-bar slot -- or, on a `half_bar` piece,
  split at the half with a drawn second chord (harmonic_planner_clock; B3).
- episode bars: a MOVING-bass progression, one root per HALF-bar
  (episode.harmonic_progression, a mined grammar walk; plan_episode_progression).
  Replaces the former single held transposition-root triad, which let the chord-tone
  figure tile one chord across the bar on a non-modulating gap (operator ruling
  2026-08-21). Each episode bar therefore contributes TWO half-bar protos.
- dominant preparation (item 4): episode bars immediately before a
  full cadence are overridden to a V prolongation; the final close
  gets V/V then V (secondary dominant), intermediate PACs one bar
  of V. A bar the caller marks `authored` (the device schedule's
  gather, #0527) is never stamped and no seam pivot arrives on it.

A D-function slot carries the true dominant chord (major third =
leading tone) where the dominant FUNCTIONS: cadences, preps, secondary
dominants, and slots resolving down a fifth into a T slot -- plus, since
L010's amendment (2026-09-22, #0411), EVERY degree-5 slot in a MINOR
local key, whether or not it resolves. A sequence-interior minor v no
longer keeps its natural third: Bach's minor key areas sound their own
leading tone 33 of 36 times (91.7%) and the raise is a property of the
station's interior, not of its cadential edge. In MAJOR nothing changed
-- the plain degree-5 triad already is the dominant there.

The builder is split across cohesive siblings (M008): the function table
(harmonic_planner_functions), the proto type (harmonic_planner_proto), the
per-owner proto builders (harmonic_planner_cadence, harmonic_planner_lines),
the dominant-prep override (harmonic_planner_dominant), and the resolve pass
(harmonic_planner_resolve). This module keeps the grid builder itself and
re-exports the pieces the plan reads.

Spec: docs/Tier4_Specs/harmonic_grid.md.
"""

import logging
from fractions import Fraction

from common.constants import HARMONIC_FUNCTIONS
from common.domain import (
    GeneratedSubjectPair,
    CadenceSpec,
    EntrySpec,
    EpisodeSpec,
    FigurationSpec,
    HarmonicGrid,
    HarmonicSlot,
)
from planner.harmonic_planner_cadence import _cadence_bar_protos
from planner.harmonic_planner_dominant import (
    _apply_dominant_prep,
    _apply_sequence_applied_dominants,
    apply_planned_secondaries,
)
from planner.harmonic_planner_seam import (
    _apply_seam_applied_dominant,
    _apply_seam_applied_dominant_imitative,
)
from planner.harmonic_planner_answer import _entry_window_protos
from planner.harmonic_planner_lines import (
    _entry_bar_proto,
    _episode_bar_protos,
    _figuration_bar_proto,
)
from planner.harmonic_planner_clock import apply_half_bar_clock
from planner.half_bar_clock import ClockContext
from planner.harmonic_planner_sounding import SoundingNote
from planner.harmonic_planner_windows import entry_protos
from planner.harmonic_planner_proto import Proto, _bar_window
from planner.harmonic_planner_resolve import QualityContext, resolve_protos
from planner.seam_grade_draw import SeamGrades
from planner.quality_drawn_slots import drawn_slots
from planner.quality_invariants import validate_quality_invariants
from planner.key_planner import key_at_bar
from theory.metre import bar_length
from tracer import NULL_TRACER, Tracer

_logger: logging.Logger = logging.getLogger(__name__)


def _validate(
    slots: list[HarmonicSlot],
    total_bars: int,
    bl: Fraction,
) -> None:
    assert slots, "harmonic grid is empty"
    assert slots[0].start == Fraction(0), (
        f"grid starts at {slots[0].start}, not 0"
    )
    assert slots[-1].end == total_bars * bl, (
        f"grid ends at {slots[-1].end}, expected {total_bars * bl}"
    )
    for a, b in zip(slots, slots[1:]):
        assert a.end == b.start, (
            f"grid gap/overlap: slot ending {a.end} followed by slot "
            f"starting {b.start}"
        )
    for s in slots:
        assert s.start < s.end, f"empty slot at {s.start}"
        assert s.function in HARMONIC_FUNCTIONS, (
            f"slot at {s.start}: function {s.function!r}"
        )
        assert len(s.chord_pcs) >= 3, (
            f"slot at {s.start}: chord has {len(s.chord_pcs)} pcs"
        )


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------


def _bar_protos(
    kind: str, spec: object, *,
    bar: int, key: str, metre: tuple[int, int],
    sounding: tuple[SoundingNote, ...] | None,
    pair: GeneratedSubjectPair | None,
    is_key_arrival: bool = False,
) -> list[Proto]:
    """The harmony prototypes for one bar, dispatched on its owner *kind*
    (A001: early-return dispatch, not a registry-shaped if/elif chain). A
    cadence bar splits into one or more protos at its template's own harmonic
    rhythm (the template is keyed by metre); entry/figuration bars contribute
    one, episode bars two."""
    if kind == "cadence":
        assert isinstance(spec, CadenceSpec)
        return _cadence_bar_protos(bar=bar, cadence=spec, metre=metre)
    bl: Fraction = bar_length(metre=metre)
    if kind == "entry":
        assert isinstance(spec, EntrySpec)
        assert (sounding is None) != (pair is None), (
            "entry harmony reads EITHER what the entries sound (`sounding`, a block-rendered piece) OR the "
            "subject pair (`pair`, the woven sinfonia) -- pass exactly one"
        )
        # Harmonise an entry's WHOLE span in the entry's OWN key, never the journey
        # key mid-statement. Key arrivals are placed by proportion+jitter
        # (key_planner.allocate_key_bars), span-agnostic, so an arrival can fall
        # INSIDE a multi-bar entry. Keying that spilled bar by key_at_bar would put
        # the new key's harmony under a subject still spelled in the entry key -- a
        # false relation at the seam (the subject's foreign degree against the
        # counter-voice, and the modulation cutting through a thematic statement).
        # An entry is a tonally-stable object; its windows are keyed by spec.local_key
        # (or its tonal answer's key windows) and the modulation waits for the following
        # span boundary (the episode), where baroque practice modulates.
        if sounding is not None:
            return entry_protos(
                bar=bar, entry=spec, bl=bl, metre=metre, sounding=sounding,
                is_key_arrival=is_key_arrival,
            )
        assert pair is not None
        if spec.key_windows:
            return _entry_window_protos(bar=bar, entry=spec, bl=bl, pair=pair)
        return [_entry_bar_proto(
            bar=bar, entry=spec, key=spec.local_key, bl=bl, pair=pair,
            is_key_arrival=is_key_arrival,
        )]
    if kind == "figuration":
        assert isinstance(spec, FigurationSpec)
        return [_figuration_bar_proto(bar=bar, figuration=spec, key=key, bl=bl)]
    assert isinstance(spec, EpisodeSpec)
    return _episode_bar_protos(bar=bar, episode=spec, key=key, bl=bl)


def _apply_harmony_passes(
    *, protos: list[Proto], cadences: list[CadenceSpec],
    key_journey: list[tuple[int, str]], owner: dict[int, tuple[str, object]],
    total_bars: int, bl: Fraction, applied_dominants: bool,
    pivot_seams: bool, tracer: Tracer, seam_grades: SeamGrades | None,
    authored: frozenset[int] = frozenset(),
) -> list[Proto]:
    """The chromatic/dominant proto overrides in order: the cadence dominant-prep, then the opt-in
    sequence applied-dominant and elided-pivot passes. Split from plan_harmonic_grid (M008); each
    pass is a no-op unless its flag/cadence calls for it. *authored* bars keep the harmony their
    model writes itself: no prep stamps them and no pivot arrives on them."""
    protos = _apply_dominant_prep(
        protos=protos, cadences=cadences, owner=owner,
        total_bars=total_bars, bl=bl, tracer=tracer, authored=authored,
    )
    if applied_dominants:
        protos = _apply_sequence_applied_dominants(
            protos=protos, owner=owner, total_bars=total_bars, bl=bl, tracer=tracer,
        )
    if pivot_seams:
        # Both seam pivots run; each no-ops on the other model's bar owners (figuration vs
        # episode), so the device-schedule path stays byte-identical while the imitative model
        # stamps its drawn seam grades (fingerprints W3) on the episode approach. Only the
        # imitative pass reads the grades: the device schedule's pass is not graded yet.
        protos = _apply_seam_applied_dominant(
            protos=protos, key_journey=key_journey, owner=owner,
            total_bars=total_bars, bl=bl, tracer=tracer, authored=authored,
        )
        protos = _apply_seam_applied_dominant_imitative(
            protos=protos, key_journey=key_journey, owner=owner,
            total_bars=total_bars, bl=bl, seam_grades=seam_grades, tracer=tracer,
        )
    return protos


def _bar_owners(
    *,
    entries: list[EntrySpec],
    episodes: list[EpisodeSpec],
    figurations: list[FigurationSpec],
    cadences: list[CadenceSpec],
    total_bars: int,
) -> dict[int, tuple[str, object]]:
    """Map each bar to its single owning span (entry/episode/figuration/cadence),
    asserting the whole-piece coverage the formal-planner invariants guarantee."""
    owner: dict[int, tuple[str, object]] = {}
    for e in entries:
        for b in range(e.bar, e.bar + e.entry_bars):
            owner[b] = ("entry", e)
    for ep in episodes:
        for b in range(ep.start_bar, ep.start_bar + ep.bars):
            owner[b] = ("episode", ep)
    for fg in figurations:
        for b in range(fg.start_bar, fg.start_bar + fg.bars):
            owner[b] = ("figuration", fg)
    for c in cadences:
        for b in range(c.bar - c.bars + 1, c.bar + 1):
            owner[b] = ("cadence", c)
    for bar in range(1, total_bars + 1):
        assert bar in owner, (
            f"bar {bar} has no owner; run validate_plan_invariants first"
        )
    return owner


def plan_harmonic_grid(
    key_journey: list[tuple[int, str]],
    cadences: list[CadenceSpec],
    entries: list[EntrySpec],
    episodes: list[EpisodeSpec],
    total_bars: int,
    metre: tuple[int, int],
    sounding: tuple[SoundingNote, ...] | None = None,
    pair: GeneratedSubjectPair | None = None,
    figurations: list[FigurationSpec] | None = None,
    tracer: Tracer = NULL_TRACER,
    applied_dominants: bool = False,
    pivot_seams: bool = False,
    quality: QualityContext | None = None,
    clock: ClockContext | None = None,
    secondaries: dict[int, tuple[str, str]] | None = None,
    seam_grades: SeamGrades | None = None,
    authored: frozenset[int] = frozenset(),
    walked: frozenset[int] = frozenset(),
) -> HarmonicGrid:
    """Build the per-bar/half-bar functional grid for the whole piece.

    Requires the coverage the formal-planner invariants guarantee:
    every bar owned by exactly one entry, episode, figuration or cadence.
    The imitative model fills entries/episodes and passes `sounding` -- every note its
    entries sound before spelling, the exposition and each later entry -- or, for the woven
    sinfonia whose surface is laid after planning, the subject `pair`; the figuration model
    fills `figurations` (no entry is sounded).

    `applied_dominants` (opt-in, default off; device_schedule sets it): bloom the
    descending-fifths SEQUENCE's supertonic->dominant step (degree 2 -> 5) into a
    secondary dominant V/V, so the spun figure spins the raised leading tone -- the
    corpus-sparse enrichment of a 2-voice fifths chain (one V/V per cycle, NOT a full
    chromatic chain). Root_pc is unchanged (the seat is untouched) and local_key is never
    re-keyed. See `_apply_sequence_applied_dominants`.

    `pivot_seams` (opt-in, default off; the device schedule always sets it, the imitative
    model from the genre's `confirm_key_seams`): voice each interior key seam as an ELIDED
    harmonic pivot -- a secondary dominant of the incoming key (V/incoming) on the outgoing
    bar, carried by the running figure with no cadence and no rhythm change, so a modulation
    is a subtle joint a trained ear hears rather than a stated interior cadence (Bach never
    wrote one). Uses the SAME clash-free secondary_target representation as
    applied_dominants (local_key stays the outgoing key), never a re-keying of local_key.
    See `_apply_seam_applied_dominant` (figuration seams, the plain V/V) and
    `_apply_seam_applied_dominant_imitative` (episode seams, graded).

    `seam_grades` (default None; the imitative model passes one whenever it sets
    `pivot_seams`, fingerprints W3): each interior arrival's drawn grade (light / approach /
    dwell / deceptive, `planner.seam_grade_draw`), which the imitative seam pass stamps on the
    outgoing episode bar. That pass REFUSES an episode seam without it; the device schedule's
    figuration seams do not read it.

    `quality` (opt-in, default None so every existing genre is unchanged; S18, #0290): the
    mined chord-quality table, the piece's own drawn profile and its RNG stream. With it,
    each diatonic slot DRAWS its quality instead of taking the single triad its degree
    implies -- the fix for a planner emitting 8 chord types where Bach plays 18 on the same
    roots. Without it the grid is bit-for-bit what it was. Root motion, span structure,
    cadence placement and length are untouched either way.

    `clock` (opt-in, default None; the device schedule passes one on a `half_bar` piece,
    prelude_break_plan.md S5.3 B3): after every functional pass, split each plain figuration bar
    at its half and draw its second chord (`harmonic_planner_clock`). A bar whose root falls a
    fifth into the next downbeat, and a bar a functional pass authored, keep one chord. Without
    it every figuration bar keeps its one whole-bar slot, as before.

    `secondaries` (opt-in, default None; the solo line passes it, cello_prelude.md S8.12): the applied
    dominants a Form PLACED up front, bar -> (the key whose dominant the bar is, its numeral), stamped on
    the bar's own proto before any pass runs (`apply_planned_secondaries`). Without it no bar is touched.

    `authored` (opt-in, default empty; the device schedule passes its pre-cadence gather's bars, #0527):
    bars whose harmony the composition model writes itself after the grid. The dominant prep does not
    stamp them and no seam pivot arrives on them, so no pass reads a chord that is never heard (the
    half-bar clock read the prep's dead V/V as the next downbeat, prelude C/12 b15). Without it every
    bar takes the passes as before.

    `walked` (opt-in, default empty; the device schedule passes a realised co-run's C bars, A3b): bars the
    figure is planned to walk. The half-bar clock holds them on one chord (`harmonic_planner_clock`), its
    ticket still thrown. Without it every plain bar takes the clock as before."""
    bl: Fraction = bar_length(metre=metre)
    figurations = figurations or []

    owner: dict[int, tuple[str, object]] = _bar_owners(
        entries=entries, episodes=episodes, figurations=figurations,
        cadences=cadences, total_bars=total_bars,
    )

    # The bar that STARTS each key area (the piece start included) is a structural
    # arrival: an entry there opens on the tonic it establishes unless its own chromatic
    # excludes it (see harmonic_planner_windows).
    key_arrival_bars: set[int] = {b for b, _ in key_journey}
    protos: list[Proto] = []
    for bar in range(1, total_bars + 1):
        key: str = key_at_bar(key_journey=key_journey, bar=bar)
        kind, spec = owner[bar]
        protos.extend(_bar_protos(
            kind=kind, spec=spec, bar=bar, key=key, metre=metre, sounding=sounding, pair=pair,
            is_key_arrival=bar in key_arrival_bars,
        ))

    protos = protos if secondaries is None else apply_planned_secondaries(
        protos=protos, planned=secondaries, bl=bl, tracer=tracer)
    protos = _apply_harmony_passes(
        protos=protos, cadences=cadences, key_journey=key_journey, owner=owner,
        total_bars=total_bars, bl=bl,
        applied_dominants=applied_dominants, pivot_seams=pivot_seams, tracer=tracer,
        seam_grades=seam_grades, authored=authored,
    )

    if clock is not None:
        protos = apply_half_bar_clock(protos=protos, owner=owner, metre=metre, clock=clock, walked=walked)
    slots: list[HarmonicSlot] = resolve_protos(protos=protos, quality=quality)
    _validate(slots=slots, total_bars=total_bars, bl=bl)
    grid = HarmonicGrid(slots=tuple(slots))
    if quality is not None:
        # Only a DRAWN grid: an undrawn one takes each degree's single diatonic triad, so
        # consecutive tonic slots legitimately repeat `major` and Q3 would fail on every
        # genre that has not adopted S18 (quality_invariants' own docstring).
        validate_quality_invariants(grid=grid, drawn=drawn_slots(protos=protos))
    _logger.debug("harmonic grid: %d slots over %d bars", len(slots), total_bars)
    return grid
