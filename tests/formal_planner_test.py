"""Tests for the FormalPlan assembler: key/arc/cadence/entry planners,
the runtime plan invariants, and the tracer.

`_make_brief` constructs a `ResolvedBrief` directly and never resolves
`data/genres/`, so the genre is an opaque LABEL here and `_GENRE` is a placeholder
(M010: no code hard-codes a genre). Where a test needs the length geometry it asks
`_genre_length_bounds` for it rather than indexing a genre-keyed table by hand --
roster-independent, and a better assertion besides.
"""

import dataclasses
from fractions import Fraction
from pathlib import Path

import pytest

from common.constants import _ROOT
from common.domain import (
    FormalPlan,
    GeneratedSubjectPair,
)
from tests.entry_plan_fixture import entry_args, planned
from tests.formal_planner_fixtures import make_brief, make_pair, make_scoring
from planner import arc_planner, cadence_planner, cadence_planner_octaves, entry_planner, formal_planner
from planner import entry_planner_build
from planner.key_planner import (
    allocate_key_bars,
    dominant,
    is_major,
    key_at_bar,
    relative,
    subdominant,
    supertonic_minor,
    tonic_midi_class,
)
from tracer import Fault, get_tracer, reset_tracer, set_trace_enabled

# An opaque label. `_make_brief` never resolves `data/genres/`, so any string serves and
# naming a real genre would pin this file to a roster it does not consult (M010).
_GENRE: str = "placeholder_genre"


TEMPLATES: Path = _ROOT / "data" / "cadences" / "templates.yaml"


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


def check_allocate_key_bars_dedupes_and_anchors() -> None:
    journey = allocate_key_bars(
        keys=["C", "C", "G", "Am", "Dm", "C"], total_bars=34,
    )
    assert journey[0] == (1, "C")
    assert [k for _, k in journey] == ["C", "G", "Am", "Dm", "C"]
    bars = [b for b, _ in journey]
    assert bars == sorted(bars)
    assert journey[-1][0] == round(34 * 0.8)
    assert all(1 <= b <= 34 for b in bars)


def check_allocate_key_bars_too_short_asserts() -> None:
    with pytest.raises(AssertionError):
        allocate_key_bars(keys=["C", "G", "C"], total_bars=4)


def check_key_at_bar() -> None:
    journey = [(1, "C"), (13, "G"), (27, "C")]
    assert key_at_bar(key_journey=journey, bar=1) == "C"
    assert key_at_bar(key_journey=journey, bar=13) == "G"
    assert key_at_bar(key_journey=journey, bar=26) == "G"
    assert key_at_bar(key_journey=journey, bar=34) == "C"


def check_key_arithmetic() -> None:
    assert dominant("C") == "G" and dominant("F") == "C"
    assert dominant("Am") == "Em"
    assert subdominant("G") == "C" and subdominant("C") == "F"
    assert relative("C") == "Am" and relative("Am") == "C"
    assert relative("G") == "Em"
    assert supertonic_minor("C") == "Dm" and supertonic_minor("G") == "Am"
    assert is_major("C") and not is_major("Am")
    assert tonic_midi_class("Am") == 9


# ---------------------------------------------------------------------------
# arc_planner
# ---------------------------------------------------------------------------


def check_plan_arc_arch_curve() -> None:
    arc = arc_planner.plan_arc(
        total_bars=34, curve_name="arch", scoring=make_scoring(),
    )
    assert len(arc.tension_curve) == 34
    assert all(0.0 <= t <= 1.0 for t in arc.tension_curve)
    # arch peaks at 75% position (0.9), so the climax sits near bar 26.
    assert arc.climax_bar == round(0.75 * 33) + 1
    assert arc.tension_curve[arc.climax_bar - 1] == max(arc.tension_curve)
    # Apices: each voice at the 80th percentile of its OWN range (voice 0 the
    # upper instrument, voice 1 the lower).
    assert arc.register_apex[0] == 53 + round(0.8 * 36)
    assert arc.register_apex[1] == 29 + round(0.8 * 36)


def check_plan_arc_unknown_curve_asserts() -> None:
    with pytest.raises(AssertionError, match="not in"):
        arc_planner.plan_arc(
            total_bars=34, curve_name="nonexistent", scoring=make_scoring(),
        )


def check_tension_at_bounds() -> None:
    arc = arc_planner.plan_arc(
        total_bars=20, curve_name="arch", scoring=make_scoring(),
    )
    assert arc_planner.tension_at(arc=arc, bar=1) == arc.tension_curve[0]
    with pytest.raises(IndexError):
        arc_planner.tension_at(arc=arc, bar=0)
    with pytest.raises(IndexError):
        arc_planner.tension_at(arc=arc, bar=21)


