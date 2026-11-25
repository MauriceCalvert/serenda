"""Prepare VPO SFZ mappings and only their referenced WAV members."""

import hashlib
from collections.abc import Callable
from io import BytesIO
from pathlib import Path, PurePosixPath
import posixpath
import re
from urllib.request import Request, urlopen
from zipfile import BadZipFile, ZipFile, ZipInfo
from zlib import crc32

from sample_archive import ArchiveSource, RemoteWaveArchive, atomic_asset, blob_id
from publisher.sfz_regions import sfz_regions, sfz_scope_blocks, sfz_uncommented
from sample_region import preview_region

_ROOT = "Virtual-Playing-Orchestra3/"
_SCRIPTS_URL = "https://virtualplaying.com/go/virtual-playing-orchestra-v3-3-performance-scripts/"
_SCRIPTS_SHA = "7543e64585ef28022bcf9759f127d12ee2d51a831f3bfba9fbb584a8bb993bfd"
_MAX_SCRIPTS = 1024 * 1024

_URL = "https://ia601403.us.archive.org/18/items/virtual-playing-orchestra-3-2-wave-files/Virtual-Playing-Orchestra3-2-wave-files.zip"
_SIZE = 616_114_842
_INDEX = 615_834_635
_INDEX_SHA = "c831f0d8f8a5efdb5548e414b7c40144abbd5a03a929b068f79693b18b13e4e8"
VPO_ARCHIVE = ArchiveSource(_URL, _SIZE, _INDEX, _INDEX_SHA, "vpo-wave-index.bin")

VPO = {
    "flute_concert": "Woodwinds/flute-SOLO-PERF-KS-C2.sfz",
    "oboe": "Woodwinds/oboe-SOLO-PERF-KS-C2.sfz",
    "bassoon": "Woodwinds/bassoon-SOLO-PERF-KS-C6.sfz",
    "horn_natural": "Brass/french-horn-SOLO-PERF-KS-C6.sfz",
    "trumpet": "Brass/trumpet-SOLO-PERF-KS-C2.sfz",
    "violin": "Strings/1st-violin-SOLO-PERF-KS-C2.sfz",
    "viola": "Strings/viola-SOLO-PERF-KS-C2.sfz",
    "viol_treble": "Strings/viola-SOLO-PERF-KS-C2.sfz",
    "viol_tenor": "Strings/cello-SOLO-PERF-KS-C6.sfz",
    "viol_bass": "Strings/cello-SOLO-PERF-KS-C6.sfz",
    "violone": "Strings/bass-SOLO-PERF-KS-C5.sfz",
}


def vpo_patch(cache: Path, stem: str) -> Path:
    return cache / "vpo" / VPO[stem]


def _scripts(cache: Path) -> bytes:
    path = cache / "vpo-performance.zip"
    old = path.read_bytes() if path.is_file() else b""
    if hashlib.sha256(old).hexdigest() == _SCRIPTS_SHA:
        return old
    request = Request(_SCRIPTS_URL, headers={"User-Agent":"curl/8.0", "Accept":"*/*"})
    with urlopen(request, timeout=15) as reply:
        data = reply.read(_MAX_SCRIPTS + 1)
    assert hashlib.sha256(data).hexdigest() == _SCRIPTS_SHA, "VPO performance scripts failed integrity verification."
    atomic_asset(path, data)
    return data


def _member(source: str, patch: str) -> str:
    normalized = source.replace(chr(92), "/")
    name = posixpath.normpath(posixpath.join(posixpath.dirname(patch), normalized))
    assert name.startswith("libs/") and PurePosixPath(name).suffix.lower() == ".wav", (
        f"Unexpected VPO sample reference {source!r} in {patch}.")
    return name


def _wav(archive: ZipFile, remote: RemoteWaveArchive, path: Path, info: ZipInfo, stop: int,
         report: Callable[[], None]) -> bytes:
    data = path.read_bytes() if path.is_file() else b""
    if len(data) == info.file_size and crc32(data) == info.CRC:
        return data
    report()
    remote.prefetch(info.header_offset, stop)
    data = archive.read(info)
    assert data[:4] == b"RIFF" and data[8:12] == b"WAVE", f"VPO archive member {info.filename} is not a WAV."
    atomic_asset(path, data)
    return data


def _preview_regions(regions: list[dict[str, str]], patch: str) -> list[dict[str, str]]:
    attacks = [row for row in regions if row.get("trigger", "attack") == "attack"]
    default = next((row["sw_default"] for row in attacks if "sw_default" in row), None)
    selected = [row for row in attacks if default is None or row.get("sw_last") in (None, default)]
    assert selected, f"No playable default VPO regions were found in {patch}."
    return selected


def performance_mapping(*, stem: str, text: str) -> str:
    """Use the same trumpet layer crossfades as the measured REAPER patch."""
    if stem != "trumpet":
        return text
    return re.sub(r"\b(xf(?:in|out)_locc1=)32(?=\s|$)", r"\g<1>64", text)


def build_vpo(cache: Path, stem: str, report: Callable[[str, bool], None]) -> list[dict]:
    patch = VPO[stem]
    try:  # lawcheck: L001 an archive failure needs a recoverable explanation at the Composer boundary
        if not (cache / "vpo-performance.zip").is_file():
            report("Downloading the VPO performance mappings.", True)
        with ZipFile(BytesIO(_scripts(cache))) as scripts:
            text = performance_mapping(stem=stem, text=scripts.read(_ROOT + patch).decode("utf-8-sig"))
        regions = sfz_regions(text)
        names = sorted({_member(row["sample"], patch) for row in regions})
        downloaded = {}
        if not (cache / VPO_ARCHIVE.index_name).is_file():
            report("Downloading the VPO archive index.", True)
        remote = RemoteWaveArchive(cache, VPO_ARCHIVE)
        with ZipFile(remote) as waves:
            offsets = sorted(info.header_offset for info in waves.infolist())
            stops = dict(zip(offsets, [*offsets[1:], VPO_ARCHIVE.index_start], strict=True))
            for index, member in enumerate(names, 1):
                path = cache / "vpo" / member
                info = waves.getinfo(_ROOT + member)
                data = _wav(waves, remote, path, info, stops[info.header_offset],
                            lambda: report(f"Downloading VPO {stem} sample {index} of {len(names)}.", True))
                downloaded[member] = {"file": str(path), "size": len(data), "blob": blob_id(data)}
    except (BadZipFile, KeyError, UnicodeError) as error:
        assert False, f"VPO could not prepare {stem}. Retry, or update Serenda if it keeps failing. ({error})"
    local = vpo_patch(cache, stem)
    encoded = text.encode("utf-8")
    if not local.is_file() or local.read_bytes() != encoded:
        report(f"Building the VPO {stem} pack.", True)
        atomic_asset(local, encoded)
    controls = {name: value for block in sfz_scope_blocks(sfz_uncommented(text))
                if block.header == "control" for name, value in block.opcodes}
    return [preview_region({**controls, **row}, downloaded[_member(row["sample"], patch)])
            for row in _preview_regions(regions, patch)]
