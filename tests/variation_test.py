"""Variation/ground model -- chaconne (M3) falsifiable tests (CLAUDE.md).

The variation invariant set ships fixtures it must REJECT: a plan with more
than one structural cadence (a chaconne is continuous), one whose interior
ground cycle does not state the whole ground, one whose final cycle is longer
than the ground, and one with no ground cycles at all -- the ground-recurrence
+ continuity contract the figuration set lacks. The end-to-end compose proves
the defining properties: the ground bass recurs bit-identically every cycle
while the upper voice's note budget BUILDS across the cycles (the chaconne's
terraced animation), registered with no orchestrator edits.
"""

from fractions import Fraction
from pathlib import Path

import pytest

from common.constants import GROUND_DEGREES, GROUND_VARIATION_DENSITY_RANGE
from common.domain import CadenceSpec, FigurationSpec
from composition_model import MODELS, get_model
from composition_model.variation import _ground_spans
from driver import compose
from figuration.ground_renderer import density_for_cycle
from planner.plan_invariants import validate_variation_invariants

_GROUND_LEN = len(GROUND_DEGREES)


@pytest.fixture
def dirs():
    root = Path(__file__).parent.parent
    return {
        "genres_dir": root / "data" / "genres",
        "affects_dir": root / "data" / "rhetoric" / "affects",
    }


def _cad(bar: int, local_key: str = "Am", ctype: str = "PAC") -> CadenceSpec:
    return CadenceSpec(
        bar=bar, cadence_type=ctype, local_key=local_key,
        suspension=None, bars=2, octaves={}, template=None,
    )


def _fig(start_bar: int, bars: int) -> FigurationSpec:
    return FigurationSpec(
        start_bar=start_bar, bars=bars, from_key="Am", lead_voice=0,
        progression=GROUND_DEGREES[:bars],
    )


# --- the validator: accept the canonical ground plan ------------------------


def check_variation_invariants_accept_ground_plan():
    figs = _ground_spans(home_key="Am", total_bars=16, ground=GROUND_DEGREES)
    validate_variation_invariants(
        figurations=figs, cadences=[_cad(16)], total_bars=16,
        ground_len=_GROUND_LEN,
    )


# --- the validator: the four fixtures it must reject ------------------------


def check_variation_invariants_reject_two_cadences():
    """A chaconne is continuous: more than the one final PAC is rejected."""
    figs = [_fig(1, 4), _fig(7, 4)]  # covers 1-4, 7-10
    cads = [_cad(6), _cad(12)]       # covers 5-6, 11-12 -> full coverage
    with pytest.raises(ValueError, match="exactly one"):
        validate_variation_invariants(
            figurations=figs, cadences=cads, total_bars=12,
            ground_len=_GROUND_LEN,
        )


def check_variation_invariants_reject_short_interior_cycle():
    """An interior cycle that does not state the WHOLE ground breaks the
    recurrence contract -- must be rejected."""
    figs = [_fig(1, 3), _fig(4, 4), _fig(8, 4), _fig(12, 3)]  # 1-14, a 3-bar interior
    with pytest.raises(ValueError, match="state the whole ground"):
        validate_variation_invariants(
            figurations=figs, cadences=[_cad(16)], total_bars=16,
            ground_len=_GROUND_LEN,
        )


def check_variation_invariants_reject_overlong_cycle():
    """A cycle longer than the ground is no ground statement -- rejected."""
    figs = [_fig(1, 4), _fig(5, 5)]  # 1-9, final span 5 bars > ground 4
    with pytest.raises(ValueError, match="longer than the ground"):
        validate_variation_invariants(
            figurations=figs, cadences=[_cad(11)], total_bars=11,
            ground_len=_GROUND_LEN,
        )


def check_variation_invariants_reject_no_cycles():
    """A piece that is all cadence and no ground is no chaconne -- rejected."""
    with pytest.raises(ValueError, match="no ground cycles"):
        validate_variation_invariants(
            figurations=[], cadences=[_cad(2)], total_bars=2,
            ground_len=_GROUND_LEN,
        )


# --- the density schedule (computed build, D005) ----------------------------


def check_density_for_cycle_builds_and_bounds():
    lo, hi = GROUND_VARIATION_DENSITY_RANGE
    seq = [density_for_cycle(c, 8) for c in range(8)]
    assert seq[0] == lo and seq[-1] == hi, f"build endpoints wrong: {seq}"
    assert seq == sorted(seq), f"density must be non-decreasing: {seq}"
    assert all(lo <= d <= hi for d in seq), f"density out of range: {seq}"
    # A single-cycle piece states the ground once, at the floor.
    assert density_for_cycle(0, 1) == lo


