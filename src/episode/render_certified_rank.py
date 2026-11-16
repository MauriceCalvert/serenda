"""RANK the certified carriers' candidates by the WARNING faults each adds (operator ruling 2026-10-07, CLAUDE.md
S *Out of the rut*; `workflow/survey_2026-10-07_constraints.md` S3 item 5).

A certified candidate is REFUSED only for what the checker files as an ERROR: a note outside its instrument's compass
(`range`, `render_certified_context.clears_compass`), a new cross-rep `literal_repeat` / `masked_resolution`
(`clears_cross_rep`), a copy of the previous exchange rep (the literal repeat its dedup refuses). Every other gate
yields one fault per hit (`priced_faults`), each of a kind `checker.fault_cost` reads as no error, and the candidate is
RANKED instead of dropped:

- a candidate adding no fault seats, the first in the carriers' order -- exactly the one the gates' first survivor was;
- otherwise the rep's search goes on (the joint solve), and the fewest-fault candidate (`Priced`, `better`) seats only
  where that search would have refused the piece: the best-ranked result of a search out of budget, never a refusal.
"""
from __future__ import annotations

from collections.abc import Callable, Iterable
from dataclasses import dataclass

from checker.fault_cost import is_hard_kind
from common.domain import Note
from episode.render_certified_chord import unstated_slots
from episode.render_certified_context import added_part_faults, crossing_faults, unison_faults
from episode.render_certified_seams import ENTRY_SEAM_KIND, seam_faults
from episode.render_refusal import CarrierDecline
from episode.render_seam_clash import SEAM_CLASH_KIND, rep_seam_clash
from episode.render_repetition_frame import _RepFrame, _RepSlice
from episode.render_solve import fewest_priced
from episode.render_types import RepetitionResult, _EpisodeContext, _RepetitionOutput

CHORD_KIND: str = "chord_not_stated"   # the checker's kind for a slot whose chord is left unstated


@dataclass(frozen=True)
class Priced:
    """A certified candidate that clears every hard gate but adds warning *faults* (their kinds, one per hit), seated
    by *path* only as a best-ranked result."""
    output: _RepetitionOutput
    path: str
    faults: tuple[str, ...]

    @property
    def rank(self) -> int:
        """Fewer is better: one unit per fault (`fault_cost`'s unit), and the entry-seam law below every other fault
        (it can fail once): the two-pass it replaces seated an otherwise-clean candidate over a lawful hand-over before
        the joint solve ran -- "the entry seam chooses; it never degrades" (fingerprints W1 S4.7c)."""
        law: int = self.faults.count(ENTRY_SEAM_KIND)
        return 2 * (len(self.faults) - law) + law

    @property
    def seam_only(self) -> bool:
        """Its one fault is the entry-seam law: it seats ahead of the joint solve, as the second pass did."""
        return self.faults == (ENTRY_SEAM_KIND,)


@dataclass(frozen=True)
class Missed:
    """A certified path that seated nothing CLEAN: why (its *decline*, for a refusal to name), and its best-ranked
    candidate, None when no candidate cleared the hard gates."""
    decline: CarrierDecline
    best: Priced | None


@dataclass(frozen=True)
class CascadeMiss:
    """Every certified carrier missed: each one's decline in the order tried, and their best-ranked candidate."""
    declines: tuple[CarrierDecline, ...]
    best: Priced | None


def better(a: Priced | None, b: Priced | None) -> Priced | None:
    """The better-ranked of two candidates, *a* on a tie (the earlier in the carriers' order)."""
    if a is None:
        return b
    if b is None:
        return a
    return b if b.rank < a.rank else a


def seat_or_miss(candidates: Iterable[Priced], decline: Callable[[], CarrierDecline]) -> _RepetitionOutput | Missed:
    """A carrier's verdict over its hard-clean *candidates*, in its order: the first adding no fault seats (read
    lazily, so the search stops there as the gates' first survivor did); else `Missed`, with the fewest-fault one and
    the path's *decline*, read once the candidates are spent (`render_solve.fewest_priced`)."""
    chosen: Priced | None = fewest_priced(candidates, priced=lambda cand: cand.rank)
    if chosen is not None and chosen.rank == 0:
        return chosen.output
    return Missed(decline=decline(), best=chosen)


def priced_faults(
    *, result: RepetitionResult, frame: _RepFrame, sl: _RepSlice, ctx: _EpisodeContext, prev_close: dict[int, int] | None,
    prior_notes: list[Note], chords: bool,
) -> tuple[str, ...] | None:
    """The warning faults seating *result* adds, one kind per hit: each rep seam it breaks (`seam_faults`: a parallel
    into either seam, an unlawful hand-over into the next stamp), each covered slot whose chord it leaves unstated where
    the path owes the chord (*chords*; `unstated_slots`, chord_not_stated), each crossing or unison between one player's
    hands (`crossing_faults`, `unison_faults`; L004 as amended: a cost, keyboards only), each new part fault between
    two players (`added_part_faults`). None when any is a kind the checker files as an ERROR
    (`fault_cost.is_hard_kind`): that candidate is refused, never priced."""
    texture = (crossing_faults(result=result, frame=frame, ctx=ctx) + unison_faults(result=result, frame=frame, ctx=ctx)
               + added_part_faults(result=result, frame=frame, ctx=ctx, prior_notes=prior_notes))
    kinds: tuple[str, ...] = tuple(
        seam_faults(result=result, ctx=ctx, frame=frame, sl=sl, prev_close=prev_close)
        + [CHORD_KIND] * (unstated_slots(result=result, ctx=ctx, frame=frame, prior_notes=prior_notes) if chords else 0)
        + [f.kind for f in texture]
        # A struck 2nd across the episode's seam left untreated (plan_execute.md S7.4.1 (B)/(D)): an ERROR kind.
        + ([SEAM_CLASH_KIND] if rep_seam_clash(result=result, frame=frame, ctx=ctx) else []))
    return None if any(is_hard_kind(kind) for kind in kinds) else kinds
