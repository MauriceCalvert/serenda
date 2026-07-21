"""Probe 1 (figuration / prelude) -- falsifiable tests.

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

from fractions import Fraction

from brief.brief_resolver import resolve
from checker.piece_checker import _check_chromatic_warrant
from common.domain import (
    CadenceSpec,
    FigurationSpec,
    HarmonicGrid,
    HarmonicSlot,
    Note,
)
from driver import compose
from figuration.figuration_renderer import render_figuration
from planner import formal_planner
from planner.progression_planner import plan_figuration_progression, plan_prelude_arc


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


def _fig(start_bar: int, bars: int, from_key: str = "C") -> FigurationSpec:
    """A figuration span with its through-composed progression filled in,
    as the model builds it (plan_figuration_progression)."""
    return FigurationSpec(
        start_bar=start_bar, bars=bars, from_key=from_key, lead_voice=0,
        progression=plan_figuration_progression(span_bars=bars),
    )


# ---------------------------------------------------------------------------
# brief_resolver -- the imitative-knob gate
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
    """An unknown Form is a hard error (falsifiable: a typo must not silently
    fall through to the imitative path). Post genre_taxonomy migration the Form
    field is `form:`; an unknown Form is rejected by the vector resolver's
    legality gate (it is not a legal Form for the occasion)."""
    genre = {
        "name": "badmodel", "occasion": "prelude", "form": "sonata_allegro",
        "default_affect": "Freude", "metre": [4, 4], "voice_count": 2,
        "harmonic_rhythm": "bar", "scope": "medium",
    }
    (tmp_path / "badmodel.yaml").write_text(
        yaml.safe_dump(genre), encoding="utf-8",
    )
    with pytest.raises(AssertionError, match="Form"):
        resolve(
            genres_dir=tmp_path, affects_dir=dirs["affects_dir"],
            brief={"genre": "badmodel"},
        )


def check_imitative_genre_still_requires_subject_length(dirs, tmp_path):
    """The gate must not weaken the imitative path: an imitative genre
    missing subject_length_bars still raises. Falsifiable -- proves the
    relaxation is scoped to composition_model == figuration, not removed."""
    genre = {
        "name": "imtest", "occasion": "invention", "form": "imitative",
        "default_affect": "Freude", "metre": [4, 4], "voice_count": 2,
        # subject_length_bars deliberately absent
        "inversion_distances": [7], "stretto": "expected",
        "opening_degree": 1, "harmonic_rhythm": "bar", "scope": "medium",
        "codetta": "optional", "archetype_bias": ["scalar"],
        "development_journey_major": ["V"],
        "development_journey_minor": ["v"],
    }
    (tmp_path / "imtest.yaml").write_text(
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


def _longest_run(seq: tuple[int, ...], val: int) -> int:
    best = cur = 0
    for d in seq:
        cur = cur + 1 if d == val else 0
        best = max(best, cur)
    return best


def check_prelude_arc_prolongs_the_tonic_head() -> None:
    """The WTC arc anchors a tonic-prolongation head (the cadential I-ii-V cell), unlike
    the cycle which leaves the tonic at bar 2. Falsifiable: fails if the arc walks off the
    tonic immediately like the cycle."""
    arc = plan_prelude_arc(30)
    cyc = plan_figuration_progression(30)
    assert cyc[1] == 4, cyc                                # cycle: off to IV at bar 2
    assert arc[0] == 1, arc                                # arc opens on the tonic
    assert set(arc[:8]) <= {1, 2, 5}, arc[:8]             # a tonic-prolongation head (no excursion yet)


def check_prelude_arc_never_holds_a_chord_over_two_bars() -> None:
    """Operator ruling: NO chord held more than 2 bars (a longer hold is a rut). Falsifiable
    -- fails on the earlier 6-bar excursion stall or any 3-bar hold."""
    arc = plan_prelude_arc(30)
    for degree in set(arc):
        assert _longest_run(arc, degree) <= 2, (degree, arc)


def check_prelude_arc_excursion_travels_descending_fifths() -> None:
    """The excursion visits IV vii iii vi ii ONE-WAY (descending fifths), each degree once,
    then reaches the dominant and closes on the tonic. Fails if it mis-orders or loops."""
    arc = plan_prelude_arc(30)
    # IV opens the excursion (it is not in the I-ii-V head); from there the back half is
    # exactly the one-way descent -> dominant -> tonic close.
    distinct: list[int] = []
    for d in arc[arc.index(4):]:
        if not distinct or distinct[-1] != d:
            distinct.append(d)
    assert distinct == [4, 7, 3, 6, 2, 5, 1], distinct    # descending fifths -> V -> I close


def check_prelude_arc_short_span_falls_back_to_cycle() -> None:
    """Too short for the staged arc -> the directed cycle (no room for head+excursion+pedals)."""
    for n in (1, 5, 11):
        assert plan_prelude_arc(n) == plan_figuration_progression(n), n


def check_figuration_invariants_accept_full_coverage():
    figs = [_fig(start_bar=1, bars=11)]
    cads = [_cad(bar=13)]  # spans 12-13
    formal_planner.validate_figuration_invariants(
        figurations=figs, cadences=cads, total_bars=13,
    )


def check_figuration_invariants_reject_coverage_gap():
    """Bar 11 owned by no section -- must be rejected."""
    figs = [_fig(start_bar=1, bars=10)]
    cads = [_cad(bar=13)]  # spans 12-13; bar 11 is a gap
    with pytest.raises(ValueError, match="coverage gaps"):
        formal_planner.validate_figuration_invariants(
            figurations=figs, cadences=cads, total_bars=13,
        )


def check_figuration_invariants_reject_overlap():
    """Two spans claiming the same bar -- must be rejected."""
    figs = [
        _fig(start_bar=1, bars=6),
        _fig(start_bar=5, bars=7),
    ]
    cads = [_cad(bar=13)]
    with pytest.raises(ValueError, match="overlaps"):
        formal_planner.validate_figuration_invariants(
            figurations=figs, cadences=cads, total_bars=13,
        )


def check_figuration_invariants_accept_non_pac_close():
    """A figuration piece may close with ANY distinctly audible cadence, not only a
    PAC (operator ruling 2026-07-21: LastCadenceIsPAC -> LastCadenceIsAudible). A
    final HC must now PASS -- the former reject is inverted."""
    figs = [_fig(start_bar=1, bars=12)]
    cads = [_cad(bar=13, ctype="HC")]  # final is HC, not PAC -- now permitted
    formal_planner.validate_figuration_invariants(
        figurations=figs, cadences=cads, total_bars=13,
    )


def check_figuration_invariants_reject_unknown_final_cadence():
    """The relaxed invariant still REJECTS a final that is not a genuine cadence
    type (the falsifiable floor: a piece must close with a real, audible cadence)."""
    figs = [_fig(start_bar=1, bars=12)]
    cads = [CadenceSpec(  # a 1-bar close at the final bar, but an unknown type
        bar=13, cadence_type="XYZ", local_key="C",
        suspension=None, bars=1, octaves={}, template=None,
    )]
    with pytest.raises(ValueError, match="not a known cadence type"):
        formal_planner.validate_figuration_invariants(
            figurations=figs, cadences=cads, total_bars=13,
        )


def check_imitative_invariants_reject_entryless_plan():
    """The imitative set rejects an entry-less (figuration-shaped) plan --
    this is exactly why the figuration model needs its own invariant set
    (prelude_probe.md S4.2), not a loosening of the imitative one."""
    cads = [_cad(bar=13)]
    with pytest.raises(ValueError):
        formal_planner.validate_plan_invariants(
            entries=[], episodes=[], cadences=cads,
            total_bars=13, voice_count=2,
        )


# ---------------------------------------------------------------------------
# Figuration renderer -- texture invariants
# ---------------------------------------------------------------------------


def check_figuration_render_upper_above_lower(dirs):
    """Figure over bass: within every figuration bar the upper (figuring)
    voice sits entirely above the lower (bass) voice (PD-6 / L004). Scoped
    to the figuration body -- cadence stamps have their own arc-driven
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


