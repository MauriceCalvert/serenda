"""Checks for tools/lab/setup_soundfonts.py.

Network-free: every check drives the pure verification/extraction/install
logic with in-memory fixtures. Each validator ships with the inputs it
must REJECT (truncated download, wrong checksum, non-SoundFont member,
empty archive) so the asserts are falsifiable.
"""

from __future__ import annotations

import hashlib
import io
import sys
import zipfile
from pathlib import Path

import pytest

_ROOT: Path = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_ROOT / "tools" / "lab"))

import setup_soundfonts as ss  # noqa: E402


def _sf2_blob(size: int = 64) -> bytes:
    """A minimal byte string with a valid RIFF/sfbk SoundFont header."""
    head: bytes = b"RIFF" + b"\x00\x00\x00\x00" + b"sfbk"
    assert size >= len(head)
    return head + b"\x00" * (size - len(head))


def _zip_with(members: dict[str, bytes]) -> bytes:
    buffer: io.BytesIO = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        for name, data in members.items():
            archive.writestr(name, data)
    return buffer.getvalue()


# ---- is_sf2 ---------------------------------------------------------------

def check_is_sf2_accepts_valid_header() -> None:
    assert ss.is_sf2(_sf2_blob())


def check_is_sf2_rejects_non_riff() -> None:
    assert not ss.is_sf2(b"PK\x03\x04" + b"\x00" * 32)


def check_is_sf2_rejects_riff_without_sfbk() -> None:
    # RIFF/WAVE is a valid RIFF but not a SoundFont.
    assert not ss.is_sf2(b"RIFF" + b"\x00\x00\x00\x00" + b"WAVE")


def check_is_sf2_rejects_too_short() -> None:
    assert not ss.is_sf2(b"RIFF")


# ---- verify_download ------------------------------------------------------

def check_verify_download_accepts_matching() -> None:
    data: bytes = b"the official archive bytes"
    ss.verify_download(data, len(data), hashlib.sha256(data).hexdigest())


def check_verify_download_rejects_wrong_size() -> None:
    data: bytes = b"truncated"
    with pytest.raises(AssertionError):
        ss.verify_download(data, len(data) + 1, hashlib.sha256(data).hexdigest())


def check_verify_download_rejects_wrong_hash() -> None:
    data: bytes = b"tampered"
    with pytest.raises(AssertionError):
        ss.verify_download(data, len(data), "0" * 64)


# ---- extract_largest_sf2 --------------------------------------------------

def check_extract_returns_largest_sf2() -> None:
    small: bytes = _sf2_blob(64)
    big: bytes = _sf2_blob(256)
    zip_bytes: bytes = _zip_with({
        "docs/README.txt": b"license text",
        "small.sf2": small,
        "GeneralUser GS 1.471/GeneralUser GS v1.471.sf2": big,
    })
    assert ss.extract_largest_sf2(zip_bytes) == big


def check_extract_rejects_archive_without_sf2() -> None:
    zip_bytes: bytes = _zip_with({"README.txt": b"no soundfont here"})
    with pytest.raises(AssertionError):
        ss.extract_largest_sf2(zip_bytes)


def check_extract_rejects_sf2_member_without_header() -> None:
    # A member named .sf2 whose contents are not a SoundFont.
    zip_bytes: bytes = _zip_with({"fake.sf2": b"this is not a soundfont"})
    with pytest.raises(AssertionError):
        ss.extract_largest_sf2(zip_bytes)


# ---- is_zip / sf2_from_download ------------------------------------------

def check_is_zip_accepts_zip_signature() -> None:
    assert ss.is_zip(_zip_with({"a.txt": b"x"}))


def check_is_zip_rejects_sf2() -> None:
    assert not ss.is_zip(_sf2_blob())


def check_sf2_from_download_passes_bare_sf2() -> None:
    blob: bytes = _sf2_blob(128)
    assert ss.sf2_from_download(blob) is blob


def check_sf2_from_download_extracts_zip() -> None:
    sf2: bytes = _sf2_blob(200)
    zip_bytes: bytes = _zip_with({"docs.txt": b"x", "bank.sf2": sf2})
    assert ss.sf2_from_download(zip_bytes) == sf2


def check_sf2_from_download_rejects_html() -> None:
    with pytest.raises(AssertionError):
        ss.sf2_from_download(b"<html>404 Not Found</html>")


# ---- source registry ------------------------------------------------------

def check_registry_is_wellformed() -> None:
    assert ss.SOURCES, "registry is empty"
    for name, source in ss.SOURCES.items():
        assert source.name == name, f"key/name mismatch for {name!r}"
        assert source.url.startswith("https://"), f"{name}: non-https url"
        assert len(source.sha256) == 64, f"{name}: sha256 not 64 hex chars"
        assert set(source.sha256) <= set("0123456789abcdef"), f"{name}: bad sha256"
        assert source.size > 0, f"{name}: non-positive size"
        assert source.license, f"{name}: missing licence"


def check_default_source_is_harpsichord() -> None:
    assert ss.DEFAULT_SOURCE == "Harpsichord_Zell"
    assert ss.DEFAULT_SOURCE in ss.SOURCES


# ---- install_sf2_bytes ----------------------------------------------------

def check_install_writes_file(tmp_path: Path) -> None:
    dest: Path = tmp_path / "nested" / "GeneralUser_GS.sf2"
    blob: bytes = _sf2_blob(128)
    ss.install_sf2_bytes(blob, dest)
    assert dest.read_bytes() == blob
    assert not dest.with_name(dest.name + ".part").exists()


def check_install_refuses_non_sf2(tmp_path: Path) -> None:
    dest: Path = tmp_path / "GeneralUser_GS.sf2"
    with pytest.raises(AssertionError):
        ss.install_sf2_bytes(b"not a soundfont", dest)
    assert not dest.exists()


# ---- resolve_fluidsynth_dir ----------------------------------------------

def check_resolve_prefers_override(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv(ss.ENV_FLUIDSYNTH_DIR, "/from/env")
    assert ss.resolve_fluidsynth_dir("/from/cli") == Path("/from/cli")


def check_resolve_uses_env_when_no_override(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv(ss.ENV_FLUIDSYNTH_DIR, "/from/env")
    assert ss.resolve_fluidsynth_dir("") == Path("/from/env")


def check_resolve_falls_back_to_default(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv(ss.ENV_FLUIDSYNTH_DIR, raising=False)
    assert ss.resolve_fluidsynth_dir("") == ss.DEFAULT_FLUIDSYNTH_DIR


# ---- looks_like_sf2_file --------------------------------------------------

def check_looks_like_sf2_file(tmp_path: Path) -> None:
    good: Path = tmp_path / "good.sf2"
    good.write_bytes(_sf2_blob(128))
    bad: Path = tmp_path / "bad.sf2"
    bad.write_bytes(b"nope")
    assert ss.looks_like_sf2_file(good)
    assert not ss.looks_like_sf2_file(bad)
    assert not ss.looks_like_sf2_file(tmp_path / "missing.sf2")
