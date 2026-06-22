"""Probe 1 (figuration / prelude) — falsifiable tests.

Each validator ships with a fixture it must REJECT (CLAUDE.md): the
figuration invariant set rejects gaps / overlaps / a non-PAC close, and
the *imitative* invariant set rejects an entry-less figuration plan
(proving the figuration model genuinely needs its own set, not that the
checks were merely deleted). The brief_resolver tests prove the
imitative-knob gate both relaxes for figuration AND still bites for
imitative.
"""

from pathlib import Path

import pytest
import yaml

from brief.brief_resolver import resolve
from common.domain import CadenceSpec, FigurationSpec
from driver import compose
from figuration.figuration_renderer import render_figuration
from planner import formal_planner


@pytest.fixture
def dirs():
    root = Path(__file__).parent.parent
    return {
        "genres_dir": root / "data" / "genres",
        "affects_dir": root / "data" / "rhetoric" / "affects",
    }


def _cad(bar: int, ctype: str = "PAC", local_key: str = "C") -> CadenceSpec:
    bars: int = 1 if ctype == "HC" else 2
    return CadenceSpec(
        bar=bar, cadence_type=ctype, local_key=local_key,
        suspension=None, bars=bars, octaves={}, template=None,
    )


# ---------------------------------------------------------------------------
# brief_resolver — the imitative-knob gate
# ---------------------------------------------------------------------------


def check_prelude_resolves_without_imitative_knobs(dirs):
    """The prelude YAML carries NONE of subject_length_bars / stretto /
    inversion_distances / opening_degree / codetta / archetype_bias /
    answer_interval. Falsifiable: before the gate, resolve() threw on the
    first missing knob (subject_length_bars)."""
    rb = resolve(
        genres_dir=dirs["genres_dir"], affects_dir=dirs["affects_dir"],
        brief={"genre": "prelude", "seed": 3331, "home_key": "C"},
    )
    assert rb.composition_model == "figuration"
    # Inert, schema-valid defaults stand in for the absent knobs.
    assert rb.stretto == "none"
    assert rb.subject_length_bars == 1
    assert rb.archetype == "scalar"
    # Tonic-framed key plan, no subject/answer exposition pair: I ... I.
    assert rb.subject_key_path[0] == "C"
    assert rb.subject_key_path[-1] == "C"


def check_unknown_composition_model_rejected(dirs, tmp_path):
    """An unknown composition_model is a hard error (falsifiable: a typo
    must not silently fall through to the imitative path)."""
    genre = {
        "name": "badmodel", "composition_model": "sonata_allegro",
        "default_affect": "Full", "metre": [4, 4], "voice_count": 2,
        "harmonic_rhythm": "bar", "scope": "medium",
        "instrument_profile": {
            "name": "harpsichord", "max_leap": 12, "requires_rest": False,
        },
    }
    (tmp_path / "badmodel.genre.yaml").write_text(
        yaml.safe_dump(genre), encoding="utf-8",
    )
    with pytest.raises(ValueError, match="composition_model"):
        resolve(
            genres_dir=tmp_path, affects_dir=dirs["affects_dir"],
            brief={"genre": "badmodel"},
        )


def check_imitative_genre_still_requires_subject_length(dirs, tmp_path):
    """The gate must not weaken the imitative path: an imitative genre
    missing subject_length_bars still raises. Falsifiable — proves the
    relaxation is scoped to composition_model == figuration, not removed."""
    genre = {
        "name": "imtest", "composition_model": "imitative",
        "default_affect": "Full", "metre": [4, 4], "voice_count": 2,
        # subject_length_bars deliberately absent
        "inversion_distances": [7], "stretto": "expected",
        "opening_degree": 1, "harmonic_rhythm": "bar", "scope": "medium",
        "codetta": "optional", "archetype_bias": ["scalar"],
        "development_journey_major": ["V"],
        "development_journey_minor": ["v"],
        "instrument_profile": {
            "name": "harpsichord", "max_leap": 12, "requires_rest": False,
        },
    }
    (tmp_path / "imtest.genre.yaml").write_text(
        yaml.safe_dump(genre), encoding="utf-8",
    )
    with pytest.raises(ValueError, match="subject_length_bars"):
        resolve(
            genres_dir=tmp_path, affects_dir=dirs["affects_dir"],
            brief={"genre": "imtest"},
        )


