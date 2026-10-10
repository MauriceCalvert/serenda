"""Periodic model -- Probe 1 (binary form) falsifiable tests (CLAUDE.md).

Each validator ships a fixture it must REJECT: the periodic invariant set
rejects a plan whose medial cadence does NOT tonicise the dominant, one
whose medial cadence is off the binary midpoint, and one with no medial
cadence at all -- the binary-form contract the figuration set lacks. The
end-to-end compose proves the model produces a symmetric two-half plan
(medial PAC in V, final PAC in I) registered with no orchestrator edits.
"""

from pathlib import Path

import pytest

from common.domain import CadenceSpec, FigurationSpec
from composition_model import get_model
from driver import compose
from planner.plan_invariants import validate_periodic_invariants
from planner.progression_planner import plan_figuration_progression


@pytest.fixture
def dirs():
    root = Path(__file__).parent.parent
    return {
        "genres_dir": root / "data" / "genres",
        "affects_dir": root / "data" / "rhetoric" / "affects",
    }


def _cad(bar: int, local_key: str, ctype: str = "PAC") -> CadenceSpec:
    return CadenceSpec(
        bar=bar, cadence_type=ctype, local_key=local_key,
        suspension=None, bars=2, octaves={}, template=None,
    )


def _full_coverage_figs(total_bars: int, cads: list[CadenceSpec]) -> list[FigurationSpec]:
    """Figuration spans covering every non-cadence bar (so coverage passes
    and the binary-structure check is what bites)."""
    cad_bars = {b for c in cads for b in range(c.bar - c.bars + 1, c.bar + 1)}

    def _span(start_bar: int, bars: int) -> FigurationSpec:
        return FigurationSpec(
            start_bar=start_bar, bars=bars, from_key="C",
            progression=plan_figuration_progression(span_bars=bars),
        )

    spans: list[FigurationSpec] = []
    start = None
    for bar in range(1, total_bars + 1):
        if bar in cad_bars:
            if start is not None:
                spans.append(_span(start_bar=start, bars=bar - start))
                start = None
        elif start is None:
            start = bar
    if start is not None:
        spans.append(_span(start_bar=start, bars=total_bars + 1 - start))
    return spans


def check_periodic_invariants_accept_binary_plan():
    cads = [_cad(8, "G"), _cad(16, "C")]
    figs = _full_coverage_figs(16, cads)
    validate_periodic_invariants(
        figurations=figs, cadences=cads, total_bars=16,
        home_key="C", medial_key="G", medial_bars=(7, 9),
    )


def check_periodic_invariants_accept_a_planned_medial_in_the_relative_major():
    """A binary plan's medial in bIII of a minor home, at its own double bar (scarlatti_genre.md S4 G1)."""
    cads = [_cad(13, "C"), _cad(30, "Am")]
    figs = _full_coverage_figs(30, cads)
    validate_periodic_invariants(
        figurations=figs, cadences=cads, total_bars=30,
        home_key="Am", medial_key="C", medial_bars=(13, 13),
    )


def check_periodic_invariants_reject_medial_not_in_dominant():
    """A medial cadence in the tonic (not the dominant) is no binary
    half-close -- must be rejected."""
    cads = [_cad(8, "C"), _cad(16, "C")]
    figs = _full_coverage_figs(16, cads)
    with pytest.raises(ValueError, match="planned medial key"):
        validate_periodic_invariants(
            figurations=figs, cadences=cads, total_bars=16,
            home_key="C", medial_key="G", medial_bars=(7, 9),
        )


def check_periodic_invariants_reject_asymmetric_halves():
    """A medial cadence far from the midpoint breaks the symmetric-halves
    contract -- must be rejected."""
    cads = [_cad(4, "G"), _cad(16, "C")]
    figs = _full_coverage_figs(16, cads)
    with pytest.raises(ValueError, match="not at the planned double bar"):
        validate_periodic_invariants(
            figurations=figs, cadences=cads, total_bars=16,
            home_key="C", medial_key="G", medial_bars=(7, 9),
        )


def check_periodic_invariants_reject_single_cadence():
    """One cadence is no binary form -- must be rejected."""
    cads = [_cad(16, "C")]
    figs = _full_coverage_figs(16, cads)
    with pytest.raises(ValueError, match="medial and a final"):
        validate_periodic_invariants(
            figurations=figs, cadences=cads, total_bars=16,
            home_key="C", medial_key="G", medial_bars=(7, 9),
        )


