"""Which phrase ends can BREATHE, and in which tier (the BR design's S3.3): plan facts only, read off the grid and the
spans' planned textures, before fill 1.

Let W be the phrase end's last chord window (it ends at the barline) and V the window sounding just before it.

- **Suitable** iff W is at least one felt beat; W's chord holds a perfect fifth (a diminished or half-diminished
  chord is unstable to land on); and an approach exists: the window the approach lies in (W itself where a plain
  breath lands inside it, else V) is the outgoing runner's spun window (a hand-over below); and the geometry
  serves it at the piece's tempo (the bar's second half under the span cap, a heard release in the span:
  `planner.phrase_breath_geometry`), else no breath is sized off the rule and the walk moves on.
- **Comma-capable** iff W is its key's tonic triad (root the local tonic, function T) and V that key's dominant (root a
  fifth above, major or dom7, not a final-prep slot), both under the same runner: the plan's own V -> I (R-2: no
  harmony is ever stamped to make one). (BR.1b's one-seat test, an upper runner's comma refused where the plan seats
  V's third away from W's leading tone, was dropped by his answer 6, 2026-10-07, survey_2026-10-07_constraints S5:
  "prefer the comma".)
  - the **full comma** where W is at most two felt beats and the span cap long (his exemplar's half bar);
  - the **thinning comma** where W is longer, with a felt beat after the arrival;
- **Plain** otherwise: the landing and release on W's own chord. At a HAND-OVER (R-7) whose window before the
  landing is another part's turn, the plain breath lands inside W -- its span at most W less one felt beat -- so the
  OUTGOING runner, whose turn ends there, walks its own approach and lands (his answer 6, 2026-10-07; it was
  "unsuitable: no approach"). Where W holds no such span -- a one-felt-beat bar, 3/8: every refused hand-over of the
  2026-10-07 seed set -- it stays unsuitable: landing on W's start with no approach of its own was tried and stopped
  at fill 1, whose approach holds at least one note (`phrase_breath_approach.tiled`), so it is design work.

The phrase end's site (`common.domain_breath.BreathSite`) carries the geometry `planner.phrase_breath_geometry`
sizes; an unsuitable one carries the reason the trace prints.
"""
from __future__ import annotations

from collections.abc import Mapping
from fractions import Fraction

from common.constants import HARMONIC_FUNCTION_TONIC, PIECE_THIRD_SEMITONE_CLASSES, SPUN_FIGURE_FAMILIES
from common.constants_piece import PIECE_OCTAVE_SEMITONES
from common.constants_figuration import FIGURE_FAMILY_CORUN
from common.constants_texture import CORUN_MIN_BARS
from common.constants_breath import (
    BREATH_SPAN_CAP_SECONDS,
    BREATH_TIER_COMMA,
    BREATH_TIER_PLAIN,
    BREATH_TIER_THINNING,
    COMMA_MAX_FELT_BEATS,
)
from common.domain import FigurationSpec, HarmonicGrid, HarmonicSlot
from common.domain_breath import BreathSite
from planner.phrase_breath_geometry import approach_of, landing_of, release_of
from register.chord_window import ChordWindow, bar_windows
from register.span_frame import texture_of
from theory.chord_spelling import QUALITY_OFFSETS, identify_quality
from theory.harmony_scale import parse_key
from theory.tempo_seconds import seconds_of

_PERFECT_FIFTH: int = 7                                    # semitones: the interval a stable landing chord holds
_DOMINANT_QUALITIES: frozenset[str] = frozenset({"major", "dom7"})   # a dominant V is a major triad or a dom7
_SHORT_WINDOW: str = "last window under a felt beat"
_NO_APPROACH: str = ("no approach: the window before the landing is another part's turn, and the outgoing runner's own "
                     "window holds no approach a felt beat in (a one-felt-beat bar: fill 1 walks an approach of at "
                     "least one note)")