# ---------------------------------------------------------------------------
# #0073 -- the COMPUTED bass rhythm (the soprano's complement) and its guard
# ---------------------------------------------------------------------------


def _fig_bars(r) -> set[int]:
    bars: set[int] = set()
    for fg in r.plan.figurations:
        bars.update(range(fg.start_bar, fg.start_bar + fg.bars))
    return bars


def check_prelude_bass_mixes_sustained_and_running(dirs):
    """The rendered prelude bass MIXES sustained notes and running passages
    (the operator brief, #0073), not one blocky value. Falsifiable: the rejected
    static bass had no running eighths and no sustained note together."""
    r = compose(
        brief_dict={"genre": "prelude", "seed": 42, "home_key": "C"},
        output_dir=None, total_bars=None, trace=False, humanise_profile=None,
    )
    bl = r.plan.bar_length
    fig_bars: set[int] = _fig_bars(r)
    bass_fracs: list[Fraction] = [
        n.duration / bl for n in r.notes
        if n.voice == 1 and int(n.onset / bl) + 1 in fig_bars
    ]
    assert any(f <= Fraction(1, 8) for f in bass_fracs), "no running eighths"
    assert any(f >= Fraction(1, 2) for f in bass_fracs), "no sustained note"


def check_prelude_bass_no_stall_on_minor_sweep(dirs):
    """A MINOR home key sweeps harmonic tension so 3+ figuration bars can share
    one complement-band centre; the soprano-led bass walk must still VARY its
    rhythm (the #0073 per-bar rotation, operator-approved 2026-07-06) rather than
    freeze into a stall. Composes a minor prelude and asserts zero bass-rhythm
    faults across every figuration span. Falsifiable two ways: the guard's own
    reject fixtures below prove figuration_bass_rhythm_faults FIRES on a stalled
    bass, and without the rotation this minor sweep trips the #0073 assert in
    _render_arpeggio_span and compose raises (a hard failure on master).

    Replaces check_prelude_bass_outruns_soprano_somewhere: the approved rotation
    trades away #0073 req-3 (the figuration bass no longer out-attacks the soprano
    -- verified 0 out-attack bars across 6 keys x 5 seeds) to break the stall;
    restoring the out-attack via a smarter, coalescing-aware fix is tracked
    separately."""
    from figuration.figuration_checker import figuration_bass_rhythm_faults
    r = compose(
        brief_dict={"genre": "prelude", "seed": 42, "home_key": "Am"},
        output_dir=None, total_bars=None, trace=False, humanise_profile=None,
    )
    for fg in r.plan.figurations:
        faults = figuration_bass_rhythm_faults(
            notes=r.notes, spec=fg, bar_length=r.plan.bar_length,
        )
        assert not faults, f"minor-sweep bass stalled: {faults}"