# --- the section builder ----------------------------------------------------


def check_ground_spans_tile_whole_cycles():
    """Whole ground cycles from bar 1; the final cycle is a prefix that hands
    its tail to the 2-bar cadence; each progression is the ground (prefix)."""
    figs = _ground_spans(home_key="Am", total_bars=32, ground=GROUND_DEGREES)
    assert figs[0].start_bar == 1
    # Contiguous coverage of bars 1..30 (32 - the 2-bar final cadence).
    covered = [b for f in figs for b in range(f.start_bar, f.start_bar + f.bars)]
    assert covered == list(range(1, 31)), covered
    for f in figs[:-1]:
        assert f.bars == _GROUND_LEN
        assert f.progression == GROUND_DEGREES
    assert figs[-1].bars <= _GROUND_LEN
    assert figs[-1].progression == GROUND_DEGREES[:figs[-1].bars]


# --- the body->cadence seam guard (finding 0139) ----------------------------


def check_seam_safe_close_dodges_a_bare_octave_close():
    """The closing-note seam guard REJECTS a bare octave/unison/fifth above the
    held ground bass (which lets the seam-blind cadence stamp complete a parallel
    perfect) and moves it to an imperfect consonance; an already-imperfect close
    is left untouched. Falsifiable: without the guard the octave close survives."""
    from figuration._skeleton import key_pos_midi
    from figuration.ground_bass_walk import _seam_safe_close

    pos_midi = key_pos_midi(key="Am")
    bass_pos = 21                       # some octave, ground root
    bass_midi = pos_midi(bass_pos)
    octave_close = bass_pos + 7         # a bare octave above the bass
    assert (pos_midi(octave_close) - bass_midi) % 12 == 0, "fixture is a bare octave"
    moved = _seam_safe_close(
        final_pos=octave_close, bass_midi=bass_midi, base_pos=bass_pos,
        prev_pos=None, inst_low=0, inst_high=127, pos_midi=pos_midi,
    )
    assert (pos_midi(moved) - bass_midi) % 12 not in (0, 7), (
        "a bare octave/fifth close must be moved to an imperfect consonance"
    )
    third_close = bass_pos + 2          # already a third: left untouched
    assert (pos_midi(third_close) - bass_midi) % 12 not in (0, 7)
    assert _seam_safe_close(
        final_pos=third_close, bass_midi=bass_midi, base_pos=bass_pos,
        prev_pos=None, inst_low=0, inst_high=127, pos_midi=pos_midi,
    ) == third_close


def check_descending_lament_passacaglia_has_no_seam_parallel(tmp_path):
    """The iconic descending lament ground (i-VII-VI-V) composes with NO parallel
    perfect at the body->cadence seam. Falsifiable: before finding 0139's closing-
    note guard this raised a parallel octave at the final variation->cadence seam
    (deterministic per key: e.g. Am 67/55 -> 62/38)."""
    res = compose(
        brief_dict={"genre": "passacaglia", "home_key": "Am", "seed": 42,
                    "ground": [1, 7, 6, 5]},
        output_dir=tmp_path, total_bars=32, trace=False, humanise_profile=None,
    )
    pp = [f for f in res.faults if f.kind == "parallel_perfect"]
    assert not pp, f"descending lament seam must be parallel-clean, got {pp}"


# --- registry + performance -------------------------------------------------


def check_variation_model_registered_and_named():
    assert get_model("variation").name == "variation"


def check_variation_is_through_composed():
    """The ground's recurrence is composition, not an A004 repeat -- the piece
    performs once (no reprises)."""
    class _Plan:
        total_bars = 32
    assert get_model("variation").reprise_bars(plan=_Plan()) == []


# --- end-to-end: the chaconne's two defining properties ---------------------


def _bass_by_bar(notes, bl):
    """The bass (voice 1) pitch at each bar, in bar order."""
    out: dict[int, int] = {}
    for n in notes:
        if n.voice != 1:
            continue
        bar = int(n.onset / bl) + 1
        out.setdefault(bar, n.pitch)  # first (downbeat) bass note of the bar
    return out


def _melody_count_in_bars(notes, bl, lo_bar, hi_bar):
    return sum(
        1 for n in notes if n.voice == 0
        and lo_bar <= int(n.onset / bl) + 1 <= hi_bar
    )


def check_chaconne_composes_ground_with_zero_faults():
    """End-to-end: the chaconne yields a single-key ground plan (no entries,
    one final PAC), with zero hard faults."""
    r = compose(
        brief_dict={"genre": "chaconne", "seed": 42, "home_key": "Am"},
        output_dir=None, trace=False, humanise_profile=None,
    )
    assert not r.plan.entries
    assert r.plan.figurations
    cads = r.plan.cadences
    assert len(cads) == 1
    assert cads[0].cadence_type == "PAC" and cads[0].bar == r.plan.total_bars
    assert {n.voice for n in r.notes} == {0, 1}
    errors = [f for f in r.faults if f.severity == "error"]
    assert not errors, f"chaconne has hard faults: {[(f.kind, f.detail) for f in errors]}"


