"""The fortspinnung Form -- falsifiable tests for the circle-of-fifths spun-cell grammar.

The model (design v2 + fortspinnung_rework.md) deploys one SUBJECT-derived cell through a
modulating arch: HEAD (Vordersatz, I-IV-V-I) -> N key-aligned carrier-swapped WHEEL sections
(descending fifths, tonic withheld as the terminal body bar; one interior pedal_leap relief)
-> one terminal cadence. Each check ships a fixture a mis-built arch, the one-key monolith, or
the retired self-sizing tower would fail.
"""
from fractions import Fraction

import pytest

from common.constants import BASS_IDIOM_DEFAULT, BASS_IDIOM_PEDAL_LEAP
from common.domain import Note
from composition_model.fortspinnung import (
    _MAX_SWAP_BARS, _WHEEL_STATIONS, _phase_spans, _reseat_section_seam, _swap_roles,
    _wheel_placements, _wheel_progression, _wheel_sections,
)
from planner.key_planner import key_at_bar
from tracer import NULL_TRACER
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


# --- pure planner-geometry checks (fast, no compose) ------------------------

def check_wheel_progression_ends_on_the_dominant():
    """The wheel is phase-aligned so its LAST bar stands on the dominant (5) -- it delivers
    V to the cadence and never presents the tonic as the terminal body bar (no premature
    resolution / double cadence, design 4.1). Falsifiable: plan_figuration_progression pins
    the last bar to the TONIC (degree 1), the very thing this variant must avoid."""
    for n in range(_MIN_N, 20):
        prog = _wheel_progression(n)
        assert len(prog) == n, (n, prog)
        assert prog[-1] == 5, (n, prog)          # delivers the dominant
        assert prog[-1] != 1                      # never a terminal tonic


def check_wheel_walks_the_descending_fifths_stations():
    """Every wheel bar is one of the descending-fifths stations I IV vii iii vi ii V -- the
    circle of fifths, not an arbitrary progression. Falsifiable: a stepwise or tonic-anchored
    fill would carry degrees outside the wheel."""
    prog = _wheel_progression(14)
    assert set(prog) <= set(_WHEEL_STATIONS), prog
    assert set(prog) == set(_WHEEL_STATIONS), prog   # two full turns hit every station


def check_phase_budget_enforced():
    """A body too short for HEAD (4) + a real WHEEL (>= 4) is a hard error, not a silent
    squeeze of the wheel to nothing. Falsifiable: proves the budget assert bites (a 6-bar
    body leaves only 2 wheel bars)."""
    with pytest.raises(AssertionError, match="wheel"):
        _phase_spans(home_key="C", body_end=6, key_journey=[(1, "C")])


# --- pure sectioning-geometry checks (fortspinnung_rework.md) ---------------

def check_wheel_sections_are_key_aligned():
    """Each WHEEL section sounds in ONE local key: its from_key == key_at_bar(journey,
    start_bar) for EVERY bar it covers, so no section straddles a key boundary and the figure's
    scale agrees with the modulating grid (fix 1). Falsifiable: a section spanning a key change
    carries a from_key that disagrees with key_at_bar for part of its bars."""
    journey = [(1, "Am"), (13, "Em"), (28, "Am")]
    secs = _wheel_sections(
        wheel_start=5, body_end=33, key_journey=journey, bass_idiom=BASS_IDIOM_DEFAULT)
    assert {s.from_key for s in secs} == {"Am", "Em"}, [s.from_key for s in secs]
    for s in secs:
        bars_keys = {key_at_bar(key_journey=journey, bar=b)
                     for b in range(s.start_bar, s.start_bar + s.bars)}
        assert bars_keys == {s.from_key}, (s.start_bar, s.bars, s.from_key, bars_keys)