def check_register_target_within_range_all_bars() -> None:
    scoring = make_scoring()
    arc = arc_planner.plan_arc(total_bars=34, curve_name="arch", scoring=scoring)
    for bar in range(1, 35):
        for voice in (0, 1):
            lo, hi = arc_planner.register_target(
                arc=arc, voice=voice, bar=bar, scoring=scoring, total_bars=34,
            )
            inst = scoring.assignments[voice]
            assert inst.sounding_low <= lo < hi <= inst.sounding_high
            assert hi - lo >= 7


# ---------------------------------------------------------------------------
# cadence_planner tables
# ---------------------------------------------------------------------------


# The old tension type-table (`cadence_type_for`) and tension template-table
# (`template_for`) were replaced by the canonical cadence policy (finding
# #0071): type follows the structural slot, realisation follows the tells and a
# seeded variant. Those decisions are now covered by cadence_policy_test.py.


def check_suspension_table() -> None:
    assert cadence_planner.suspension_for(tension=0.8, inversion_interval=9) == "4-3"
    assert cadence_planner.suspension_for(tension=0.8, inversion_interval=7) == "7-6"
    assert cadence_planner.suspension_for(tension=0.5, inversion_interval=7) == "7-6"
    assert cadence_planner.suspension_for(tension=0.3, inversion_interval=7) is None


# ---------------------------------------------------------------------------
# entry_planner units
# ---------------------------------------------------------------------------


def _scalar_canon_pair() -> GeneratedSubjectPair:
    """A subject that is a rising diatonic scale, imitated at a 7-note
    (an octave) stretto delay: at every common offset both voices sound
    an octave apart and step up together -- parallel octaves. The octave
    class is INVARIANT under both octave shift and voice inversion, so
    neither the anchor grid nor a crossing can escape it. The realisation
    gate must therefore REJECT the stretto rather than ship the parallel
    (#0023 Layer 2)."""
    import dataclasses as _dc
    pls: list[int] = list(range(16))
    return _dc.replace(
        make_pair(),
        subject_degrees=[(pl % 7) + 1 for pl in pls],
        subject_durations=[Fraction(1, 8)] * 16,
        subject_pitch_levels=pls,
        stretto_offset=Fraction(7, 8),
    )


