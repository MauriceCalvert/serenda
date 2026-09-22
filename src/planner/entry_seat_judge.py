"""One judgement of one entry SEAT -- the realisation gate's terms, stated once (A007).

Split out of `entry_planner_build._search_anchor_grid` (#0414) because a second reader needs the
very same judgement: `entry_pair_yield` re-decides an entry the grid seated in a fused register,
and a candidate it tries must be priced by exactly the terms the grid prices with, or the two
would disagree about which seat is clean.

A seat is rendered and checked WITH the adjoining stamps' own notes (#0008 seam contract),
answering only for the faults it ADDS over that context's baseline.
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from fractions import Fraction

from common.constants import PIECE_ENDING_SCOPED_KINDS
from common.domain import EntrySpec, GeneratedSubjectPair, GRAIL_DEVICE_TREATMENTS, Note
from planner.entry_planner_crossing import (
    FUSION_MIN_SEPARATION,
    crossing_vertical_count,
    deep_inversion_count,
    muddy_crossing_count,
)
from planner.entry_planner_seam import _new_faults
from planner.entry_seat_ledger import SeatKey, seat_key


@dataclass(frozen=True)
class SeatContext:
    """What every candidate seat of ONE entry is judged against."""
    pair: GeneratedSubjectPair
    bar_length: Fraction
    context: list[Note]                         # the adjoining stamps' own notes (#0008)
    voice_ranges: dict[int, tuple[int, int]]    # each voice's per-body compass (#0111)
    baseline: Counter                           # the faults the context carries on its own
    seats: frozenset[SeatKey]                   # the seats the piece has already sounded


@dataclass(frozen=True)
class SeatVerdict:
    """The gate's terms for one rendered seat."""
    errors: list
    inverted: int
    warnings: int
    crossing: int
    muddy: int
    fusion: int
    reused: int
    notes: list[Note]

    def perfect(self) -> bool:
        """Every grid term clean -- the grid's early return."""
        return (not self.errors and self.inverted == 0 and self.warnings == 0
                and self.crossing == 0 and self.muddy == 0 and self.reused == 0)

    def grid_key(self) -> tuple[int, int, int, int, int, int]:
        """The grid's ranking, lexicographic: errors, then role inversion, then warnings, then the
        two register tiebreakers, then seat reuse (the reasons are in `judge_seat`)."""
        return (len(self.errors), self.inverted, self.warnings, self.crossing, self.muddy,
                self.reused)


def judge_seat(*, candidate: EntrySpec, ctx: SeatContext, cs_voice: int) -> SeatVerdict:
    """Render *candidate* and price it.

    Two kinds the gate does not answer for, for two different reasons. voice_crossing: every entry
    the entry planner builds is a development/peroration entry, and those are crossing-exempt at the
    final gate (driver_spans._plan_spans; idiomatic invertible imitation, #0318 / Bob 2026-08-23).
    PIECE_ENDING_SCOPED_KINDS: an entry is a mid-piece FRAGMENT, and `final_sonority` (#0399) would
    read its stopping point as the piece's close -- an ERROR, the first ranking term (#0050).

    crossing / muddy: a proxy for register OVERLAP and a smear -- tiebreakers after errors and
    warnings, so neither trades a clean vertical for a fault. STRETTO and MIRROR_STRETTO are exempt
    from both: their vertical is the canon's DEVICE, not a free register choice (GRAIL_DEVICE_
    TREATMENTS; the ricercar Dm 1000 bar-22 regression). inverted (#0358) is NOT exempt: a canon may
    cross, it may not turn upside down -- Bach's inventions never cross deeper than 4 semitones.
    fusion (#0414) is not exempt either: the device fixes the OFFSET, the octave is free. reused:
    two entries alike in (key, treatment, lead) render identical bars at the same seat
    (entry_seat_ledger)."""
    from checker.piece_checker import check_piece
    from entry.entry_renderer import render_entry

    notes: list[Note] = render_entry(spec=candidate, pair=ctx.pair, bar_length=ctx.bar_length)
    faults = [
        f for f in _new_faults(
            faults=check_piece(notes=ctx.context + notes, metre=ctx.pair.metre,
                               voice_ranges=ctx.voice_ranges),
            baseline=ctx.baseline)
        if f.kind != "voice_crossing" and f.kind not in PIECE_ENDING_SCOPED_KINDS
    ]
    errors = [f for f in faults if f.severity == "error"]
    lead: int = candidate.lead_voice
    device: bool = candidate.treatment in GRAIL_DEVICE_TREATMENTS
    return SeatVerdict(
        errors=errors,
        inverted=deep_inversion_count(notes=notes, lead_voice=lead, cs_voice=cs_voice),
        warnings=len(faults) - len(errors),
        crossing=0 if device else crossing_vertical_count(
            notes=notes, lead_voice=lead, cs_voice=cs_voice),
        muddy=0 if device else muddy_crossing_count(
            notes=notes, lead_voice=lead, cs_voice=cs_voice),
        fusion=muddy_crossing_count(notes=notes, lead_voice=lead, cs_voice=cs_voice,
                                    min_separation=FUSION_MIN_SEPARATION),
        reused=1 if seat_key(spec=candidate) in ctx.seats else 0,
        notes=notes,
    )
