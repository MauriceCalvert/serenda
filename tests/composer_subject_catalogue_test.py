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


def _controls(consort: str) -> dict:
    from composer_preview import preview_controls
    return preview_controls({"genre": "invention", "consort": consort, "seed": 1000})


def check_the_preview_tells_the_tab_to_send_the_brief_for_a_three_line_invention() -> None:
    # The Subject tab only sends its Brief (and so only receives the frame's own rows) when this is true.
    controls = _controls("harpsichord_pair")
    assert controls["subject_frame_rows"] is True and controls["voice_count"] >= 3, controls["voice_count"]


def check_the_preview_keeps_a_two_line_invention_on_the_flat_catalogue() -> None:
    controls = _controls("harpsichord")
    assert controls["subject_frame_rows"] is False and controls["voice_count"] == 2


import composer_subject_lookup as lookup
import pytest

_CANDIDATE_FRAME = "4-4_1bar_bar_3v"


def _candidate(stem: str, *, mode: str = "major", notes: int = 8, cs: int = 7, cs2: int = 6, strettos: int = 2) -> dict:
    degrees = list(range(notes))
    return {"stem": stem, "home_mode": mode, "subject_degrees": degrees, "cs_degrees": degrees[:cs],
            "cs2_degrees": degrees[:cs2], "stretto_offsets": [0] * strettos, "inversion_stretto_offsets": [],
            "invertible_at": [8, 10, 12], "subject_pitch_levels": degrees}


def _library(monkeypatch, rows: list[dict]) -> None:
    monkeypatch.setattr(reference, "manifest", lambda frame: {"subjects": rows})
    monkeypatch.setattr(reference, "library_frames", lambda: {_CANDIDATE_FRAME: None})
    monkeypatch.setattr(lookup, "manifest", lambda frame: {"subjects": rows})
    monkeypatch.setattr(lookup, "library_frames", lambda: {_CANDIDATE_FRAME: None})
    monkeypatch.setattr(lookup, "flat_entries", lambda: [])
    reference._frame_names.cache_clear()


def check_raw_candidate_stems_get_a_readable_audition_style_name(monkeypatch) -> None:
    _library(monkeypatch, [_candidate("candidate_C_d1_bbbb_2222"), _candidate("candidate_C_d1_aaaa_1111")])
    names = [reference.subject_name(_CANDIDATE_FRAME, s) for s in ("candidate_C_d1_aaaa_1111", "candidate_C_d1_bbbb_2222")]
    assert names == ["C876231", "C876232"], "mode, subject/CS/CS2 notes, strettos, invertible distances, then a sequence by stem"
    reference._frame_names.cache_clear()


def check_a_readable_stem_or_an_unknown_frame_is_left_alone(monkeypatch) -> None:
    _library(monkeypatch, [_candidate("candidate_C_d1_aaaa_1111")])
    assert reference.subject_name(_CANDIDATE_FRAME, "C58L1A2") == "C58L1A2"
    assert reference.subject_name("12-8_1bar_bar_2v", "candidate_C_d1_aaaa_1111") == "candidate_C_d1_aaaa_1111"
    reference._frame_names.cache_clear()


def check_every_name_in_a_frame_is_unique_and_the_pin_key_is_kept(monkeypatch) -> None:
    rows = [_candidate(f"candidate_C_d1_{n:04d}_{m:04d}", notes=8 + n % 2) for n in range(6) for m in range(3)]
    _library(monkeypatch, rows)
    catalogue = [reference._catalogue_row(_CANDIDATE_FRAME, row, "-") for row in rows]
    assert len({row["name"] for row in catalogue}) == len(rows)
    assert [row["stem"] for row in catalogue] == [row["stem"] for row in rows], "the stem stays the key a pin uses"
    reference._frame_names.cache_clear()


def check_a_typed_display_name_finds_its_subject(monkeypatch) -> None:
    _library(monkeypatch, [_candidate("candidate_C_d1_aaaa_1111"), _candidate("candidate_C_d1_bbbb_2222")])
    assert lookup.lookup_subject("c876232", frame=_CANDIDATE_FRAME) == {"frame": _CANDIDATE_FRAME, "stem": "candidate_C_d1_bbbb_2222"}
    assert lookup.lookup_subject("candidate_C_d1_aaaa_1111", frame=_CANDIDATE_FRAME)["stem"] == "candidate_C_d1_aaaa_1111"
    with pytest.raises(AssertionError):
        lookup.lookup_subject("C000000", frame=_CANDIDATE_FRAME)
    reference._frame_names.cache_clear()
