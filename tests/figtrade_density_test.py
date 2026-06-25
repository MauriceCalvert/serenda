"""Falsifiable tests for the figure-trading slow-line density arc (finding #0099).

In a bass-led figuration span the SLOW upper line must breathe a clear margin
BELOW the running figure across the WHOLE span — sparser, not denser, where the
figure is busiest. The pre-fix slow line was the figure's arithmetic complement
(``total - figure_count + tension``): when the figure's harmonic tension peaked
mid-span the complement floored NEAR the figure (the bug's bar-15 9/9), narrowing
the fast/slow contrast the trade exists for. The fix sizes the slow line from its
OWN descending arc (rhythm_budget._trade_slow_centre), capped a clear margin below
the figure.

These tests ship the fixture the fix must reject: the bug's exact mid-span inputs
(a dense figure under high harmonic tension on a drive bar). The pre-fix
``bass_note_band`` returned a band centred at the figure's own count for that
fixture (9/9); the arc-sized band must hold a clear margin below it. The
integration test then pins the property on the composed prelude across seeds.
"""

from fractions import Fraction
from collections import defaultdict

from driver import compose
from figuration.rhythm_budget import bass_note_band, soprano_count_range

_M: tuple[int, int] = (4, 4)
_BL: Fraction = Fraction(1)

# The slow line must always stay at least this far below the figure (the trade's
# fast/slow gap) and be meaningfully sparser where the figure peaks. These mirror
# the finding's acceptance bar; a regression that lets the slow line creep up
# trips them.
_MIN_MARGIN_BELOW_FIGURE: int = 2          # slow_count <= figure_count - 2 always
_SPARSE_FRACTION_AT_PEAK: Fraction = Fraction(3, 5)  # slow <= 0.6 * figure where figure densest


# ---------------------------------------------------------------------------
# Unit: the bug fixture — a dense figure under peak tension on a drive bar.
# ---------------------------------------------------------------------------


def check_trade_slow_band_stays_below_a_dense_figure_under_peak_tension() -> None:
    """The bass-led (variety_index set) slow-line band must hold a clear margin
    below the figure even at the bug's worst inputs: a dense figure (count 9)
    under peak harmonic tension (5, a vii chord) on a drive bar. The pre-fix
    complement (``13 - 9 + 5 + drive`` floored to ``contour+1``) centred the band
    at the FIGURE'S OWN count (9) — the muddy bar-15 9/9. The arc-sized band must
    sit at least _MIN_MARGIN_BELOW_FIGURE below the figure.

    Falsifiable: a slow line re-coupled to the figure's tension/complement (the
    reverted bug) returns a band centred at or just under the figure for this
    fixture, and the assertion fails."""
    figure_count: int = 9
    lo, hi = bass_note_band(
        soprano_count=figure_count, drive=True, tension=5, contour_steps=3,
        metre=_M, bar_length=_BL, variety_index=2,   # the bug's mid-span bar
    )
    assert hi <= figure_count - _MIN_MARGIN_BELOW_FIGURE, (
        f"the bass-led slow line bands at {(lo, hi)} against a figure of "
        f"{figure_count} — it must stay at least {_MIN_MARGIN_BELOW_FIGURE} "
        f"attacks below the figure, not floor near it (#0099)"
    )


def check_trade_slow_band_ignores_the_figures_harmonic_tension() -> None:
    """The bass-led slow line must NOT thicken with the figure's harmonic tension
    — that coupling was the bug (``complement = total - figure + tension`` floored
    the slow line near the figure exactly where mid-span tension peaked, the muddy
    9/9). The arc-sized slow line is independent of *tension*, so a dense figure
    under PEAK tension still leaves it a clear margin below.

    Falsifiable: the pre-fix band rose one attack per unit of tension, so at
    tension 5 it returned a count 5 higher than at tension 0 — for a figure of 9
    that lifts the slow line from 4 to the figure's own 9 (the bug). This pins the
    slow line FLAT across tension and well below the figure at the worst case."""
    figure_count: int = 9
    calm = bass_note_band(
        soprano_count=figure_count, drive=True, tension=0, contour_steps=1,
        metre=_M, bar_length=_BL, variety_index=2,
    )
    tense = bass_note_band(
        soprano_count=figure_count, drive=True, tension=5, contour_steps=1,
        metre=_M, bar_length=_BL, variety_index=2,
    )
    assert tense == calm, (
        f"the bass-led slow line thickened with harmonic tension: tension 0 -> "
        f"{calm}, tension 5 -> {tense}; the singing line must follow its OWN arc, "
        f"not the figure's tension-driven complement (#0099)"
    )
    assert tense[1] <= figure_count - _MIN_MARGIN_BELOW_FIGURE, (
        f"under peak tension the slow line bands at {tense} against a figure of "
        f"{figure_count} — it must stay {_MIN_MARGIN_BELOW_FIGURE} attacks below "
        f"the figure regardless of tension (#0099)"
    )