def check_irreducible_stretto_parallel_redelays_or_surfaces(monkeypatch) -> None:
    """#0050 + no-fallback (operator ruling 2026-08-24): the gate resolves a
    self-imitation parallel by RE-DELAYING the stretto, and when it cannot it
    ships the stretto AS a stretto with the parallel surfaced -- it NEVER
    substitutes another treatment (the #0023 statement/inversion fallback is
    retired; fallback is a sin).

    The octave-canon fixture parallels octaves at its canonical octave delay, and
    the octave class is invariant under both octave shift and voice inversion -- so
    with the delay PINNED to the canonical (here forced by stubbing the delay
    candidate set) the anchor grid cannot escape it. The entry is kept as a stretto
    and the parallel SURFACES (a warning since 2026-08-28, not a gate) rather than
    the device being substituted. Falsifiable: stub-pinned, the stretto candidate
    must parallel AND the shipped entry is STILL a stretto that carries the parallel
    (not a substituted clean treatment).

    #0050 adds the stretto DELAY as a search dimension: at a non-octave delay the
    same scale imitates in thirds/sevenths, not octaves, so the gate re-delays to a
    clean stretto WITHIN the treatment. Falsifiable: with the full candidate set the
    shipped entry is a parallel-free stretto whose delay has moved off the
    canonical."""
    from tests.scoring_free_faults import scoring_free_faults
    from entry.entry_renderer import render_entry

    pair = _scalar_canon_pair()
    scoring = make_scoring()
    total_bars: int = 32
    arc = arc_planner.plan_arc(
        total_bars=total_bars, curve_name="arch", scoring=scoring,
    )
    bl: Fraction = Fraction(pair.metre[0], pair.metre[1])
    canonical: Fraction = pair.stretto_offset

    # --- Pre-#0050 world: delay pinned to the canonical octave offset. The
    # monkeypatch fixture restores the real candidate set at teardown even if an
    # assertion below fails (no try/except, L001); undo() restores it in-test
    # before the #0050 world span.
    # _stretto_delay_candidates + _best_candidate_for_treatment now live in the
    # entry_planner_build sibling (M008 split); patch where the name is looked up.
    monkeypatch.setattr(
        entry_planner_build, "_stretto_delay_candidates",
        lambda canonical, subject_durations, metre: [canonical],
    )
    # Arm 1: pinned, the stretto candidate carries a parallel the octave-anchor grid cannot escape
    # (else the fixture is vacuous). parallel_perfect is a WARNING at the piece level since 2026-08-28
    # (checker_bach_calibration.md), so the entry planner's error-only tally no longer carries it --
    # verify the parallel on the candidate's rendered surface instead.
    _spec, _ = entry_planner._best_candidate_for_treatment(
        bar=10, local_key="C", lead_voice=1, treatment="stretto",
        entry_bars=2, pair=pair, arc=arc, scoring=scoring,
        total_bars=total_bars,
    )
    assert any(
        f.kind == "parallel_perfect"
        for f in scoring_free_faults(notes=render_entry(spec=_spec, pair=pair, bar_length=bl),
                                     metre=pair.metre)
    ), "fixture is not an irreducible-at-canonical stretto (the pinned candidate must parallel)"
    # Arm 2: pinned (no clean delay available), _build_entry keeps the entry AS a
    # stretto and SURFACES the parallel -- it never substitutes another treatment
    # (fallback retired, operator ruling 2026-08-24). E010 gates the faulty surface.
    pinned_spec = entry_planner._build_entry(
        bar=10, local_key="C", lead_voice=1, treatment="stretto",
        entry_bars=2, pair=pair, arc=arc, scoring=scoring,
        total_bars=total_bars,
    )
    assert pinned_spec.treatment == "stretto", (
        "the entry was substituted to another treatment -- the retired fallback"
    )
    pinned_notes = render_entry(spec=pinned_spec, pair=pair, bar_length=bl)
    assert any(
        f.kind == "parallel_perfect"
        for f in scoring_free_faults(notes=pinned_notes, metre=pair.metre)
    ), "the pinned stretto should ship its irreducible parallel (surfaced, not substituted away)"
    monkeypatch.undo()  # restore the real candidates for the #0050 world below

    # --- #0050 world: the delay search resolves the parallel in place. ---
    spec = entry_planner._build_entry(
        bar=10, local_key="C", lead_voice=1, treatment="stretto",
        entry_bars=2, pair=pair, arc=arc, scoring=scoring,
        total_bars=total_bars,
    )
    assert spec.treatment == "stretto", (
        "a clean re-delayed stretto exists; the gate dropped the device anyway"
    )
    assert spec.delay != canonical, (
        "the gate kept the paralleling canonical delay instead of re-delaying"
    )
    notes = render_entry(spec=spec, pair=pair, bar_length=bl)
    assert not any(
        f.kind == "parallel_perfect"
        for f in scoring_free_faults(notes=notes, metre=pair.metre)
    ), "the re-delayed stretto still parallels"


