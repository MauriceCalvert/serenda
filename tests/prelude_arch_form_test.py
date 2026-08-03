"""The prelude-arch Form -- falsifiable tests for the WTC prelude phase-bank grammar.

The model deploys one figure through a FIXED arch: HEAD (tonic prolongation) -> two
carrier-swapped SPIN spans (descending fifths, tonic withheld) -> GATHER (dominant pedal)
-> PEDAL (tonic pedal) -> one terminal cadence (docs/Tier3_Design/wtc_prelude_analysis).
Each check ships a fixture the pre-grammar single-span arpeggio prelude, or a mis-built
arch, would fail.
"""
import random

import pytest

from composition_model.prelude_arch import _phase_spans
from driver import compose


def _prelude(seed: int = 1000, home_key: str = "C", bars: int = 32):
    return compose(
        brief_dict={"genre": "wtc_prelude", "seed": seed, "home_key": home_key},
        output_dir=None, total_bars=bars, trace=False, humanise_profile=None,
    )


def _phases(r):
    return sorted(r.plan.figurations, key=lambda f: f.start_bar)


def check_prelude_arch_builds_the_phase_bank():
    """The body is the HEAD -> SPIN -> SPIN -> GATHER -> PEDAL phase-bank (5 typed spans +
    the cadence): the HEAD and two SPIN spans spin the drawn gesture, the two pedals hold.
    NOT one uniform span. Falsifiable: the plain `prelude` genre is a single figuration span."""
    phases = _phases(_prelude())
    assert [f.figure_family for f in phases] == [
        "spun_gesture", "spun_gesture", "spun_gesture", "pedal", "pedal",
    ], [f.figure_family for f in phases]
    for a, b in zip(phases, phases[1:]):
        assert b.start_bar == a.start_bar + a.bars, (a.start_bar, a.bars, b.start_bar)


def check_prelude_arch_gather_dominant_then_tonic_pedal():
    """GATHER holds the DOMINANT pedal (degree 5), PEDAL the TONIC (degree 1) -- the tension
    arrival then the resolution (form_dossier S4). Falsifiable: a tonic-only pedal has both 1."""
    pedals = [f for f in _phases(_prelude()) if f.figure_family == "pedal"]
    assert [f.pedal_degree for f in pedals] == [5, 1], [f.pedal_degree for f in pedals]


def check_prelude_arch_pedals_are_three_then_two():
    """The pedals are asymmetric -- 3 dominant bars then 2 tonic bars (operator 2026-07-12,
    "3 and then 2"). Falsifiable: the earlier equal 4+4 over-repeated."""
    pedals = [f for f in _phases(_prelude()) if f.figure_family == "pedal"]
    assert [f.bars for f in pedals] == [3, 2], [f.bars for f in pedals]


def check_prelude_arch_spin_carrier_swaps():
    """The two SPIN spans TRADE the figure hand-to-hand -- soprano then bass (form_dossier
    S3.2, carrier-swap). Falsifiable: a non-trading prelude keeps both soprano."""
    spins = [f for f in _phases(_prelude()) if f.figure_family == "spun_gesture"][1:3]
    assert [f.lead_role for f in spins] == ["soprano", "bass"], [f.lead_role for f in spins]


def check_prelude_arch_spin_withholds_the_tonic():
    """The SPIN body withholds the tonic (no degree 1) so it never cadences internally
    (form_dossier S3.10). Falsifiable: the tonic-anchored figuration cycle resolves home
    mid-body."""
    for sp in [f for f in _phases(_prelude()) if f.figure_family == "spun_gesture"][1:3]:
        assert 1 not in sp.progression, (sp.start_bar, sp.progression)


def check_prelude_arch_spins_one_invariant_mined_cell():
    """The HEAD and both SPIN spans carry the SAME drawn cell -- one invariant gesture
    (shape + coupled rhythm) over travelling harmony, not a per-phase re-draw. Falsifiable:
    the pre-gesture fixed arpeggio carried no cell; a per-bar-variety engine would differ."""
    spun = [f for f in _phases(_prelude()) if f.figure_family == "spun_gesture"]
    cells = [f.spun_cell for f in spun]
    assert all(c is not None for c in cells), cells
    assert len({(c.intervals, c.durations) for c in cells}) == 1, [c.intervals for c in cells]
    cell = cells[0]
    assert cell.intervals and len(cell.durations) == len(cell.intervals) + 1, (
        cell.intervals, cell.durations)   # a real, rhythm-coupled gesture


