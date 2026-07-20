"""Deterministic seatable-subject draw for the fortspinnung Form (#0164).

The Form's HEAD renders the generated subject's kopfmotiv as a ``spun_gesture`` whose
seat RESERVES the cell's reach both ways; a subject whose kopfmotiv over-reaches the seat
budget (``kopfmotiv_seats`` -> ``_KOPFMOTIV_REACH_CAP``) cannot be octave-placed and the
seat aborts. Likewise the WHEEL's spin model has a sanity reach budget (``spin_model_seats``
-> ``_SPIN_MODEL_REACH_CAP``); a subject that over-reaches EITHER fails the whole Form -- so
~10-20% of seeds fail (#0164). This module re-draws the subject DETERMINISTICALLY (a seed
offset, no RNG -- A005) until its kopfmotiv AND its spin model both seat.

The offset reshapes ONLY the drawn subject: the caller keeps the original ``brief`` (and its
seed) for the rest of the pipeline, and the FIRST draw wins for every already-seating seed,
so a seating seed is byte-identical and only an over-reaching seed re-selects. Never a silent
fallback (L021): if no draw seats within the budget the assert names the fix.
"""
from __future__ import annotations

from dataclasses import replace

from common.domain import GeneratedSubjectPair, ResolvedBrief
from figuration.melody_core.head_from_subject import kopfmotiv_seats, spin_model_seats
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
    *, brief: ResolvedBrief, subject_source: SubjectSource, tracer: Tracer,
) -> GeneratedSubjectPair:
    """The subject pair whose kopfmotiv AND fort-zone spin model both seat (#0164): the natural
    draw if it seats (byte-identical), else the next deterministic seed-offset draw that does.
    The HEAD's spun_gesture seat reserves the kopfmotiv reach and the WHEEL's sanity budget
    bounds the spin-model reach; a draw that over-reaches EITHER cannot render, so both are
    pre-screened here rather than crashing the seed downstream (~10-20% of seeds over-reach)."""
    for attempt in range(_KOPFMOTIV_REDRAW_ATTEMPTS):
        draw_brief: ResolvedBrief = (
            brief if attempt == 0
            else replace(brief, seed=brief.seed + attempt * _REDRAW_SEED_STRIDE)
        )
        pair: GeneratedSubjectPair = subject_source.generate(brief=draw_brief)
        if kopfmotiv_seats(pair=pair) and spin_model_seats(pair=pair):
            if attempt > 0:
                tracer.trace_decision(
                    f"L1 fortspinnung: kopfmotiv or spin model over-reached the spun seat; "
                    f"re-drew the subject at seed offset {attempt * _REDRAW_SEED_STRIDE} "
                    f"(attempt {attempt + 1})"
                )
            return pair
    assert False, (
        f"no fortspinnung subject whose kopfmotiv AND spin model both seat in "
        f"{_KOPFMOTIV_REDRAW_ATTEMPTS} deterministic re-draws from seed {brief.seed}; "
        f"every draw over-reaches the spun seat -- widen the seat budgets "
        f"(_KOPFMOTIV_REACH_CAP / _SPIN_MODEL_REACH_CAP in figuration.melody_core."
        f"head_from_subject) or the subject generator's kopfmotiv/fortspinnung zone so a "
        f"seatable subject exists."
    )
