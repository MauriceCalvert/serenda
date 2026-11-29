"""Falsifiers for the metre-free subject: a line is valid in every metre it fits, and the sweep, the catalogue and the
readers all say so.

A subject is a line with no metre of its own. `valid_frames` names the frames its length and rhythm fit; the sweep
certifies it in each (`shared_subjects`); the collector keeps one id with a record per metre; the readers yield one
row per (subject, metre) and refuse a metre the subject is not valid in."""
from fractions import Fraction
from pathlib import Path

import pytest
import yaml

from counterpoint.subject_search_melody import spell_melody
from counterpoint.subject_search_meterless import UnmeteredSubject
from subject_generator import subject_dcp_catalogue_cache, subject_dcp_flat_library
from subject_generator.subject_dcp_collect import SUBJECTS_VERSION, subjects_file
from subject_generator.subject_dcp_mapping import mapped_subjects, shared_subjects, valid_frames
from subject_generator.subject_dcp_sweep_records import CANDIDATE_DIR, SWEEP_RECORD

_Q = Fraction(1, 4)
_E = Fraction(1, 8)
_DOT = Fraction(3, 8)
# Three lines of one bar-and-a-half (3/2): valid in 6/8 x 2 and 12/8 x 1 / in 12/8 x 1 only / in 3/4 x 2 only.
_BOTH = (_E, _Q, _DOT, _DOT, _DOT)
_ONLY_12_8 = (_E, _DOT, _DOT, _Q, _DOT)
_ONLY_3_4 = (_DOT, _DOT, _E, _DOT, _Q)
_BOTH_FRAMES = [((6, 8), 2), ((12, 8), 1)]


def _line(durations: tuple[Fraction, ...]) -> UnmeteredSubject:
    levels = tuple((0, 2, 1, -1, 0, 2, 1)[i % 7] for i in range(len(durations)))
    return UnmeteredSubject(spell_melody(levels=levels, opening_degree=1, key="Am"), durations, "Am")


def check_a_line_is_valid_in_every_frame_it_fits() -> None:
    assert valid_frames(_BOTH) == _BOTH_FRAMES
    assert valid_frames(_ONLY_12_8) == [((12, 8), 1)]
    assert valid_frames(_ONLY_3_4) == [((3, 4), 2)]
    four_four = (_E,) * 4 + (Fraction(1, 2),)
    assert valid_frames(four_four) == [((4, 4), 1)]


def check_a_line_that_fills_no_whole_bar_is_valid_nowhere() -> None:
    assert valid_frames((_E,) * 5 + (Fraction(1, 4),)) == []


def check_each_frame_certifies_every_line_it_fits_whoever_picked_it() -> None:
    pool = (_line(_ONLY_12_8), _line(_BOTH))
    peers = tuple(_BOTH_FRAMES)
    # One line a frame: 12/8 picks only ONLY_12_8 on its own, 6/8 x 2 picks BOTH.
    assert [s.durations for s in mapped_subjects(pool, metre=(12, 8), bars=1, limit=1)] == [_ONLY_12_8]
    in_12_8 = shared_subjects(pool, metre=(12, 8), bars=1, peers=peers, limit=1, seen={})
    in_6_8 = shared_subjects(pool, metre=(6, 8), bars=2, peers=peers, limit=1, seen={})
    assert {s.durations for s in in_12_8} == {_ONLY_12_8, _BOTH}, "12/8 must also certify the line 6/8 picked"
    assert {s.durations for s in in_6_8} == {_BOTH}, "6/8 must not take a line that does not fit it"
    assert {s.metre for s in in_12_8} == {(12, 8)} and {s.metre for s in in_6_8} == {(6, 8)}


def check_no_line_is_certified_twice_in_one_frame() -> None:
    pool = (_line(_ONLY_12_8), _line(_BOTH))
    peers = tuple(_BOTH_FRAMES)
    seen: dict = {}
    first = shared_subjects(pool, metre=(12, 8), bars=1, peers=peers, limit=1, seen=seen)
    again = shared_subjects(pool, metre=(12, 8), bars=1, peers=peers, limit=1, seen=seen)
    assert len(first) == 2 and again == [], "a second unit offering the same lines must find them already taken"


def check_the_frames_agree_on_what_each_has_taken() -> None:
    """Each frame's order keeps its own `seen`; they must evolve identically so the picks never depend on who asks."""
    pool = (_line(_ONLY_12_8), _line(_BOTH))
    peers = tuple(_BOTH_FRAMES)
    a: dict = {}
    b: dict = {}
    shared_subjects(pool, metre=(12, 8), bars=1, peers=peers, limit=1, seen=a)
    shared_subjects(pool, metre=(6, 8), bars=2, peers=peers, limit=1, seen=b)
    assert a == b


