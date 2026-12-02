"""Exact Composer failures reported by the operator, exercised through launch preflight."""

from pathlib import Path
import sys

import pytest

from driver import compose
from output.pdf_compile import lilypond_path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools" / "composer"))

from composer_inputs import compose_brief, preview


_TOCCATA = {
    "genre": "toccata", "variant": "pedal_entrance", "consort": "organ", "consort_layout": "toccata",
    "affect": "Zorn", "home_key": "Gm", "seed": 1384, "voice_count": 4, "ornamentation": "ornate",
}
_PASSACAGLIA = {
    "genre": "passacaglia", "variant": "standard", "consort": "recorder_trio", "seed": 6145,
    "metre": [3, 4], "ornamentation": "plain", "playback_tempo_bpm": 65, "voice_count": 3,
}
_PRELUDE = {
    "genre": "prelude", "variant": "standard", "consort": "clavichord", "consort_layout": "two_hands",
    "affect": "Zaertlichkeit", "home_key": "C", "metre": [6, 8], "ornamentation": "plain",
    "playback_tempo_bpm": 66, "seed": 8135, "voice_count": 2,
}


def check_pedal_entrance_rejects_the_stale_browser_metre(tmp_path: Path) -> None:
    assert preview(_TOCCATA)["metres"] == ["4/4"]
    with pytest.raises(AssertionError, match="this form composes in 4/4"):
        compose_brief({**_TOCCATA, "metre": [12, 16]}, tmp_path)


@pytest.mark.parametrize(("selection", "pdf"), [
    ({**_PASSACAGLIA, "home_key": "Em"}, True),
    ({**_PASSACAGLIA, "affect": "Sehnsucht", "home_key": "Bm"}, False),
    (_PRELUDE, False),
    ({**_TOCCATA, "metre": [4, 4]}, False),
    ({"genre": "invention", "consort": "harpsichord", "seed": 1271}, False),
    ({"genre": "partite", "consort": "clavichord", "seed": 1000, "tune": "scarborough"}, False),
    ({"genre": "sinfonia", "variant": "standard", "consort": "wind_trio", "affect": "Freude",
      "home_key": "auto", "intricacy": "ordinary", "metre": [4, 4], "ornamentation": "ornate",
      "playback_tempo_bpm": 93, "seed": 1602, "title": "Sinfonia", "voice_count": 3}, False),
], ids=["pdf-recorder-trio-6145", "grounded-bass-6145", "clavichord-cap-8135",
        "pedal-entrance-1384", "invention-harpsichord-1271", "partite-scarborough-clavichord", "sinfonia-wind-trio-1602"])
def check_reported_composer_brief_produces_score_and_midi(selection: dict, pdf: bool, tmp_path: Path) -> None:
    if pdf and lilypond_path() is None:
        pytest.skip("LilyPond is required for the PDF regression.")
    brief, _ = compose_brief(selection, tmp_path)
    result = compose(brief, output_dir=tmp_path, notation=True, pdf=pdf, trace=False)
    assert not [fault for fault in result.faults if fault.severity == "error"]
    assert result.mid_path is not None and result.mid_path.is_file()
    assert result.musicxml_path is not None and result.musicxml_path.is_file()
    if pdf:
        assert result.pdf_path is not None and result.pdf_path.is_file()


def check_tune_metre_is_shared_by_the_menu_and_launch(tmp_path: Path) -> None:
    request = {"genre": "partite", "seed": 1000, "tune": "scarborough"}
    assert preview(request)["metres"] == ["3/4"]
    with pytest.raises(AssertionError, match="This tune uses 3/4"):
        compose_brief({**request, "metre": [4, 4]}, tmp_path)


def check_preview_recovers_a_saved_layout_that_launch_refuses(tmp_path: Path) -> None:
    request = {**_TOCCATA, "consort_layout": "retired_layout"}
    data = preview(request)
    assert data["consort_reset"] and data["consort_layout"] == "toccata"
    assert "retired_layout" in data["warning"]
    with pytest.raises(AssertionError, match="retired_layout"):
        compose_brief(request, tmp_path)


def check_automatic_subject_metre_requires_an_eligible_catalogue_row(tmp_path: Path) -> None:
    request = {"genre": "invention", "seed": 1000, "home_key": "C"}
    result = preview({**request, "metre": [3, 4]})
    assert "3/4" in result["metres"]
    automatic, _ = compose_brief({**request, "metre": [3, 4]}, tmp_path)
    assert "subject_stem" not in automatic, "an Auto draw pins the key and length, never the subject (the seed's walk may pass an uncertified one)"
    assert automatic["subject_length_bars"] == int(result["subject_choice"]["frame"].split("_")[1].removesuffix("bar"))
    assert "subject_prizes_only" not in automatic
    # A subject is valid in every metre it fits, so 6/8 and 12/8 have catalogue rows too; a metre with none (2/4) is refused.
    assert {"6/8", "12/8"} <= set(result["metres"])
    with pytest.raises(AssertionError, match="No library subject fits"):
        compose_brief({**request, "metre": [2, 4]}, tmp_path)


def check_subject_selection_and_name_pin_the_preview_frame(tmp_path: Path) -> None:
    """An automatic catalogue choice is also an exact selectable filename."""
    selection = {
        "genre": "invention", "consort": "harpsichord", "seed": 1001,
        "home_key": "C", "intricacy": "grail", "metre": [3, 4],
    }
    choice = preview(selection)["subject_choice"]
    bars = int(choice["frame"].split("_")[1].removesuffix("bar"))
    assert choice["frame"] == f"3-4_{bars}bar_bar_2v", "the frame is the 3/4 frame of the length the draw chose"
    from composer_inputs import import_subject

    direct = import_subject({**selection, "action": "select", "subject_choice": choice}, tmp_path)
    typed = import_subject({**selection, "action": "select_name", "name": choice["stem"].upper()}, tmp_path)
    assert direct == typed
    brief, _ = compose_brief({**selection, **typed}, tmp_path)
    assert brief["subject_stem"] == choice["stem"]
    assert brief["subject_length_bars"] == bars
    with pytest.raises(AssertionError, match="No subject named"):
        import_subject({**selection, "action": "select_name", "name": "no_such_subject"}, tmp_path)


def check_solo_intricacy_is_refused_for_a_three_part_imitative_piece(tmp_path: Path) -> None:
    """REJECT: `solo` composes the subject alone, which cannot seat a trio's three thematic lines."""
    request = {"genre": "sinfonia", "seed": 1000, "home_key": "C"}
    assert "solo" not in preview(request)["intricacy_choices"]
    with pytest.raises(AssertionError, match="composes the subject alone"):
        compose_brief({**request, "intricacy": "solo"}, tmp_path)
    assert "solo" in preview({"genre": "invention", "seed": 1000, "home_key": "C"})["intricacy_choices"]


def check_solo_intricacy_is_refused_for_the_organ_toccata(tmp_path: Path) -> None:
    """REJECT: the toccata always draws a committed subject, so `solo` is not a choice."""
    request = {"genre": "toccata", "seed": 1000, "home_key": "Dm"}
    assert "solo" not in preview(request)["intricacy_choices"]
    with pytest.raises(AssertionError, match="composes the subject alone"):
        compose_brief({**request, "intricacy": "solo"}, tmp_path)