_NO_SPAN: str = (f"no span: the least the rule allows (the bar's second half, or the last window where shorter) is "
                 f"over the {float(BREATH_SPAN_CAP_SECONDS):.2f} s cap at this tempo")
_NO_RELEASE: str = "no release: no legal silence of a quarter second fits half the span at this tempo"


def assess(*, bar: int, kinds: frozenset[str], spans: Mapping[int, FigurationSpec], harmonic_grid: HarmonicGrid,
           bar_length: Fraction, felt: Fraction, tempo_bpm: int) -> tuple[str, BreathSite | None, str | None]:
    """(W's chord, the phrase end's site or None, why it is unsuitable or None) for the phrase end at *bar*."""
    windows = bar_windows(bar=bar, bar_length=bar_length, grid=harmonic_grid)
    last = windows[-1]
    before_bar = bar if len(windows) > 1 else bar - 1
    before_windows = windows if len(windows) > 1 else bar_windows(bar=before_bar, bar_length=bar_length,
                                                                  grid=harmonic_grid)
    before = before_windows[-2] if len(windows) > 1 else before_windows[-1]
    chord = f"{last.slot.numeral} in {last.slot.local_key}"
    why = _unstable(last=last, felt=felt)
    if why is not None:
        return chord, None, why
    same_runner = _same_runner(before=spans.get(before_bar), spec=spans[bar])
    capable = same_runner and comma_capable(last=last.slot, before=before.slot)
    room = last.win_end - last.win_start
    tier = tier_of(comma_capable=capable, room=room, felt=felt, tempo_bpm=tempo_bpm)
    geometry = landing_of(tier=tier, window_start=last.win_start, barline=last.win_end, felt=felt,
                          bar_length=bar_length, tempo_bpm=tempo_bpm)
    if geometry is None:
        return chord, None, _NO_SPAN
    in_last = tier == BREATH_TIER_PLAIN and geometry[0] > last.win_start
    if not (in_last or before_bar == bar or same_runner):
        # A hand-over (module docstring): the outgoing runner approaches and lands inside its own window, one felt
        # beat in.
        geometry = landing_of(tier=tier, window_start=last.win_start + felt, barline=last.win_end, felt=felt,
                              bar_length=bar_length, tempo_bpm=tempo_bpm)
        if geometry is None:
            return chord, None, _NO_APPROACH
        in_last = True
    crowded = _corun_crowded(bar=bar, approach_bar=bar if in_last else before_bar, spans=spans)
    if crowded is not None:
        return chord, None, crowded
    release = release_of(span=geometry[2], tempo_bpm=tempo_bpm)
    if release is None:
        return chord, None, _NO_RELEASE
    return chord, _site(bar=bar, kinds=kinds, tier=tier, last=last, approach_window=last if in_last else before,
                        geometry=(*geometry, release), felt=felt, tempo_bpm=tempo_bpm,
                        dominant_root_pc=None if tier == BREATH_TIER_PLAIN else before.slot.root_pc), None


def _corun_crowded(*, bar: int, approach_bar: int, spans: Mapping[int, FigurationSpec]) -> str | None:
    """Why a phrase end on a CO-RUN turn's last bar is unsuitable (A3b, design S4.1): its approach, from
    *approach_bar*, leaves fewer than `CORUN_MIN_BARS` of the turn running before it. None off a co-run."""
    if spans[bar].figure_family != FIGURE_FAMILY_CORUN:
        return None
    first = bar
    while first - 1 in spans and spans[first - 1].figure_family == FIGURE_FAMILY_CORUN:
        first -= 1
    return None if approach_bar - first >= CORUN_MIN_BARS else (
        f"inside the co-run b{first}-{bar}: its approach leaves {approach_bar - first} running bar(s), under "
        f"{CORUN_MIN_BARS}")