def check_prelude_bass_has_no_stall(dirs):
    """End-to-end: the live prelude bass trips NO stall in the #0073 guard -- no
    uniform bar, no unvaried multi-bar stretch. Falsifiable via the guard's own
    reject fixtures below; this asserts the renderer itself stays clean."""
    from figuration.figuration_checker import figuration_bass_rhythm_faults
    r = compose(
        brief_dict={"genre": "prelude", "seed": 42, "home_key": "C"},
        output_dir=None, total_bars=None, trace=False, humanise_profile=None,
    )
    for fg in r.plan.figurations:
        faults = figuration_bass_rhythm_faults(
            notes=r.notes, spec=fg, bar_length=r.plan.bar_length,
        )
        assert not faults, f"bass stalled: {faults}"


def _checker_spec(bars: int) -> FigurationSpec:
    return _fig(start_bar=1, bars=bars)


def _bass(onset: Fraction, dur: Fraction) -> Note:
    return Note(pitch=48, onset=onset, duration=dur, voice=1, degree=1)


def _sop(bar: int) -> Note:
    return Note(pitch=72, onset=Fraction(bar), duration=Fraction(1), voice=0, degree=1)


def check_bass_guard_rejects_uniform_bar():
    """The #0073 guard's reject fixture: a bar of nothing but crotchets is
    flagged uniform. Falsifiable -- a varied bar in its place (the next test)
    passes, so the guard is not vacuously rejecting."""
    from figuration.figuration_checker import figuration_bass_rhythm_faults
    notes = [_sop(0)] + [_bass(Fraction(i, 4), Fraction(1, 4)) for i in range(4)]
    faults = figuration_bass_rhythm_faults(
        notes=notes, spec=_checker_spec(1), bar_length=Fraction(1),
    )
    assert any("uniform" in f for f in faults), faults


