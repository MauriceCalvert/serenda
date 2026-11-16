"""The per-repetition phase of the episode renderer.

`_render_repetition` realises one episode repetition to a `RepetitionResult`
plus the accumulator updates the caller folds in. It owns the transform
back-off, the pedal/joint-3/pair/organum solve cascade and the seam contracts;
every leaf helper it calls lives in the sibling render_* modules.

FACADE (M008 split): the per-repetition pipeline -- frame / slice / boundary /
transform back-off loop / finalise -- lives in the cohesive sibling modules
`render_repetition_frame` / `_boundary` / `_lines` / `_solve` / `_store`. The
public entry point `_render_repetition` and the module `logger` stay here so
`episode.episode_renderer` (and the white-box test, which reads `rr.logger`)
resolve them from `episode.render_repetition` exactly as before. The pipeline is
a pure move of the original single function's blocks, so the realised music stays
byte-identical.
"""
from __future__ import annotations

import logging
from fractions import Fraction

from episode.episode_planner_schedule import carrier_texture
from episode.render_certified_arpeggio import _certified_arpeggio_output
from episode.render_certified_exchange import _certified_exchange_output
from episode.render_certified_rank import CascadeMiss, Priced, better, priced_faults
from episode.render_entry_seam import entry_seam_boundary
from episode.render_refusal import EXCHANGE_DECLINED, CarrierDecline, reject_infeasible_rep
from episode.render_seam_clash import rep_seam_clash
from episode.render_repetition_boundary import (  # noqa: F401
    _cross_rep_boundary,
)
from episode.render_repetition_frame import (  # noqa: F401
    _RepFrame,
    _RepSlice,
    _build_rep_frame,
    _build_rep_slice,
)
from episode.render_repetition_solve import (  # noqa: F401
    _LoopWin,
    _run_transform_loop,
)
from episode.render_repetition_store import (  # noqa: F401
    _finalise_repetition,
)
from episode.render_types import (
    _EpisodeContext,
    _RepetitionOutput,
)
from tracer import NULL_TRACER, Tracer

logger: logging.Logger = logging.getLogger(__name__)


def _realised(
    output: _RepetitionOutput, *, tracer: Tracer, ctx: _EpisodeContext, frame: _RepFrame,
    r: int, path: str,
) -> _RepetitionOutput:
    """Record WHICH path realised this rep and return *output* unchanged (D003, #0377).

    A REFUSED rep names why every path declined (`render_refusal`); a realised one named
    nothing, so a seed that composes could not be read against one that does not -- which is
    exactly what #0377's hypothesis (iv) needs, since it turns on whether a kadenz rep was
    carried by a certified path or realised under a transform that SUBDIVIDES the re-struck
    note. The record carries the episode's skeleton source, which the `L2 Episode` plan line
    does not, and the transform pair that won, which only the solve loop knows.

    It wraps the RETURN VALUE rather than tracing beside each return because `_render_repetition`
    sits at the M008 function cap: a wrapped return replaces an existing statement and adds none.
    Diagnostic only -- it passes *output* through untouched, so no note changes."""
    tracer.trace_decision(
        f"L2e Episode bar {int(frame.rep_onset / ctx.bar_length) + 1} (rep {r}, "
        f"{ctx.spec.skeleton.source} skeleton, {frame.n_notes} of "
        f"{len(ctx.spec.skeleton.upper_degrees)} skeleton notes, span "
        f"{frame.rep_onset}-{frame.rep_end}): realised by {path}"
    )
    return output