def check_a_one_frame_sweep_takes_only_its_own_picks() -> None:
    pool = (_line(_ONLY_12_8), _line(_BOTH))
    got = shared_subjects(pool, metre=(12, 8), bars=1, peers=(((12, 8), 1),), limit=1, seen={})
    assert [s.durations for s in got] == [_ONLY_12_8]


def _receipt(frame_dir: Path, stem: str, *, audition: str, strettos: int = 0) -> None:
    """One certification: a receipt of one combination and the clean-audition claim beside it."""
    candidates = frame_dir / CANDIDATE_DIR
    candidates.mkdir(parents=True, exist_ok=True)
    row = {"home_mode": "minor", "subject_degrees": [1, 3, 2, 7, 1], "subject_durations": ["1/8"] * 5,
           "subject_pitch_levels": [0, 2, 1, -1, 0], "kopfmotiv_notes": 3, "fortspinnung_notes": 5,
           "cs_degrees": [5, 4, 3], "cs_durations": ["1/4"] * 3, "stretto_offsets": [1] * strettos}
    (candidates / f"{stem}.yaml").write_text(yaml.safe_dump({"combinations": [row]}), encoding="utf-8")
    (candidates / f"{stem}.audition").write_text(yaml.safe_dump({"general": audition}), encoding="utf-8")


def _frame(run: Path, name: str, metre: list[int], bars: int) -> Path:
    frame_dir = run / name
    frame_dir.mkdir(parents=True, exist_ok=True)
    record = {"frame": {"metre": metre, "bars": bars, "harmonic_rhythm": "bar", "invertible": True}}
    (frame_dir / SWEEP_RECORD).write_text(yaml.safe_dump(record), encoding="utf-8")
    return frame_dir


_STEM = "candidate_Am_d1_" + "ab" * 32


def _two_metre_run(root: Path) -> Path:
    run = root / "run"
    _receipt(_frame(run, "6-8_2bar_bar_2v", [6, 8], 2), _STEM, audition="A530001Z.mid")
    _receipt(_frame(run, "12-8_1bar_bar_2v", [12, 8], 1), _STEM, audition="A530101Y.mid", strettos=1)
    only = "candidate_Am_d1_" + "cd" * 32
    _receipt(_frame(run, "3-4_2bar_bar_2v", [3, 4], 2), only, audition="A530001X.mid")
    return run


def check_the_collector_keeps_one_id_with_a_record_per_metre(tmp_path: Path) -> None:
    content = subjects_file([_two_metre_run(tmp_path)])
    assert content["version"] == SUBJECTS_VERSION and content["subject_count"] == 1 + 1 == 2
    assert content["frame_count"] == 3
    shared = next(e for e in content["subjects"] if len(e["frames"]) == 2)
    assert [tuple(r["frame"]["metre"]) for r in shared["frames"]] == [(6, 8), (12, 8)]
    assert shared["id"][0] == "A" and len(shared["id"]) == 8, shared["id"]
    assert [r["devices"] for r in shared["frames"]] == [1, 1]
    assert [r["audition"][:7] for r in shared["frames"]] == ["A530001", "A530101"], "each metre keeps its own counts"


def check_a_later_run_replaces_the_same_line_in_the_same_frame_only(tmp_path: Path) -> None:
    first = _two_metre_run(tmp_path / "a")
    later = tmp_path / "b" / "run"
    _receipt(_frame(later, "6-8_2bar_bar_2v", [6, 8], 2), _STEM, audition="A530002W.mid")
    content = subjects_file([first, later])
    shared = next(e for e in content["subjects"] if len(e["frames"]) == 2)
    assert [r["audition"] for r in shared["frames"]] == ["A530002W.mid", "A530101Y.mid"]


def check_the_collector_refuses_two_certifications_that_disagree_on_the_line(tmp_path: Path) -> None:
    run = _two_metre_run(tmp_path)
    receipt = run / "12-8_1bar_bar_2v" / CANDIDATE_DIR / f"{_STEM}.yaml"
    data = yaml.safe_load(receipt.read_text(encoding="utf-8"))
    data["combinations"][0]["subject_pitch_levels"] = [0, 2, 1, -1, 1]
    receipt.write_text(yaml.safe_dump(data), encoding="utf-8")
    with pytest.raises(AssertionError, match="disagree"):
        subjects_file([run])


