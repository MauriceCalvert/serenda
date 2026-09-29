"""tools/q1: the confirming-set instrument (compose a set in one tree, diff two composes, read the published).

Falsifiers first (E007): a malformed sets file is refused; `diff` reports a moved file and an unmatched one
and is blind to what a re-compose legitimately changes (a zip's member timestamps, the output root and
worker order in the logs); `published` reports a moved bundle; the brief projection carries the inputs a
published piece was composed from, the subject's library among them. Nothing is composed: `_run` is the
one subprocess seam and is replaced by a recorder.
"""
from __future__ import annotations

import json
import sys
import threading
import time
import zipfile
from pathlib import Path

import pytest
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import q1_compose  # noqa: E402
import q1_diff  # noqa: E402
import q1_sets  # noqa: E402


def check_the_committed_sets_load_and_hold_the_approved_and_published_sets() -> None:
    sets = q1_sets.load_sets()
    assert {"N2", "B", "C", "V", "CN", "CS"} <= set(sets)
    assert sets["B"]["briefs"] == q1_sets.BRIEFS_PUBLISHED


def _sets_file(tmp: Path, sets: object, schema: str = q1_sets.SCHEMA, **extra: object) -> Path:
    path = tmp / "sets.yaml"
    path.write_text(yaml.safe_dump({"schema": schema, "sets": sets, **extra}), encoding="utf-8")
    return path


GOOD = {"why": "w", "composes": [{"genre": "g", "seeds": [1, 2]}]}


@pytest.mark.parametrize("sets, schema, extra", [
    ({"P": GOOD}, "q1_sets/0", {}),                                              # wrong schema
    ({"P": GOOD}, q1_sets.SCHEMA, {"extra": 1}),                                      # unknown top key
    ({}, q1_sets.SCHEMA, {}),                                                         # no sets
    ({"P": {"why": "w"}}, q1_sets.SCHEMA, {}),                                        # neither composes nor briefs
    ({"P": {**GOOD, "briefs": "published"}}, q1_sets.SCHEMA, {}),                     # both
    ({"P": {"why": "w", "briefs": "drafts"}}, q1_sets.SCHEMA, {}),                    # briefs other than published
    ({"P": {"why": "w", "composes": [{"genre": "g"}]}}, q1_sets.SCHEMA, {}),          # no seeds
    ({"P": {"why": "w", "composes": [{"genre": "g", "seeds": ["1"]}]}}, q1_sets.SCHEMA, {}),        # a seed not an int
    ({"P": {"why": "w", "composes": [{"genre": "g", "seeds": [1], "keys": "C"}]}}, q1_sets.SCHEMA, {}),  # a typo
    ({"P": {"why": "w", "composes": [{"genre": "g", "seeds": [1], "consort": ""}]}}, q1_sets.SCHEMA, {}),  # empty
    ({"P": {"why": "w", "composes": [{"genre": "g", "seeds": [1], "consort": 3}]}}, q1_sets.SCHEMA, {}),   # not a stem
])
def check_a_malformed_sets_file_is_refused(tmp_path: Path, sets: object, schema: str, extra: dict) -> None:
    with pytest.raises(AssertionError):
        q1_sets.load_sets(_sets_file(tmp_path, sets, schema, **extra))


def check_a_compose_with_a_consort_passes_it_and_names_its_folder_by_it(tmp_path: Path,
                                                                         monkeypatch: pytest.MonkeyPatch) -> None:
    """A consort no genre binds is composed through a genre with `--consort` (design S10.0, set CS)."""
    item = {"genre": "g", "seeds": [1], "key": "C", "consort": "recorder_duo"}
    sets = {"CS": {"why": "w", "composes": [item, {"genre": "g", "seeds": [1], "key": "C"}]}}
    q1_sets.load_sets(_sets_file(tmp_path, sets))
    job_a, job_b = q1_compose.jobs_of(tmp_path / "out", "CS", sets, performed=False, budget=8)
    (with_consort, dest_a), (without, dest_b) = (list(job_a.tail), job_a.dest), (list(job_b.tail), job_b.dest)
    assert with_consort[with_consort.index("--consort") + 1] == "recorder_duo" and "--consort" not in without
    assert dest_a.name == "CS_g_recorder_duo_C" and dest_b.name == "CS_g_C"