def check_bass_guard_rejects_unvaried_stretch():
    """The #0073 guard's other reject fixture: the SAME (varied-within-bar)
    rhythm held for three bars is an unvaried stretch. Falsifiable: two bars of
    it pass (a brief repeat is allowed) -- the third trips the guard."""
    from figuration.figuration_checker import figuration_bass_rhythm_faults
    notes: list[Note] = []
    for b in range(3):
        notes.append(_sop(b))
        base = Fraction(b)
        notes += [_bass(base, Fraction(1, 2)),
                  _bass(base + Fraction(1, 2), Fraction(1, 4)),
                  _bass(base + Fraction(3, 4), Fraction(1, 4))]
    faults = figuration_bass_rhythm_faults(
        notes=notes, spec=_checker_spec(3), bar_length=Fraction(1),
    )
    assert any("unvaried stretch" in f for f in faults), faults
    # Two bars of the same rhythm is NOT a stretch -- the threshold bites at 3.
    two = [n for n in notes if n.onset < Fraction(2)]
    assert not figuration_bass_rhythm_faults(
        notes=two, spec=_checker_spec(2), bar_length=Fraction(1),
    )


def check_bass_guard_accepts_varied_bass():
    """A genuinely varied bass (a different rhythm each bar) trips nothing --
    proving the guard accepts the clean case it is meant to pass."""
    from figuration.figuration_checker import figuration_bass_rhythm_faults
    rhythms = [
        [Fraction(1, 2), Fraction(1, 4), Fraction(1, 4)],
        [Fraction(1, 4), Fraction(1, 4), Fraction(1, 2)],
        [Fraction(1, 4), Fraction(1, 2), Fraction(1, 4)],
    ]
    notes: list[Note] = []
    for b, rh in enumerate(rhythms):
        notes.append(_sop(b))
        t = Fraction(b)
        for d in rh:
            notes.append(_bass(t, d))
            t += d
    assert not figuration_bass_rhythm_faults(
        notes=notes, spec=_checker_spec(3), bar_length=Fraction(1),
    )


# ---------------------------------------------------------------------------
# Probe 2 -- figural chromatic warrant (amended L010) and the family lock
# ---------------------------------------------------------------------------


def _tonic_c_grid() -> HarmonicGrid:
    """A single C-major tonic slot over [0, 4) -- no harmonic chromatic
    warrant (raised_natural_pcs empty), so any chromatic note must earn the
    FIGURAL warrant or be flagged."""
    return HarmonicGrid(slots=(HarmonicSlot(
        start=Fraction(0), end=Fraction(4), local_key="C",
        function="T", numeral="I", root_pc=0,
        chord_pcs=frozenset({0, 4, 7}), raised_natural_pcs=frozenset(),
        is_dominant_prep=False,
    ),))


