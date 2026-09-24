"""L004 voice-crossing and #0325 unison-collapse checks for the piece checker.

Two verticals-over-a-pair detectors that share ONE persistent-run engine
(`_persistent_relation_faults`, L017):

- `_check_voice_crossing`: the lower-index voice sounding BELOW the higher-index
  voice for ANY duration (VOICE_CROSSING_MIN_BAR_FRACTION = 0 since the operator
  ruling 2026-08-22: any UNPLANNED crossing is illegal).
- `_check_voice_unison` (#0325): two INDEPENDENT voices sounding the SAME pitch --
  the boundary case of a crossing (the two lines meet before they invert), which
  folds the two-voice frame into one audible line.

Both scope to shared-body voice pairs (#0103) and fold at the same zero-tolerance
threshold. Both are a WARNING (D012 tier, `PIECE_WARNING_KINDS`: demoted from error by the
operator ruling of 2026-08-28, docs/Tier3_Design/checker_bach_calibration.md -- Bach crosses
hands routinely). They differ only in the vertical relation and the span
exemption: crossing excuses a crossing_exempt span; unison excuses that AND a cadence
span (a cadential unison, where two voices converge on the tonic, is idiomatic, not a
mid-phrase collapse). A single voice's DOUBLE-STOP (the duetto's Device D) shares ONE
voice id, so `for_simultaneous_pairs` never pairs it against itself -- a chord is not
two voices colliding, and is never a unison fault. Split out of piece_checker (M008);
re-exported from checker.piece_checker.
"""

from collections.abc import Callable
from fractions import Fraction

from annotation.vocab import voice_full
from common import voice_layout
from common.domain import Note
from common.voice_layout import VoiceLayout
from theory.metre import bar_length

from checker.piece_checker_applicator import (
    _all_voice_pairs,
    for_simultaneous_pairs,
)
from checker.piece_checker_faults import PieceFault, PieceSpan, VerticalPair
from checker.piece_checker_render import at


# The vertical relation the run engine folds over: given the canonical vertical
# (va the upper voice, vb the lower), True iff the pair is in the flagged relation at
# this offset -- crossing: na sounds below nb; unison: na == nb. exempt/threshold are
# the engine's, so a relation is a pure pitch predicate.
_Relation = Callable[[VerticalPair], bool]
# Build the fault for one flagged run [start, end) of a pair (va, vb).
_FaultOf = Callable[[int, int, Fraction, Fraction], PieceFault]


def _persistent_relation_faults(
    by_voice: dict[int, list[Note]],
    metre: tuple[int, int],
    spans: list[PieceSpan] | None,
    voice_bodies: dict[int, str] | None,
    relation: _Relation,
    fault_of: _FaultOf,
    span_is_exempt: "Callable[[PieceSpan], bool]",
) -> list[PieceFault]:
    """The shared engine behind the crossing and unison checks (L017: one run-fold,
    two detectors). Folds each shared-body pair's verticals into maximal RUNS where
    `relation` holds outside a span the detector's `span_is_exempt` excuses, and emits
    `fault_of` for every run at least `min_span` long. VOICE_CROSSING_MIN_BAR_FRACTION
    = 0 makes min_span 0, so a run of any length flags (the zero-tolerance ruling
    2026-08-22). The two detectors differ ONLY in `relation` and `span_is_exempt`."""
    from common.constants import VOICE_CROSSING_MIN_BAR_FRACTION

    min_span: Fraction = bar_length(metre=metre) * VOICE_CROSSING_MIN_BAR_FRACTION
    # (start, end, pairs): `pairs` None exempts EVERY pair in the window -- the imitative entry
    # span, where the whole texture rearranges itself. A set names exactly the pairs the window
    # covers (#0356: a canon exempts its own images, never the composed bass against one of them).
    exempt_windows: list[tuple[Fraction, Fraction, frozenset[tuple[int, int]] | None]] = [
        (s.start, s.end, s.exempt_pairs) for s in (spans or []) if span_is_exempt(s)
    ]

    def exempt(t: Fraction, va: int, vb: int) -> bool:
        pair: tuple[int, int] = (min(va, vb), max(va, vb))
        return any(
            start <= t < end and (pairs is None or pair in pairs)
            for start, end, pairs in exempt_windows
        )

    def rule(verticals: list[VerticalPair]) -> list[PieceFault]:
        faults: list[PieceFault] = []
        run_start: Fraction | None = None
        run_end: Fraction | None = None

        def flush() -> None:
            if (
                run_start is not None
                and run_end is not None
                and run_end - run_start >= min_span
            ):
                faults.append(fault_of(
                    verticals[-1].va, verticals[-1].vb, run_start, run_end,
                ))

        for vp in verticals:
            hit: bool = relation(vp) and not exempt(vp.t, vp.va, vp.vb)
            if hit:
                if run_start is None:
                    run_start = vp.t
                run_end = min(
                    vp.na.onset + vp.na.duration,
                    vp.nb.onset + vp.nb.duration,
                )
                continue
            flush()
            run_start = None
            run_end = None
        flush()
        return faults

    return for_simultaneous_pairs(
        by_voice=by_voice, rule=rule,
        pair_selector=_shared_body_pair_selector(voice_bodies=voice_bodies),
    )


