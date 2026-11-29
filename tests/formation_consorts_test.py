"""Every consort binds a formation, row i = part i (docs/Tier3_Design/nvoice_parts.md S2.1, S2.4 (8)).

The consort files are data the engine loads; `mix.consort_loader` reads their `formation:` and each row's `part:`
in the one consort parse and builds the planner-facing `FormationBinding`. Must-reject first (E007): a consort
naming no formation, one whose rows bind the parts out of order or leave one unbound, and one whose rows name no
part. Then the shipped consorts and the default binding, whose rows state each part's humanise `profile:` as a
consort row does (the parts core's K9b): refused when a row omits it or names no profile file, and read by the
no-consort compose path as the consort path reads a consort's.
"""
from __future__ import annotations

import dataclasses
from pathlib import Path

import pytest
import yaml

import driver_resolve
from brief.brief_resolver import resolve
from common.constants import CONSORTS_DIR, HUMANISATION_DEFAULT_STYLE, HUMANISATION_PROFILES_DIR
from common.formation_binding import default_humanise_profile, load_default_binding, load_default_profiles
from driver_resolve import _resolve_scoring
from driver_scoring import AFFECTS_DIR, GENRES_DIR
from mix import consort_layouts
from mix.consort import consort_voice_count, load_consort_binding
from tests.genre_fixture import a_composable_genre

_ROWS = [{"index": 0, "part": "upper", "instrument": "harpsichord", "actuator": "right_hand",
          "profile": "harpsichord", "mix": "harpsichord"},
         {"index": 1, "part": "lower", "instrument": "harpsichord", "actuator": "left_hand",
          "profile": "harpsichord", "mix": "harpsichord"}]


def _consort(tmp: Path, data: dict, monkeypatch: pytest.MonkeyPatch) -> None:
    (tmp / "cx.yaml").write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")
    monkeypatch.setattr(consort_layouts, "CONSORTS_DIR", tmp)       # the one reader of consort files (consort_document)


@pytest.mark.parametrize("data", [
    {"voices": _ROWS},                                                             # no formation named
    {"formation": "keyboard_2", "voices": [{**_ROWS[0], "part": "lower"}, {**_ROWS[1], "part": "upper"}]},
    {"formation": "keyboard_2", "voices": [{k: v for k, v in r.items() if k != "part"} for r in _ROWS]},
])
def check_a_consort_whose_binding_is_wrong_is_refused(tmp_path: Path, data: dict,
                                                       monkeypatch: pytest.MonkeyPatch) -> None:
    _consort(tmp_path, data, monkeypatch)
    with pytest.raises(AssertionError):
        load_consort_binding("cx", voice_count=len(data["voices"]))


def check_a_consort_that_leaves_a_part_unbound_is_refused(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    _consort(tmp_path, {"formation": "keyboard_2", "voices": [_ROWS[0]]}, monkeypatch)
    with pytest.raises(AssertionError, match="row i = part i"):
        load_consort_binding("cx", voice_count=1)


def check_the_fixture_binding_itself_loads(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    _consort(tmp_path, {"formation": "keyboard_2", "voices": _ROWS}, monkeypatch)
    binding = load_consort_binding("cx", voice_count=2)
    assert binding.formation.name == "keyboard_2" and [r.actuators for r in binding.rows] == [
        ("right_hand",), ("left_hand",)]


@pytest.mark.parametrize("consort", sorted(p.stem for p in CONSORTS_DIR.glob("*.yaml")))
def check_every_shipped_consort_binds_its_formation_in_part_order(consort: str) -> None:
    binding = load_consort_binding(consort, voice_count=consort_voice_count(consort))
    assert [r.part for r in binding.rows] == [p.name for p in binding.formation.parts]


def check_the_default_binding_is_the_two_hand_keyboard() -> None:
    binding = load_default_binding(voice_count=2)
    assert binding.formation.name == "keyboard_2" and set(binding.instruments) == {"harpsichord"}
    assert [r.actuators for r in binding.rows] == [("right_hand",), ("left_hand",)]


def check_the_default_binding_refuses_another_voice_count() -> None:
    with pytest.raises(AssertionError, match="name a consort with 3 parts"):
        load_default_binding(voice_count=3)


# --- the default binding's render half: each row's humanise `profile:` (the parts core's K9b) ---------------


def _defaults(tmp: Path, rows: list[dict]) -> Path:
    """A formations dir whose `_defaults.yaml` binds *rows* on the shipped keyboard_2."""
    doc = {"schema": "formation_defaults",
           "no_consort": {"instrument": "harpsichord", "formation": "keyboard_2", "rows": rows}}
    (tmp / "_defaults.yaml").write_text(yaml.safe_dump(doc, sort_keys=False), encoding="utf-8")
    return tmp


_DEFAULT_ROWS = [{"part": "upper", "actuator": "right_hand", "profile": "harpsichord"},
                 {"part": "lower", "actuator": "left_hand", "profile": "harpsichord"}]


def check_every_default_row_names_a_humanise_profile() -> None:
    profiles = load_default_profiles()
    assert len(profiles) == len(load_default_binding(voice_count=2).rows)
    assert all((HUMANISATION_PROFILES_DIR / f"{p}.yaml").is_file() for p in profiles)
    assert default_humanise_profile() == f"{profiles[0]}/{HUMANISATION_DEFAULT_STYLE}"
    assert default_humanise_profile(style="cantabile") == f"{profiles[0]}/cantabile"


def check_a_default_row_without_a_profile_is_refused(tmp_path: Path) -> None:
    rows = [{k: v for k, v in r.items() if k != "profile"} for r in _DEFAULT_ROWS]
    with pytest.raises(AssertionError, match="required"):
        load_default_profiles(formations_dir=_defaults(tmp_path, rows))


def check_a_default_row_naming_no_profile_file_is_refused(tmp_path: Path) -> None:
    rows = [_DEFAULT_ROWS[0], {**_DEFAULT_ROWS[1], "profile": "no_such_profile"}]
    with pytest.raises(AssertionError, match="name no humanise profile"):
        load_default_profiles(formations_dir=_defaults(tmp_path, rows))


def check_default_rows_on_two_profiles_have_no_one_humanise_spec(tmp_path: Path) -> None:
    rows = [_DEFAULT_ROWS[0], {**_DEFAULT_ROWS[1], "profile": "organ"}]
    with pytest.raises(AssertionError, match="same `profile:`"):
        default_humanise_profile(formations_dir=_defaults(tmp_path, rows))


def _no_consort_brief() -> object:
    """A roster brief moved onto the default binding (no consort, two parts)."""
    brief = resolve(genres_dir=GENRES_DIR, affects_dir=AFFECTS_DIR,
                    brief={"genre": a_composable_genre(), "home_key": "C", "seed": 1})
    return dataclasses.replace(brief, consort=None, voice_count=2)


def check_the_no_consort_path_humanises_through_the_default_rows(monkeypatch: pytest.MonkeyPatch) -> None:
    """FALSIFIABLE: the instrument is the default binding's rows' (the data reader, here replaced), the caller
    naming only the style -- before K9b the caller's profile was taken verbatim."""
    monkeypatch.setattr(driver_resolve, "load_default_profiles", lambda: ("organ", "organ"))
    assert _resolve_scoring(brief=_no_consort_brief(), humanise_profile="cantabile")[2] == "organ/cantabile"


def check_the_no_consort_path_reads_the_shipped_default_rows() -> None:
    got = _resolve_scoring(brief=_no_consort_brief(), humanise_profile=HUMANISATION_DEFAULT_STYLE)[2]
    assert got == default_humanise_profile()