def check_an_unknown_set_name_is_refused(tmp_path: Path) -> None:
    with pytest.raises(AssertionError, match="no Q1 set"):
        q1_compose.jobs_of(tmp_path, "ZZ", {"P": GOOD}, performed=False, budget=8)


def check_a_tree_without_its_own_python_is_refused(tmp_path: Path) -> None:
    with pytest.raises(AssertionError, match="no .venv python"):
        q1_compose.compose(tmp_path / "out", "P", tmp_path, {"P": GOOD})


def check_two_items_writing_one_destination_are_refused(tmp_path: Path) -> None:
    """Concurrent items must never share a folder: the same item twice in a set is refused before anything runs."""
    item = {"genre": "g", "seeds": [1], "key": "C"}
    with pytest.raises(AssertionError, match="share a destination"):
        q1_compose.jobs_of(tmp_path, "P", {"P": {"why": "w", "composes": [item, item]}}, performed=False, budget=8)


def check_an_item_runs_its_seeds_at_once_up_to_the_budget_and_the_largest_goes_first(tmp_path: Path) -> None:
    sets = {"P": {"why": "w", "composes": [{"genre": "a", "seeds": [1]},
                                           {"genre": "b", "seeds": list(range(1, 26))},
                                           {"genre": "c", "seeds": [1, 2, 3]}]}}
    jobs = q1_compose.jobs_of(tmp_path, "P", sets, performed=False, budget=10)
    assert [(j.dest.name, j.workers) for j in jobs] == [("P_b_drawn", 10), ("P_c_drawn", 3), ("P_a_drawn", 1)]
    assert jobs[0].tail[jobs[0].tail.index("--workers") + 1] == "10"


def check_the_budget_never_lets_more_cores_run_than_it_holds() -> None:
    """Twenty jobs of 1-4 cores through a budget of 5: the cores taken at once never exceed 5, and every job ran."""
    budget, lock = q1_compose._Budget(5), threading.Lock()
    held, peak, done = [0], [0], []

    def job(n: int) -> None:
        budget.take(n)
        with lock:
            held[0] += n
            peak[0] = max(peak[0], held[0])
        time.sleep(0.01)
        with lock:
            held[0] -= n
            done.append(n)
        budget.give(n)

    threads = [threading.Thread(target=job, args=(1 + i % 4,)) for i in range(20)]
    for th in threads:
        th.start()
    for th in threads:
        th.join()
    assert peak[0] <= 5 and len(done) == 20 and held[0] == 0


def check_the_default_budget_is_the_hardwired_32() -> None:
    assert q1_compose.DEFAULT_BUDGET == 32