def check_final_cadence_bass_is_grounded() -> None:
    """P1.3: the FINAL cadence grounds its bass on a low root rather than the
    arc's raised final-bar register, so the close resolves low. The #0038 lift
    no longer applies to the final (the spacing ceiling is a warning there); it
    still bounds INTERIOR cadences. Two falsifiable claims: (1) with the is_final
    grounding inert the final bass would sit at the same register as the
    interior path -- so min(final_bass) must be strictly below min(interior_bass);
    (2) the interior path's span stays within the ceiling (the #0038 lift)."""
    from common.constants import PIECE_MAX_SPACING_SEMITONES
    scoring = make_scoring()
    arc = arc_planner.plan_arc(
        total_bars=30, curve_name="arch", scoring=scoring,
    )
    template = cadence_planner.load_cadence_template(
        templates_path=TEMPLATES, name="cadenza_finale", metre=(4, 4),
    )

    def _pitches(is_final: bool) -> tuple[list[int], list[int]]:
        octaves = cadence_planner._octaves_for(
            template_name="cadenza_finale", local_key="C", start_bar=29,
            arc=arc, scoring=scoring, total_bars=30, metre=(4, 4),
            templates_path=TEMPLATES, is_final=is_final,
        )
        assert list(octaves) == [scoring.formation.first_in_order(), scoring.formation.foundation()], (
            f"the planner keys a close's octaves the formation's first part, then its foundation "
            f"(CadenceSpec.octaves' order contract), got {list(octaves)}")
        sop_v, bass_v = tuple(octaves)
        sop = [
            entry_planner._degree_octave_midi(degree=d, octave=o, key="C")
            for d, o in zip(template.soprano.degrees, octaves[sop_v])
        ]
        bass = [
            entry_planner._degree_octave_midi(degree=d, octave=o, key="C")
            for d, o in zip(template.bass.degrees, octaves[bass_v])
        ]
        return sop, bass

    final_sop, final_bass = _pitches(is_final=True)
    interior_sop, interior_bass = _pitches(is_final=False)

    # (1) The final grounds the bass strictly lower than the interior rule would UNDER THE SAME
    # SOPRANO. (Since 2026-09-23 an interior cadence keeps its formula's shape while a final keeps
    # the per-note walk, so the two paths no longer seat the same soprano, and comparing their
    # basses across two sopranos would test the soprano, not the grounding.)
    sop_v, bass_v = sorted(scoring.assignments)
    interior_rule_bass: list[int] = [
        entry_planner._degree_octave_midi(degree=d, octave=o, key="C")
        for d, o in zip(template.bass.degrees, cadence_planner_octaves.bass_octaves(
            template=template, local_key="C", start_bar=29, arc=arc, scoring=scoring,
            total_bars=30, bass_voice=bass_v, sop_pitches=final_sop, is_final=False))
    ]
    assert min(final_bass) < min(interior_rule_bass), (
        f"final bass min {min(final_bass)} not grounded below the interior rule's "
        f"{min(interior_rule_bass)} under the same soprano (P1.3 grounding inert)"
    )
    # No voice crossing in either: every bass note stays below the soprano floor.
    assert max(final_bass) < min(final_sop), (
        f"final bass max {max(final_bass)} crosses soprano min {min(final_sop)}"
    )
    assert max(interior_bass) < min(interior_sop), (
        f"interior bass max {max(interior_bass)} crosses soprano min "
        f"{min(interior_sop)}"
    )
    # (2) The #0038 lift still bounds the INTERIOR cadence span to the ceiling.
    interior_span = max(interior_sop) - min(interior_bass)
    assert interior_span <= PIECE_MAX_SPACING_SEMITONES, (
        f"interior cadence span {interior_span} > ceiling "
        f"{PIECE_MAX_SPACING_SEMITONES}"
    )


def check_assign_octaves_stays_in_register() -> None:
    octaves = entry_planner.assign_octaves(
        degrees=[1, 3, 5, 3, 4, 6, 7, 1], key="C", register=(60, 72),
    )
    pitches = [
        entry_planner._degree_octave_midi(degree=d, octave=o, key="C")
        for d, o in zip([1, 3, 5, 3, 4, 6, 7, 1], octaves)
    ]
    assert all(60 <= p <= 72 for p in pitches), pitches


def check_assign_octaves_prefers_register_over_proximity() -> None:
    """Degrees [5, 1] in C, register (60, 72): from G4=67 the nearest
    C is C5=72 or C4=60 (tie at 5 -> prefer lower octave -> C4=60);
    C3=48 (outside) must not be chosen."""
    octaves = entry_planner.assign_octaves(degrees=[5, 1], key="C", register=(60, 72))
    pitch = entry_planner._degree_octave_midi(degree=1, octave=octaves[1], key="C")
    assert pitch in (60, 72)


def check_assign_octaves_impossible_register_raises() -> None:
    with pytest.raises(ValueError, match="No octave places"):
        entry_planner.assign_octaves(degrees=[1, 2], key="C", register=(61, 62))


def _am_pitches(degrees: list[int], octaves: list[int]) -> list[int]:
    return [entry_planner._degree_octave_midi(degree=d, octave=o, key="Am")
            for d, o in zip(degrees, octaves)]


def check_assign_octaves_last_target_aims_the_arrival(
) -> None:
    """#0417: the forward walk ends wherever proximity puts it, `last_target` where the
    line ARRIVES. Degrees [4, 5, 1] (a final clausula's bass) in Am over (45, 66): the
    plain walk goes D3=50 -> E3=52 -> A3=57, because from E3 the nearer A is A3 (5) not
    A2 (7) -- so the line ends ABOVE everything it just sang. Aimed at 45 it ends on A2,
    the lowest note of the line, which is what grounding means."""
    degrees: list[int] = [4, 5, 1]
    walk: list[int] = _am_pitches(degrees, entry_planner.assign_octaves(
        degrees=degrees, key="Am", register=(45, 66)))
    assert walk == [50, 52, 57] and walk[-1] == max(walk), walk
    aimed: list[int] = _am_pitches(degrees, entry_planner.assign_octaves(
        degrees=degrees, key="Am", register=(45, 66), last_target=45))
    assert aimed == [50, 52, 45] and aimed[-1] == min(aimed), aimed