def _voice0_by_bar(r, bars: range) -> list[tuple[int, ...]]:
    """Voice-0 pitch sequence per bar (whole-note bars) over *bars*."""
    from fractions import Fraction
    out: list[tuple[int, ...]] = []
    for b in bars:
        notes = sorted(
            (n for n in r.notes
             if n.voice == 0 and Fraction(b - 1) <= n.onset < Fraction(b)),
            key=lambda n: n.onset,
        )
        out.append(tuple(n.pitch for n in notes))
    return out


def check_prelude_arch_spin_does_not_repeat_bars_verbatim():
    """A SPIN bar must not be a pure function of its chord root: two bars on one root do not
    render byte-identically. The corpus is the calibration -- over the 125-movement prelude
    slice Bach writes genuinely different material at 98.67% of repeated-root bar pairs
    (WTC-49 97.23%) and a literally identical bar at 1.16%, and 120 of the 125 movements never
    restate a bar at all (harmonic_grammar_campaign S5.2).

    **THIS CHECK IS CURRENTLY RED, IT IS CORRECT TO BE RED, AND IT IS NOT TO BE WEAKENED.**
    The mechanism is architectural, not a blemish: a non-elaborate spun span states one
    invariant cell per chord from a root-seated anchor (figuration_spun_cell.spin_bar_figure),
    so the bar is a pure function of (chord root, drawn cell, seat) and equal roots give equal
    bars by construction. The grammar emits equal roots deliberately -- prolongation is
    first-class in Bach at 0.147, and harmonic_grammar._closing_a_loop keeps the second bar on
    a root while refusing the third. The failing pair is bars 5 and 10, both degree 4, five
    bars apart, which no anti-repetition rule over seven diatonic degrees in a thirteen-bar
    span could prevent either. Three routes to per-bar variation have been measured and all
    three are refuted (campaign S5.2 and S5.4): making the span `elaborate` leaves 18 of 44
    adjacent pairs identical and does not reach this pair; a continuous anchor cursor doubles
    the per-bar register move 2.00 -> 5.00; and running the cell across the barline is either
    inert on half the mined vocabulary or unmoors 38.9% of the figure's notes from the chord
    they sound over. The cure is one layer up, in how a bar is composed at all.

    Two earlier readings of this docstring were stale and are recorded here so they are not
    re-invented: it used to attribute the check to `STATIONS_SPIN` re-tiling five stations over
    a ten-bar spin (those stations were deleted by the campaign's step 3, which put the spin's
    roots on the grammar) and to a per-bar rotation that "alternates direction" (the even-bar
    anchor reversal, deleted by operator ruling 2026-08-03 -- it was a root-independent
    register jolt, not an arch, and it was MASKING this defect).

    Falsifiable: passes the moment a spun bar carries something the chord root does not
    determine; fails on today's build, which is the fixture."""
    r = _prelude()
    block_a = _voice0_by_bar(r, range(5, 10))    # SPIN-A, first five bars
    block_b = _voice0_by_bar(r, range(10, 15))   # SPIN-A, next five -- each bar 5 later
    assert block_a != block_b, "SPIN emits two five-bar windows as identical bars"
    # and no bar equals the one exactly five bars after it either
    for a, b in zip(block_a, block_b):
        assert a != b, f"a spin bar repeats verbatim five bars later: {a}"


def check_prelude_arch_seeds_draw_different_cells():
    """Different seeds draw DIFFERENT mined openings -- the whole piece differs, not just
    its final cadence (the seed-near-determinism the fixed arpeggio left). Falsifiable: a
    seed-independent cell yields one distinct shape across every seed."""
    heads = {
        _phases(_prelude(seed=s))[0].spun_cell.intervals
        for s in (1000, 1001, 1002, 1003, 1004, 1005)
    }
    assert len(heads) > 1, f"every seed drew the same cell {heads} -- no seed variety"


def check_prelude_arch_composes_fault_clean():
    """0 hard-fault ERRORS across major home keys and seeds -- INCLUDING the SPIN->GATHER
    seam (the bass-led spin meeting the pedal). Falsifiable: before the pedal span-open seam
    guard the 3+2 arch threw parallel_perfect at the seam."""
    for key in ("C", "G", "D"):
        for seed in (1000, 1234):
            r = _prelude(seed=seed, home_key=key)
            errors = [f for f in r.faults if f.severity == "error"]
            assert errors == [], f"{key}/{seed}: {[(f.kind, f.detail) for f in errors]}"


def check_prelude_arch_phase_budget_enforced():
    """A body too short for the phase-bank (HEAD 4 + SPIN >= 4 + GATHER 3 + PEDAL 2) is a hard
    error, not a silent squeeze of the spin to nothing. Falsifiable: proves the budget assert
    bites (a 12-bar body leaves only 3 spin bars)."""
    with pytest.raises(AssertionError, match="spin"):
        _phase_spans(home_key="C", body_end=12, content_rng=random.Random(1))