def _render_repetition(
    ctx: _EpisodeContext,
    r: int,
    cumulative_offset: Fraction,
    figure_history: dict[int, list[str]],
    tracer: Tracer = NULL_TRACER,
    prev_close: dict[int, int] | None = None,
    prev_exchange_sig: tuple | None = None,
    prior_notes: list | None = None,
) -> _RepetitionOutput:
    """Render one episode repetition to a `RepetitionResult` plus the
    accumulator updates the caller folds in (the pure-core ruling): the
    resolved `leader_voice` and the cumulative-offset `advance`. Reads only
    the frozen `ctx`, the repetition index `r`, the running
    `cumulative_offset`, and the `figure_history` Rule-of-Three accumulator
    (mutated in place via the figure selectors, then carried forward by the
    caller). No episode-loop state is mutated through closure.

    The body is a thin pipeline over the `render_repetition_*` siblings: build
    the rep frame (roles + span + dominant-prep swap), fragment / transpose /
    range the skeleton, compute the cross-rep boundary veto, run the transform
    back-off loop to a resolved `_LoopWin`, then finalise it to the stored result
    and offset advance."""
    frame = _build_rep_frame(ctx=ctx, r=r, cumulative_offset=cumulative_offset)
    # Illegal-stretch guard (fix-at-source, no fallback): a no-free-tail episode's
    # last statement must REACH the boundary on its own material -- else the renderer
    # would pad the remainder with dead filler (the old grid-stretch noodling). The
    # planner's _fill_schedule keeps this true (whole statements + a directed free
    # tail for any remainder); fail loudly and name it if ever violated. An augment
    # last statement legitimately spans 2x its neighbours.
    if frame.is_last_rep and ctx.spec.target_pitch_level is None:
        last_span: Fraction = ctx.statement_span * (
            2 if ctx.spec.transform_schedule[-1].startswith("augment") else 1
        )
        assert frame.rep_onset + last_span >= ctx.episode_end, (
            f"episode fill UNDERFILLS its gap: the last statement at "
            f"{frame.rep_onset} spans {last_span} but the episode ends at "
            f"{ctx.episode_end}. The renderer would pad the remainder with dead "
            f"filler (the old grid-stretch noodling). Fix the PLANNER, not the "
            f"renderer: episode_planner_build._fill_schedule must leave any "
            f"remainder to the directed free tail, never a short last statement."
        )
    sl = _build_rep_slice(ctx=ctx, r=r, frame=frame)
    carried: _RepetitionOutput | CascadeMiss = _certified_cascade(
        ctx=ctx, r=r, frame=frame, sl=sl, prev_close=prev_close,
        prev_exchange_sig=prev_exchange_sig, prior_notes=prior_notes, tracer=tracer)
    if isinstance(carried, _RepetitionOutput):
        return carried
    if carried.best is not None and carried.best.seam_only:
        # THE ENTRY SEAM CHOOSES; it never degrades (fingerprints W1 S4.7c). The law ranked every
        # certified carrier's candidates (`render_certified_rank.Priced.rank`, below every other
        # fault) and none hands over lawfully, so the best otherwise-clean one seats: a rep is never
        # handed to the joint solve for a seam the joint solve's pinned leader cannot repair either.
        tracer.trace_decision(
            f"L2e Episode bar {int(frame.rep_onset / ctx.bar_length) + 1} (rep {r}): entry seam -- "
            f"no certified candidate hands over lawfully into the next stamp; the carriers seat as "
            f"before (fingerprints W1 S4.7c)")
        return _realised(carried.best.output, tracer=tracer, ctx=ctx, frame=frame, r=r, path=carried.best.path)
    # The joint solve's boundary: at a rep abutting the next stamp the entry-seam law, which its
    # termination prefers (fingerprints W1 S4.7c); else the next rep's opening (#0023).
    boundary = (entry_seam_boundary(ctx=ctx, frame=frame, sl=sl)
                or _cross_rep_boundary(ctx=ctx, frame=frame, sl=sl))
    win, declines = _run_transform_loop(
        ctx=ctx, r=r, frame=frame, sl=sl, boundary=boundary,
        figure_history=figure_history, tracer=tracer, declines=carried.declines,
    )
    if win is not None and (clean := _clean_joint(ctx=ctx, frame=frame, sl=sl, win=win)) is not None:
        return _realised(clean, tracer=tracer, ctx=ctx, frame=frame, r=r, path=f"transform {win.transform_name}")
    # Out of budget (operator ruling 2026-10-07): no path seated clean, so the best-ranked result seats --
    # the certified carriers' fewest-warning candidate or the joint solve's priced win, by the same count
    # (`render_certified_rank.priced_faults`), the certified one on a tie -- and only when there is none
    # is the rep refused (L030).
    joint: Priced | None = None if win is None else _priced_joint(
        output=_finalise_repetition(ctx=ctx, frame=frame, sl=sl, win=win), path=f"transform {win.transform_name}",
        frame=frame, sl=sl, ctx=ctx, prev_close=prev_close, prior_notes=prior_notes if prior_notes is not None else [])
    chosen: Priced | None = better(carried.best, joint)
    if chosen is None:
        reject_infeasible_rep(
            bar=int(frame.rep_onset / ctx.bar_length) + 1, r=r, metre=ctx.metre, declines=declines)
    return _realised(chosen.output, tracer=tracer, ctx=ctx, frame=frame, r=r,
                     path=f"{chosen.path}, best-ranked: {', '.join(chosen.faults) or 'no fault'} priced")