def check_final_cadence_bass_arrives_on_its_lowest_note() -> None:
    """#0417: `_FINAL_BASS_DROP` measures the ROOT (P1.3), so the piece's LAST bass note
    must be the lowest the close sounds -- the bass ARRIVES low rather than plunging on
    the way in. Aimed at the close's FIRST note instead (the pre-dominant, degree 4 in
    every final clausula) the bass bottomed out on entry and climbed out to its tonic:
    sarabande Am/1000 read C4 -> D2 -> E2 -> A2, a 22-semitone drop into a close whose
    own root sat 7 semitones above its first note.

    The INTERIOR path is untouched and is the control: it aims its first note (a tenth+
    below the soprano) and has no arrival target, so its bass need not end lowest."""
    scoring = make_scoring()
    arc = arc_planner.plan_arc(total_bars=30, curve_name="arch", scoring=scoring)
    template = cadence_planner.load_cadence_template(
        templates_path=TEMPLATES, name="cadenza_finale", metre=(4, 4))
    octaves = cadence_planner._octaves_for(
        template_name="cadenza_finale", local_key="C", start_bar=29, arc=arc,
        scoring=scoring, total_bars=30, metre=(4, 4), templates_path=TEMPLATES,
        is_final=True)
    _sop_v, bass_v = sorted(octaves)
    bass = [entry_planner._degree_octave_midi(degree=d, octave=o, key="C")
            for d, o in zip(template.bass.degrees, octaves[bass_v])]
    assert bass[-1] == min(bass), (
        f"the final close's bass ends on {bass[-1]} but reaches {min(bass)} on the way: "
        f"{bass} -- P1.3 grounds the ROOT, so nothing in the close may speak below the "
        f"note the piece ends on (#0417)")


def check_grounded_bass_extends_an_infeasible_arc_floor() -> None:
    from planner.register_final_clearance import grounded_floor

    assert grounded_floor(degrees=(4, 5, 1), key="Bm", preferred=65, compass=(53, 76)) == 59
    assert grounded_floor(degrees=(4, 5, 1), key="Bm", preferred=58, compass=(53, 76)) == 58
    with pytest.raises(AssertionError, match="cannot ground within"):
        grounded_floor(degrees=(4, 5, 1), key="Bm", preferred=65, compass=(65, 76))


def check_the_grounding_root_stays_inside_the_planned_band() -> None:
    """#0417: `_FINAL_BASS_DROP` is a PREFERENCE inside the band the plan gave this voice,
    never a licence to leave it, and a BOUND below (2026-10-09). A soprano closing LOW -- a
    third-close arriving on E4=64 -- aims the root at 40, where C2=36 is NEARER than C3=48:
    taken as nearest, the close grounds 19 semitones under its own approach (G3 -> C2), which
    the checker reads as a masked resolution. MUST REJECT C2 however wide the band (the
    essercizio genre's let it in: final_ninth, A3 -> D2); where the band holds no root at or
    above the aim, its highest is taken."""
    from planner.cadence_planner_octaves import _FINAL_BASS_DROP, _root_seat
    aim: int = 64 - _FINAL_BASS_DROP
    assert _root_seat(degrees=(1,), local_key="C", register=(29, 68), target=aim) == 48
    assert _root_seat(degrees=(1,), local_key="C", register=(39, 68), target=aim) == 48
    assert _root_seat(degrees=(1,), local_key="C", register=(29, 47), target=aim) == 36


# ---------------------------------------------------------------------------
# Full assembly
# ---------------------------------------------------------------------------


def _plan() -> FormalPlan:
    return formal_planner.plan(
        brief=make_brief(),
        pair=make_pair(),
        scoring=make_scoring(),
        tension_curve="arch",
    )


def check_a_form_with_no_geometry_is_rejected() -> None:
    """The "no third state" gate, at the granularity the 2026-08-06 ruling moved it to.

    It replaces `genre_length_test`'s `check_a_genre_in_neither_route_is_rejected`, which
    went with the assert it covered: the authored route resolves through TWO tables, so
    the question is whether the FORM declares a geometry, never whether the GENRE tunes
    one. An unknown genre is legal -- it takes the form's default -- and an unknown form
    is not, because nothing is left to default to.
    """
    with pytest.raises(AssertionError, match="no default bar geometry"):
        formal_planner._genre_length_bounds(genre=_GENRE, form="not_a_form", authored=None)


def check_an_untuned_genre_takes_its_forms_default() -> None:
    """The other half: the gate is on the form, so a genre absent from both tuned tables
    resolves rather than throwing."""
    form: str = make_brief().composition_model
    assert _GENRE not in formal_planner.GENRE_BARS_RANGE
    got = formal_planner._genre_length_bounds(genre=_GENRE, form=form, authored=None)
    assert got == (formal_planner._FORM_DEFAULT_MIN_BARS[form],
                   formal_planner._FORM_DEFAULT_BARS_RANGE[form])


