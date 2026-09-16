"""Fixtures for the `invertible` genre flag (operator rulings 2026-09-15, sg_engaging_subjects_solution.md 4.6).

A genre with `invertible: false` is to draw its countersubject from a LINE frame: one CONSTRUCTED for its line (4.7),
still octave-invertible. These falsify the flag's plumbing: the frame folder it keys, the manifest header that
carries it, the genre files and brief that set it (the invention draws the promoted line frame since 2026-09-16), and
the refusals that guard it. The octave gate and the rung-free order sit beside their own fixtures
(subject_dcp_search_test), a line unit's constructed countersubjects beside the bridge's (subject_dcp_bridge_test),
the draw beside the source's (subject_source_dcp_test).
"""
from pathlib import Path

import pytest
import yaml

from brief.brief_resolver import _resolve_invertible
from brief.brief_resolver_genre import _load_and_overlay
from common.constants import INTRICACY_DEFAULT
from subject_generator.subject_dcp_frame import frame_dirname, frame_invertible
from subject_generator.subject_dcp_promote import promote_manifest
from subject_generator.subject_dcp_render import pair_from_survivor

_ROOT: Path = Path(__file__).parent.parent
_GENRES: Path = _ROOT / "data" / "genres"
_AFFECTS: Path = _ROOT / "data" / "rhetoric" / "affects"
_FRAME: dict = {"metre": [4, 4], "bars": 1, "harmonic_rhythm": "bar"}


def _row() -> dict:
    """A minimal renderable, NAMED, answer-clean library row."""
    return {
        "stem": "subject_C_0_00", "seed": 0, "home_mode": "major",
        "subject_degrees": [1, 4, 2, 3, 5], "subject_durations": ["1/4"] * 5,
        "subject_pitch_levels": [0, 3, 1, 2, -3],
        "cs_degrees": [6, 7, 6, 5, 4], "cs_durations": ["1/4"] * 5,
        "cs_pitch_levels": [0, 1, 0, -1, -2], "kopfmotiv_notes": 3, "answer_clean": True,
    }


# ---- the frame key and its header ---------------------------------------------------------------

def check_a_line_frame_takes_its_own_folder() -> None:
    """The line frame keys its own `_line` folder; the invertible frame's name is unchanged."""
    assert frame_dirname(metre=(4, 4), bars=1, harmonic_rhythm="bar", invertible=False) == (
        "4-4_1bar_bar_2v_line")
    assert frame_dirname(metre=(4, 4), bars=1, harmonic_rhythm="bar", invertible=True) == "4-4_1bar_bar_2v"


def check_a_line_frame_is_two_voice() -> None:
    """REJECT: the 3-voice sweep layers onto the invertible frame, so there is no 3-voice line frame."""
    with pytest.raises(AssertionError, match="2-voice"):
        frame_dirname(metre=(4, 4), bars=1, harmonic_rhythm="bar", voice_count=3, invertible=False)


def check_the_header_flag_reads_true_when_absent_and_refuses_a_non_boolean() -> None:
    """A header written before the flag is an invertible frame; a quoted 'false' is refused, never coerced."""
    assert frame_invertible(_FRAME) is True
    assert frame_invertible({**_FRAME, "invertible": False}) is False
    with pytest.raises(AssertionError, match="true or false"):
        frame_invertible({**_FRAME, "invertible": "false"})


def check_a_line_frame_promotes_into_its_own_folder(tmp_path: Path) -> None:
    """Promotion keys the folder on the header's flag, so a line frame never overwrites the invertible one."""
    src: Path = tmp_path / "subject_prizes.yaml"
    src.write_text(yaml.safe_dump({"frame": {**_FRAME, "invertible": False}, "subjects": [_row()]}),
                   encoding="utf-8")
    assert promote_manifest(src=src, dest_root=tmp_path / "lib", git_rev="x") == "4-4_1bar_bar_2v_line"


