"""The realizer's resolution context + position-parameterised selector (recipe_driven_realizer.md S4.5).

Every mined distribution resolves to ONE value by `Locus.stream_index` -- a pure function of the
span's position axes (phrase_index / segment / span_start_bar), a per-FIELD salt (so currency,
contour, direction, run-length, axis each walk their own spread from an independent offset), and a
CONSECUTIVE per-span run ordinal (so within a span the selector walks the spread at consecutive
offsets -- finite-exact, S6.1). No hidden mutable state (V001); no RNG (A005).
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from typing import Callable

from common.domain import GestureCell, HarmonicSlot
from register.skeleton import PosMidi
from realizer.realize_recipe import MinedFigureRecipe

RawNote = tuple[Fraction, Fraction, int, int]     # (onset, duration, natural_midi, degree_1based)
Realizer = Callable[["RealizeCtx"], list[RawNote]]  # each PURE, per-run

# Per-field phase salts (S4.5): distinct offsets so the fields decorrelate.
(_KIND_CURRENCY, _KIND_CONTOUR, _KIND_DIRECTION, _KIND_RUNLEN, _KIND_AXIS,
 _KIND_COMPANION) = range(6)
KIND_CURRENCY: int = _KIND_CURRENCY
KIND_CONTOUR: int = _KIND_CONTOUR
KIND_DIRECTION: int = _KIND_DIRECTION
KIND_RUNLEN: int = _KIND_RUNLEN
KIND_AXIS: int = _KIND_AXIS
KIND_COMPANION: int = _KIND_COMPANION   # T7: which holder sounds under the runner
_KIND_SALT: tuple[int, ...] = (0, 17, 29, 43, 57, 71)  # distinct per-field phase offsets
_MIX_PHRASE, _MIX_SEGMENT, _MIX_SPANBAR = 131, 89, 71   # coprime span-base multipliers


@dataclass(frozen=True)
class Locus:
    """The span's V001 position axes + the genre grain. `is_minor` is INERT in v1 (S2.3: the mine
    ships no per-mode split distributions), carried for the interface only."""
    phrase_index: int
    segment: int
    span_start_bar: int
    base_subdivision: int
    is_minor: bool

    def stream_index(self, *, kind: int, ordinal: int) -> int:
        """Pure selector index. The span base varies cross-span; the per-KIND salt decorrelates
        the fields; `ordinal` (the consecutive per-span run counter 0,1,2,...) walks the spread at
        consecutive offsets so the mined proportions reproduce finite-exact over the span (S6.1)."""
        span_base = (_MIX_PHRASE * self.phrase_index + _MIX_SEGMENT * self.segment
                     + _MIX_SPANBAR * self.span_start_bar)
        return span_base + _KIND_SALT[kind] + ordinal


@dataclass(frozen=True)
class RealizeRoles:
    """Static per-span role info (D011: a line is its ROLE, not a register name)."""
    pos_midi: PosMidi                   # register.skeleton.key_pos_midi(frame_key): pos -> midi
    inst_low: int                       # runner voice compass (concert MIDI)
    inst_high: int
    runner_voice: int                   # the voice index carrying the run (fig_voice)
    holder_voice: int                   # the companion voice index (walk_voice)
    lead_is_upper: bool                 # from register.span_frame.span_roles (L004)


@dataclass(frozen=True)
class RealizeCtx:
    """One run's (or one bar's) resolution context. `bar_start` is the RUN's onset (pack_runs sets
    it to the running cursor); `bar_end` is the bar boundary (R016 truncation); `fig_base_pos` is
    the bar's chord-root diatonic position (register.span_frame._bar_base_positions)."""
    recipe: MinedFigureRecipe
    slot: HarmonicSlot
    bar_start: Fraction
    bar_end: Fraction
    metre: tuple[int, int]
    frame_key: str
    locus: Locus
    roles: RealizeRoles
    fig_base_pos: int
    run_ordinal0: int                   # the CURRENT run's ordinal -- per-run fields (currency, run-len)
    bar_ordinal0: int                   # the BAR's first run ordinal -- bar-stable fields (contour /
    #                                     direction / axis): constant across a bar's runs, so a bar
    #                                     sweeps ONE direction (osc-clean; the arch is a phrase envelope)
    drive_to_finest: bool = False       # the gather's final bar drives in the finest grain into the
    #                                     close (an ear-tuned cadence-approach knob, not a mined field)
    notes_before: int = 0               # notes already laid in THIS bar before this run (pack_runs
    #                                     threads it): the bar-global note index a continuous
    #                                     climbing sweep advances by, so two-apart notes always differ
    #                                     (osc-clean) across run/grain boundaries
    anchor_root: bool = False           # s/violin-capriccio: emit a SINGLE-voice bariolage -- the low
    #                                     chord ROOT recurs every group as the pedal, the ladder rungs
    #                                     climbing between, so one violin plays "bass note, then the
    #                                     arpeggio above" as one line (no double-stop). False = the
    #                                     ordinary root-excluded sweep (every keyboard genre unchanged).
    subject_cell: "GestureCell | None" = None  # s/violin-capriccio: STATE this (transformed) subject
    #                                     ONCE per bar as a single scalar line seated LOWEST-note-at-root,
    #                                     then RUN ON to the barline -- the Ronde-des-Lutins body.
    #                                     None (the default) = not a subject span (every other genre
    #                                     unchanged); when present it overrides the arpeggio sweep.
    register_octave: int = 0            # s/violin-capriccio: diatonic octaves to lift the subject seat
    #                                     (the register ARC). 0 (default) = the low lowest-on-root seat;
    #                                     realize_subject fits the lift to the compass at source.
    breathe: bool = False               # s/violin-capriccio: a BREATH bar -- state the cell, do NOT run
    #                                     on, leaving a short rest at the bar end (default False = fill).