def check_an_authored_range_wins_and_a_second_home_is_refused() -> None:
    """The genre file's `body_bars_range` is the range; a genre also tuned in GENRE_BARS_RANGE has two homes and is
    refused (must-reject)."""
    form: str = make_brief().composition_model
    assert formal_planner._genre_length_bounds(genre=_GENRE, form=form, authored=(44, 50))[1] == (44, 50)
    tuned: str = next(iter(formal_planner.GENRE_BARS_RANGE))
    with pytest.raises(AssertionError, match="a length has one home"):
        formal_planner._genre_length_bounds(genre=tuned, form=form, authored=(44, 50))


def check_plan_returns_validated_formal_plan() -> None:
    plan = _plan()
    assert plan.coverage_validated is True
    assert plan.genre == _GENRE
    assert plan.voice_count == 2
    # Seed-aware form (v1.3 item 1): bars drawn from the genre range,
    # deterministic per seed.
    _min, (lo, hi) = formal_planner._genre_length_bounds(
        genre=_GENRE, form=make_brief().composition_model, authored=None)
    assert lo <= plan.total_bars <= hi
    assert _plan().total_bars == plan.total_bars  # same seed, same form
    assert len(plan.entries) >= 2
    assert len(plan.cadences) >= 1
    assert len(plan.episodes) >= 1


def check_plan_exposition_shape() -> None:
    plan = _plan()
    expo = sorted(plan.entries, key=lambda e: e.bar)[:2]
    assert expo[0].bar == 1 and expo[0].lead_voice == 0
    assert expo[0].treatment == "statement"
    assert expo[1].bar == 1 + expo[0].entry_bars and expo[1].lead_voice == 1


def check_plan_last_cadence_is_audible_final() -> None:
    # The final close is a distinctly audible AUTHENTIC cadence -- perfect (PAC) or,
    # since the cadence redesign, the imperfect/tenth (IAC) drawn from the family
    # (operator ruling 2026-07-21: any audible cadence may close, not only a PAC;
    # LastCadenceIsPAC -> LastCadenceIsAudible). The default genre draws the authentic
    # family, so the close is one of {PAC, IAC}.
    plan = _plan()
    last = max(plan.cadences, key=lambda c: c.bar)
    assert last.cadence_type in ("PAC", "IAC")
    assert last.bar == plan.total_bars
    assert last.local_key == "C"


def check_plan_appends_the_final_past_the_declared_body() -> None:
    """The close engine (close_append, unified_close.md Stage 3): the body's spans fill exactly
    `body_bars`, the final cadence starts on the very next bar, and the piece is the body plus
    the final's own span -- the S5.10 shape the post-close gate asserts on every plan."""
    plan = _plan()
    final = max(plan.cadences, key=lambda c: c.bar)
    assert plan.total_bars == plan.body_bars + final.bars
    assert final.bar - final.bars + 1 == plan.body_bars + 1
    reach = max(
        [e.bar + e.entry_bars - 1 for e in plan.entries]
        + [ep.start_bar + ep.bars - 1 for ep in plan.episodes]
    )
    assert reach == plan.body_bars
    assert len(plan.arc.tension_curve) == plan.total_bars   # padded over the appended close


def check_plan_stretto_iff_delay() -> None:
    plan = _plan()
    for e in plan.entries:
        assert (e.treatment == "stretto") == (e.delay is not None)


def check_plan_octaves_present_for_active_voices() -> None:
    plan = _plan()
    for e in plan.entries:
        assert e.lead_voice in e.octaves
        assert len(e.octaves[e.lead_voice]) > 0
    for c in plan.cadences:
        # A TEMPLATE cadence carries a per-voice octave for both voices; a RETRIEVED
        # final (template is None) draws its register from the mined Bach gesture, so
        # its octaves are legitimately empty and it must instead carry the gesture it
        # renders from (cadence-retrieval landing ffc2cbe4; finding 0319).
        if c.template is None:
            assert c.octaves == {}
            assert c.retrieved is not None
        else:
            assert sorted(c.octaves) == [0, 1]


def check_validate_invariants_rejects_gap() -> None:
    plan = _plan()
    with pytest.raises(ValueError, match="Coverage gaps"):
        formal_planner.validate_plan_invariants(
            entries=plan.entries,
            episodes=plan.episodes[:-1] if len(plan.episodes) > 1 else [],
            cadences=plan.cadences,
            total_bars=plan.total_bars,
            voice_count=plan.voice_count,
        )