def _clean_joint(
    *, ctx: _EpisodeContext, frame: _RepFrame, sl: _RepSlice, win: _LoopWin,
) -> _RepetitionOutput | None:
    """The joint solve's win as it seats CLEAN: no priced fault, and no struck 2nd across the episode's seam left
    untreated (`render_seam_clash`, plan_execute.md S7.4.1 (B)/(D)) -- else None, and it is ranked with the certified
    candidates (`_priced_joint`), where the clash, an ERROR kind, refuses it."""
    if win.leader_result.priced != 0:
        return None
    output: _RepetitionOutput = _finalise_repetition(ctx=ctx, frame=frame, sl=sl, win=win)
    return None if rep_seam_clash(result=output.result, frame=frame, ctx=ctx) else output


def _priced_joint(
    *, output: _RepetitionOutput, path: str, frame: _RepFrame, sl: _RepSlice, ctx: _EpisodeContext,
    prev_close: dict[int, int] | None, prior_notes: list,
) -> Priced | None:
    """The joint solve's priced win as a candidate ranked beside the certified ones, by the same count; None when it
    adds a fault the checker files as an ERROR."""
    faults: tuple[str, ...] | None = priced_faults(
        result=output.result, frame=frame, sl=sl, ctx=ctx, prev_close=prev_close, prior_notes=prior_notes,
        chords=True)
    return None if faults is None else Priced(output=output, path=path, faults=faults)


