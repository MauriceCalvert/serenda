"""Checks for publishing a composed folder (tools/publish_folder.py): which piece a folder holds,
and which compose inputs its resolved `.brief` passes back. The publish itself composes, renders and
engraves, and is exercised by running publish.cmd; here only the folder and brief reading, each
refusal with a fixture it must reject."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))

import publish_folder as pf  # noqa: E402


def _folder(tmp_path: Path, *stems: str, brief: str | None = None, note: bool = True) -> Path:
    for stem in stems:
        (tmp_path / f"{stem}.human.mid").write_bytes(b"MThd")
        if brief is not None:
            (tmp_path / f"{stem}.brief").write_text(brief, encoding="utf-8")
        if note:
            (tmp_path / f"{stem}.note").write_text("offset,midi\n", encoding="utf-8")
    return tmp_path


_BRIEF: str = ("genre: duetto\naffect: Freude\nhome_key: G\nseed: 1\nconsort: harpsichord\n"
               "title: null\nschedule_bars: null\nrealizer: legacy\nborrow_mine: ''\n"
               "subject_stem: null\ndrawn_subject: prize_C_3_03\nintricacy: grail\n"
               "tempo_bpm: 100\nmetre:\n- 9\n- 8\n")


def check_a_folder_yields_its_one_pieces_brief_and_note(tmp_path: Path) -> None:
    folder = _folder(tmp_path, "duetto_G_1", brief=_BRIEF)
    assert pf._piece(folder) == (folder / "duetto_G_1.brief", folder / "duetto_G_1.note")


def check_a_folder_with_no_or_two_pieces_is_refused(tmp_path: Path) -> None:
    """MUST-REJECT: publish.cmd publishes one piece; which of two is not its guess to make."""
    with pytest.raises(AssertionError, match="holds 0 .human.mid"):
        pf._piece(tmp_path)
    _folder(tmp_path, "a_C_1", "b_C_2", brief=_BRIEF)
    with pytest.raises(AssertionError, match="holds 2 .human.mid"):
        pf._piece(tmp_path)


def check_a_piece_without_its_brief_or_note_is_refused(tmp_path: Path) -> None:
    """MUST-REJECT: no .brief, nothing to re-compose from; no .note, nothing to check against."""
    with pytest.raises(AssertionError, match=r"not \['duetto_G_1.brief'\]"):
        pf._piece(_folder(tmp_path, "duetto_G_1"))


def check_the_brief_passes_back_the_inputs_it_resolved(tmp_path: Path) -> None:
    """HOLD: the flag-set keys that carry a value, the METRE the piece was composed in (#0478 --
    no flag sets it and a drawing genre would otherwise re-draw it), the seed and bars; unset ones
    (null, '') and derived ones (drawn_subject, tempo_bpm) stay out."""
    path = tmp_path / "x.brief"
    path.write_text(_BRIEF, encoding="utf-8")
    brief, seed, bars = pf._brief_dict(path)
    assert brief == {"genre": "duetto", "home_key": "G", "affect": "Freude",
                     "consort": "harpsichord", "realizer": "legacy", "intricacy": "grail",
                     "metre": [9, 8]}
    assert (seed, bars) == (1, None)


def check_the_brief_passes_back_the_subject_library_its_pin_came_from(tmp_path: Path) -> None:
    """HOLD: a stem pinned from the imported library re-composes against that library, not the committed
    default, which would refuse the pin (published 003, `subject_library: imported`)."""
    path = tmp_path / "x.brief"
    path.write_text(_BRIEF.replace("subject_stem: null\n", "subject_stem: import_x_00\nsubject_library: imported\n"),
                    encoding="utf-8")
    brief, _, _ = pf._brief_dict(path)
    assert (brief["subject_stem"], brief["subject_library"]) == ("import_x_00", "imported")


@pytest.mark.parametrize("text, match", [
    ("- genre\n", "not a YAML mapping"),
    ("genre: duetto\nhome_key: G\n", r"names no \['seed'\]"),
    ("genre: duetto\nhome_key: G\nseed: one\n", "must be integers"),
])
def check_a_faulty_brief_is_refused(tmp_path: Path, text: str, match: str) -> None:
    """MUST-REJECT: external YAML is faulty until proven otherwise."""
    path = tmp_path / "x.brief"
    path.write_text(text, encoding="utf-8")
    with pytest.raises(AssertionError, match=match):
        pf._brief_dict(path)
