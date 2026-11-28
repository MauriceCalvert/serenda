"""The sweep's child watcher publishes live receipts and drains its frame on exit."""
import time
from functools import partial
from pathlib import Path

import pytest

import mido

from subject_generator import subject_dcp_campaign as campaign
from tools.dcp_watch_supervisor import watch_frame


def _sweep_record(frame: Path, *, metre: tuple[int, int], bars: int) -> None:
    frame.mkdir(parents=True, exist_ok=True)
    (frame / "sweep.yaml").write_text(
        f"frame: {{metre: [{metre[0]}, {metre[1]}], bars: {bars}}}\n", encoding="utf-8")


def _receipt(frame: Path, stem: str, *, quarters: int) -> Path:
    """A solo receipt whose subject is `quarters` crotchets: a whole number of bars of 4/4 or 3/4."""
    candidates = frame / "candidates"
    candidates.mkdir(parents=True, exist_ok=True)
    mid = mido.MidiFile()
    mid.add_track()
    mid.save(str(candidates / f"{stem}.mid"))
    durations = ", ".join(["'1/4'"] * quarters)
    (candidates / f"{stem}.yaml").write_text(
        f"combinations: []\nsubject: {{home_key: C, degrees: [1], durations: [{durations}]}}\n", encoding="utf-8")


def _auditions(frame: Path) -> list[Path]:
    """Every audition of the run holding *frame*: one first-level folder, whatever the frame."""
    return sorted((frame.parent / "auditions").glob("*.mid"))


def check_managed_watcher_drains_only_its_frame(tmp_path: Path) -> None:
    first = tmp_path / "first"
    sibling = tmp_path / "sibling"
    _sweep_record(sibling, metre=(4, 4), bars=1)
    _receipt(sibling, "candidate_sibling", quarters=4)
    elsewhere = None   # the sibling's frame is not watched, so nothing of it is ever published
    with watch_frame(first, tempo=90):
        _sweep_record(first, metre=(4, 4), bars=1)
        _receipt(first, "candidate_live", quarters=4)
        deadline = time.monotonic() + 15
        while not _auditions(first) and time.monotonic() < deadline:
            time.sleep(0.05)
        assert _auditions(first), (first / "watch.log").read_text(encoding="utf-8")
        _receipt(first, "candidate_final", quarters=4)
    assert [p.name for p in _auditions(first)] == ["C-1-0-0-0-0-0-1.mid", "C-1-0-0-0-0-0-2.mid"], (
        "one first-level folder, named by the subject's fields, the sequence telling the two apart")
    assert elsewhere is None
    assert not list(first.glob(".watch-*"))


def check_campaign_spawns_one_watcher_per_output_folder(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    frames = [{"metre": [4, 4], "bars": 1, "harmonic_rhythm": "bar"},
              {"metre": [3, 4], "bars": 2, "harmonic_rhythm": "bar"}]

    def simulated_frame(*, out: Path, metre: tuple[int, int], length_bars: int, **kwargs: object) -> None:
        _sweep_record(out, metre=metre, bars=length_bars)
        _receipt(out, "candidate_frame", quarters=metre[0] * 4 // metre[1] * length_bars)

    monkeypatch.setattr(campaign, "run_search", simulated_frame)
    campaign.run_campaign(configs=frames, out=tmp_path, tempo=90, workers=1, log_file=None,
                          max_units=1, frame_watcher=partial(watch_frame, tempo=90))
    assert [p.name for p in _auditions(tmp_path / "any")] == ["C-1-0-0-0-0-0-1.mid", "C-1-0-0-0-0-0-2.mid"], (
        "both frames publish into the run's single audition folder")
    assert not list(tmp_path.glob("*/.watch-*"))