def _check_voice_crossing(
    by_voice: dict[int, list[Note]],
    metre: tuple[int, int],
    spans: list[PieceSpan] | None,
    voice_bodies: dict[int, str] | None = None,
) -> list[PieceFault]:
    """L004 (v1_3_plan item 7): crossing -- the lower-index voice sounding
    BELOW the higher-index voice for ANY duration (operator ruling 2026-08-22,
    VOICE_CROSSING_MIN_BAR_FRACTION = 0) -- outside crossing_exempt spans
    (intentional invertible counterpoint). The #0015 interlocked-register class.

    Topology-scoped (#0103, FD-12): crossing is a fault only between two
    voices that ride the SAME physical body (a keyboard's two hands lose
    their hand identity, #0015). Voices on distinct bodies (a consort) each
    ride an independent instrument, where register inversion is idiomatic
    counterpoint, not a fault -- so the rule visits shared-body pairs only.
    `voice_bodies` None keeps the historic all-pairs (keyboard) behaviour."""
    return _persistent_relation_faults(
        by_voice=by_voice, metre=metre, spans=spans, voice_bodies=voice_bodies,
        relation=lambda vp: vp.na.pitch < vp.nb.pitch,
        fault_of=lambda va, vb, start, end: _crossing_fault(
            va=va, vb=vb, start=start, end=end, metre=metre, layout=voice_layout.from_present(indices=by_voice)),
        span_is_exempt=lambda s: s.crossing_exempt,
    )


def _check_voice_unison(
    by_voice: dict[int, list[Note]],
    metre: tuple[int, int],
    spans: list[PieceSpan] | None,
    voice_bodies: dict[int, str] | None = None,
) -> list[PieceFault]:
    """#0325: a UNISON collapse -- two INDEPENDENT voices (distinct voice ids, a
    shared body) sounding the exact SAME pitch for ANY duration, outside
    crossing_exempt spans. The boundary case of a crossing (`==` where the crossing
    check reads `<`): the two lines meet on one pitch and the two-voice texture
    folds into a single audible line, then typically recovers by a wide leap.

    Same zero-tolerance threshold and shared-body / crossing_exempt scoping as
    `_check_voice_crossing` (both are L004's spirit). A single voice's double-stop
    (Device D) is ONE voice id and is never paired against itself, so a chord is not
    flagged; only two SEPARATE voices landing on one pitch is. An OCTAVE (12 apart)
    is two distinct pitches, not a collapse, and does not fire (`==` is exact).

    Exempt inside a CADENCE span as well as a crossing_exempt span: two voices
    converging on the tonic at a cadence is an idiomatic arrival (the species rule
    permits a unison on the final note), not a mid-phrase texture collapse -- so the
    finding's mid-flow collapses still fire while a cadential unison does not."""
    from common.constants import PIECE_CADENCE_SPAN_PREFIX
    return _persistent_relation_faults(
        by_voice=by_voice, metre=metre, spans=spans, voice_bodies=voice_bodies,
        relation=lambda vp: vp.na.pitch == vp.nb.pitch,
        fault_of=lambda va, vb, start, end: _unison_fault(
            va=va, vb=vb, start=start, end=end, metre=metre, layout=voice_layout.from_present(indices=by_voice)),
        span_is_exempt=lambda s: (
            s.crossing_exempt or s.name.startswith(PIECE_CADENCE_SPAN_PREFIX)),
    )


def _shared_body_pair_selector(
    voice_bodies: dict[int, str] | None,
) -> Callable[[list[int]], list[tuple[int, int]]]:
    """The pair_selector the crossing/unison checks apply their rule over:
    shared-body voice pairs only (#0103). Two voices share a body iff `voice_bodies`
    maps them to the same id (`Scoring.voice_bodies`). When `voice_bodies` is None
    (partial fixtures / no scoring) every pair is shared -- the historic
    all-pairs keyboard behaviour, so the keyboard corpus is byte-identical."""
    if voice_bodies is None:
        return _all_voice_pairs

    def selector(voices: list[int]) -> list[tuple[int, int]]:
        missing: list[int] = [v for v in voices if v not in voice_bodies]
        assert not missing, (
            f"_check_voice_crossing: voice_bodies has no body for voices "
            f"{missing}; the driver must map every voice to its instrument "
            f"body (Scoring.voice_bodies) before scoping the crossing check"
        )
        return [
            (va, vb) for va, vb in _all_voice_pairs(voices)
            if voice_bodies[va] == voice_bodies[vb]
        ]

    return selector


def _crossing_fault(
    va: int,
    vb: int,
    start: Fraction,
    end: Fraction,
    metre: tuple[int, int],
    layout: VoiceLayout,
) -> PieceFault:
    return PieceFault(
        kind="voice_crossing",
        onset=start,
        voices=(va, vb),
        detail=(
            f"the {voice_full(va, layout)} sounds below the {voice_full(vb, layout)} from "
            f"{at(onset=start, metre=metre)} to {at(onset=end, metre=metre)} "
            f"(unplanned crossing, L004; hand identity lost, #0015)"
        ),
    )


def _unison_fault(
    va: int,
    vb: int,
    start: Fraction,
    end: Fraction,
    metre: tuple[int, int],
    layout: VoiceLayout,
) -> PieceFault:
    return PieceFault(
        kind="voice_unison",
        onset=start,
        voices=(va, vb),
        detail=(
            f"the {voice_full(va, layout)} and the {voice_full(vb, layout)} sound the same pitch from "
            f"{at(onset=start, metre=metre)} to {at(onset=end, metre=metre)} "
            f"(unison collapse of the two-voice texture, #0325; L004 boundary)"
        ),
    )
