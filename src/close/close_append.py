# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""The close engine (S5.10): the final cadence is APPENDED after the declared body -- at plan time.

Every model plans its BODY over ``body_bars`` and places the final ``CadenceSpec`` AT the body's last
bar (the shared `cadence_planner.plan_cadences`, or a model's own spine for the periodic and
ritornello Forms). The close engine then moves that final to resolve at ``body_bars + final.bars``:
the body's spans fill bars ``1..body_bars`` untouched, the close is a SEPARATE appended gesture, and
the piece is ``body_bars + final.bars`` long (`piece_total_bars`). Interior cadences live inside the
body and are not moved. A Form with no cadence stamp at all (the canon, whose coda is body music)
appends nothing and its piece is its body.

This is the ONE placement mechanism for every genre (docs/Tier3_Design/unified_close.md, Stage 3).
It runs INSIDE each model's spine, before the span builder, so that builder sees the cadence bars
past the body and fills the body to its declared length (its cadence-bar reservation is untouched),
the harmonic grid covers the appended bars natively (harmonic_planner's cadence protos), and the
S5.10 post-close gate (`plan_invariants.assert_declared_total_matches_spans`) compares
``total_bars`` (the piece) with ``body_bars`` (what the model declared) -- two genuinely different
numbers. The device-schedule spine re-derives the tiling `build_spans` uses, so the append cannot
happen between spine and spans without breaking their lock-step (A005, L017).
"""
from dataclasses import replace

from common.domain import CadenceSpec, DramaturgicArc


def _final(cadences: list[CadenceSpec]) -> CadenceSpec:
    """The final cadence: the one resolving last."""
    return max(cadences, key=lambda c: c.bar)


def append_final_cadence(*, cadences: list[CadenceSpec], body_bars: int) -> list[CadenceSpec]:
    """``cadences`` with the final re-placed PAST the body: planned to resolve AT the body's last
    bar, it now resolves ``final.bars`` bars after it. Interiors are returned as they are; an empty
    list (a Form with no cadence stamp) is returned empty."""
    if not cadences:
        return []
    final: CadenceSpec = _final(cadences)
    assert final.bar == body_bars, (
        f"the final cadence was planned to resolve at bar {final.bar}, not at the body's last bar "
        f"{body_bars}; a model's spine places the final AT the body end and the close engine moves "
        f"it past it")
    appended: CadenceSpec = replace(final, bar=body_bars + final.bars)
    return [appended if c is final else c for c in cadences]


def piece_total_bars(*, body_bars: int, cadences: list[CadenceSpec]) -> int:
    """The piece's length: the body plus the appended close. Asserts the final WAS appended
    (`append_final_cadence`) and that every interior cadence lies inside the body."""
    if not cadences:
        return body_bars
    final: CadenceSpec = _final(cadences)
    assert final.bar == body_bars + final.bars, (
        f"the final cadence resolves at bar {final.bar}, but an appended {final.bars}-bar close on "
        f"a {body_bars}-bar body resolves at {body_bars + final.bars}; append_final_cadence first")
    past: list[int] = [c.bar for c in cadences if c is not final and c.bar > body_bars]
    assert not past, (
        f"interior cadence(s) resolving at bar(s) {past} lie past the body's last bar {body_bars}; "
        f"only the final is appended")
    return final.bar


def close_bars(*, body_bars: int, cadences: list[CadenceSpec]) -> range:
    """The bars the close engine appended, 1-based: ``body_bars + 1 .. total`` (empty when nothing
    was appended). The S5.10 gate reads its length off THIS range, never off a drawn budget."""
    return range(body_bars + 1, piece_total_bars(body_bars=body_bars, cadences=cadences) + 1)


def pad_arc_to(*, arc: DramaturgicArc, total_bars: int) -> DramaturgicArc:
    """The arc with its tension curve extended to ``total_bars`` by repeating its final value: the
    arc is planned over the BODY (S4.3) and the close sustains the arrival tension, so the scorer's
    plan curve spans the whole piece."""
    curve: list[float] = list(arc.tension_curve)
    assert curve, "the arc has no tension curve to pad"
    assert total_bars >= len(curve), (
        f"cannot pad a {len(curve)}-bar arc down to {total_bars} bars")
    return replace(arc, tension_curve=curve + [curve[-1]] * (total_bars - len(curve)))
