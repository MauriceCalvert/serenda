"""The annotation builder (annotation.md S4, S5, S8): header, marks, spans and
the operator timeline are generated field-by-field from the plan / brief /
scores. The shared 8-bar invention fixture (a modulation, an inverted
development entry, a fragmenting episode and a final PAC) lives in
tests.annotation_fixtures (lifted for M008, finding #0168) and is reused by the
validator's reject fixtures.
"""

import dataclasses
from fractions import Fraction

from annotation.build_header import _opening_register, _score_lines
from annotation.model import (
    LAYER_TEXTURAL,
    LAYER_THEMATIC,
    LAYER_TONAL,
)
from common.domain import FormalPlan, HarmonicSlot
from common.formation_load import load_formation
from common.testing.dto_builders import (
    a_arc,
    a_grid,
    a_note,
    a_slot,
)
from scorer.evaluation_scorer import score_piece
from tests.annotation_fixtures import (
    _f,
    build_sample_annotation as _annotation,
    sample_brief as _brief,
    sample_plan as _plan,
)


def _half(*, start: Fraction, numeral: str, grade: str = "", key: str = "C") -> HarmonicSlot:
    """One half-bar slot of an episode bar, as a W3 seam stamp leaves it: a secondary dominant
    (function D) carrying the stamp's grade, or an ungraded slot when *grade* is ""."""
    return a_slot(start=start, end=start + _f(1, 2), local_key=key, function="D",
                  numeral=numeral, seam_grade=grade)


def _graded_plan(*, bar_two: tuple[HarmonicSlot, ...]) -> FormalPlan:
    """The sample plan (C@1 G@3 Am@5 C@7) with bar 2 -- the episode bar before the G arrival --
    replaced by *bar_two*, the halves a seam stamp wrote; every other slot is the sample grid."""
    return dataclasses.replace(_plan(), harmonic_grid=a_grid(slots=(
        a_slot(start=_f(0), end=_f(1), local_key="C"),
        *bar_two,
        a_slot(start=_f(2), end=_f(4), local_key="G", numeral="V"),
        a_slot(start=_f(4), end=_f(6), local_key="Am", numeral="i"),
        a_slot(start=_f(6), end=_f(8), local_key="C", numeral="I"),
    )))


# The W3 approach into G: V/II on the first half, V/V on the last (fingerprints_w3_seams.md S3.2).
_APPROACH_BAR_TWO: tuple[HarmonicSlot, ...] = (
    _half(start=_f(1), numeral="V/II", grade="approach"),
    _half(start=_f(3, 2), numeral="V/V", grade="approach"),
)


# The invention's default binding (data/formations/_defaults.yaml): the annotation names parts by it.
_KEYBOARD = load_formation("keyboard_2")


def _figuration_thematic(*, lead_part: int | None, later_part: int | None, lead_voice: int = 0) -> list:
    """The Thematic spans of a two-span figuration plan whose first span is led by *lead_part*, the second by
    *later_part*, both stamped `lead_voice`."""
    from annotation.build_running import build_marks_spans
    from annotation.tonal import key_area_timeline
    from common.testing.dto_builders import a_figuration_spec, a_plan
    plan = a_plan(
        total_bars=8, entries=[], episodes=[], cadences=[],
        figurations=[a_figuration_spec(start_bar=1, bars=4, lead_voice=lead_voice, lead_part=lead_part),
                     a_figuration_spec(start_bar=5, bars=4, lead_voice=lead_voice, lead_part=later_part)],
        arc=a_arc(climax_bar=4, tension_curve=[0.5] * 8),
        harmonic_grid=a_grid(slots=(a_slot(start=_f(0), end=_f(8), local_key="C"),)),
    )
    notes = [a_note(pitch=72, onset=_f(0), duration=_f(1), voice=0, degree=1),
             a_note(pitch=48, onset=_f(0), duration=_f(1), voice=1, degree=1)]
    _m, spans = build_marks_spans(plan=plan, brief=_brief(), notes=notes, span_marks=(),
                                  key_areas=key_area_timeline(plan, _brief()), formation=_KEYBOARD)
    return [s for s in spans if s.layer == LAYER_THEMATIC]


