"""CP-SAT subject generation pipeline -- orchestration facade.

The raw single-seed core lives across ``generate_seed_setup`` (compass budget,
per-seed setup, seed/raw drivers), ``generate_candidate_cascade`` and
``generate_candidate_assembly`` (the per-candidate cascade), sharing the frozen
``_SeedContext`` from ``generate_seed_context``; the statement realiser and
hard-fault detectors live in ``generate_statement_gate``. This module keeps the
attempt/retry orchestration (``generate``, ``_run_attempts``,
``_attempt_pair`` and its logging) and the ``statement_pair_faults`` authority --
the code a test monkeypatches ``_attempt_pair`` / ``PAIR_ATTEMPT_WORKERS`` /
``REJECT_CROSSED_MINOR_SECOND`` on -- and re-imports the moved public names so
every external caller resolves them from ``subject_generator.generate``
unchanged (M008 split; behaviour byte-identical).
"""

import logging
from concurrent.futures import ThreadPoolExecutor

from common.domain import (
    GeneratedSubjectPair,
    ResolvedBrief,
)
from theory.sg_constants import (
    LINE_SPAN_SAFETY_CEILING,
)

from subject_generator.generate_statement_gate import (
    _crossed_minor_seconds,
    _pair_gate_keys,
    _pair_statement_faults,
    _realise_pair_statement,
    _realise_statement_notes,
    _statement_hard_faults,
)
from subject_generator.generate_seed_setup import (
    _clamp_to_budget,
    _generate_raw,
    _pair_seats_in_instrumentation,
)
from subject_generator.generate_stretto_rank import (
    STRETTO_RANK_BUDGET,
    is_stretto_rank_genre,
    subject_stretto_richness,
)


