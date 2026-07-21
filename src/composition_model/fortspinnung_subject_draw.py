"""Deterministic seatable-subject draw (#0164) -- the ONE redraw loop.

A Form that spins subject material through a seat that RESERVES the cell's reach
(``spun_gesture``) can meet a subject whose zones over-reach the budget; such a draw
cannot render, so the Form pre-screens with a NON-throwing ``seats`` predicate and
re-draws DETERMINISTICALLY (a seed offset, no RNG -- A005) until a seatable subject
appears. The predicate is the caller's: fortspinnung gates kopfmotiv + spin model,
the derivation prelude gates kopfmotiv + tail + its derived cells + the per-bar grid
seat. One loop, many gates (A007).

The offset reshapes ONLY the drawn subject: the caller keeps the original ``brief``
(and its seed) for the rest of the pipeline, and the FIRST draw wins for every
already-seating seed, so a seating seed is byte-identical and only an over-reaching
seed re-selects. Never a silent fallback (L021): if no draw seats within the budget
the assert names the caller's requirement (``what``) and the fix.
"""
from __future__ import annotations

import typing
from dataclasses import replace

from common.domain import GeneratedSubjectPair, ResolvedBrief
from subject_source import SubjectSource
from tracer import Tracer

# ~10-20% of minor seeds over-reach naturally, and the per-key rate has a tail (an Em seed
# was measured needing 5 re-draws), so this budget sits comfortably above the observed worst
# case. Exhaustion just reverts to the pre-#0164 hard crash -- but with a fix-naming assert
# (a genuinely pathological config), never a silent degrade (L021). Bounded (L011).
_KOPFMOTIV_REDRAW_ATTEMPTS: int = 12
# A prime stride keeps each re-draw seed clear of the neighbouring natural seeds an operator
# audits (e.g. 1000-1009), so a re-drawn subject is an independent draw, not seed+1's subject.
_REDRAW_SEED_STRIDE: int = 100_003


def draw_seatable_subject(
    *,
    brief: ResolvedBrief,
    subject_source: SubjectSource,
    tracer: Tracer,
    seats: typing.Callable[[GeneratedSubjectPair], bool],
    what: str,
) -> GeneratedSubjectPair:
    """The subject pair passing the caller's ``seats`` gate: the natural draw if it
    passes (byte-identical), else the next deterministic seed-offset draw that does.
    ``what`` names the caller's requirement in the trace and the exhaustion assert."""
    for attempt in range(_KOPFMOTIV_REDRAW_ATTEMPTS):
        draw_brief: ResolvedBrief = (
            brief if attempt == 0
            else replace(brief, seed=brief.seed + attempt * _REDRAW_SEED_STRIDE)
        )
        pair: GeneratedSubjectPair = subject_source.generate(brief=draw_brief)
        if seats(pair):
            if attempt > 0:
                tracer.trace_decision(
                    f"L1 subject draw ({what}): a zone over-reached its seat; re-drew "
                    f"the subject at seed offset {attempt * _REDRAW_SEED_STRIDE} "
                    f"(attempt {attempt + 1})"
                )
            return pair
    assert False, (
        f"no subject satisfying [{what}] in {_KOPFMOTIV_REDRAW_ATTEMPTS} deterministic "
        f"re-draws from seed {brief.seed}; every draw over-reaches a seat gate -- widen "
        f"the seat budgets (figuration.melody_core.head_from_subject) or the subject "
        f"generator's zones/interval vocabulary so a seatable subject exists."
    )
