"""The annotation builder (annotation.md S4, S5, S8): header, marks, spans and
the operator timeline are generated field-by-field from the plan / brief /
scores. The shared fixture here (an 8-bar invention with a modulation, an
inverted development entry, a fragmenting episode and a final PAC) is reused by
the validator's reject fixtures.
"""

from fractions import Fraction

from annotation.build import build_annotation
from annotation.model import (
    LAYER_TEXTURAL,
    LAYER_THEMATIC,
    LAYER_TONAL,
)
from annotation.provenance import Provenance, brief_hash
from common.testing.dto_builders import (
    a_arc,
    a_brief,
    a_cadence_spec,
    a_entry_spec,
    a_episode_spec,
    a_grid,
    a_note,
    a_slot,
)
from scorer.evaluation_scorer import PieceScores

_f = Fraction


def _plan():
    grid = a_grid(slots=(
        a_slot(start=_f(0), end=_f(2), local_key="C"),
        a_slot(start=_f(2), end=_f(4), local_key="G", numeral="V"),
        a_slot(start=_f(4), end=_f(6), local_key="Am", numeral="i"),
        a_slot(start=_f(6), end=_f(8), local_key="C", numeral="I"),
    ))
    from common.testing.dto_builders import a_plan
    return a_plan(
        total_bars=8,
        entries=[
            a_entry_spec(bar=1, local_key="C", lead_voice=0, treatment="statement", entry_bars=2),
            a_entry_spec(bar=3, local_key="G", lead_voice=1, treatment="inversion", entry_bars=2),
        ],
        episodes=[a_episode_spec(start_bar=5, bars=2, from_key="Am", to_key="C",
                                 lead_voice=0, fragmentation_schedule=(3, 2))],
        cadences=[a_cadence_spec(bar=7, cadence_type="PAC", local_key="C", bars=2)],
        arc=a_arc(climax_bar=5, tension_curve=[0.2, 0.3, 0.5, 0.6, 0.9, 0.7, 0.4, 0.3]),
        harmonic_grid=grid,
    )


def _brief():
    return a_brief(genre="invention", affect="Freude", home_key="C",
                   composition_model="imitative")


def _scores():
    return PieceScores(
        hard_fault_count=1, smoothness=0.2195, smoothness_by_voice=(0.1049, 0.3943),
        mean_interval_st=5.2285, harmonic_quality=0.6904, key_correlation=0.7173,
    )


def _annotation():
    brief = _brief()
    notes = [a_note(pitch=72, onset=_f(0), voice=0), a_note(pitch=48, onset=_f(0), voice=1)]
    prov = Provenance(seed=13, gen_commit="4d0219a", brief_hash=brief_hash(brief),
                      date="MMXXVI-07-08")
    return build_annotation(
        plan=_plan(), brief=brief, scores=_scores(), notes=notes,
        tempo_bpm=96, section_marks=(), provenance=prov,
    )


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

    def check_hard_fault_count_is_an_integer(self) -> None:
        scores = {s.name: s.value for s in _annotation().header.scores}
        assert scores["hard_fault_count"] == "1", "a count prints as an int, not 1.0000"
        assert scores["smoothness"] == "0.2195", "a float score keeps four decimals"

    def check_score_glosses_present_per_voice(self) -> None:
        glosses = {s.name: s.gloss for s in _annotation().header.scores}
        assert "soprano (voice 0)" in glosses["smoothness_v0"]
        assert "bass (voice 1)" in glosses["smoothness_v1"]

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

    def check_section_letters_from_section_marks(self) -> None:
        from annotation.build_running import build_marks_spans
        from annotation.tonal import key_area_timeline
        plan, brief = _plan(), _brief()
        marks, _spans = build_marks_spans(
            plan=plan, brief=brief, notes=[], section_marks=(4,),
            key_areas=key_area_timeline(plan, brief),
        )
        rhetorical = [(m.bar, m.text) for m in marks if m.layer == "rhetorical"]
        assert rhetorical == [(5, "B")], "section 2 (letter B) opens the bar after mark 4"

    def check_section_mark_at_final_bar_is_not_marked(self) -> None:
        # A section ending at the piece end has no following section (its close is
        # the light-heavy barline) -- no phantom mark one bar past the piece.
        from annotation.build_running import build_marks_spans
        from annotation.tonal import key_area_timeline
        plan, brief = _plan(), _brief()   # total_bars == 8
        marks, _spans = build_marks_spans(
            plan=plan, brief=brief, notes=[], section_marks=(8,),
            key_areas=key_area_timeline(plan, brief),
        )
        assert all(m.bar <= plan.total_bars for m in marks), "no mark past the piece end"
        assert not [m for m in marks if m.layer == "rhetorical"], "no phantom Section mark"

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
            plan=plan, brief=brief, notes=[lead, inner], section_marks=(), key_areas=ka)
        by_text = {s.text: (s.voice, s.start_bar, s.end_bar) for s in spans}
        assert by_text.get("Vordersatz") == (0, 1, 1), by_text
        assert "Fortspinnung" in by_text, by_text
        _m2, spans2 = build_marks_spans(
            plan=plan, brief=brief, notes=[lead], section_marks=(), key_areas=ka)
        assert not any(s.text == "Vordersatz" for s in spans2), "no fill -> no Vordersatz"
