"""The fortspinnung Form -- falsifiable tests for the circle-of-fifths spun-cell grammar.

The model (design v2 + fortspinnung_rework.md) deploys one SUBJECT-derived cell through a
modulating arch: HEAD (Vordersatz, I-IV-V-I) -> N key-aligned carrier-swapped WHEEL spans
(descending fifths, tonic withheld as the terminal body bar; one interior pedal_leap relief)
-> one terminal cadence. Each check ships a fixture a mis-built arch, the one-key monolith, or
the retired self-sizing tower would fail.

The pure geometry checks live in `fortspinnung_layout_test.py` and the seam-reseat units
in `fortspinnung_reseat_test.py` (M008, #0176); what remains here is what needs a real
compose.
"""
from fractions import Fraction

from composition_model.fortspinnung_layout import _wheel_progression
from driver import compose

_S16: Fraction = Fraction(1, 16)

_R = None


def _piece(seed: int = 1000, home_key: str = "C", bars: int = 32):
    return compose(
        brief_dict={"genre": "fortspinnung_form", "seed": seed, "home_key": home_key},
        output_dir=None, total_bars=bars, trace=False, humanise_profile=None,
    )
def _cached():
    global _R
    if _R is None:
        _R = _piece()
    return _R
def _phases(r):
    return sorted(r.plan.figurations, key=lambda f: f.start_bar)
# --- composed-piece checks (share one compose) ------------------------------

def check_fortspinnung_builds_head_then_wheel():
    """The body is HEAD (spun_gesture Vordersatz) -> N key-aligned THREADED wheel spans
    (spun_thread), tiling the body contiguously with a carrier-swap (>= 2 wheel spans).
    Falsifiable: a single figuration span, a gap/overlap, or the retired all-spun_gesture body."""
    phases = _phases(_cached())
    assert phases[0].figure_family == "spun_gesture", phases[0].figure_family
    assert all(f.figure_family == "spun_thread" for f in phases[1:]), (
        [f.figure_family for f in phases])
    assert len(phases) >= 3, len(phases)   # HEAD + at least two carrier-swapped wheel spans
    for a, b in zip(phases, phases[1:]):
        assert b.start_bar == a.start_bar + a.bars, (a.start_bar, a.bars, b.start_bar)
def check_fortspinnung_head_is_the_vordersatz():
    """The HEAD span states the Vordersatz I-IV-V-I (design 3), founding the key -- NOT the
    prelude_arch I-ii-V-I. Falsifiable: any other head cell differs."""
    head = _phases(_cached())[0]
    assert head.progression == (1, 4, 5, 1), head.progression
def check_fortspinnung_wheel_carrier_swaps():
    """The WHEEL spans TRADE the figure hand-to-hand -- both soprano and bass leads appear
    (carrier-swap). Falsifiable: a non-trading body keeps every span soprano."""
    wheel = _phases(_cached())[1:]
    assert {f.lead_role for f in wheel} == {"soprano", "bass"}, [f.lead_role for f in wheel]
def check_fortspinnung_wheel_withholds_the_terminal_tonic():
    """The WHEEL spans' progressions, concatenated in playing order, end on the dominant (5) --
    the tonic is withheld as the terminal body bar so the one cadence owns the V->I (D017,
    design 4.1) -- and they TILE the wheel exactly, one degree per bar with no gap at a span seam.

    The second assertion used to be `prog == _wheel_progression(len(prog))`, i.e. that the
    concatenation reproduced the phase-aligned descending-fifths wheel exactly. The wheel's roots
    are drawn from the grammar now (campaign step 3), so re-deriving them cannot reproduce the
    same draw and that equality is no longer the contract. What it was really guarding -- that the
    per-span SLICES abut and lose no bar -- is asserted directly here instead, which is stricter:
    the old form would have passed a correct-looking wheel of the wrong length."""
    plan = _cached()
    wheel = _phases(plan)[1:]
    prog = tuple(d for f in wheel for d in f.progression)
    assert prog[-1] == 5, prog
    assert all(len(f.progression) == f.bars for f in wheel), (
        [(f.start_bar, f.bars, len(f.progression)) for f in wheel])
    assert len(prog) == sum(f.bars for f in wheel), prog
def check_fortspinnung_head_cell_and_wheel_spin_model():
    """The HEAD carries the KOPFMOTIV statement cell (spun_cell); both WHEEL spans carry the
    SAME fort-zone SPIN MODEL (spin_model), drawn from the subject's fortspinnung zone and
    DISTINCT from the head cell (design 4.1 -- the wheel spins the developmental zone, not
    the tiny head incipit). Falsifiable: a wheel that re-uses the head cell, or spans with
    no material, or per-span-varying models fail."""
    phases = _phases(_cached())
    head, wheel = phases[0], phases[1:]
    # HEAD: the kopfmotiv statement cell, no spin model.
    assert head.spun_cell is not None and head.spin_model is None, head
    assert head.spun_cell.intervals and (
        len(head.spun_cell.durations) == len(head.spun_cell.intervals) + 1)
    # WHEEL: one invariant spin model on both carrier spans, no head cell.
    models = [w.spin_model for w in wheel]
    assert all(m is not None for m in models) and all(w.spun_cell is None for w in wheel), wheel
    assert len({(m.intervals, m.durations) for m in models}) == 1, [m.intervals for m in models]
    model = models[0]
    assert model.intervals and len(model.durations) == len(model.intervals) + 1, model
def check_fortspinnung_composes_fault_clean():
    """0 hard-fault ERRORS across home keys -- including the HEAD->WHEEL and carrier-swap
    seams. Falsifiable: a bad seam throws parallel_perfect / out-of-range."""
    for key, seed in (("C", 1000), ("G", 1001), ("Am", 1002)):
        r = _piece(seed=seed, home_key=key)
        errors = [f for f in r.faults if f.severity == "error"]
        assert errors == [], f"{key}/{seed}: {[(f.kind, f.detail) for f in errors]}"
