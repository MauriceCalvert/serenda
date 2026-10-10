"""tools/q1: the confirming-set instrument (compose a set in one tree, diff two composes, read the published).

Falsifiers first (E007): a malformed sets file is refused; `diff` reports a moved file and an unmatched one
and is blind to what a re-compose legitimately changes (a zip's member timestamps, the output root and
worker order in the logs); `published` reports a moved bundle; the brief projection carries the inputs a
published piece was composed from, the subject's library among them. Nothing is composed: `_run` is the
one subprocess seam and is replaced by a recorder.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import threading
import time
import zipfile
from pathlib import Path

import psutil
import pytest
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import q1_compose  # noqa: E402
import q1_diff  # noqa: E402
import q1_guard  # noqa: E402
import q1_sets  # noqa: E402


def check_the_committed_sets_load_and_hold_the_approved_and_published_sets() -> None:
    sets = q1_sets.load_sets()
    assert {"N2", "B", "C", "V", "CN", "CS", "G3D"} <= set(sets)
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
    ({"P": {"why": "w", "composes": [{"genre": "g", "seeds": [1], "subject": 42}]}}, q1_sets.SCHEMA, {}),  # not a stem
    ({"P": {"why": "w", "composes": [{"genre": "g", "seeds": [1], "affect": ""}]}}, q1_sets.SCHEMA, {}),   # empty
    ({"P": {"why": "w", "composes": [{"genre": "g", "seeds": [1], "subjects": "s"}]}}, q1_sets.SCHEMA, {}),  # typo
    ({"P": {"why": "w", "composes": [{"genre": "g", "seeds": [1], "idiom": ""}]}}, q1_sets.SCHEMA, {}),    # empty
    ({"P": {"why": "w", "composes": [{"genre": "g", "seeds": [1], "idioms": "c"}]}}, q1_sets.SCHEMA, {}),  # typo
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


def check_a_compose_with_a_subject_and_an_affect_passes_both(tmp_path: Path) -> None:
    """Set DA's shape (M3.0): a pinned DCP row and an affect reach the compose as `--subject` and `--affect`; a
    compose without them passes neither, and no key names the folder `drawn`."""
    item = {"genre": "duetto", "seeds": [37], "subject": "prize_C_42_09", "affect": "stolz"}
    sets = {"DA": {"why": "w", "composes": [item, {"genre": "g", "seeds": [1], "key": "C"}]}}
    q1_sets.load_sets(_sets_file(tmp_path, sets))
    job_a, job_b = q1_compose.jobs_of(tmp_path / "out", "DA", sets, performed=False, budget=8)
    with_pin, without = list(job_a.tail), list(job_b.tail)
    assert with_pin[with_pin.index("--subject") + 1] == "prize_C_42_09"
    assert with_pin[with_pin.index("--affect") + 1] == "stolz"
    assert "--subject" not in without and "--affect" not in without
    assert job_a.dest.name == "DA_duetto_drawn"


def check_a_compose_with_an_idiom_passes_it_and_names_its_folder_by_it(tmp_path: Path) -> None:
    """Set G3D's shape (scarlatti_grips design S8.1): a body the genre does not default to reaches the compose as
    `--idiom` and names the folder; a compose without one passes none, so two idioms of one key never share a
    folder."""
    item = {"genre": "g", "seeds": [1000, 1001], "key": "Dm", "idiom": "chordal"}
    sets = {"G3D": {"why": "w", "composes": [item, {"genre": "g", "seeds": [1000, 1001], "key": "Dm"}]}}
    q1_sets.load_sets(_sets_file(tmp_path, sets))
    job_a, job_b = sorted(q1_compose.jobs_of(tmp_path / "out", "G3D", sets, performed=False, budget=8),
                          key=lambda j: j.dest.name)
    with_idiom, without = list(job_b.tail), list(job_a.tail)
    assert with_idiom[with_idiom.index("--idiom") + 1] == "chordal" and "--idiom" not in without
    assert (job_a.dest.name, job_b.dest.name) == ("G3D_g_Dm", "G3D_g_chordal_Dm")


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
    assert [(j.dest.name, j.workers, j.rounds) for j in jobs] == [("P_b_drawn", 10, 3), ("P_c_drawn", 3, 1),
                                                                   ("P_a_drawn", 1, 1)]
    assert jobs[0].tail[jobs[0].tail.index("--workers") + 1] == "10"


def check_the_budget_never_lets_more_cores_run_than_it_holds() -> None:
    """Twenty jobs of 1-4 cores through a budget of 5: the cores taken at once never exceed 5, and every job ran."""
    budget, lock = q1_guard.Budget(5), threading.Lock()
    held, peak, done = [0], [0], []

    def job(n: int) -> None:
        with q1_guard.Slots(budget, n):
            with lock:
                held[0] += n
                peak[0] = max(peak[0], held[0])
            time.sleep(0.01)
            with lock:
                held[0] -= n
                done.append(n)

    threads = [threading.Thread(target=job, args=(1 + i % 4,)) for i in range(20)]
    for th in threads:
        th.start()
    for th in threads:
        th.join()
    assert peak[0] <= 5 and len(done) == 20 and held[0] == 0


def check_a_job_larger_than_the_budget_is_refused_not_left_waiting() -> None:
    with pytest.raises(AssertionError, match="can never run"):
        q1_guard.Budget(5).take(6)


def check_slots_are_given_back_when_the_run_raises() -> None:
    """Falsifiable against a bare take/give pair: a run that raises inside its slots (as a Popen refused for want of
    commit does) leaves the budget whole, so a job of the WHOLE budget still starts (within 5 s, never waiting)."""
    budget = q1_guard.Budget(3)
    with pytest.raises(OSError, match="1455"):
        with q1_guard.Slots(budget, 3):
            raise OSError("[WinError 1455] The paging file is too small for this operation to complete")
    started: list[bool] = []
    taker = threading.Thread(target=lambda: (budget.take(3), started.append(True)), daemon=True)
    taker.start()
    taker.join(5)
    assert started == [True]


def check_the_default_budget_is_the_hardwired_16() -> None:
    assert q1_compose.DEFAULT_BUDGET == 16


def _fake_tree(tmp_path: Path) -> Path:
    tree = tmp_path / "tree"
    (tree / ".venv" / "Scripts").mkdir(parents=True)
    (tree / ".venv" / "Scripts" / "python.exe").write_bytes(b"")
    return tree


_ONE = {"P": {"why": "w", "composes": [{"genre": "a", "seeds": [1]}]}}


def check_compose_runs_every_job_in_its_tree(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    tree = _fake_tree(tmp_path)
    ran: list[tuple[Path, str]] = []

    def record(python: Path, tr: Path, job: q1_compose.Job, budget: object, lock: object) -> q1_guard.Outcome:
        ran.append((tr, job.dest.name))
        return q1_guard.Outcome(job.dest, 0, "")

    monkeypatch.setattr(q1_compose, "_run", record)
    sets = {"P": {"why": "w", "composes": [{"genre": "a", "seeds": [1]}, {"genre": "b", "seeds": [1, 2]}]}}
    assert q1_compose.compose(tmp_path / "out", "P", tree, sets, budget=4) == 0
    assert sorted(ran) == [(tree, "P_a_drawn"), (tree, "P_b_drawn")]
    assert not (tmp_path / "out" / q1_diff.INVALID_MARKER).exists()


# --- the guard (2026-09-30: MemoryError starved a Q1 and one compose's pool hung it for 70 minutes) -------------------

def check_a_command_that_finishes_returns_its_code_and_output(tmp_path: Path) -> None:
    code, out, err, _ = q1_guard.run_watched(
        [sys.executable, "-c", "import sys; print('said'); sys.stderr.write('warned'); sys.exit(3)"], cwd=tmp_path,
        env={**os.environ}, deadline_s=60.0)
    assert (code, out.strip(), err) == (3, "said", "warned")


def check_the_output_reads_back_exactly_as_a_text_pipe_decodes_it(tmp_path: Path) -> None:
    """The compose logs Q1 compares must not move: a command writing CRLF, LF and a non-ASCII character reads back
    as `subprocess.run(capture_output=True, text=True)` decodes the same output."""
    cmd = [sys.executable, "-c", "import sys; sys.stdout.write('a\\r\\nb\\n\\u00e9\\n'); sys.stderr.write('x\\r\\ny')"]
    piped = subprocess.run(cmd, cwd=tmp_path, capture_output=True, text=True)
    _, out, err, _ = q1_guard.run_watched(cmd, cwd=tmp_path, env={**os.environ}, deadline_s=60.0)
    assert (out, err) == (piped.stdout, piped.stderr)


def _spawner(pid_file: Path, then: str) -> str:
    """A command that starts a child sleeping 120 s (a seed worker holding its compose's output), records the
    child's pid, then does *then*."""
    return ("import subprocess, sys, time\n"
            "child = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(120)'])\n"
            f"open(r'{pid_file}', 'w').write(str(child.pid))\n" + then)


def _gone(pid: int) -> bool:
    return not psutil.pid_exists(pid) or psutil.Process(pid).status() == psutil.STATUS_ZOMBIE


def check_a_hung_command_is_killed_with_every_process_under_it(tmp_path: Path) -> None:
    """Falsifiable against a watchdog that kills only the command: past the deadline the result is HUNG (None), it
    returns, and the child is gone."""
    pid_file: Path = tmp_path / "child.pid"
    code, _, _, seconds = q1_guard.run_watched([sys.executable, "-c", _spawner(pid_file, "time.sleep(120)\n")],
                                               cwd=tmp_path, env={**os.environ}, deadline_s=15.0)
    assert code is None and seconds < 60
    assert _gone(int(pid_file.read_text()))


def check_an_orphan_of_a_dead_command_neither_holds_the_run_nor_survives_it(tmp_path: Path) -> None:
    """Falsifiable against output on pipes (the orphan would hold them for 120 s) and against a tree-only kill (its
    parent is dead, out of `taskkill /T`'s reach): the command starts a child, lives long enough for the watchdog to
    record it (3 s, several polls), then exits 0 -- as a compose dies of the commit limit under its seed workers.
    The run returns at once with the command's own exit code, and the orphan is gone."""
    pid_file: Path = tmp_path / "child.pid"
    code, _, _, seconds = q1_guard.run_watched([sys.executable, "-c", _spawner(pid_file, "time.sleep(3)\n")],
                                               cwd=tmp_path, env={**os.environ}, deadline_s=60.0)
    assert code == 0 and seconds < 30
    assert _gone(int(pid_file.read_text()))


@pytest.mark.parametrize("code, log", [
    (None, ""),                                                     # HUNG
    (0xC000012D, ""),                                               # STATUS_COMMITMENT_LIMIT: no text at all
    (1, "seed 4 FAILED: MemoryError"),
    (1, "OSError: [WinError 1455] The paging file is too small for this operation to complete"),
    (1, "concurrent.futures.process.BrokenProcessPool: A process in the process pool was terminated abruptly"),
    (1, "RuntimeError: can't start new thread"),
])
def check_every_starvation_signature_makes_the_run_invalid(tmp_path: Path, code: int | None, log: str) -> None:
    assert q1_guard.starved(q1_guard.Outcome(tmp_path / "I_x", code, log)) is not None


@pytest.mark.parametrize("code, log", [
    (0, "wrote 9 pieces"),
    (1, "AssertionError: 64 draws of the inventions walk ... met none of the six conditions"),   # a refusal
])
def check_a_clean_run_or_a_refusal_is_a_compared_result(tmp_path: Path, code: int, log: str) -> None:
    assert q1_guard.starved(q1_guard.Outcome(tmp_path / "I_x", code, log)) is None


def check_the_invalid_reasons_name_each_starved_item(tmp_path: Path) -> None:
    ok, refused = q1_guard.Outcome(tmp_path / "A_ok", 0, ""), q1_guard.Outcome(tmp_path / "B_refused", 1, "Assert")
    starved, hung = q1_guard.Outcome(tmp_path / "C_starved", 1, "MemoryError"), q1_guard.Outcome(tmp_path / "D_hung", None, "")
    assert q1_guard.invalid_reasons([ok, refused]) == []
    assert [r.split(":")[0] for r in q1_guard.invalid_reasons([ok, refused, starved, hung])] == ["C_starved", "D_hung"]


def check_an_invalid_run_returns_1_and_marks_its_folder(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(q1_compose, "_run", lambda python, tr, job, budget, lock: q1_guard.Outcome(job.dest, 1, "MemoryError"))
    assert q1_compose.compose(tmp_path / "out", "P", _fake_tree(tmp_path), _ONE, budget=4) == 1
    assert "P_a_drawn: out of memory" in (tmp_path / "out" / q1_diff.INVALID_MARKER).read_text(encoding="utf-8")


def check_a_valid_run_clears_a_stale_marker(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    (tmp_path / "out").mkdir()
    (tmp_path / "out" / q1_diff.INVALID_MARKER).write_text("P_a_drawn: out of memory\n", encoding="utf-8")
    monkeypatch.setattr(q1_compose, "_run", lambda python, tr, job, budget, lock: q1_guard.Outcome(job.dest, 0, ""))
    assert q1_compose.compose(tmp_path / "out", "P", _fake_tree(tmp_path), _ONE, budget=4) == 0
    assert not (tmp_path / "out" / q1_diff.INVALID_MARKER).exists()


def check_a_run_that_raises_leaves_its_folder_marked(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Falsifiable against a marker written only at a finished invalid run: an exception mid-run leaves it."""
    def boom(python: Path, tr: Path, job: q1_compose.Job, budget: object, lock: object) -> q1_guard.Outcome:
        raise OSError("[WinError 1455] The paging file is too small")

    monkeypatch.setattr(q1_compose, "_run", boom)
    with pytest.raises(OSError):
        q1_compose.compose(tmp_path / "out", "P", _fake_tree(tmp_path), _ONE, budget=4)
    assert "INCOMPLETE" in (tmp_path / "out" / q1_diff.INVALID_MARKER).read_text(encoding="utf-8")


def check_an_invalid_run_is_never_diffed(tmp_path: Path) -> None:
    files = {"P_prelude_drawn/a.note": b"1,60\n"}
    before = _tree(tmp_path / "b", files)
    after = _tree(tmp_path / "a", {**files, q1_diff.INVALID_MARKER: b"P_prelude_drawn: out of memory\n"})
    with pytest.raises(AssertionError, match="INVALID"):
        q1_diff.diff(before, after)


def check_an_invalid_run_is_never_read_against_the_published(tmp_path: Path) -> None:
    out = _tree(tmp_path / "out", {q1_diff.INVALID_MARKER: b"B_003_x: HUNG\n"})
    with pytest.raises(AssertionError, match="INVALID"):
        q1_diff.published(out)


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


def check_a_moved_lines_sidecar_is_shown_as_text_and_a_one_sided_one_as_moved(tmp_path: Path,
                                                                             capsys: pytest.CaptureFixture) -> None:
    """A `.lines` (G3d design S7.1) is text: its moved rows are printed; one only one side wrote is reported."""
    before = _tree(tmp_path / "b", {"S/a.lines": b"offset,track,midi\n0,0,79",
                                    "S/c.lines": b"offset,track,midi\n0,0,77"})
    after = _tree(tmp_path / "a", {"S/a.lines": b"offset,track,midi\n0,0,81"})
    assert q1_diff.diff(before, after) == 1
    out = capsys.readouterr().out
    assert "DIFF: S" in out and "+0,0,81" in out and "BEFORE only: S" in out and "c.lines" in out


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