def _mods(*, plan: FormalPlan, key_areas: tuple[tuple[int, str], ...] | None = None) -> list[str]:
    """The Tonal `Mod` marks the builder derives from *plan* (its own key areas unless given)."""
    from annotation.build_running import build_marks_spans
    from annotation.tonal import key_area_timeline
    marks, _spans = build_marks_spans(
        plan=plan, brief=_brief(), notes=[], span_marks=(),
        key_areas=key_areas if key_areas is not None else key_area_timeline(plan, _brief()),
        formation=_KEYBOARD,
    )
    return [m.text for m in marks if m.layer == LAYER_TONAL and m.text.startswith("Mod ")]


class CheckHeader:
    def check_baseline_states_occasion_form_idiom_key(self) -> None:
        header = _annotation().header
        got = dict(header.fields)
        assert got["Occasion"] == "invention"
        assert got["Form"] == "imitative"
        assert got["Idiom"] == "broken_chord"
        assert got["Key"] == "C major", "the home key stated as words (S7 baseline)"

    def check_force_and_instrument_are_split(self) -> None:
        got = dict(_annotation().header.fields)
        assert got["Force"] == "keyboard", "a keyboard render is not a consort (S4)"
        assert got["Instrument"] == "harpsichord"

    def check_opening_register_is_first_soprano_note(self) -> None:
        # voice-0 opens on MIDI 72 = C5 (L025: C4 = 60).
        assert dict(_annotation().header.fields)["Opening register"] == "C5"

    def check_opening_register_reads_the_first_sounding_part_in_part_order(self) -> None:
        """S1.0 C22: the first SOUNDING part in part order, not voice 0 -- a piece whose voice 0 never sounds
        opens on voice 1's first note (HEAD refused it: "no voice-0 notes")."""
        notes = [a_note(pitch=67, onset=Fraction(1, 4), voice=1), a_note(pitch=64, onset=Fraction(0), voice=1),
                 a_note(pitch=48, onset=Fraction(0), voice=2)]
        assert _opening_register(notes) == "E4"

    def check_hard_fault_count_is_an_integer(self) -> None:
        scores = {s.name: s.value for s in _annotation().header.scores}
        assert scores["hard_fault_count"] == "1", "a count prints as an int, not 1.0000"
        assert scores["smoothness"] == "0.2195", "a float score keeps four decimals"

    def check_score_glosses_present_per_voice(self) -> None:
        glosses = {s.name: s.gloss for s in _annotation().header.scores}
        assert "soprano (voice 0)" in glosses["smoothness_v0"]
        assert "bass (voice 1)" in glosses["smoothness_v1"]

    def check_a_score_line_names_the_kth_sounding_part(self) -> None:
        """`smoothness_v{k}` numbers the k-th SOUNDING part in part order (`_smoothness_by_voice` sorts the voices):
        with parts 1 and 2 sounding on keyboard_3_rh, v0 is part 1 and is glossed by part 1's label. Falsifiable: a
        gloss reading part k names part 0's label for v0, and the two labels differ."""
        formation = load_formation("keyboard_3_rh")
        notes = ([a_note(pitch=p, onset=_f(i, 4), voice=1) for i, p in enumerate((67, 69, 71))]
                 + [a_note(pitch=p, onset=_f(i, 4), voice=2) for i, p in enumerate((48, 43, 48))])
        scores = score_piece(notes=notes, metre=(4, 4), home_key="C", hard_fault_count=0, tension_plan=())
        glosses = {s.name: s.gloss for s in _score_lines(scores, (1, 2), formation)}
        assert (glosses["smoothness_v0"], glosses["smoothness_v1"]) == (
            f"step-fraction, {formation.label_of(1)} (voice 0)", f"step-fraction, {formation.label_of(2)} (voice 1)")
        assert formation.label_of(0) != formation.label_of(1), "the falsifier needs part 0 and part 1 labelled apart"

    def check_key_areas_are_cadence_confirmed(self) -> None:
        assert _annotation().header.key_areas == (
            (1, "C"), (3, "G"), (5, "Am"), (7, "C"),
        )

    def check_one_tension_sample_per_region_peaks_at_climax(self) -> None:
        header = _annotation().header
        assert header.region_count == 4
        assert header.tension_arc == (0.3, 0.6, 0.9, 0.4), (
            "each region samples the PEAK of its bars; the climax region reads 0.9"
        )

    def check_provenance_date_has_no_label(self) -> None:
        # The date closes the provenance with a BARE value (empty label, S4), so a
        # sink prints it without a "date" key. Checked on the header DATA now that
        # the header is no longer engraved.
        provenance = _annotation().header.provenance
        assert any(v.endswith("MMXXVI-07-08") for lbl, v in provenance if lbl == "")
        assert all(lbl != "date" for lbl, _ in provenance)