def check_trade_slow_band_breathes_wider_as_the_figure_peaks() -> None:
    """Across the figure's OWN dynamic range, the bass-led slow line is sparser
    (or equal), never denser, where the figure is BUSIER — it follows its own
    descending arc (D005, #0099). At the figure's peak the slow line is
    meaningfully sparse (<= _SPARSE_FRACTION_AT_PEAK of it)."""
    fig_min, fig_max = soprano_count_range(metre=_M, bar_length=_BL)
    # Hold contour and oscillation fixed (variety_index 0 -> no oscillation, a
    # 1-step contour floor) so the comparison isolates the figure's intensity.
    centres: list[int] = []
    for figure_count in range(fig_min, fig_max + 1):
        lo, hi = bass_note_band(
            soprano_count=figure_count, drive=False, tension=0, contour_steps=1,
            metre=_M, bar_length=_BL, variety_index=0,
        )
        assert lo == hi, (lo, hi)  # radius 0: the band is its centre
        centres.append(hi)
    assert centres[-1] <= centres[0], (
        f"the slow line did not breathe wider as the figure peaked: centres "
        f"{centres} for figure counts {fig_min}..{fig_max} (#0099)"
    )
    assert centres[-1] <= _SPARSE_FRACTION_AT_PEAK * fig_max, (
        f"at the figure's peak ({fig_max}) the slow line bands at {centres[-1]} — "
        f"not meaningfully sparse (<= {_SPARSE_FRACTION_AT_PEAK} * {fig_max}); the "
        f"singing line must breathe under the busiest figure (#0099)"
    )


# ---------------------------------------------------------------------------
# Integration: the composed bass-led span breathes below the figure throughout.
# ---------------------------------------------------------------------------


def _bass_led_density_table(seed: int) -> list[tuple[int, int, int]]:
    """(bar, slow_v0_attacks, figure_v1_attacks) for every bar of every bass-led
    span in a trading prelude."""
    r = compose(
        brief_dict={
            "genre": "prelude", "seed": seed, "home_key": "C",
            "figure_trading": True,
        },
        output_dir=None, total_bars=34, trace=False, humanise_profile=None,
    )
    bl: Fraction = r.plan.bar_length
    v0: dict[int, int] = defaultdict(int)
    v1: dict[int, int] = defaultdict(int)
    for n in r.notes:
        bar: int = int(n.onset / bl) + 1
        (v0 if n.voice == 0 else v1)[bar] += 1
    rows: list[tuple[int, int, int]] = []
    for fg in sorted(r.plan.figurations, key=lambda f: f.start_bar):
        if fg.lead_role != "bass":
            continue
        for bar in range(fg.start_bar, fg.start_bar + fg.bars):
            rows.append((bar, v0[bar], v1[bar]))
    return rows


def check_bass_led_slow_line_keeps_a_clear_margin_below_the_figure() -> None:
    """In every bass-led bar of the composed trading prelude the slow line sits a
    clear margin below the figure (slow <= figure - _MIN_MARGIN_BELOW_FIGURE) —
    no bar where the slow line approaches the figure's pace (the muddy mid-span
    the finding rejected). Pinned across three seeds so it is not a single-seed
    accident.

    Falsifiable: the pre-fix engine produced bar-15 9/9 and bar-22 9/10 for
    seed 3331 — slow == figure (margin 0/1) — which this assertion rejects."""
    for seed in (3331, 42, 13):
        rows = _bass_led_density_table(seed=seed)
        assert rows, f"seed {seed}: no bass-led span in the trading prelude"
        for bar, slow, fig in rows:
            assert slow <= fig - _MIN_MARGIN_BELOW_FIGURE, (
                f"seed {seed} bar {bar}: slow line {slow} attacks against figure "
                f"{fig} — only {fig - slow} apart; the singing line must breathe "
                f"at least {_MIN_MARGIN_BELOW_FIGURE} attacks below the running "
                f"figure across the WHOLE span (#0099)"
            )


def check_bass_led_slow_line_is_sparse_where_the_figure_is_densest() -> None:
    """Where the figure is at its busiest within a bass-led span, the slow line
    is meaningfully sparser (<= _SPARSE_FRACTION_AT_PEAK of the figure) — the
    contrast reads through the MIDDLE of the span, not only its edges (#0099).

    Falsifiable: the pre-fix slow line touched 8-9 attacks against the figure's
    8-10 mid-span (ratio ~1.0), far above 0.6 — exactly the thin contrast the
    finding flagged."""
    for seed in (3331, 42, 13):
        rows = _bass_led_density_table(seed=seed)
        peak_fig: int = max(fig for _b, _s, fig in rows)
        at_peak = [(bar, slow, fig) for bar, slow, fig in rows if fig == peak_fig]
        assert any(
            slow <= _SPARSE_FRACTION_AT_PEAK * fig for _bar, slow, fig in at_peak
        ), (
            f"seed {seed}: at the figure's peak ({peak_fig} attacks) no bar's slow "
            f"line is <= {_SPARSE_FRACTION_AT_PEAK} * figure — the singing line "
            f"does not breathe under the busiest figure: {at_peak} (#0099)"
        )