def _eighth(pitch: int, onset: Fraction, dur: Fraction = Fraction(1, 8)) -> Note:
    return Note(pitch=pitch, onset=onset, duration=dur, voice=0, degree=1)


def check_figural_chromatic_neighbour_licensed():
    """A brief C# stepping by a semitone to a licit D (chromatic passing) is
    licensed without a grid warrant (amended L010)."""
    notes = [
        _eighth(60, Fraction(0)),          # C  (diatonic)
        _eighth(61, Fraction(1, 8)),       # C# (chromatic, resolves up to D)
        _eighth(62, Fraction(2, 8)),       # D  (diatonic, licit)
    ]
    faults = _check_chromatic_warrant(by_voice={0: notes}, harmonic_grid=_tonic_c_grid())
    assert not faults, f"figural chromatic passing must be licensed: {faults}"


def check_leap_isolated_chromatic_rejected():
    """A C# approached AND left by leap is no passing tone -- still a hard
    fault. Falsifiable: this is the fixture the figural warrant must reject."""
    notes = [
        _eighth(57, Fraction(0)),          # A
        _eighth(61, Fraction(1, 8)),       # C# (leapt to and from)
        _eighth(65, Fraction(2, 8)),       # F
    ]
    faults = _check_chromatic_warrant(by_voice={0: notes}, harmonic_grid=_tonic_c_grid())
    assert any(f.kind == "unwarranted_chromatic" for f in faults), (
        "a leap-isolated chromatic note must remain unwarranted"
    )


def check_sustained_chromatic_rejected():
    """A chromatic note longer than FIGURAL_CHROMATIC_MAX_DURATION is a
    harmonic member, not figuration -- still a hard fault even though it
    resolves by a semitone. Falsifiable: proves the duration cap bites."""
    notes = [
        _eighth(60, Fraction(0)),
        _eighth(61, Fraction(1, 8), dur=Fraction(1, 2)),  # C# half note
        _eighth(62, Fraction(5, 8)),
    ]
    faults = _check_chromatic_warrant(by_voice={0: notes}, harmonic_grid=_tonic_c_grid())
    assert any(f.kind == "unwarranted_chromatic" for f in faults), (
        "a sustained chromatic note must not earn the figural warrant"
    )


def check_figure_family_validated(dirs):
    """An unknown figure_family is a hard error (no silent fallback)."""
    with pytest.raises(ValueError, match="figure_family"):
        resolve(
            genres_dir=dirs["genres_dir"], affects_dir=dirs["affects_dir"],
            brief={"genre": "prelude", "figure_family": "wholetone"},
        )


def check_unbuilt_figuration_idiom_rejected(dirs):
    """A legal-but-unbuilt figuration idiom (batterie is legal on figuration in
    the matrix but has no figure realisation yet) is a hard, named error -- NOT a
    silent fallback to arpeggio (genre_taxonomy.md debt). Falsifiable: the built
    figure idioms (broken_chord/chromatic/walking_bass/scalar/bariolage/chordal/
    pedal/suspension_chain) resolve fine, so the gate is scoped to the
    still-unbuilt idioms."""
    with pytest.raises(ValueError, match="no figure realisation"):
        resolve(
            genres_dir=dirs["genres_dir"], affects_dir=dirs["affects_dir"],
            brief={"occasion": "prelude", "form": "figuration",
                   "idiom": "batterie"},
        )