def check_compose_runs_every_job_in_its_tree(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    tree = tmp_path / "tree"
    (tree / ".venv" / "Scripts").mkdir(parents=True)
    (tree / ".venv" / "Scripts" / "python.exe").write_bytes(b"")
    ran: list[tuple[Path, str]] = []
    monkeypatch.setattr(q1_compose, "_run", lambda python, tr, job, budget, lock: ran.append((tr, job.dest.name)))
    sets = {"P": {"why": "w", "composes": [{"genre": "a", "seeds": [1]}, {"genre": "b", "seeds": [1, 2]}]}}
    q1_compose.compose(tmp_path / "out", "P", tree, sets, budget=4)
    assert sorted(ran) == [(tree, "P_a_drawn"), (tree, "P_b_drawn")]


# --- diff -----------------------------------------------------------------------------------------------------------

def _tree(root: Path, files: dict[str, bytes]) -> Path:
    for rel, data in files.items():
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_bytes(data)
    return root


def _mxl(path: Path, when: tuple[int, ...], score: str = "<score/>") -> bytes:
    with zipfile.ZipFile(path, "w") as z:
        z.writestr(zipfile.ZipInfo("score.xml", date_time=when), score)
    return path.read_bytes()


def check_identical_composes_diff_clean(tmp_path: Path) -> None:
    files = {"P_prelude_drawn/a.note": b"1,60\n", "P_prelude_drawn/a.mid": b"MThd"}
    assert q1_diff.diff(_tree(tmp_path / "b", files), _tree(tmp_path / "a", files)) == 0


def check_a_moved_note_and_an_unmatched_file_are_reported(tmp_path: Path, capsys: pytest.CaptureFixture) -> None:
    before = _tree(tmp_path / "b", {"S/a.note": b"1,60\n", "S/gone.mid": b"x"})
    after = _tree(tmp_path / "a", {"S/a.note": b"1,62\n"})
    assert q1_diff.diff(before, after) == 1
    out = capsys.readouterr().out
    assert "DIFF: S" in out and "BEFORE only" in out and "+1,62" in out


def check_a_zip_whose_members_are_equal_is_the_same_file(tmp_path: Path) -> None:
    (tmp_path / "b" / "S").mkdir(parents=True)
    (tmp_path / "a" / "S").mkdir(parents=True)
    _mxl(tmp_path / "b" / "S" / "x.mxl", (2026, 9, 28, 10, 0, 0))
    _mxl(tmp_path / "a" / "S" / "x.mxl", (2026, 9, 28, 11, 0, 0))
    assert (tmp_path / "b" / "S" / "x.mxl").read_bytes() != (tmp_path / "a" / "S" / "x.mxl").read_bytes()
    assert q1_diff.diff(tmp_path / "b", tmp_path / "a") == 0


def check_engravings_differing_only_in_their_compose_date_are_the_same(tmp_path: Path) -> None:
    b, a = tmp_path / "b", tmp_path / "a"
    _tree(b, {"S/x.ly": b'composer = "S 26/09/28"\nc4 d4\n'})
    _tree(a, {"S/x.ly": b'composer = "S 26/09/29"\nc4 d4\n'})
    (b / "S" / "x.mxl").write_bytes(_mxl(tmp_path / "b.mxl", (2026, 9, 28, 10, 0, 0), "<c>S 26/09/28</c><n>C</n>"))
    (a / "S" / "x.mxl").write_bytes(_mxl(tmp_path / "a.mxl", (2026, 9, 29, 10, 0, 0), "<c>S 26/09/29</c><n>C</n>"))
    assert q1_diff.diff(b, a) == 0


def check_an_engraving_that_differs_beyond_its_date_is_reported(tmp_path: Path) -> None:
    b = _tree(tmp_path / "b", {"S/x.ly": b'composer = "S 26/09/28"\nc4 d4\n'})
    a = _tree(tmp_path / "a", {"S/x.ly": b'composer = "S 26/09/29"\nc4 e4\n'})
    assert q1_diff.diff(b, a) == 1
    (b / "S" / "x.ly").unlink()
    (a / "S" / "x.ly").unlink()
    (b / "S" / "x.mxl").write_bytes(_mxl(tmp_path / "b.mxl", (2026, 9, 28, 10, 0, 0), "<c>S 26/09/28</c><n>C</n>"))
    (a / "S" / "x.mxl").write_bytes(_mxl(tmp_path / "a.mxl", (2026, 9, 29, 10, 0, 0), "<c>S 26/09/29</c><n>D</n>"))
    assert q1_diff.diff(b, a) == 1


def check_a_refusal_is_compared_by_its_message_not_its_traceback_frames(tmp_path: Path) -> None:
    b, a = tmp_path / "b", tmp_path / "a"
    frame = '  File "x.py", line {n}, in compose\n    run()\nAssertionError: {msg}\n'
    _tree(b, {"S/_compose_stderr.txt": ("Traceback (most recent call last):\n" + frame.format(n=299, msg="no subject")).encode()})
    _tree(a, {"S/_compose_stderr.txt": ("Traceback (most recent call last):\n" + frame.format(n=295, msg="no subject")).encode()})
    assert q1_diff.diff(b, a) == 0
    _tree(a, {"S/_compose_stderr.txt": ("Traceback (most recent call last):\n" + frame.format(n=295, msg="other")).encode()})
    assert q1_diff.diff(b, a) == 1


def check_logs_differing_only_in_root_and_worker_order_are_the_same(tmp_path: Path) -> None:
    b, a = tmp_path / "b", tmp_path / "a"
    _tree(b, {"S/_compose_stdout.txt": f"x {b.resolve()}\ny 3 bars, 0 error(s)\n".encode()})
    _tree(a, {"S/_compose_stdout.txt": f"y 3 bars, 0 error(s)\nx {a.resolve()}\n".encode()})
    assert q1_diff.diff(b, a) == 0
    _tree(a, {"S/_compose_stdout.txt": f"y 3 bars, 1 error(s)\nx {a.resolve()}\n".encode()})
    assert q1_diff.diff(b, a) == 1


# --- published bundles ------------------------------------------------------------------------------------------------

BRIEF = ("genre: g\nhome_key: Dm\nseed: 1000\nschedule_bars: null\naffect: Freude\nconsort: harpsichord\n"
         "subject_stem: import_x_00\nsubject_library: imported\nrealizer: legacy\nmetre: [3, 4]\ntitle: t\n")


def _bundle(root: Path, name: str, note: bytes) -> Path:
    return _tree(root / name, {f"{name}.human.mid": b"MThd", f"{name}.brief": BRIEF.encode(), f"{name}.note": note}) \
        .parent


def check_published_reports_a_bundle_whose_notes_moved(tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
                                                         capsys: pytest.CaptureFixture) -> None:
    monkeypatch.setattr(q1_diff, "PUBLISH_DIR", _bundle(tmp_path / "publish", "003_x", b"1,60\n"))
    out = _tree(tmp_path / "out", {"B_003_x/g_Dm_1000.note": b"1,60\n"})
    assert q1_diff.published(out) == 0
    (out / "B_003_x" / "g_Dm_1000.note").write_bytes(b"1,61\n")
    assert q1_diff.published(out) == 1 and any(l.split()[:2] == ["MOVES", "003_x"] for l in capsys.readouterr().out.splitlines())


def check_published_reports_a_bundle_the_tree_refused_to_compose(tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
                                                                  capsys: pytest.CaptureFixture) -> None:
    monkeypatch.setattr(q1_diff, "PUBLISH_DIR", _bundle(tmp_path / "publish", "003_x", b""))
    out = _tree(tmp_path / "out", {"B_003_x/_compose_stderr.txt": b"no committed DCP subjects"})
    assert q1_diff.published(out) == 1 and "REFUSED" in capsys.readouterr().out


def check_published_refuses_a_bundle_that_was_not_composed(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(q1_diff, "PUBLISH_DIR", _bundle(tmp_path / "publish", "003_x", b"1,60\n"))
    with pytest.raises(AssertionError, match="compose set B there first"):
        q1_diff.published(_tree(tmp_path / "out", {"B_other/x.note": b""}))


def check_the_performed_pass_is_the_only_compose_without_mechanical(tmp_path: Path,
                                                                    monkeypatch: pytest.MonkeyPatch) -> None:
    """A mechanical compose writes no `.human.mid`, so only the performed pass measures the mix (design S10.0)."""
    (mechanical_job,) = q1_compose.jobs_of(tmp_path / "m", "P", {"P": GOOD}, performed=False, budget=8)
    (performed_job,) = q1_compose.jobs_of(tmp_path / "h", "P", {"P": GOOD}, performed=True, budget=8)
    mechanical, performed = list(mechanical_job.tail), list(performed_job.tail)
    assert mechanical[-1] == "--mechanical" and "--mechanical" not in performed
    assert mechanical[:-1] == performed


def check_a_bundle_composes_from_its_own_brief_with_its_library(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(q1_compose, "PUBLISH_DIR", _bundle(tmp_path / "publish", "003_x", b"1,60\n"))
    (job,) = q1_compose.jobs_of(tmp_path / "out", "B", {"B": {"why": "w", "briefs": "published"}}, performed=False, budget=8)
    tail, dest = list(job.tail), job.dest
    assert dest.name == "B_003_x" and job.workers == 1
    assert tail[0] == str(dest / q1_compose.BRIEF_INPUT) and tail[1:3] == ["--seed", "1000"] and "--bars" not in tail
    projected = json.loads((dest / q1_compose.BRIEF_INPUT).read_text(encoding="utf-8"))
    assert projected["subject_library"] == "imported" and projected["metre"] == [3, 4]
    assert "seed" not in projected and "schedule_bars" not in projected