def check_periodic_model_registered_and_named():
    assert get_model("periodic").name == "periodic"


def check_minuet_composes_symmetric_binary(dirs):
    """End-to-end: the minuet genre yields two symmetric halves split by a
    medial authentic close in the dominant (the DOUBLE-BAR slot -- PAC or IAC
    by the seeded draw, finding #0071), closing on a final PAC in the tonic,
    with zero hard faults -- and zero entries (the defining non-imitative
    shape).

    `chord_not_stated` and `unrooted_arrival` are both warnings (operator ruling 2026-08-26,
    "perfection is not reachable"): a two-voice gait cannot always voice a full triad or root
    every structural arrival, and neither gates. The error-severity filter leaves it clean.
    (The old xfail tracked the gait bass's unrooted arrival as an error, finding 0315 -- now
    closed wontfix; the demotion made this pass.)"""
    r = compose(
        brief_dict={"genre": "minuet", "seed": 3331, "home_key": "C"},
        output_dir=None, trace=False, humanise_profile=None,
    )
    assert not r.plan.entries
    assert r.plan.figurations
    cads = sorted(r.plan.cadences, key=lambda c: c.bar)
    assert len(cads) == 2
    medial, final = cads
    assert medial.cadence_type in ("PAC", "IAC") and medial.local_key == "G"
    assert medial.slot == "double-bar"
    # The final is an AUTHENTIC close in the tonic -- perfect (PAC) or the imperfect/tenth (IAC)
    # by the seeded family draw (operator ruling 2026-07-21, LastCadenceIsAudible). The close
    # engine now draws it FIRST (its span decides the piece midpoint, unified_close.md Stage 3),
    # so which of the two a seed lands on is not a contract.
    assert final.cadence_type in ("PAC", "IAC") and final.local_key == "C"
    assert final.slot == "final"
    assert final.bar == r.plan.total_bars
    assert medial.bar == r.plan.total_bars // 2  # symmetric halves
    errors = [f for f in r.faults
              if f.severity == "error" and f.kind != "chord_not_stated"]
    assert not errors, f"minuet has hard faults: {[(f.kind, f.detail) for f in errors]}"


def check_periodic_performs_once_no_reprises():
    """The dance is performed ONCE -- no reprises (operator 2026-07-10): the
    render matches the each-span-once engraved score, since the notation
    writers draw no repeat barline. Falsifiable: the pre-ruling binary dance
    returned its two halves [(1, 8), (9, 16)]; every model now performs once.

    Iterates EVERY registered model rather than a hand-listed subset, so a
    renamed or added model cannot silently drop out of the guarantee (the old
    list named ``figuration``/``variation``, both since removed -- a stale
    KeyError, not a real check)."""
    from composition_model import MODELS

    class _Plan:
        total_bars = 16
    for name in MODELS:
        assert MODELS[name].reprise_bars(plan=_Plan()) == [], (
            f"{name} must perform once (no reprises)"
        )


def check_reprise_expander_realises_A_A_B_B():
    """||: A :||: B :|| -- each segment sounded twice, laid contiguously.
    Falsifiable: a play-once realiser would not duplicate the segments."""
    from fractions import Fraction

    from driver import _expand_reprises
    from exordium.exordium_writer import _Event

    evs = [
        _Event(onset=Fraction(b), duration=Fraction(1), pitch=60 + b,
               channel=0, velocity=80)
        for b in range(4)  # bl=1: one note per bar at bars 1..4
    ]
    out = _expand_reprises(events=evs, reprises=[(1, 2), (3, 4)],
                           bar_length=Fraction(1))
    assert [(str(e.onset), e.pitch) for e in out] == [
        ("0", 60), ("1", 61),   # A
        ("2", 60), ("3", 61),   # A again
        ("4", 62), ("5", 63),   # B
        ("6", 62), ("7", 63),   # B again
    ]
    # Empty reprises is the play-once no-op (the through-composed models).
    assert _expand_reprises(events=evs, reprises=[], bar_length=Fraction(1)) == evs


