"""Shared DTO builders for the formal planner's tests.

NOT collected (no `_test` suffix). Split out of `formal_planner_test` under M008: that module is
grandfathered far over the cap and must not grow, and two more test modules now need the same
scoring, pair and brief.

`make_brief` constructs a `ResolvedBrief` directly and never resolves `data/genres/`, so the genre
is an opaque LABEL here and `_GENRE` is a placeholder (M010: no code hard-codes a genre). The two
keys it DOES read off the live roster -- the imitative Form's device grammar and its flow -- are
read, never written, for the same reason.
"""
from __future__ import annotations

from fractions import Fraction
from pathlib import Path

from common.constants import _ROOT
from common.domain import (
    GeneratedSubjectPair,
    Instrument,
    ResolvedBrief,
    Scoring,
    SubjectZones,
)
from common.formation_load import load_formation
from tests.genre_fixture import form_field

# An opaque label. `make_brief` never resolves `data/genres/`, so any string serves and naming a
# real genre would pin this file to a roster it does not consult (M010).
_GENRE: str = "placeholder_genre"

TEMPLATES: Path = _ROOT / "data" / "cadences" / "templates.yaml"


def make_scoring() -> Scoring:
    """The two-hand harpsichord (RH 53-89, LH 29-65, each hand its own compass) on its formation, `keyboard_2`: the
    plan's root pins name its foundation and its template closes sound on its first part and its foundation, which
    refuse a scoring with no formation (the parts core's K6)."""
    upper: Instrument = Instrument(
        name="harpsichord_rh", sounding_low=53, sounding_high=89,
        written_low=53, written_high=89, transposition=0, monophonic=False,
        body="harpsichord_rh", stem="harpsichord", gm_program=6,
    )
    lower: Instrument = Instrument(
        name="harpsichord_lh", sounding_low=29, sounding_high=65,
        written_low=29, written_high=65, transposition=0, monophonic=False,
        body="harpsichord_lh", stem="harpsichord", gm_program=6,
    )
    return Scoring(
        assignments={0: upper, 1: lower},
        formation=load_formation("keyboard_2"),
    )


def make_pair() -> GeneratedSubjectPair:
    """Two-bar 4/4 subject + CS with simple zones (km 4, fort 2, kad 2)."""
    return GeneratedSubjectPair(
        subject_degrees=[1, 3, 5, 3, 4, 6, 7, 1],
        subject_durations=[Fraction(1, 8)] * 4 + [Fraction(1, 4)] * 2 + [Fraction(1, 2)] * 2,
        answer_degrees=[5, 7, 2, 7, 1, 3, 4, 5],
        answer_durations=[Fraction(1, 8)] * 4 + [Fraction(1, 4)] * 2 + [Fraction(1, 2)] * 2,
        answer_type="tonal",
        cs1_degrees=[5, 3, 1, 5, 6, 4, 2, 3],
        cs1_durations=[Fraction(1, 4)] * 2 + [Fraction(1, 8)] * 4 + [Fraction(1, 2)] * 2,
        cs2_degrees=None,
        cs2_durations=None,
        subject_pitch_levels=[0, 2, 4, 2, 3, 5, 6, 7],
        cs1_pitch_levels=[0, -2, -4, 0, 1, -1, -3, -2],
        cs2_pitch_levels=None,
        zones=SubjectZones(
            kopfmotiv_end=4, fortspinnung_end=6, kadenz_end=8, codetta_end=None,
        ),
        home_key="C",
        metre=(4, 4),
        cs1_transform="cp_sat",
        stretto_offset=Fraction(1, 2),
    )


def make_brief(**overrides) -> ResolvedBrief:
    defaults: dict = dict(
        genre=_GENRE,
        affect="Freude",
        mode="major",
        home_key="C",
        # ONE development key area besides the home and return areas: at a 2-bar subject and the
        # body's length floor, four areas are each one arrival cell long, and the only plan they admit
        # enters every 4 bars -- the retired grid's clock, which the layout settle's ruler refuses
        # (charter section 4 W1, LS2.4). Since ruling (b) (LS10) the home area is the slice's measured
        # 0.137 of the body, so the middle takes its bars and splits them evenly: two middle areas are
        # 8 bars each, one short of a sequence panel (2 of subject + 3 of span) beside its 4-bar
        # opening ground. The property this fixture needs is a journey whose areas can seat a walk.
        subject_key_path=["C", "C", "G", "C"],
        answer_key_path=None,
        archetype="scalar",
        metre=(4, 4),
        voice_count=2,
        thematic_voices=2,
        subject_length_bars=2,
        inversion_distances=[7],
        stretto="required",
        opening_degree=1,
        harmonic_rhythm="bar",
        scope="medium",
        opening_octave=4,
        subject_modulates=False,
        answer_interval=8,
        exordium="standard_exposition",
        # The promoted device grammar the development walks, and the flow the Form runs on, both
        # read off the live roster (M010). Every imitative genre is continuous-flow (D017: the
        # running surface spins through an interior arrival and only the final closes hard), so a
        # fixture that left it off would model a genre the roster does not have.
        device_grammar=form_field(form="imitative", field="device_grammar"),
        continuous_flow=bool(form_field(form="imitative", field="continuous_flow")),
        seed=42,
        rhythmic_archetype="running",
    )
    defaults.update(overrides)
    # Every formation but trio_continuo's makes every part thematic: the thematic count follows the voice count.
    if "thematic_voices" not in overrides:
        defaults["thematic_voices"] = defaults["voice_count"]
    return ResolvedBrief(**defaults)


# ---------------------------------------------------------------------------
# key_planner
# ---------------------------------------------------------------------------


