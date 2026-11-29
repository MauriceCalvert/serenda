"""Coverage and failure-mode fixtures for the portable sample catalogue."""

from pathlib import Path
import sys

import pytest

from common.constants import _ROOT
from mix.reaper_host import load_reaper_host

sys.path.insert(0, str(_ROOT / "tools" / "composer"))
from preview_packs import PACKS, install_pack
from sample_archive import ArchiveSource, RemoteWaveArchive
from sample_region import preview_region


def check_pack_catalogue_covers_render_host() -> None:
    assert PACKS == load_reaper_host().fx_sources.keys()


def check_unregistered_pack_refuses_before_creating_assets() -> None:
    with pytest.raises(AssertionError, match="No sample source"):
        install_pack("../not-an-instrument")


def check_archive_refuses_changed_index(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    source = ArchiveSource("https://example.invalid/wave.zip", 10, 4, "bad", "index.bin")
    (tmp_path / "index.bin").write_bytes(b"stale")
    monkeypatch.setattr("sample_archive._range", lambda *_: b"changed")
    with pytest.raises(AssertionError, match="archive index changed"):
        RemoteWaveArchive(tmp_path, source)
    assert (tmp_path / "index.bin").read_bytes() == b"stale"


def check_preview_retains_region_mapping_and_converts_offsets(monkeypatch: pytest.MonkeyPatch) -> None:
    from types import SimpleNamespace
    monkeypatch.setattr("sample_region.soundfile.info", lambda _: SimpleNamespace(samplerate=48000))
    row = preview_region({"pitch_keycenter": "a4", "lokey": "68", "hikey": "71",
                          "volume": "-2.5", "tune": "8", "offset": "240",
                          "lovel": "66", "hivel": "99"}, {"file": "sample.wav"})
    assert row == {"file": "sample.wav", "pitch": 69, "low": 68, "high": 71, "db": -2.5,
                   "tune": 8, "offset": 0.005, "velocity_low": 66, "velocity_high": 99,
                   "cc1_default": 0, "cc1_gain_db": 0.0}   # the CC1 mix inputs a preview carries (eea67b65b)