# ---------------------------------------------------------------------------
# Figuration invariants
# ---------------------------------------------------------------------------


def check_figuration_invariants_accept_full_coverage():
    figs = [FigurationSpec(start_bar=1, bars=11, from_key="C", lead_voice=0)]
    cads = [_cad(bar=13)]  # spans 12-13
    formal_planner.validate_figuration_invariants(
        figurations=figs, cadences=cads, total_bars=13,
    )


def check_figuration_invariants_reject_coverage_gap():
    """Bar 11 owned by no section — must be rejected."""
    figs = [FigurationSpec(start_bar=1, bars=10, from_key="C", lead_voice=0)]
    cads = [_cad(bar=13)]  # spans 12-13; bar 11 is a gap
    with pytest.raises(ValueError, match="coverage gaps"):
        formal_planner.validate_figuration_invariants(
            figurations=figs, cadences=cads, total_bars=13,
        )


def check_figuration_invariants_reject_overlap():
    """Two spans claiming the same bar — must be rejected."""
    figs = [
        FigurationSpec(start_bar=1, bars=6, from_key="C", lead_voice=0),
        FigurationSpec(start_bar=5, bars=7, from_key="C", lead_voice=0),
    ]
    cads = [_cad(bar=13)]
    with pytest.raises(ValueError, match="overlaps"):
        formal_planner.validate_figuration_invariants(
            figurations=figs, cadences=cads, total_bars=13,
        )


def check_figuration_invariants_reject_non_pac_close():
    """A figuration piece must still close with a PAC (shared invariant)."""
    figs = [FigurationSpec(start_bar=1, bars=12, from_key="C", lead_voice=0)]
    cads = [_cad(bar=13, ctype="HC")]  # final is HC, not PAC
    with pytest.raises(ValueError, match="not PAC"):
        formal_planner.validate_figuration_invariants(
            figurations=figs, cadences=cads, total_bars=13,
        )


def check_imitative_invariants_reject_entryless_plan():
    """The imitative set rejects an entry-less (figuration-shaped) plan —
    this is exactly why the figuration model needs its own invariant set
    (prelude_probe.md §4.2), not a loosening of the imitative one."""
    cads = [_cad(bar=13)]
    with pytest.raises(ValueError):
        formal_planner.validate_plan_invariants(
            entries=[], episodes=[], cadences=cads,
            total_bars=13, voice_count=2,
        )


# ---------------------------------------------------------------------------
# Figuration renderer — texture invariants
# ---------------------------------------------------------------------------


def check_figuration_render_upper_above_lower(dirs):
    """Figure over bass: within every figuration bar the upper (figuring)
    voice sits entirely above the lower (bass) voice (PD-6 / L004). Scoped
    to the figuration body — cadence stamps have their own arc-driven
    voicing (the close legitimately climbs)."""
    r = compose(
        brief_dict={"genre": "prelude", "seed": 3331, "home_key": "C"},
        output_dir=None, total_bars=34, trace=False, humanise_profile=None,
    )
    bl = r.plan.bar_length
    checked = 0
    for fg in r.plan.figurations:
        for bar in range(fg.start_bar, fg.start_bar + fg.bars):
            lo, hi = (bar - 1) * bl, bar * bl
            up = [n.pitch for n in r.notes if n.voice == 0 and lo <= n.onset < hi]
            dn = [n.pitch for n in r.notes if n.voice == 1 and lo <= n.onset < hi]
            assert up and dn, f"bar {bar}: figure or bass empty"
            assert min(up) > max(dn), (
                f"bar {bar}: figure {min(up)} crosses below bass {max(dn)}"
            )
            checked += 1
    assert checked > 0


def check_prelude_renders_fault_free(dirs):
    """The figure-over-bass texture is parallel-clean by construction
    (static bass -> oblique motion; figure opens on the third). Falsifiable:
    a root-opening arpeggio over a moving bass would log parallel octaves."""
    r = compose(
        brief_dict={"genre": "prelude", "seed": 3331, "home_key": "C"},
        output_dir=None, total_bars=34, trace=False, humanise_profile=None,
    )
    errors = [f for f in r.faults if f.severity == "error"]
    assert not errors, f"prelude has hard faults: {[(f.kind, f.detail) for f in errors]}"
    # Zero entries, all-figuration body (the genre's defining shape).
    assert not r.plan.entries
    assert r.plan.figurations