def check_minuet_performed_once_mid_matches_note(dirs, tmp_path):
    """No reprises (operator 2026-07-10): the minuet is performed ONCE, so the
    .mid spans the SAME length as the composed .note -- render and engraved score
    agree. Falsifiable: the pre-ruling binary repeat made the .mid twice the
    composed span (2 x here would trip the equality)."""
    import mido

    from driver import compose

    r = compose(
        brief_dict={"genre": "minuet", "seed": 3331, "home_key": "C"},
        output_dir=tmp_path,
    )
    mid = mido.MidiFile(str(r.mid_path))
    mid_ticks = max(sum(m.time for m in tr) for tr in mid.tracks)
    mid_quarters = mid_ticks / mid.ticks_per_beat
    # The composed span in quarter-beats, metre-agnostic: note onsets are in
    # whole-note units, so a whole note is four quarters. (The minuet is 3/4, so
    # a bar-count comparison would be wrong -- finding the 4/4 assumption.)
    composed_quarters = float(
        max(n.onset + n.duration for n in r.notes)
    ) * 4
    # Performed once => the .mid EQUALS the composed span (no reprise doubling).
    # The pre-ruling binary repeat would make it 2x -- the falsifying case.
    assert abs(mid_quarters - composed_quarters) < 4.0, (
        f"performance {mid_quarters:.1f} quarters != composed "
        f"{composed_quarters:.1f} (a reprise slipped back in?)"
    )


def check_minuet_resolves_without_imitative_knobs(dirs):
    """The minuet YAML carries no subject/answer knobs (periodic states no
    subject). Falsifiable: before the model gate, resolve threw on the first
    missing knob."""
    from brief.brief_resolver import resolve
    rb = resolve(
        genres_dir=dirs["genres_dir"], affects_dir=dirs["affects_dir"],
        brief={"genre": "minuet", "seed": 3331, "home_key": "C"},
    )
    assert rb.composition_model == "periodic"
    assert rb.stretto == "none"


def check_periodic_invariants_find_the_medial_among_phrase_closes():
    """A measured plan's phrase closes (planner.binary_phrases, P1) sit either side of the medial: the medial is the
    LAST close at or before the double bar, never the second-to-last stamp."""
    cads = [_cad(4, "C"), _cad(8, "G"), _cad(12, "C"), _cad(16, "C")]
    validate_periodic_invariants(
        figurations=_full_coverage_figs(16, cads), cadences=cads, total_bars=16,
        home_key="C", medial_key="G", medial_bars=(8, 8),
    )


def check_periodic_invariants_reject_a_phrase_close_standing_for_the_medial():
    """MUST REJECT: with no close at the double bar, the last close before it is not the plan's medial."""
    cads = [_cad(4, "G"), _cad(12, "C"), _cad(16, "C")]
    with pytest.raises(ValueError, match="planned double bar"):
        validate_periodic_invariants(
            figurations=_full_coverage_figs(16, cads), cadences=cads, total_bars=16,
            home_key="C", medial_key="G", medial_bars=(8, 8),
        )


def check_a_span_before_a_downbeat_arrival_ends_on_its_dominant():
    """The span before an arrival (a one-degree-bass interior stamp, templates.yaml `arrivo_*`) takes the dominant
    close; before a V-I stamp, a half arrival or no stamp it keeps the default. Must reject the default contract
    there: the span walked V | I and the stamp re-cadenced on the weak quaver (Bob, four reads of four)."""
    from composition_model.periodic import _arrival_close
    from planner.harmonic_grammar import DOMINANT_CLOSE
    fg = FigurationSpec(start_bar=1, bars=3, from_key="C", progression=(1, 5, 1))
    arrival = CadenceSpec(bar=4, cadence_type="PAC", local_key="C", suspension=None, bars=1, octaves={},
                          template="arrivo_salto", slot="span-end")
    comma = CadenceSpec(bar=4, cadence_type="PAC", local_key="C", suspension=None, bars=1, octaves={},
                        template="comma", slot="span-end")
    half = CadenceSpec(bar=4, cadence_type="HC", local_key="C", suspension=None, bars=1, octaves={},
                       template="arrivo_mezzo", slot="phrase-antecedent")
    assert _arrival_close(fg=fg, cadences=[arrival], metre=(3, 8)) == DOMINANT_CLOSE
    assert _arrival_close(fg=fg, cadences=[comma], metre=(3, 8)) is None
    assert _arrival_close(fg=fg, cadences=[half], metre=(3, 8)) is None
    assert _arrival_close(fg=fg, cadences=[], metre=(3, 8)) is None