class CheckRunning:
    def check_modulations_mark_each_key_change(self) -> None:
        mods = [m.text for m in _annotation().marks
                if m.layer == LAYER_TONAL and m.text.startswith("Mod ")]
        assert mods == ["Mod G", "Mod Am", "Mod C"], "one Mod per key-area change (S5)"

    def check_final_cadence_is_flagged(self) -> None:
        cadences = [m.text for m in _annotation().marks
                    if m.layer == LAYER_TONAL and not m.text.startswith("Mod ")]
        assert cadences == ["PAC (final)"]

    def check_first_entry_is_subject_second_is_development(self) -> None:
        thematic = {(s.voice, s.start_bar): s.text
                    for s in _annotation().spans if s.layer == LAYER_THEMATIC}
        assert thematic[(0, 1)] == "subject", "the first entry states the subject"
        assert thematic[(1, 3)] == "development", "the G-major entry is a development"
        assert thematic[(0, 5)] == "episode"

    def check_treatment_becomes_a_textural_span(self) -> None:
        textural = {(s.voice, s.start_bar): s.text
                    for s in _annotation().spans if s.layer == LAYER_TEXTURAL}
        assert textural[(1, 3)] == "inversion", "the inverted entry is a Textural span"
        assert textural[(0, 5)] == "fragmentation", "the fragmenting episode too"

    def check_span_letters_from_span_marks(self) -> None:
        from annotation.build_running import build_marks_spans
        from annotation.tonal import key_area_timeline
        plan, brief = _plan(), _brief()
        marks, _spans = build_marks_spans(
            plan=plan, brief=brief, notes=[], span_marks=(4,),
            key_areas=key_area_timeline(plan, brief), formation=_KEYBOARD,
        )
        rhetorical = [(m.bar, m.text) for m in marks if m.layer == "rhetorical"]
        assert rhetorical == [(5, "B")], "section 2 (letter B) opens the bar after mark 4"

    def check_span_mark_at_final_bar_is_not_marked(self) -> None:
        # A span ending at the piece end has no following span (its close is
        # the light-heavy barline) -- no phantom mark one bar past the piece.
        from annotation.build_running import build_marks_spans
        from annotation.tonal import key_area_timeline
        plan, brief = _plan(), _brief()   # total_bars == 8
        marks, _spans = build_marks_spans(
            plan=plan, brief=brief, notes=[], span_marks=(8,),
            key_areas=key_area_timeline(plan, brief), formation=_KEYBOARD,
        )
        assert all(m.bar <= plan.total_bars for m in marks), "no mark past the piece end"
        assert not [m for m in marks if m.layer == "rhetorical"], "no phantom Span mark"

    def check_figuration_spans_label_the_fortspinnungstypus(self) -> None:
        """A figuration genre states no subject, so its Thematic spans are read off
        the surface: a VORDERSATZ over the bars an inner fill voice sounds, then the
        FORTSPINNUNG. Falsifiable control: with no inner voice there is no
        Vordersatz -- only the spun figuration."""
        from annotation.build_running import build_marks_spans
        from annotation.tonal import key_area_timeline
        from common.testing.dto_builders import a_figuration_spec, a_plan
        plan = a_plan(
            total_bars=8, entries=[], episodes=[], cadences=[],
            figurations=[a_figuration_spec(start_bar=1, bars=8, lead_voice=0)],
            arc=a_arc(climax_bar=4, tension_curve=[0.5] * 8),
            harmonic_grid=a_grid(slots=(a_slot(start=_f(0), end=_f(8), local_key="C"),)),
        )
        brief = _brief()
        ka = key_area_timeline(plan, brief)
        inner = a_note(pitch=60, onset=_f(0), duration=_f(1), voice=2, degree=1)
        lead = a_note(pitch=72, onset=_f(0), duration=_f(1), voice=0, degree=1)
        _m, spans = build_marks_spans(
            plan=plan, brief=brief, notes=[lead, inner], span_marks=(), key_areas=ka,
            formation=load_formation("keyboard_3_rh"))
        by_text = {s.text: (s.voice, s.start_bar, s.end_bar) for s in spans}
        assert by_text.get("Vordersatz") == (0, 1, 1), by_text
        assert "Fortspinnung" in by_text, by_text
        _m2, spans2 = build_marks_spans(
            plan=plan, brief=brief, notes=[lead], span_marks=(), key_areas=ka, formation=_KEYBOARD)
        assert not any(s.text == "Vordersatz" for s in spans2), "no fill -> no Vordersatz"

    def check_the_thematic_lead_is_the_first_spans_owner_part(self) -> None:
        """S58 (nvoice_parts.md S10.6 item 88): the Thematic spans sit on the FIRST span's `lead_part`, its owner --
        not on `lead_voice`, which the spun Forms pin to 0 whichever part leads. Falsifiable: the first span is led
        by part 1 while `lead_voice` says 0, and a later span's owner is not read."""
        spans = _figuration_thematic(lead_part=1, later_part=0)
        assert {s.voice for s in spans} == {1}, spans

    def check_a_plan_with_no_owner_leads_on_the_formations_first_part(self) -> None:
        """item 35: a Form that plans no owner schedule leaves `lead_part` None; its Thematic spans sit on the
        formation's first part, whatever `lead_voice` says."""
        spans = _figuration_thematic(lead_part=None, later_part=None, lead_voice=1)
        assert {s.voice for s in spans} == {0}, spans