def check_chaconne_ground_bass_recurs():
    """The defining property: the ground bass is a FIXED substrate -- every full
    cycle states the identical bass DOWNBEAT roots (the harmony recurs intact).
    Falsifiable: a freely recomposed bass (or a per-cycle transposition) would
    differ between cycles. (The occasional beat-3 walk decorates the bar without
    touching the downbeat root -- see check_chaconne_bass_has_occasional_surprise.)"""
    r = compose(
        brief_dict={"genre": "chaconne", "seed": 42, "home_key": "Am"},
        output_dir=None, trace=False, humanise_profile=None,
    )
    bl = r.plan.bar_length
    bass = _bass_by_bar(r.notes, bl)  # the bar's DOWNBEAT (first) bass note
    n_full = (r.plan.total_bars - 2) // _GROUND_LEN  # whole cycles before the cadence
    assert n_full >= 3, f"expected several ground cycles, got {n_full}"
    cycles = [
        tuple(bass[c * _GROUND_LEN + k + 1] for k in range(_GROUND_LEN))
        for c in range(n_full)
    ]
    assert len(set(cycles)) == 1, f"ground bass does not recur intact: {cycles}"


def check_chaconne_bass_has_occasional_surprise():
    """Operator steer (2026-06-23): the ground bass takes an occasional walk to
    add life. A later cycle carries a bar with a SECOND bass note (a beat-3 walk
    tone) over the unchanged downbeat root. Falsifiable two ways: a purely static
    ground would have exactly one bass note per body bar (no surprise), and a
    bass that walked every bar would not be 'occasional'."""
    from collections import Counter

    r = compose(
        brief_dict={"genre": "chaconne", "seed": 42, "home_key": "Am"},
        output_dir=None, trace=False, humanise_profile=None,
    )
    bl = r.plan.bar_length
    body_bars = r.plan.total_bars - 2  # bars 1..body are the ground (not the cadence)
    per_bar = Counter(
        int(n.onset / bl) + 1 for n in r.notes
        if n.voice == 1 and int(n.onset / bl) + 1 <= body_bars
    )
    walked = [bar for bar, c in per_bar.items() if c >= 2]
    assert walked, "the ground bass never walks -- no surprise was emitted"
    assert len(walked) <= body_bars // _GROUND_LEN, (
        f"the bass walks on {len(walked)} of {body_bars} bars -- not occasional"
    )


def check_chaconne_variation_surface_builds():
    """The upper voice ANIMATES across the cycles -- a late cycle carries more
    notes than the first (the terraced chaconne build). Falsifiable: a constant
    surface (the prelude failure mode) would carry equal counts."""
    r = compose(
        brief_dict={"genre": "chaconne", "seed": 42, "home_key": "Am"},
        output_dir=None, trace=False, humanise_profile=None,
    )
    bl = r.plan.bar_length
    first = _melody_count_in_bars(r.notes, bl, 1, _GROUND_LEN)
    late = _melody_count_in_bars(
        r.notes, bl, 5 * _GROUND_LEN + 1, 6 * _GROUND_LEN,
    )
    assert late > first, f"surface did not build: first cycle {first}, late {late}"


def check_chaconne_deterministic():
    """A005: same brief, byte-identical composition (the .note is mechanical)."""
    kw = dict(
        brief_dict={"genre": "chaconne", "seed": 42, "home_key": "Cm"},
        output_dir=None, trace=False, humanise_profile=None,
    )
    a = compose(**kw)
    b = compose(**kw)
    sig = lambda notes: [(n.pitch, n.onset, n.duration, n.voice) for n in notes]
    assert sig(a.notes) == sig(b.notes)


def check_chaconne_resolves_without_imitative_knobs(dirs):
    """The chaconne YAML carries no subject/answer knobs (variation states no
    subject). Falsifiable: before the model gate, resolve threw on the first
    missing knob."""
    from brief.brief_resolver import resolve
    rb = resolve(
        genres_dir=dirs["genres_dir"], affects_dir=dirs["affects_dir"],
        brief={"genre": "chaconne", "seed": 42, "home_key": "Am"},
    )
    assert rb.composition_model == "variation"
    assert rb.stretto == "none"
    # A ground is tonic-anchored: the whole piece sounds in one key.
    assert set(rb.subject_key_path) == {"Am"}