def check_plan_no_longer_takes_a_pinned_total() -> None:
    """Length is an OUTPUT: `plan` derives or draws the BODY and takes no total (S4.3).

    This replaces `check_validate_invariants_rejects_short_total`, whose contract moved
    in two directions at once: `--bars` became a driver-level REQUEST guarded there
    against MIN_BODY_BARS (S4.4), and the per-genre minimum became a statement about the
    length the PIECE will have, so it moved to the post-close gate (S4.3 step 6). The
    close-independent body floor is witnessed in `genre_length_test` on both draw routes.
    """
    with pytest.raises(TypeError, match="total_bars"):
        formal_planner.plan(
            brief=make_brief(),
            pair=make_pair(),
            scoring=make_scoring(),
            tension_curve="arch",
            total_bars=8,
        )


# ---------------------------------------------------------------------------
# Tracer
# ---------------------------------------------------------------------------


def check_tracer_disabled_by_default(tmp_path: Path) -> None:
    reset_tracer()
    set_trace_enabled(False)
    t = get_tracer()
    t.start(genre=_GENRE, affect="Freude", key="C", output_dir=tmp_path)
    assert t.write(tmp_path) is None
    assert list(tmp_path.iterdir()) == []


def check_tracer_plan_and_write(tmp_path: Path) -> None:
    set_trace_enabled(True)
    t = reset_tracer()
    t.start(genre=_GENRE, affect="Freude", key="C", output_dir=tmp_path)
    plan = _plan()
    t.trace_plan(plan=plan, affect="Freude", tempo=96, metre=(6, 8))
    out = t.get_output()
    assert f"L1 Plan: {plan.total_bars} bars" in out
    # The metre is the brief's, printed as handed down; a bar length cannot name it (6/8 and 3/4 share one), so a
    # line derived from it (`bar_length * 4` crotchets) must not appear.
    assert " | 6/8 | " in out and f" | {int(plan.bar_length * 4)}/4 | " not in out, out
    assert "L2 Entry" in out
    assert "L2 Episode" in out
    # The episode's planned BAND rides its span line (#0518). It is the one register bound the
    # episode planner produces, and until it was traced no reader could hold it against the
    # notes -- which is half of why the overflow went unmeasured for a month.
    episode_line = next(ln for ln in out.splitlines() if ln.startswith("L2 Episode"))
    assert " band v" in episode_line, episode_line
    for voice, (lo, hi) in sorted(plan.episodes[0].register.items()):
        assert f"v{voice}=({lo},{hi})" in episode_line, episode_line
    assert "L2 Cadence" in out
    t.trace_faults(faults=[])
    assert "Faults: 0 error(s), 0 warning(s)" in t.get_output()
    t.trace_faults(faults=[
        Fault(bar=3, beat=Fraction(1), category="parallel_perfect", message="G/D to A/E"),
    ])
    assert "parallel_perfect" in t.get_output()
    assert "bar 3" in t.get_output()
    path = t.write(tmp_path)
    assert path is not None and path.exists()
    assert path.suffix == ".trace"
    set_trace_enabled(False)
    reset_tracer()


def check_a_confirming_imitative_plan_draws_and_stamps_its_seam_grades(tmp_path: Path) -> None:
    """Fingerprints W3, the imitative model's wiring: a brief that confirms its key seams draws ONE
    grade per interior arrival from its `cadence_vocabulary` table (the L1 SeamGrades line), and
    every drawn seam gets exactly one L2h line (D9) -- a stamp, whose last half is a graded slot
    right before the key change, or the reason it was not stamped. Deceptive never reaches the
    imitative grid (it is stamped as light). REJECT below: no `cadence_vocabulary` is refused."""
    set_trace_enabled(True)
    t = reset_tracer()
    t.start(genre=_GENRE, affect="Freude", key="C", output_dir=tmp_path)
    plan = formal_planner.plan(
        brief=make_brief(confirm_key_seams=True, cadence_vocabulary="inventions"),
        pair=make_pair(), scoring=make_scoring(), tension_curve="arch", tracer=t)
    lines: list[str] = t.get_output().splitlines()
    set_trace_enabled(False)
    reset_tracer()
    journey: str = next(ln for ln in lines if ln.startswith("L1 KeyJourney: "))
    arrivals: int = len(journey.split(": ", 1)[1].split()) - 1
    assert arrivals >= 1, journey
    assert len([ln for ln in lines if ln.startswith("L1 SeamGrades inventions: ")]) == 1, lines
    seams: list[str] = [ln for ln in lines if ln.startswith("L2h Harmony: imitative seam bar ")]
    assert len(seams) == arrivals, (journey, seams)
    slots = plan.harmonic_grid.slots
    assert {s.seam_grade for s in slots} <= {"", "light", "approach", "dwell"}, slots
    pivots: int = sum(1 for a, b in zip(slots, slots[1:])
                      if a.seam_grade and b.local_key != a.local_key)
    assert pivots >= 1 and pivots == sum(1 for ln in seams if "elides a pivot" in ln), (
        pivots, seams)


