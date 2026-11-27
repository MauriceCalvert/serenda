"""The sweep's child watcher publishes live receipts and drains its frame on exit."""
import time
from functools import partial
from pathlib import Path

import pytest

import mido

from subject_generator import subject_dcp_campaign as campaign
from tools.dcp_watch_supervisor import watch_frame


def _receipt(frame: Path, stem: str) -> Path:
    candidates = frame / "candidates"
    candidates.mkdir(parents=True, exist_ok=True)
    mid = mido.MidiFile()
    mid.add_track()
    mid.save(str(candidates / f"{stem}.mid"))
    (candidates / f"{stem}.yaml").write_text("combinations: []\nsubject: {degrees: [1]}\n", encoding="utf-8")
    return frame / "auditions" / "clean" / "general" / f"{stem}.mid"


def check_managed_watcher_drains_only_its_frame(tmp_path: Path) -> None:
    first = tmp_path / "first"
    sibling = tmp_path / "sibling"
    sibling.mkdir()
    (sibling / "sweep.yaml").write_text("frame: {}\n", encoding="utf-8")
    elsewhere = _receipt(sibling, "candidate_sibling")
    with watch_frame(first, tempo=90):
        (first / "sweep.yaml").write_text("frame: {}\n", encoding="utf-8")
        live = _receipt(first, "candidate_live")
        deadline = time.monotonic() + 15
        while not live.is_file() and time.monotonic() < deadline:
            time.sleep(0.05)
        assert live.is_file(), (first / "watch.log").read_text(encoding="utf-8")
        final = _receipt(first, "candidate_final")
    assert final.is_file()
    assert not elsewhere.exists()
    assert not list(first.glob(".watch-*"))


def check_campaign_spawns_one_watcher_per_output_folder(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    frames = [{"metre": [2, 4], "bars": 1, "harmonic_rhythm": "bar"},
              {"metre": [3, 4], "bars": 2, "harmonic_rhythm": "bar"}]
    auditions: list[Path] = []

    def simulated_frame(*, out: Path, **kwargs: object) -> None:
        (out / "sweep.yaml").write_text("frame: {}\n", encoding="utf-8")
        auditions.append(_receipt(out, "candidate_frame"))

    monkeypatch.setattr(campaign, "run_search", simulated_frame)
    campaign.run_campaign(configs=frames, out=tmp_path, tempo=90, workers=1, log_file=None,
                          max_units=1, frame_watcher=partial(watch_frame, tempo=90))
    assert [p.parents[3].name for p in auditions] == [campaign.frame_name(cfg) for cfg in frames]
    assert all(p.is_file() for p in auditions)
    assert not list(tmp_path.glob("*/.watch-*"))