def check_wheel_splits_long_regions_for_carrier_swap():
    """A long single-key region is broken into sections no longer than _MAX_SWAP_BARS so the
    figure TRADES hands (the A1 echange-de-mains) instead of one 'same idiom' monolith. Both
    leads appear. Falsifiable: a 29-bar one-key wheel staying one soprano span (the old body)."""
    secs = _wheel_sections(
        wheel_start=5, body_end=33, key_journey=[(1, "Am")], bass_idiom=BASS_IDIOM_DEFAULT)
    assert len(secs) >= 5, len(secs)
    assert all(s.bars <= _MAX_SWAP_BARS for s in secs), [s.bars for s in secs]
    assert {s.lead_role for s in secs} == {"soprano", "bass"}, [s.lead_role for s in secs]


def check_pedal_leap_is_one_calm_interior_relief():
    """pedal_leap is DEMOTED to a single INTERIOR sustained-pedal relief (soprano-led = a calm
    pedal, not a leap); every other section rides the default active bass (fix 3). Falsifiable:
    pedal_leap riding all sections (the boring-follower audition), the relief on the terminal-V
    section, or a bass-led relief (a wide leap, not the calm eye of the storm)."""
    secs = _wheel_sections(
        wheel_start=5, body_end=33, key_journey=[(1, "Am")], bass_idiom=BASS_IDIOM_PEDAL_LEAP)
    relief = [s for s in secs if s.bass_idiom == BASS_IDIOM_PEDAL_LEAP]
    assert len(relief) == 1, [s.bass_idiom for s in secs]
    assert relief[0].lead_role == "soprano", relief[0]
    assert relief[0] is not secs[-1], "the relief must not be the terminal-V section"
    assert all(s.bass_idiom == BASS_IDIOM_DEFAULT for s in secs if s is not relief[0])


def check_bass_idiom_none_has_no_relief():
    """With bass_idiom 'none' every section rides the active bass -- no pedal_leap relief at all
    (the interesting follower). Falsifiable: a relief appearing without the idiom on."""
    secs = _wheel_sections(
        wheel_start=5, body_end=33, key_journey=[(1, "Am")], bass_idiom=BASS_IDIOM_DEFAULT)
    assert all(s.bass_idiom == BASS_IDIOM_DEFAULT for s in secs), [s.bass_idiom for s in secs]


def check_swap_roles_hold_the_prior_lead_on_a_short_section():
    """A section shorter than the trade minimum holds the prior lead (a trade needs room, D005);
    a long section flips. Falsifiable: a blind per-index toggle would flip on the 1-bar section."""
    roles = _swap_roles([(5, 6, "Am"), (11, 1, "Am"), (12, 6, "Am")])
    assert roles == ["soprano", "soprano", "bass"], roles


def _note(pitch: int, onset: Fraction, voice: int) -> Note:
    return Note(pitch=pitch, onset=onset, duration=_S16, voice=voice, degree=1)


def check_seam_reseat_lifts_an_unreachable_section():
    """A carrier-swap section whose upper voice opens more than the physical ceiling BELOW its
    predecessor is octave-lifted (whole-section, preserving the spread) so the seam is reachable.
    Falsifiable: no reseat leaves the >24-st hand leap in the output."""
    notes = [_note(59, Fraction(0), 0), _note(48, Fraction(0), 1)]
    out = _reseat_section_seam(
        phase_notes=notes, prev_close={0: 84, 1: 50},
        voice_max_leap={0: 24, 1: 24}, compass={0: (36, 89), 1: (24, 72)},
        tracer=NULL_TRACER, start_bar=5)
    v0_open = next(n.pitch for n in out if n.voice == 0)
    assert abs(v0_open - 84) <= 24, (v0_open, "voice 0 must reach the predecessor within 24 st")
    assert v0_open == 71 and next(n.pitch for n in out if n.voice == 1) == 60, out  # whole +1 octave


