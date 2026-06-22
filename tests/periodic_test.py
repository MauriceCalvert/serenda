"""Periodic model — Probe 1 (binary form) falsifiable tests (CLAUDE.md).

Each validator ships a fixture it must REJECT: the periodic invariant set
rejects a plan whose medial cadence does NOT tonicise the dominant, one
whose medial cadence is off the binary midpoint, and one with no medial
cadence at all — the binary-form contract the figuration set lacks. The
end-to-end compose proves the model produces a symmetric two-half plan
(medial PAC in V, final PAC in I) registered with no orchestrator edits.
"""

from pathlib import Path

import pytest

from common.domain import CadenceSpec, FigurationSpec
from composition_model import get_model
from driver import compose
from planner.plan_invariants import validate_periodic_invariants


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
    spans: list[FigurationSpec] = []
    start = None
    for bar in range(1, total_bars + 1):
        if bar in cad_bars:
            if start is not None:
                spans.append(FigurationSpec(start_bar=start, bars=bar - start,
                                             from_key="C", lead_voice=0))
                start = None
        elif start is None:
            start = bar
    if start is not None:
        spans.append(FigurationSpec(start_bar=start, bars=total_bars + 1 - start,
                                    from_key="C", lead_voice=0))
    return spans


def check_periodic_invariants_accept_binary_plan():
    cads = [_cad(8, "G"), _cad(16, "C")]
    figs = _full_coverage_figs(16, cads)
    validate_periodic_invariants(
        figurations=figs, cadences=cads, total_bars=16,
        home_key="C", dominant_key="G",
    )


def check_periodic_invariants_reject_medial_not_in_dominant():
    """A medial cadence in the tonic (not the dominant) is no binary
    half-close — must be rejected."""
    cads = [_cad(8, "C"), _cad(16, "C")]
    figs = _full_coverage_figs(16, cads)
    with pytest.raises(ValueError, match="tonicise the dominant"):
        validate_periodic_invariants(
            figurations=figs, cadences=cads, total_bars=16,
            home_key="C", dominant_key="G",
        )


def check_periodic_invariants_reject_asymmetric_halves():
    """A medial cadence far from the midpoint breaks the symmetric-halves
    contract — must be rejected."""
    cads = [_cad(4, "G"), _cad(16, "C")]
    figs = _full_coverage_figs(16, cads)
    with pytest.raises(ValueError, match="not at the binary midpoint"):
        validate_periodic_invariants(
            figurations=figs, cadences=cads, total_bars=16,
            home_key="C", dominant_key="G",
        )


def check_periodic_invariants_reject_single_cadence():
    """One cadence is no binary form — must be rejected."""
    cads = [_cad(16, "C")]
    figs = _full_coverage_figs(16, cads)
    with pytest.raises(ValueError, match="medial and a final"):
        validate_periodic_invariants(
            figurations=figs, cadences=cads, total_bars=16,
            home_key="C", dominant_key="G",
        )


def check_periodic_model_registered_and_named():
    assert get_model("periodic").name == "periodic"


def check_minuet_composes_symmetric_binary(dirs):
    """End-to-end: the minuet genre yields two symmetric halves split by a
    medial PAC in the dominant, closing on a final PAC in the tonic, with
    zero hard faults — and zero entries (the defining non-imitative shape)."""
    r = compose(
        brief_dict={"genre": "minuet", "seed": 3331, "home_key": "C"},
        output_dir=None, trace=False, humanise_profile=None,
    )
    assert not r.plan.entries
    assert r.plan.figurations
    cads = sorted(r.plan.cadences, key=lambda c: c.bar)
    assert len(cads) == 2
    medial, final = cads
    assert medial.cadence_type == "PAC" and medial.local_key == "G"
    assert final.cadence_type == "PAC" and final.local_key == "C"
    assert final.bar == r.plan.total_bars
    assert medial.bar == r.plan.total_bars // 2  # symmetric halves
    errors = [f for f in r.faults if f.severity == "error"]
    assert not errors, f"minuet has hard faults: {[(f.kind, f.detail) for f in errors]}"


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