class CheckSeamPivotText:
    """The `Mod X (...)` pivot text a W3 seam grade writes (fingerprints_w3_seams.md, annotation.md
    S5): `{grade} {numerals}` -- the chain ONE stamp wrote, walked back over the adjacent slots of
    the same grade in the same local key, equal neighbours deduplicated, joined `->` -- and the bare
    numeral for a pivot no grade touched."""

    def check_approach_reads_its_grade_and_both_numerals(self) -> None:
        mods: list[str] = _mods(plan=_graded_plan(bar_two=_APPROACH_BAR_TWO))
        assert mods == ["Mod G (approach V/II->V/V)", "Mod Am", "Mod C"], mods

    def check_dwell_deduplicates_its_repeated_numeral(self) -> None:
        plan: FormalPlan = _graded_plan(bar_two=(
            _half(start=_f(1), numeral="V/V", grade="dwell"),
            _half(start=_f(3, 2), numeral="V/V", grade="dwell"),
        ))
        assert _mods(plan=plan)[0] == "Mod G (dwell V/V)", _mods(plan=plan)

    def check_an_ungraded_pivot_reads_the_bare_numeral(self) -> None:
        # D10: a pivot no grade touched (the prelude's seams until its arm lands) is unchanged.
        plan: FormalPlan = _graded_plan(bar_two=(
            _half(start=_f(1), numeral="I"),
            _half(start=_f(3, 2), numeral="V/V"),
        ))
        assert _mods(plan=plan)[0] == "Mod G (V/V)", _mods(plan=plan)

    def check_the_walk_back_skips_an_ungraded_applied_dominant(self) -> None:
        """A sequence's own V/V, ungraded and ADJACENT to a light C->Am stamp, is not the stamp's:
        a walk-back that took every same-key `V/x` would read `light V/V->V/vi`."""
        plan: FormalPlan = dataclasses.replace(_plan(), harmonic_grid=a_grid(slots=(
            a_slot(start=_f(0), end=_f(3), local_key="C"),
            _half(start=_f(3), numeral="V/V"),
            _half(start=_f(7, 2), numeral="V/vi", grade="light"),
            a_slot(start=_f(4), end=_f(8), local_key="Am", numeral="i"),
        )))
        mods: list[str] = _mods(plan=plan, key_areas=((1, "C"), (5, "Am")))
        assert mods == ["Mod Am (light V/vi)"], mods

    def check_the_walk_back_stops_at_the_previous_seams_key(self) -> None:
        """Two approach stamps back to back (a one-bar G area): each seam reads its own chain,
        because the stamp never re-keys -- a walk-back blind to the local key would run the C->G
        stamp into the G->D one and read `approach V/II->V/V->V/II->V/V` at bar 4."""
        plan: FormalPlan = dataclasses.replace(_plan(), harmonic_grid=a_grid(slots=(
            a_slot(start=_f(0), end=_f(1), local_key="C"),
            *_APPROACH_BAR_TWO,
            _half(start=_f(2), numeral="V/II", grade="approach", key="G"),
            _half(start=_f(5, 2), numeral="V/V", grade="approach", key="G"),
            a_slot(start=_f(3), end=_f(8), local_key="D"),
        )))
        mods: list[str] = _mods(plan=plan, key_areas=((1, "C"), (3, "G"), (4, "D")))
        assert mods == ["Mod G (approach V/II->V/V)", "Mod D (approach V/II->V/V)"], mods