def check_seam_reseat_per_voice_when_whole_section_would_overflow():
    """When a single whole-octave shift cannot fit both voices (the upper must lift but the lower
    would leave its compass), the fallback lifts ONLY the upper voice -- widening the gap, never
    crossing. Falsifiable: a whole-section-only reseat leaves the seam faulted, or lifts the lower
    voice out of compass."""
    notes = [_note(59, Fraction(0), 0), _note(59, _S16, 0), _note(70, Fraction(0), 1)]
    out = _reseat_section_seam(
        phase_notes=notes, prev_close={0: 84, 1: 68},
        voice_max_leap={0: 24, 1: 24}, compass={0: (36, 89), 1: (24, 72)},
        tracer=NULL_TRACER, start_bar=5)
    assert next(n.pitch for n in out if n.voice == 0) == 71, out   # upper lifted +12 (reaches 84)
    assert next(n.pitch for n in out if n.voice == 1) == 70, out   # lower unchanged (would overflow 72)


def check_seam_reseat_is_a_no_op_when_reachable():
    """A section already within the ceiling of its predecessor is returned byte-identical.
    Falsifiable: a reseat that always shifts would move a reachable section."""
    notes = [_note(70, Fraction(0), 0), _note(50, Fraction(0), 1)]
    out = _reseat_section_seam(
        phase_notes=notes, prev_close={0: 72, 1: 52},
        voice_max_leap={0: 24, 1: 24}, compass={0: (36, 89), 1: (24, 72)},
        tracer=NULL_TRACER, start_bar=5)
    assert out == notes


def check_wheel_placements_tile_the_body_contiguously():
    """The section placements exactly tile [wheel_start, body_end] with no gap/overlap.
    Falsifiable: a split that drops or double-counts a bar."""
    placements = _wheel_placements(wheel_start=5, body_end=33, key_journey=[(1, "Am"), (13, "Em"), (28, "Am")])
    bar = 5
    for start, bars, _k in placements:
        assert start == bar, (start, bar)
        bar += bars
    assert bar == 34, bar


# --- composed-piece checks (share one compose) ------------------------------

def check_fortspinnung_builds_head_then_wheel():
    """The body is HEAD (spun_gesture Vordersatz) -> N key-aligned THREADED wheel sections
    (spun_thread), tiling the body contiguously with a carrier-swap (>= 2 wheel sections).
    Falsifiable: a single figuration span, a gap/overlap, or the retired all-spun_gesture body."""
    phases = _phases(_cached())
    assert phases[0].figure_family == "spun_gesture", phases[0].figure_family
    assert all(f.figure_family == "spun_thread" for f in phases[1:]), (
        [f.figure_family for f in phases])
    assert len(phases) >= 3, len(phases)   # HEAD + at least two carrier-swapped wheel sections
    for a, b in zip(phases, phases[1:]):
        assert b.start_bar == a.start_bar + a.bars, (a.start_bar, a.bars, b.start_bar)


def check_fortspinnung_head_is_the_vordersatz():
    """The HEAD span states the Vordersatz I-IV-V-I (design 3), founding the key -- NOT the
    prelude_arch I-ii-V-I. Falsifiable: any other head cell differs."""
    head = _phases(_cached())[0]
    assert head.progression == (1, 4, 5, 1), head.progression


def check_fortspinnung_wheel_carrier_swaps():
    """The WHEEL sections TRADE the figure hand-to-hand -- both soprano and bass leads appear
    (carrier-swap). Falsifiable: a non-trading body keeps every section soprano."""
    wheel = _phases(_cached())[1:]
    assert {f.lead_role for f in wheel} == {"soprano", "bass"}, [f.lead_role for f in wheel]


def check_fortspinnung_wheel_withholds_the_terminal_tonic():
    """The WHEEL sections' progressions, concatenated in playing order, ARE the phase-aligned
    descending-fifths wheel ending on the dominant (5) -- the tonic is withheld as the terminal
    body bar so the one cadence owns the V->I (D017, design 4.1). Falsifiable: a terminal tonic
    (degree 1), or a concatenation that is not the phase-aligned wheel (a broken slice)."""
    wheel = _phases(_cached())[1:]
    prog = tuple(d for f in wheel for d in f.progression)
    assert prog[-1] == 5, prog
    assert prog == _wheel_progression(len(prog)), prog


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


# The smallest body the phase-bank accepts: HEAD 4 + MIN_WHEEL 4.
_MIN_N: int = 4
