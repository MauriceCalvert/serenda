"""M3c.3 (b): the episodes are planned from the entries' UNALTERED frame (output/nvoice_parts/m3/m3c3/design_v2.md S2).

Falsifiers: `entries_sounding` hands each development entry the row WITHOUT its stored alterations when the plan's
stamps read it, and WITH them when the harmonic planner reads it (what the piece sounds); the exposition's read is
the same in both; and the plan's stamp read (`driver_spans.planned_stamp_pitches`) asks for the unaltered frame.
"""
from dataclasses import replace
from fractions import Fraction
from types import SimpleNamespace

import pytest

import driver_spans
from composition_model import imitative_sounding
from common.testing.dto_builders import a_entry_spec, a_pair

_ROW = replace(a_pair(home_key="Am", subject_degrees=[1, 2, 7, 1], subject_pitch_levels=[0, 1, -1, 0]),
               subject_alteration=[0, 0, 1, 0])
_ENTRIES = [a_entry_spec(bar=1, lead_voice=0), a_entry_spec(bar=2, lead_voice=1), a_entry_spec(bar=5, lead_voice=0)]


def _read(monkeypatch: pytest.MonkeyPatch, *, development_alterations: bool) -> tuple[list, list]:
    """The pairs the exposition and each development entry were rendered from."""
    exposition, development = [], []
    monkeypatch.setattr(imitative_sounding, "exordium_raw",
                        lambda *, pair, brief, exposition_end, scoring: exposition.append(pair) or {})
    monkeypatch.setattr(imitative_sounding, "entry_raw",
                        lambda *, spec, pair, bar_length, scoring: development.append(pair) or {})
    imitative_sounding.entries_sounding(entries=_ENTRIES, pair=_ROW, brief=SimpleNamespace(voice_count=2, thematic_voices=2),
                                        scoring=None, bar_length=Fraction(1),
                                        development_alterations=development_alterations)
    return exposition, development


def check_the_sounding_read_keeps_the_stored_alterations(monkeypatch: pytest.MonkeyPatch) -> None:
    exposition, development = _read(monkeypatch, development_alterations=True)
    assert exposition == [_ROW] and development == [_ROW]


def check_the_plan_read_strips_them_from_the_development_only(monkeypatch: pytest.MonkeyPatch) -> None:
    exposition, development = _read(monkeypatch, development_alterations=False)
    assert exposition == [_ROW], "the exposition sounded its alterations before M3c.3 and is planned from them"
    assert [p.subject_alteration for p in development] == [None]
    assert development[0] == replace(_ROW, subject_alteration=None, cs1_alteration=None, cs2_alteration=None)


def check_the_plan_stamps_ask_for_the_unaltered_frame(monkeypatch: pytest.MonkeyPatch) -> None:
    asked: list[bool] = []
    monkeypatch.setattr(driver_spans, "entries_sounding",
                        lambda *, entries, pair, brief, scoring, development_alterations, bar_length:
                        asked.append(development_alterations) or ())
    plan = SimpleNamespace(entries=_ENTRIES, cadences=[], bar_length=Fraction(1), harmonic_grid=None)
    driver_spans.planned_stamp_pitches(plan=plan, pair=_ROW, brief=SimpleNamespace(metre=(4, 4)), scoring=None)
    assert asked == [False], asked
