"""The Subject tab lists a brief's own frame when that frame carries three lines."""
import sys
from pathlib import Path

from common.testing.dto_builders import a_brief

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools" / "composer"))

import composer_subject_reference as reference

_FLAT = ({"frame": "4-4_1bar_bar_2v", "values": ["Maj", 5, 1, 0, 0, 0, "-"]},)
_FRAME = ({"frame": "4-4_1bar_bar_3v", "values": ["Maj", 5, 1, 1, 0, 0, "-"]},)


def _stub(monkeypatch) -> None:
    monkeypatch.setattr(reference, "flat_entries", lambda: _FLAT)
    monkeypatch.setattr(reference, "frame_library_rows", lambda frame: _FRAME)


def check_a_three_line_imitative_brief_drops_two_voice_rows(monkeypatch) -> None:
    monkeypatch.setattr(reference, "frame_library_rows", lambda frame: (*_FLAT, *_FRAME))
    rows = reference.catalogue_rows(a_brief(genre="invention", voice_count=3, thematic_voices=3))
    assert rows == _FRAME, "only three-voice frames can be pinned by a three-voice brief"


def check_a_three_line_imitative_brief_lists_its_frame(monkeypatch) -> None:
    _stub(monkeypatch)
    rows = reference.catalogue_rows(a_brief(genre="invention", voice_count=3, thematic_voices=3))
    assert rows == _FRAME and all(row["values"][3] for row in rows), "a 3-voice brief must see subjects with a CS2"


def check_a_two_line_imitative_brief_keeps_the_flat_catalogue(monkeypatch) -> None:
    _stub(monkeypatch)
    assert reference.catalogue_rows(a_brief(genre="invention", voice_count=2, thematic_voices=2)) == _FLAT


def check_no_brief_keeps_the_flat_catalogue(monkeypatch) -> None:
    _stub(monkeypatch)
    assert reference.catalogue_rows(None) == _FLAT


def check_a_form_without_library_subjects_keeps_the_flat_catalogue(monkeypatch) -> None:
    _stub(monkeypatch)
    brief = a_brief(genre="invention", voice_count=3, thematic_voices=3)
    assert not reference.lists_frame_rows(brief.__class__(**{**brief.__dict__, "composition_model": "sectional"}))