@pytest.fixture
def catalogue(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    path = tmp_path / "subjects.yaml"
    path.write_text(yaml.safe_dump(subjects_file([_two_metre_run(tmp_path)])), encoding="utf-8")
    monkeypatch.setattr(subject_dcp_flat_library, "_PATH", path)
    return path


def check_the_readers_yield_a_row_per_subject_and_metre(catalogue: Path) -> None:
    rows = subject_dcp_flat_library.flat_entries()
    assert len(rows) == 3
    shared = [r for r in rows if r["metres"] == ["6/8", "12/8"]]
    assert len(shared) == 2 and len({r["stem"] for r in shared}) == 1
    assert {r["frame"] for r in shared} == {"6-8_2bar_bar_2v", "12-8_1bar_bar_2v"}
    by_frame = {r["frame"]: r["values"] for r in shared}
    assert by_frame["6-8_2bar_bar_2v"][4] == 0 and by_frame["12-8_1bar_bar_2v"][4] == 1, "strettos are per metre"
    assert subject_dcp_flat_library.flat_manifest("3-4_2bar_bar_2v")["frame"]["metre"] == [3, 4]


def check_a_subject_in_several_metres_asks_for_the_metre(catalogue: Path) -> None:
    stem = next(r["stem"] for r in subject_dcp_flat_library.flat_entries() if len(r["metres"]) == 2)
    with pytest.raises(AssertionError, match="name the frame"):
        subject_dcp_flat_library.flat_subject(stem)
    name, frame, row = subject_dcp_flat_library.flat_subject(stem, "12-8_1bar_bar_2v")
    assert name == "12-8_1bar_bar_2v" and frame["metre"] == [12, 8] and row["stem"] == stem


def check_a_metre_the_subject_is_not_valid_in_is_refused_with_the_valid_ones(catalogue: Path) -> None:
    stem = next(r["stem"] for r in subject_dcp_flat_library.flat_entries() if len(r["metres"]) == 2)
    with pytest.raises(AssertionError, match="not valid for the frame 4-4_1bar_bar_2v.*6-8_2bar_bar_2v"):
        subject_dcp_flat_library.flat_subject(stem, "4-4_1bar_bar_2v")
    assert subject_dcp_flat_library.flat_subject("A0000000", "4-4_1bar_bar_2v") is None


def check_an_old_catalogue_is_refused_with_the_fix_named(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    path = tmp_path / "subjects.yaml"
    path.write_text(yaml.safe_dump({"version": 1, "subjects": []}), encoding="utf-8")
    monkeypatch.setattr(subject_dcp_flat_library, "_PATH", path)
    with pytest.raises(AssertionError, match="dcp_collect_subjects"):
        subject_dcp_flat_library.flat_entries()


def check_the_second_read_of_the_catalogue_takes_the_cache_not_the_yaml(catalogue: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    first = subject_dcp_flat_library.flat_entries()
    assert catalogue.with_name(catalogue.name + ".cache.json").is_file()
    subject_dcp_flat_library._indexed.cache_clear()
    subject_dcp_flat_library._rows.cache_clear()

    def refuse(*args: object, **kwargs: object) -> None:
        raise AssertionError("the YAML was parsed although a fresh cache exists")

    monkeypatch.setattr(subject_dcp_catalogue_cache, "read_yaml", refuse)
    assert subject_dcp_flat_library.flat_entries() == first


def check_a_changed_catalogue_is_reread_not_served_from_a_stale_cache(catalogue: Path) -> None:
    subject_dcp_flat_library.flat_entries()
    data = yaml.safe_load(catalogue.read_text(encoding="utf-8"))
    data["subjects"] = data["subjects"][:1]
    catalogue.write_text(yaml.safe_dump(data), encoding="utf-8")
    subject_dcp_flat_library._indexed.cache_clear()
    subject_dcp_flat_library._rows.cache_clear()
    assert len({r["stem"] for r in subject_dcp_flat_library.flat_entries()}) == 1


def check_a_corrupt_cache_is_rebuilt_from_the_yaml(catalogue: Path) -> None:
    subject_dcp_flat_library.flat_entries()
    cache = catalogue.with_name(catalogue.name + ".cache.json")
    cache.write_text('{"stamp": [1, 2], "da', encoding="utf-8")
    subject_dcp_flat_library._indexed.cache_clear()
    subject_dcp_flat_library._rows.cache_clear()
    assert len(subject_dcp_flat_library.flat_entries()) == 3
    assert "stamp" in cache.read_text(encoding="utf-8") and cache.read_text(encoding="utf-8").rstrip().endswith("}")