def check_chromatic_prelude_faultless_and_chromatic(dirs):
    """The chromatic family renders fault-free AND introduces genuinely
    out-of-key pitch classes the arpeggio family never sounds (so the
    contrast is chromatic-vs-arpeggio, not scalar-vs-triadic)."""
    arp = compose(
        brief_dict={"genre": "prelude", "seed": 3331, "home_key": "C",
                    "figure_family": "arpeggio"},
        output_dir=None, total_bars=34, trace=False, humanise_profile=None,
    )
    chrom = compose(
        brief_dict={"genre": "prelude", "seed": 3331, "home_key": "C",
                    "figure_family": "chromatic"},
        output_dir=None, total_bars=34, trace=False, humanise_profile=None,
    )
    assert not [f for f in chrom.faults if f.severity == "error"], (
        f"chromatic prelude has hard faults: "
        f"{[(f.kind, f.detail) for f in chrom.faults if f.severity == 'error']}"
    )
    arp_pcs = {n.pitch % 12 for n in arp.notes}
    chrom_pcs = {n.pitch % 12 for n in chrom.notes}
    new_pcs = chrom_pcs - arp_pcs
    assert new_pcs, (
        "the chromatic family must sound pitch classes the arpeggio never does"
    )
    # The two families must produce different surfaces on the same brief.
    assert [n.pitch for n in arp.notes] != [n.pitch for n in chrom.notes]


def check_default_family_is_arpeggio(dirs):
    """Omitting figure_family yields the arpeggio family (Probe-1 default)."""
    default = compose(
        brief_dict={"genre": "prelude", "seed": 3331, "home_key": "C"},
        output_dir=None, total_bars=34, trace=False, humanise_profile=None,
    )
    arp = compose(
        brief_dict={"genre": "prelude", "seed": 3331, "home_key": "C",
                    "figure_family": "arpeggio"},
        output_dir=None, total_bars=34, trace=False, humanise_profile=None,
    )
    assert [n.pitch for n in default.notes] == [n.pitch for n in arp.notes]


# ---------------------------------------------------------------------------
# Through-composed harmonic engine -- the descending circle of fifths
# ---------------------------------------------------------------------------


def check_progression_rejects_zero_bars():
    """A span must have at least one bar. Falsifiable: the planner asserts
    rather than returning an empty progression that would leave bars
    rootless."""
    with pytest.raises(AssertionError, match=">= 1 bar"):
        plan_figuration_progression(span_bars=0)


def check_progression_is_tonic_anchored_and_resolves():
    """The walk opens on the tonic and resolves home via its dominant, so
    the harmony hands cleanly to the cadence (no span-ending V -> IV
    retrogression, #0053)."""
    for span_bars in range(1, 40):
        prog = plan_figuration_progression(span_bars=span_bars)
        assert len(prog) == span_bars, "one degree per bar"
        assert prog[0] == 1, f"span of {span_bars} must open on the tonic"
        if span_bars >= 2:
            assert prog[-1] == 1, f"span of {span_bars} must resolve home"
        if span_bars >= 3:
            assert prog[-2] == 5, (
                f"span of {span_bars} must close V -> I, got {prog[-2:]}"
            )


def check_progression_walks_descending_fifths_not_the_old_loop():
    """The body is a descending circle of fifths (each root a fifth below
    the last: degree + 3 mod 7), NOT the retired four-chord (1,4,5,1)
    bar-loop. Falsifiable: this rejects any regression to the ostinato the
    operator's ear failed.

    (A *short* span legitimately resolves to I-IV-V-I, so the test is not
    "never (1,4,5,1)" -- it is that a long span genuinely moves: it visits
    degrees the old loop's {I, IV, V} never reached, and is not that loop
    tiled.)"""
    prog = plan_figuration_progression(span_bars=8)
    # The interior (before the tonic resolution) descends by fifths.
    interior = prog[:-2]
    for a, b in zip(interior, interior[1:]):
        assert b == ((a - 1 + 3) % 7) + 1, (
            f"{a} -> {b} is not a descending fifth"
        )
    # A full-cycle span visits degrees the {I, IV, V} ostinato never did.
    long_prog = plan_figuration_progression(span_bars=11)
    assert set(long_prog) - {1, 4, 5}, (
        f"the progression never leaves the old loop's chords: {long_prog}"
    )
    # And it is not that four-chord loop tiled across the span.
    tiled = tuple((1, 4, 5, 1)[i % 4] for i in range(11))
    assert long_prog != tiled, "progression collapsed to the tiled loop"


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