def _unstable(*, last: ChordWindow, felt: Fraction) -> str | None:
    """Why W cannot be landed on (under a felt beat; no perfect fifth in its chord), or None."""
    if last.win_end - last.win_start < felt:
        return _SHORT_WINDOW
    quality = identify_quality(root_pc=last.slot.root_pc, pcs=last.slot.chord_pcs)
    if _PERFECT_FIFTH not in QUALITY_OFFSETS.get(quality, frozenset()):
        return f"unstable chord ({quality}): no perfect fifth"
    return None


def _site(*, bar: int, kinds: frozenset[str], tier: str, last: ChordWindow, approach_window: ChordWindow,
          geometry: tuple[Fraction, Fraction | None, Fraction, Fraction], felt: Fraction, tempo_bpm: int,
          dominant_root_pc: int | None) -> BreathSite:
    landing, arrival, span, release = geometry
    return BreathSite(
        bar=bar, kinds=kinds, tier=tier, window_start=last.win_start, barline=last.win_end,
        release=last.win_end - release, landing=landing, arrival=arrival,
        approach=approach_of(approach_window_start=approach_window.win_start,
                             into=landing if arrival is None else arrival, span=span),
        span=span, felt=felt, seconds=seconds_of(duration=landing, tempo_bpm=tempo_bpm), root_pc=last.slot.root_pc,
        upper_landing_pc=upper_landing_pc(slot=last.slot, tier=tier), dominant_root_pc=dominant_root_pc)


def _same_runner(*, before: FigurationSpec | None, spec: FigurationSpec) -> bool:
    """The window before the phrase end's last bar lies in a spun, accompanied span under the same runner."""
    if before is None or before.figure_family not in SPUN_FIGURE_FAMILIES or texture_of(spec=before).runner_alone:
        return False
    return texture_of(spec=before).runner == texture_of(spec=spec).runner


def comma_capable(*, last: HarmonicSlot, before: HarmonicSlot) -> bool:
    """W is its key's tonic triad and V that key's dominant, no final-prep slot: the plan's own V -> I."""
    tonic = parse_key(last.local_key)[0]
    return (last.root_pc == tonic and last.function == HARMONIC_FUNCTION_TONIC
            and before.root_pc == (tonic + _PERFECT_FIFTH) % PIECE_OCTAVE_SEMITONES
            and identify_quality(root_pc=before.root_pc, pcs=before.chord_pcs) in _DOMINANT_QUALITIES
            and not before.is_dominant_prep)


def tier_of(*, comma_capable: bool, room: Fraction, felt: Fraction, tempo_bpm: int) -> str:
    """The full comma into a tonic window of at most two felt beats and the cap; the thinning comma into a longer one
    with a felt beat after the arrival; plain otherwise."""
    if comma_capable and room <= COMMA_MAX_FELT_BEATS * felt and seconds_of(
            duration=room, tempo_bpm=tempo_bpm) <= BREATH_SPAN_CAP_SECONDS:
        return BREATH_TIER_COMMA
    if comma_capable and room - felt >= felt:
        return BREATH_TIER_THINNING
    return BREATH_TIER_PLAIN


def upper_landing_pc(*, slot: HarmonicSlot, tier: str) -> int:
    """The upper part's landing tone: the tonic at a full comma, else W's third -- its root where the third is an
    applied dominant's raised leading tone, which the principal's own exclusion forbids (`raised_natural_pcs`)."""
    if tier == BREATH_TIER_COMMA:
        return slot.root_pc
    thirds = [pc for pc in slot.chord_pcs if (pc - slot.root_pc) % PIECE_OCTAVE_SEMITONES in PIECE_THIRD_SEMITONE_CLASSES]
    assert len(thirds) == 1, (
        f"the {slot.numeral} in {slot.local_key} sounds thirds {sorted(thirds)} over its root: a landing chord holding "
        f"a perfect fifth holds exactly one third")
    return slot.root_pc if (thirds[0] - 1) % PIECE_OCTAVE_SEMITONES in slot.raised_natural_pcs else thirds[0]