def check_a_line_frame_row_rebuilds_a_line_brief() -> None:
    """A row read back from a line frame re-gates and re-ranks as one: its rebuilt brief carries the flag."""
    assert pair_from_survivor(_row(), {**_FRAME, "invertible": False})[1].invertible is False
    assert pair_from_survivor(_row(), _FRAME)[1].invertible is True


# ---- the genre flag -----------------------------------------------------------------------------

def check_the_invention_draws_the_line_frame_and_the_duetto_and_sinfonia_the_invertible_one() -> None:
    """CONTROL (operator rulings 2026-09-15 and 2026-09-16): the line frame `4-4_1bar_bar_2v_line` is promoted and the
    invention draws it; the duetto and the sinfonia keep the invertible frame."""
    for genre, expected in (("invention", False), ("duetto", True), ("sinfonia", True)):
        merged: dict = _load_and_overlay(genres_dir=_GENRES, brief={"genre": genre})
        intricacy: str = merged.get("intricacy", INTRICACY_DEFAULT)
        assert _resolve_invertible(merged=merged, intricacy=intricacy) is expected, genre


def check_the_promoted_line_frame_certifies_every_row_at_the_octave() -> None:
    """The frame the invention draws exists, is headed as a line frame, and every listed row inverts at the octave
    (the exposition sounds the countersubject over the answer)."""
    manifest: Path = _ROOT / "data" / "counterpoint" / "subjects" / "4-4_1bar_bar_2v_line" / "subject_prizes.yaml"
    doc: dict = yaml.load(manifest.read_text(encoding="utf-8"), Loader=yaml.CSafeLoader)
    assert frame_invertible(doc["frame"]) is False
    assert doc["subjects"] and all(8 in row["invertible_at"] for row in doc["subjects"])  # interval numbers


def check_the_resolved_brief_carries_the_flag() -> None:
    """The wiring falsifier: the flag reaches the brief DcpSubjectSource reads. The invention resolves false, and
    the same brief overlaid with `invertible: true` resolves true."""
    from brief.brief_resolver import resolve
    base: dict = {"genre": "invention", "affect": "Freude", "home_key": "C"}
    assert resolve(genres_dir=_GENRES, affects_dir=_AFFECTS, brief=base).invertible is False
    assert resolve(genres_dir=_GENRES, affects_dir=_AFFECTS,
                   brief={**base, "invertible": True}).invertible is True


def check_a_non_boolean_flag_is_refused() -> None:
    """REJECT: external data -- a string is not a flag."""
    with pytest.raises(AssertionError, match="true or false"):
        _resolve_invertible(merged={"invertible": "no"}, intricacy="ordinary")


def check_a_line_frame_refuses_the_rungs_it_cannot_answer() -> None:
    """REJECT x3: rich, tour_de_force and grail query the tenth and twelfth, which a line frame never selects
    for. Solo and ordinary are admitted."""
    for rung in ("rich", "tour_de_force", "grail"):
        with pytest.raises(AssertionError, match="tenth and twelfth"):
            _resolve_invertible(merged={"invertible": False}, intricacy=rung)
    for rung in ("solo", "ordinary"):
        assert _resolve_invertible(merged={"invertible": False}, intricacy=rung) is False


# ---- the sweep ----------------------------------------------------------------------------------

def check_a_line_sweep_is_refused_on_three_voices(tmp_path: Path) -> None:
    """REJECT: `--invertible false` sweeps a 2-voice frame, whose countersubject is CONSTRUCTED against a composed,
    frozen subject (sg_engaging_subjects_solution.md 4.7). The layered sweep layers onto the invertible frame, so a
    3-voice line sweep refuses before any unit runs."""
    from subject_generator.subject_dcp_run import run_search
    sweep: dict = dict(mode="major", length_bars=1, metre=(4, 4), harmonic_rhythm="bar", seeds=1, seed_base=0,
                       n=0, tempo=110, out=tmp_path, workers=1, log_file=None, skeletons=False, max_units=1,
                       manifest_limit=0, invertible=False)
    with pytest.raises(AssertionError, match="CONSTRUCTED"):
        run_search(**sweep, voice_count=3)