def _certified_cascade(
    *, ctx: _EpisodeContext, r: int, frame: _RepFrame, sl: _RepSlice,
    prev_close: dict[int, int] | None, prev_exchange_sig: tuple | None,
    prior_notes: list | None, tracer: Tracer,
) -> _RepetitionOutput | CascadeMiss:
    """The certified carriers in their order -- the scheduled interval exchange, the compound and
    plain arpeggio carriers, the D3 exchange -- returning the first that seats clean, or every
    decline in the order tried for the joint loop's refusal to name (D003, #0377) with the
    carriers' best-ranked candidate (`render_certified_rank`, the earliest carrier's on a tie). Each carrier's candidates
    are ranked by the shared seam faults (`render_certified_seams.seam_faults`), which at a rep abutting the next
    stamp is where the entry-seam law chooses, weighed below every other fault (fingerprints W1 S4.7c)."""
    # Finding 0314: a two-voice episode states its moving half-bar harmony by DIVISION OF LABOUR --
    # one voice arpeggiates the grid chord (root/third/fifth), the other develops a line, the roles
    # trading each bar (BWV 779 b13-14). This covers a MODULATING episode too (Am->C and the like),
    # whose descending chords most need the third stated; the arpeggio spells in one frame key, so a
    # modulating rep only takes a slot whose WHOLE chord is frame-diatonic (`_all_slots_diatonic`),
    # else it falls through rather than fabricate a chromatic.
    # A dominant-PREP rep is EXCLUDED, like the two exchange paths either side of it. The comment
    # here used to claim the b12 case for the arpeggio -- "the arpeggio rides the top while the
    # bass HOLDS its pedal" -- and it does not: the arpeggio's other voice is
    # `arpeggio_dovetail_candidates`' ordinary SUPPORT line, which steps through the chord. So the
    # build-up was offered to an ordinary figure fragment by fragment and the held bass lost it
    # about half the time (#0465: invention E/1126 bars 38-39 alternate pedal, arpeggio, pedal,
    # arpeggio over one two-bar zone). The hold owns the whole stretch (operator ruling), and the
    # pedal is reached on the transform path below, which is where it has always lived.
    # Tried FIRST, because the stepwise certified/joint paths below leave a scale subject's
    # moving-chord third silent. None -> fall through to the existing paths (the additive net);
    # never a degrade (L030).
    # The duetto's SCHEDULED certified interval exchange (duetto_genre.md Device B) is the
    # episode's whole PURPOSE -- exhibiting double counterpoint at the 10th/12th -- so it takes
    # PRIORITY over the finding-0314 arpeggio here (which merely states the moving chord). For every
    # other genre `exchange_interval` is None, so this branch never fires and the arpeggio-first
    # order below is byte-identical. When the scheduled interval cannot seat on this rep the caller
    # falls through exactly as the generic exchange does (graceful, never a throw).
    # Every certified path that declines, in the order tried: a rep the joint loop cannot realise
    # either is refused naming each of them (D003, #0377).
    declines: list[CarrierDecline] = []
    best: Priced | None = None
    if ctx.spec.exchange_interval is not None and not frame.is_prep_rep:
        developed = _certified_exchange_output(
            ctx=ctx, frame=frame, sl=sl, prev_close=prev_close,
            prev_exchange_sig=prev_exchange_sig,
            prior_notes=prior_notes if prior_notes is not None else [],
        )
        if isinstance(developed, _RepetitionOutput):
            return _realised(developed, tracer=tracer, ctx=ctx, frame=frame, r=r,
                             path="certified exchange (scheduled interval)")
        declines.append(developed.decline)
        best = better(best, developed.best)
    # WHICH texture takes this branch is `carrier_texture`, the one statement of the rule the
    # planner reads too: it withholds augment from a carrier texture's schedule, since a carried
    # repetition advances one span and never sounds the augment it would be charged two for.
    if carrier_texture(scoring=ctx.scoring) and not frame.is_prep_rep:
        # Device E (duetto_genre.md S3.3b): a scheduled compound episode tries the two-band
        # compound-melody carrier FIRST -- one line implies two, the pair reads near-three-voice.
        # It recedes to the plain arpeggio below where it cannot seat (a clean chord-stating texture,
        # not a degrade -- L030). ctx.spec.implied_polyphony is False for every other episode of every
        # genre, so that path is byte-identical.
        if ctx.spec.implied_polyphony:
            compounded = _certified_arpeggio_output(
                ctx=ctx, frame=frame, sl=sl, r=r, prev_close=prev_close,
                prev_exchange_sig=prev_exchange_sig,
                prior_notes=prior_notes if prior_notes is not None else [],
                compound=True,
            )
            if isinstance(compounded, _RepetitionOutput):
                return _realised(compounded, tracer=tracer, ctx=ctx, frame=frame, r=r,
                                 path="compound carrier")
            declines.append(compounded.decline)
            best = better(best, compounded.best)
        arped = _certified_arpeggio_output(
            ctx=ctx, frame=frame, sl=sl, r=r, prev_close=prev_close,
            prev_exchange_sig=prev_exchange_sig,
            prior_notes=prior_notes if prior_notes is not None else [],
        )
        if isinstance(arped, _RepetitionOutput):
            return _realised(arped, tracer=tracer, ctx=ctx, frame=frame, r=r,
                             path="plain certified arpeggio")
        declines.append(arped.decline)
        best = better(best, arped.best)
    # D3 (S15 step 3): develop EVERY non-prep rep of an exchange episode from CERTIFIED,
    # dovetailed material -- not only the r >= exchange_at trade reps. The frame's leader voice
    # already encodes the arrangement (plain statement at the home lead, voices exchanged when
    # swapped); the construct-and-select machinery is voice-agnostic, so the one path seats both.
    # This RETIRES the per-rep joint-solve re-solve (`_run_transform_loop`) and its organum
    # fallback on the invention path -- the legacy approximation that seated the weak-beat
    # masked_resolution / exposed_second_over_sustain clashes (S16.4). The seat is judged by the
    # PIECE's own error standard (S18: certify_slice.seat_faults), so a rep is developed unless it
    # would carry a check_piece ERROR. Left on the joint solve: prep reps (a held dominant pedal,
    # not a developed CS) and non-exchange episodes (spec.exchange_at is None -- other genres, S15
    # step 4).
    # The exchange is tried at most once per rep: a declined first attempt above already sits in
    # `declines`, so its presence is the "already tried" guard.
    if (
        ctx.spec.exchange_at is not None and not frame.is_prep_rep
        and EXCHANGE_DECLINED not in declines
    ):
        developed = _certified_exchange_output(
            ctx=ctx, frame=frame, sl=sl, prev_close=prev_close,
            prev_exchange_sig=prev_exchange_sig,
            prior_notes=prior_notes if prior_notes is not None else [],
        )
        # S15(3): no certified candidate is a SUBJECT-SELECTION signal, never the organum
        # fallback (retired, #0312). The drawn subject is not two-voice-developable at this rep
        # by the piece's own standard; the fix is at DRAW time (a developable subject / the S12
        # intricacy ladder), not a degraded seat here.
        if isinstance(developed, _RepetitionOutput):
            return _realised(developed, tracer=tracer, ctx=ctx, frame=frame, r=r,
                             path="certified exchange (D3)")
        declines.append(developed.decline)
        best = better(best, developed.best)
        # S18c: measured, NO subject develops every rep cleanly (the residual hard reps carry a
        # genuine masked_resolution / exposed_second_over_sustain both engines fail), so the
        # S15(3) hard SIGNAL would make almost every compose fail. This is the additive HYBRID
        # the operator's EAR approved (prize_C_0_236, 2026-08-20): the certified development seats
        # what it can (~49 reps) and its flowing dovetail is kept on its SOUND; a hard rep falls
        # through to the joint solve here. See counterpoint_solver_legal_set.md S19.
    return CascadeMiss(declines=tuple(declines), best=best)