_logger: logging.Logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Piece-clean pair gate (v1_3_plan item 11, ruling B: the D013/R015
# common-offset statement walk lives IN the generator -- relocated
# verbatim from driver._generate_piece_clean_pair, same derived-seed
# stride and span cap, so the pipeline output is byte-identical
# including the burned-seed sequence. PR-011/012 attack sampling
# stays as the cheap internal filter; this walk is the authority.
# ---------------------------------------------------------------------------

MAX_PAIR_ATTEMPTS: int = 30
_PAIR_SEED_STRIDE: int = 100_003  # prime stride keeps retry seeds disjoint

# #0027 Move 4: the line-span constraint is now a RELAXABLE cost in the
# continuation / CS solve (LINE_SPAN_SOFT_TARGET, priced by
# LINE_SPAN_EXCESS_PENALTY), so the solve prefers a coupled line and only
# a sanctioned gesture that cannot be kept narrow widens the hand. The
# former hard reject at 13 is demoted to a high SAFETY CEILING that fires
# only on a genuinely unplayable span (a wider subject occupies most of a
# hand by itself: no octave anchoring can then keep the two voices both
# coupled, spacing <= 30, and uncrossed, L004). v1 texture calibration.
MAX_LINE_SPAN_DIATONIC: int = LINE_SPAN_SAFETY_CEILING


def statement_pair_faults(
    subject_degrees: list[int],
    subject_durations: list,
    subject_pitch_levels: list[int],
    cs_degrees: list[int],
    cs_durations: list,
    cs_pitch_levels: list[int],
    brief: ResolvedBrief,
    metre: tuple[int, int],
) -> list:
    """THE single authority for the hard faults the pair gate flags on an
    (upper = subject, lower = cs1) statement: D013 parallels + unprepared
    dissonances in EVERY journey-mode key, plus a HOME-key crossed minor 2nd
    (#0067).

    Both the pair gate (_attempt_pair) and CS selection
    (countersubject._cs_realised_clean) call this, so the gate predicate and
    the predicate the CS solver optimises toward cannot drift -- the drift
    (selection omitting the crossing and using a wider anchor) is what dropped
    gesture heads to enumerated fallback (#0028)."""
    faults: list = []
    for key in _pair_gate_keys(brief=brief):
        faults.extend(_statement_hard_faults(
            subject_degrees=subject_degrees, subject_durations=subject_durations,
            subject_pitch_levels=subject_pitch_levels, cs_degrees=cs_degrees,
            cs_durations=cs_durations, cs_pitch_levels=cs_pitch_levels,
            key=key, metre=metre,
        ))
    # The crossing is mode-dependent, so it is judged in the HOME key alone --
    # the key the audition plays and the ear ruled on (#0067). UNCONDITIONAL
    # since the knob diet (2026-07-21, hardened from the reject_crossed_minor_second
    # flag): the crossed minor 2nd -- the lower-role voice a semitone ABOVE the
    # subject -- is the seed-44 clash the operator's ear rejected (verdict
    # 2026-06-20). A crossed MAJOR 2nd (seeds 13/3331) and an uncrossed minor 2nd
    # (subject above CS) are both tolerated; only the crossed semitone offends.
    faults.extend(_crossed_minor_seconds(notes=_realise_statement_notes(
        subject_degrees=subject_degrees, subject_durations=subject_durations,
        subject_pitch_levels=subject_pitch_levels, cs_degrees=cs_degrees,
        cs_durations=cs_durations, cs_pitch_levels=cs_pitch_levels,
        key=brief.home_key, metre=metre,
    )))
    return faults


# Retry attempts run SERIALLY (W=1). The countersubject solves -- the bulk of
# an attempt's cost -- are now fanned out across a shared, bounded thread pool
# (see countersubject.py `_solve_best_cs_safe`), so one attempt already uses
# every core. Running attempts concurrently on top of that does NOT help: the
# per-attempt SUBJECT solve it would overlap is small, while each speculative
# attempt drags its whole GIL-bound CS SELECTION (a `check_piece` per kept
# candidate) into contention with the others -- measured catastrophic (a
# >15x regression at W=8). Serial attempts keep each attempt on the full pool
# and add no speculative GIL pressure. Byte-identical either way (generate()
# returns the lowest-index passer).
PAIR_ATTEMPT_WORKERS: int = 1


def _attempt_pair(
    brief: ResolvedBrief,
    attempt: int,
    clamp_span: bool = False,
) -> GeneratedSubjectPair | None:
    """Run one raw-generation attempt; return its pair iff it clears the
    line-span cap and the D013/R015 statement walk in every journey mode,
    else None. Attempts are independent (own derived seed, no shared
    mutable state), so they are safe to run concurrently.

    `clamp_span` (#0098): forwarded to the raw generation and the safety
    ceiling. Default False is the natural pass; True (the re-span pass) tightens
    the span budget to the scored consort compass."""
    import dataclasses as _dc
    seed: int = brief.seed + attempt * _PAIR_SEED_STRIDE
    attempt_brief: ResolvedBrief = _dc.replace(brief, seed=seed)
    _logger.info(
        "generating subject pair (seed %d, attempt %d)...", seed, attempt + 1,
    )
    pair: GeneratedSubjectPair = _generate_raw(
        brief=attempt_brief, clamp_span=clamp_span,
    )
    subject_span: int = max(pair.subject_pitch_levels) - min(pair.subject_pitch_levels)
    cs_span: int = max(pair.cs1_pitch_levels) - min(pair.cs1_pitch_levels)
    # #0098: on the natural pass the safety ceiling is MAX_LINE_SPAN_DIATONIC
    # (byte-identical); on the re-span pass it tightens to the scored consort
    # compass, the last line of R014 defence -- a pair wider than the tightest
    # voice's compass is genuinely unplayable (no octave seats it), rejected at
    # generation, not written off the instrument.
    span_ceiling: int = _clamp_to_budget(
        constant=MAX_LINE_SPAN_DIATONIC, brief=brief, clamp_span=clamp_span,
    )
    if max(subject_span, cs_span) > span_ceiling:
        _logger.info(
            "pair from seed %d rejected: line span %d diatonic steps "
            "exceeds the safety ceiling %d (the line-span SOFT cost in the "
            "solve preferred narrower; this pair is genuinely unplayable)",
            seed, max(subject_span, cs_span), span_ceiling,
        )
        return None
    # The pair gate predicate -- the single authority CS selection also calls
    # (statement_pair_faults), so the two cannot drift (#0028). Parallels and
    # unprepared dissonances in every journey-mode key; a crossed minor 2nd in
    # the home key when REJECT_CROSSED_MINOR_SECOND (#0067).
    faults: list = statement_pair_faults(
        subject_degrees=pair.subject_degrees,
        subject_durations=pair.subject_durations,
        subject_pitch_levels=pair.subject_pitch_levels,
        cs_degrees=pair.cs1_degrees,
        cs_durations=pair.cs1_durations,
        cs_pitch_levels=pair.cs1_pitch_levels,
        brief=brief,
        metre=pair.metre,
    )
    if faults:
        _log_statement_rejection(pair=pair, seed=seed, faults=faults)
        return None
    return pair


def _log_statement_rejection(
    pair: GeneratedSubjectPair,
    seed: int,
    faults: list,
) -> None:
    """Surface a statement-walk rejection. A plain enumerated pair is an
    expected retry step (INFO). A GESTURE-born pair is not: a gesture led
    the pool yet its pair hit D013 in the statement walk, so generate()
    will fall back to a plain subject and the gesture's character is lost
    -- that substitution must be VISIBLE (#0028, L021-style), not silent. The fix is the gesture-vs-CS
    coupling at source (#0028 ask 1), not this signal."""
    kinds: list[str] = [f.kind for f in faults]
    if pair.gesture is None:
        _logger.info(
            "pair from seed %d rejected: %d intrinsic statement fault(s): %s",
            seed, len(faults), kinds,
        )
        return
    _logger.warning(
        "gesture %r led the pool for seed %d but its pair was rejected by "
        "the D013/R015 statement walk (%d fault(s): %s); generate() falls "
        "back to an enumerated subject and the gesture's character is lost. "
        "Fix the gesture-vs-CS coupling at source (#0028).",
        pair.gesture, seed, len(faults), kinds,
    )


def _warm_lazy_caches() -> None:
    """Build the module-level lazy caches once, before any concurrency, so
    the parallel attempts only ever read them (the inits are benignly racy
    but warming keeps the first batch from rebuilding them redundantly)."""
    from subject_generator.countersubject import _load_cs_weights
    from theory.gestures import load_head_gestures
    from theory.rhythm_km_templates import _load_km_templates
    _load_km_templates()
    _load_cs_weights()
    load_head_gestures()


def _collect_passers(
    brief: ResolvedBrief,
    attempts: int,
    clamp_span: bool,
    limit: int,
) -> list[GeneratedSubjectPair]:
    """Scan the deterministic derived-seed attempt sequence in order and return
    the first `limit` pairs that clear the line-span cap and the D013/R015
    statement walk (fewer if the budget of `attempts` runs out first). Runs on the
    bounded thread pool, in batches. `limit=1` stops at the LOWEST-index passer --
    byte-identical to the former first-pass-wins loop. `clamp_span` selects the
    natural (#0098 master-identical) or the fallback re-span generation."""
    found: list[GeneratedSubjectPair] = []
    with ThreadPoolExecutor(max_workers=PAIR_ATTEMPT_WORKERS) as pool:
        for base in range(0, attempts, PAIR_ATTEMPT_WORKERS):
            batch: list[int] = list(
                range(base, min(base + PAIR_ATTEMPT_WORKERS, attempts))
            )
            for pair in pool.map(
                lambda a: _attempt_pair(
                    brief=brief, attempt=a, clamp_span=clamp_span,
                ),
                batch,
            ):
                if pair is not None:
                    found.append(pair)
                    if len(found) >= limit:
                        return found
    return found


def _run_attempts(
    brief: ResolvedBrief,
    attempts: int,
    clamp_span: bool,
) -> GeneratedSubjectPair | None:
    """The deterministic derived-seed retry loop: return the LOWEST-index pair
    that clears the line-span cap and the D013/R015 statement walk, or None when
    none of `attempts` does. Byte-identical to a sequential first-pass-wins loop
    (delegates to `_collect_passers` with `limit=1`). This is the FIRST-PASSER
    path every non-stretto genre uses; stretto genres route through
    `_run_attempts_ranked` instead."""
    found: list[GeneratedSubjectPair] = _collect_passers(
        brief=brief, attempts=attempts, clamp_span=clamp_span, limit=1,
    )
    return found[0] if found else None


def _run_attempts_ranked(
    brief: ResolvedBrief,
    attempts: int,
    clamp_span: bool,
) -> GeneratedSubjectPair | None:
    """The stretto-genre selector: enumerate the first STRETTO_RANK_BUDGET
    statement-clean pairs and return the one whose FULL subject strettos RICHEST
    (most, tightest, cleanest viable delays -- `subject_stretto_richness`), not
    the first passer. Same seed -> same enumeration -> same choice (A005): the
    candidates are collected in attempt order and ties break to the lowest attempt
    index (strict `>` keeps the earlier pair).

    When no collected pair strettos at any viable delay (every richness is 0.0)
    the lowest-index passer wins the tie-break -- identical to first-passing, not
    a silent degrade -- and a warning records that no strettoable subject was
    found in the budget, so the piece will state the subject plainly. The
    operator's lever is to raise STRETTO_RANK_BUDGET (brief Design point 3)."""
    found: list[GeneratedSubjectPair] = _collect_passers(
        brief=brief, attempts=attempts, clamp_span=clamp_span,
        limit=STRETTO_RANK_BUDGET,
    )
    if not found:
        return None
    best: GeneratedSubjectPair = found[0]
    best_score: float = subject_stretto_richness(pair=best)
    for pair in found[1:]:
        score: float = subject_stretto_richness(pair=pair)
        if score > best_score:
            best, best_score = pair, score
    if best_score == 0.0:
        _logger.warning(
            "no strettoable subject among %d candidate(s) (seed %d, genre %r, "
            "stretto=%r): every candidate strettos at no viable delay, so the "
            "piece states the subject plainly. Raise STRETTO_RANK_BUDGET to "
            "survey more candidates (brief Design point 3).",
            len(found), brief.seed, brief.genre, brief.stretto,
        )
    return best


def _select_pair(
    brief: ResolvedBrief,
    attempts: int,
    clamp_span: bool,
) -> GeneratedSubjectPair | None:
    """Dispatch attempt selection: a stretto genre (stretto required/expected)
    ranks the first STRETTO_RANK_BUDGET passers by full-subject stretto richness;
    every other genre keeps the byte-identical first-passer path (`_run_attempts`).
    Gating here, not inside the loop, is what keeps non-stretto output unchanged."""
    if is_stretto_rank_genre(brief=brief):
        return _run_attempts_ranked(
            brief=brief, attempts=attempts, clamp_span=clamp_span,
        )
    return _run_attempts(brief=brief, attempts=attempts, clamp_span=clamp_span)


def generate(
    brief: ResolvedBrief,
    max_attempts: int | None = None,
) -> GeneratedSubjectPair:
    """Generate a PIECE-CLEAN subject pair: raw generation along a
    deterministic derived-seed sequence until one passes the full
    D013/R015 statement walk in every journey mode plus the line-span
    cap (D010: the generator prevents; the piece checker still
    detects). Same brief + seed -> same pair, always.

    The deterministic retry attempts run on a thread pool, in batches. For a
    NON-STRETTO genre the LOWEST-index passing pair is returned -- byte-identical
    to the old sequential first-pass-wins loop. For a STRETTO genre (stretto
    required/expected) the first STRETTO_RANK_BUDGET passers are enumerated and
    the one whose FULL subject strettos richest is returned instead
    (`_select_pair` -> `_run_attempts_ranked`): the first statement-clean subject
    often strettos loosely or not at all, so first-passing loses the tight stretto
    the genre calls for. The choice is deterministic (same seed -> same
    enumeration -> same pick; A005). CP-SAT releases the GIL during solve, so the
    attempts overlap; the win is capped at about one attempt's latency, which a
    small pool reaches.

    `max_attempts` defaults to the production `MAX_PAIR_ATTEMPTS` (the D015
    substitution budget, load-bearing for hard seeds -- see #0030). A
    DIAGNOSTIC caller (gesture_sweep, #0029) may pass a lower cap to
    fast-fail dead seeds; because the lowest-index passing pair always
    wins, any cap that is at least as large as a feasible seed's first
    success yields the identical pair -- only seeds whose first success
    lies beyond the cap are reported infeasible. Never lower the
    production default; that would turn slow-success into fast-failure
    batch-wide.

    #0098 (least intervention): the FIRST pass is unclamped -- byte-identical to
    the keyboard for any instrumentation. For scored consort instrumentation, if that natural
    pair's subject does not octave-seat in every recorder voice
    (`_pair_seats_in_instrumentation`), and only then, a SECOND pass re-spans with the
    span budget bound to the tightest voice's compass (R014, A006), yielding a
    narrower seatable subject. A consort subject that already fits the recorder
    (seed 42) never reaches the second pass, so it is generated exactly as
    master does -- no soft target reshapes it into the voices' parallels."""
    attempts: int = MAX_PAIR_ATTEMPTS if max_attempts is None else max_attempts
    assert attempts >= 1, (
        f"max_attempts must be >= 1, got {attempts}; the retry budget "
        f"needs at least one attempt"
    )
    _warm_lazy_caches()
    # Natural pass: master-identical generation (no compass clamp). `_select_pair`
    # first-passes for a non-stretto genre (byte-identical) and enumerate-and-ranks
    # for a stretto genre.
    natural: GeneratedSubjectPair | None = _select_pair(
        brief=brief, attempts=attempts, clamp_span=False,
    )
    if natural is not None and _pair_seats_in_instrumentation(pair=natural, brief=brief):
        return natural
    # The natural subject does not seat in the scored consort compass (or no
    # natural pair survived): re-span bound to the tightest voice (#0098). The
    # keyboard never reaches here (`_pair_seats_in_instrumentation` is always True when
    # instrumentation is None), so the keyboard corpus is byte-identical.
    if brief.instrumentation is not None:
        respanned: GeneratedSubjectPair | None = _select_pair(
            brief=brief, attempts=attempts, clamp_span=True,
        )
        if respanned is not None:
            return respanned
    assert natural is not None, (
        f"No piece-clean pair within {attempts} attempts from seed "
        f"{brief.seed} (neither the natural nor the re-span pass produced one)."
    )
    return natural