def check_a_confirming_imitative_plan_without_a_cadence_vocabulary_is_refused() -> None:
    with pytest.raises(AssertionError, match="cadence_vocabulary"):
        formal_planner.plan(
            brief=make_brief(confirm_key_seams=True), pair=make_pair(), scoring=make_scoring(),
            tension_curve="arch")


def check_tracer_singleton() -> None:
    assert get_tracer() is get_tracer()


def check_the_exposition_answer_entry_is_planned_in_the_dominant() -> None:
    """The exposition entry the recipe gives the answer is keyed to the dominant (G in C) when the answer transposes;
    REJECT: no answer voice named, or an octave answer, keeps the home key."""
    args = entry_args()
    real = dataclasses.replace(args["pair"], answer_type="real")
    keyed = planned(args, pair=real, answer_voices=frozenset({1}))
    assert [(e.bar, e.local_key) for e in keyed[:2]] == [(1, "C"), (1 + keyed[0].entry_bars, "G")]
    assert planned(args, pair=real)[1].local_key == "C"
    octave = dataclasses.replace(real, answer_type="octave")
    assert planned(args, pair=octave, answer_voices=frozenset({1}))[1].local_key == "C"


def check_a_tonal_answer_entry_is_harmonised_window_by_window() -> None:
    """The exposition's tonal answer keeps its home-key run (answered at the fourth) as its own slot: the entry
    carries key windows C then G, and the harmony windows of its first bar are cut where the step changes as well
    as at the half bar -- C, then G, then G (#0462). REJECT: a real answer (one run) has no key windows."""
    from planner.harmonic_planner_windows import entry_protos
    args = entry_args()
    pair = dataclasses.replace(args["pair"], answer_type="tonal")
    runs = ((Fraction(0), 3), (Fraction(1, 4), 4))
    entries = planned(args, pair=pair, answer_voices=frozenset({1}), answer_runs=runs)
    answer = entries[1]
    assert answer.local_key == "G" and answer.key_windows == ((Fraction(0), "C"), (Fraction(1, 4), "G"))
    protos = entry_protos(bar=answer.bar, entry=answer, bl=Fraction(1), metre=(4, 4), sounding=(),
                          is_key_arrival=False)
    start = Fraction(answer.bar - 1)
    assert [(p.start - start, p.end - start, p.local_key) for p in protos] == [
        (Fraction(0), Fraction(1, 4), "C"), (Fraction(1, 4), Fraction(1, 2), "G"), (Fraction(1, 2), Fraction(1), "G")]
    real = planned(args, pair=dataclasses.replace(pair, answer_type="real"),
                                      answer_voices=frozenset({1}), answer_runs=((Fraction(0), 4),))
    assert real[1].key_windows == () and real[1].local_key == "G"


def check_a_woven_tonal_answer_entry_is_harmonised_window_by_window() -> None:
    """The WOVEN sinfonia's path (#0462): the exposition's tonal answer keeps its home-key run (answered at the fourth) as its own slot: the entry
    carries key windows C then G, and the harmony grid for its first bar is two slots, C then G, split where the
    step changes. REJECT: a real answer (one run) is one G slot."""
    from planner import harmonic_planner_answer
    args = entry_args()
    pair = dataclasses.replace(args["pair"], answer_type="tonal")
    runs = ((Fraction(0), 3), (Fraction(1, 4), 4))
    entries = planned(args, pair=pair, answer_voices=frozenset({1}), answer_runs=runs)
    answer = entries[1]
    assert answer.local_key == "G" and answer.key_windows == ((Fraction(0), "C"), (Fraction(1, 4), "G"))
    protos = harmonic_planner_answer._entry_window_protos(bar=answer.bar, entry=answer, bl=Fraction(1), pair=pair)
    start = Fraction(answer.bar - 1)
    assert [(p.start - start, p.end - start, p.local_key) for p in protos] == [
        (Fraction(0), Fraction(1, 4), "C"), (Fraction(1, 4), Fraction(1), "G")]
    real = planned(args, pair=dataclasses.replace(pair, answer_type="real"),
                                      answer_voices=frozenset({1}), answer_runs=((Fraction(0), 4),))
    assert real[1].key_windows == () and real[1].local_key == "G"
