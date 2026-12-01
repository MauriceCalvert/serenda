"""The Subject tab lists the catalogue frames of the brief's own voice count."""
import sys
from pathlib import Path

from common.testing.dto_builders import a_brief

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools" / "composer"))

import composer_subject_reference as reference

_TWO = {"frame": "4-4_1bar_bar_2v", "values": ["Maj", 5, 1, 0, 0, 0, 7]}
_THREE = {"frame": "4-4_1bar_bar_3v", "values": ["Maj", 5, 1, 1, 0, 0, 0]}


def _stub(monkeypatch) -> None:
    monkeypatch.setattr(reference, "flat_entries", lambda: [_TWO, _THREE])


def check_a_three_line_imitative_brief_lists_only_three_voice_frames(monkeypatch) -> None:
    _stub(monkeypatch)
    rows = reference.catalogue_rows(a_brief(genre="invention", voice_count=3, thematic_voices=3))
    assert rows == [_THREE] and all(row["values"][3] for row in rows), "a 3-voice brief must see subjects with a CS2"


def check_a_two_line_imitative_brief_lists_only_two_voice_frames(monkeypatch) -> None:
    _stub(monkeypatch)
    assert reference.catalogue_rows(a_brief(genre="invention", voice_count=2, thematic_voices=2)) == [_TWO]


def check_a_subject_with_no_device_is_listed(monkeypatch) -> None:
    _stub(monkeypatch)
    rows = reference.catalogue_rows(a_brief(genre="invention", voice_count=3, thematic_voices=3))
    assert rows[0]["values"][6] == 0, "a subject that certifies no device is still a subject, shown with a 0"


def check_no_brief_lists_the_whole_catalogue(monkeypatch) -> None:
    _stub(monkeypatch)
    assert reference.catalogue_rows(None) == [_TWO, _THREE]


def check_a_form_without_library_subjects_lists_the_whole_catalogue(monkeypatch) -> None:
    _stub(monkeypatch)
    brief = a_brief(genre="invention", voice_count=3, thematic_voices=3)
    sectional = brief.__class__(**{**brief.__dict__, "composition_model": "sectional"})
    assert not reference.lists_by_voice_count(sectional)
    assert reference.catalogue_rows(sectional) == [_TWO, _THREE]


def _controls(consort: str) -> dict:
    from composer_preview import preview_controls
    return preview_controls({"genre": "invention", "consort": consort, "seed": 1000})


def check_the_preview_tells_the_tab_to_send_the_brief_for_an_imitative_form() -> None:
    # The Subject tab only sends its Brief (and so only receives its own voice count's rows) when this is true.
    for consort in ("harpsichord", "harpsichord_pair"):
        assert _controls(consort)["subject_frame_rows"] is True
