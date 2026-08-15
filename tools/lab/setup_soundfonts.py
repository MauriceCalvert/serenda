"""Fetch a free, redistributable soundfont for the Serenda lab's HQ render.

The lab's optional FluidSynth render (``lab_core.render_wav``) needs at
least one ``*.sf2`` in the FluidSynth folder. That folder is gitignored
and ships no soundfonts: banks are large and frequently
non-redistributable, so a fresh public clone has none and the lab simply
falls back to the browser synth (``lab_core.fluidsynth_available`` ->
``False``).

This installs one of a few free, redistributable banks into that folder
so HQ render works. Each download (a bare ``.sf2`` or a ``.zip``) is
verified against a pinned size and SHA-256, then -- if zipped -- its
per-member CRCs are checked and the largest ``.sf2`` extracted; the
result is confirmed to be a real SoundFont (RIFF/sfbk header) and
installed atomically. It does NOT install the FluidSynth binary itself.

    python tools/lab/setup_soundfonts.py                 # default: Harpsichord_Zell
    python tools/lab/setup_soundfonts.py --source FluidR3_GM
    python tools/lab/setup_soundfonts.py --source GeneralUser_GS

The default is ``Harpsichord_Zell`` because the pipeline composes for
harpsichord, so it is the timbre HQ render should reach for. It is large
(~420 MB); ``GeneralUser_GS`` (~28 MB) is the light general-purpose
alternative and ``FluidR3_GM`` (~144 MB) the fuller GM bank. See SOURCES
below for the exact sizes and licences.

Idempotent: skips the download when the target ``*.sf2`` already exists.
Stdlib only. The FluidSynth folder is resolved exactly as the lab
resolves it: ``$SERENDA_FLUIDSYNTH_DIR`` if set, else ``<repo>/fluidsynth``
(``--dir`` overrides both).

The pinned checksum is fail-closed: a mismatch refuses to install and
prints both digests, so corruption or a silently changed upstream is
loud, never silently accepted. If upstream legitimately changes, update
``sha256``/``size`` in the registry below.
"""

from __future__ import annotations

import argparse
import hashlib
import io
import os
import sys
import urllib.request
import zipfile
from dataclasses import dataclass
from pathlib import Path

# Resolution mirrors lab_core.py (FLUIDSYNTH_DIR); the env var name MUST
# stay in sync with it.
ENV_FLUIDSYNTH_DIR: str = "SERENDA_FLUIDSYNTH_DIR"
ROOT: Path = Path(__file__).resolve().parents[2]
DEFAULT_FLUIDSYNTH_DIR: Path = ROOT / "fluidsynth"

CHUNK_BYTES: int = 1 << 16
NETWORK_TIMEOUT_S: int = 60
USER_AGENT: str = "serenda-setup-soundfonts/1.0"

# A SoundFont 2 file is a RIFF container whose form type is "sfbk":
# bytes 0..3 == b"RIFF", bytes 8..11 == b"sfbk".
SF2_HEADER_LEN: int = 12


@dataclass(frozen=True)
class SoundfontSource:
    """A pinned, redistributable soundfont download.

    ``name`` is the installed stem (the file becomes ``<name>.sf2`` and is
    offered in the lab by that stem). ``sha256``/``size`` pin the
    downloaded file, which may be a bare ``.sf2`` or a ``.zip`` containing
    one; the RIFF/sfbk check (and, for zips, per-member CRCs) guard the
    bytes that actually get installed.
    """

    name: str
    url: str
    sha256: str
    size: int
    license: str


# Default: the pipeline composes for harpsichord, so the harpsichord bank
# is the timbre HQ render should default to. It is large (~420 MB).
HARPSICHORD_ZELL: SoundfontSource = SoundfontSource(
    name="Harpsichord_Zell",
    url="https://www.musical-artifacts.com/artifacts/728/Harpsichord_Zell.sf2",
    sha256="14570532fd5fa8ee9b7c4534c3f78b5115f9066461a8e410faadbe1272a4924f",
    size=440707062,
    license="Christian Zell 1737 harpsichord, equal temperament "
            "(musical-artifacts.com/artifacts/728) -- free download",
)

GENERALUSER_GS: SoundfontSource = SoundfontSource(
    name="GeneralUser_GS",
    url="https://dl.dropbox.com/s/4x27l49kxcwamp5/GeneralUser_GS_1.471.zip",
    sha256="4203835164766f428c4926c097c9ea58dae431c7fb8f9dbe277b92d80da45ec2",
    size=28373045,
    license="GeneralUser GS 1.471 (S. Christian Collins) -- free use and redistribution",
)

FLUIDR3_GM: SoundfontSource = SoundfontSource(
    name="FluidR3_GM",
    url="https://archive.org/download/fluidr3-gm-gs/FluidR3_GM_GS.sf2",
    sha256="545b2833936f15f04df5f0c5c4096b3ba6ced46ec7031f61991cae46f8681986",
    size=151001312,
    license="FluidR3 GM+GS (Frank Wen) -- MIT-style; free use and redistribution",
)

SOURCES: dict[str, SoundfontSource] = {
    source.name: source
    for source in (HARPSICHORD_ZELL, GENERALUSER_GS, FLUIDR3_GM)
}
DEFAULT_SOURCE: str = HARPSICHORD_ZELL.name


def is_sf2(data: bytes) -> bool:
    """True when ``data`` begins with a SoundFont 2 (RIFF/sfbk) header."""
    if len(data) < SF2_HEADER_LEN:
        return False
    return data[0:4] == b"RIFF" and data[8:12] == b"sfbk"


def is_zip(data: bytes) -> bool:
    """True when ``data`` begins with a Zip local-file or empty-archive signature."""
    return data[:4] in (b"PK\x03\x04", b"PK\x05\x06")


def looks_like_sf2_file(path: Path) -> bool:
    """True when ``path`` exists and its first bytes are a SoundFont header."""
    if not path.exists():
        return False
    with path.open("rb") as handle:
        return is_sf2(handle.read(SF2_HEADER_LEN))


def resolve_fluidsynth_dir(override: str = "") -> Path:
    """The FluidSynth folder: ``--dir`` > ``$SERENDA_FLUIDSYNTH_DIR`` > default."""
    if override:
        return Path(override)
    env: str = os.environ.get(ENV_FLUIDSYNTH_DIR, "")
    if env:
        return Path(env)
    return DEFAULT_FLUIDSYNTH_DIR


def verify_download(data: bytes, expected_size: int, expected_sha256: str) -> None:
    """Assert the downloaded archive matches its pinned size and SHA-256."""
    assert len(data) == expected_size, (
        f"Downloaded {len(data)} bytes, expected {expected_size}: the "
        f"transfer was truncated or upstream changed. Retry; if upstream "
        f"genuinely changed, update size in this script's registry."
    )
    digest: str = hashlib.sha256(data).hexdigest()
    assert digest == expected_sha256, (
        f"SHA-256 mismatch -- refusing to install.\n"
        f"  got      {digest}\n  expected {expected_sha256}\n"
        f"This is corruption or tampering. If upstream legitimately "
        f"changed, update SHA256 in this script; otherwise discard."
    )


def sf2_from_download(data: bytes) -> bytes:
    """Return the SoundFont bytes from a verified download.

    Accepts either a bare ``.sf2`` (returned as-is) or a ``.zip`` (largest
    ``.sf2`` member extracted). ``data`` must already have passed
    ``verify_download``.
    """
    if is_sf2(data):
        return data
    assert is_zip(data), (
        "Download is neither a SoundFont (RIFF/sfbk) nor a Zip archive; the "
        "source served something unexpected -- an HTML error page or a "
        "format change. Check the URL in the registry."
    )
    return extract_largest_sf2(data)


def extract_largest_sf2(zip_bytes: bytes) -> bytes:
    """Return the largest ``.sf2`` member of the archive, CRC- and header-checked.

    ``zip_bytes`` must already have passed ``verify_download``.
    """
    with zipfile.ZipFile(io.BytesIO(zip_bytes)) as archive:
        corrupt: str | None = archive.testzip()
        assert corrupt is None, (
            f"Archive CRC check failed for member {corrupt!r}; the download "
            f"is corrupt despite matching length -- retry."
        )
        members: list[zipfile.ZipInfo] = [
            info for info in archive.infolist()
            if not info.is_dir() and info.filename.lower().endswith(".sf2")
        ]
        assert members, (
            "No .sf2 member in the downloaded archive; the upstream layout "
            "changed -- update extract_largest_sf2 / the registry."
        )
        largest: zipfile.ZipInfo = max(members, key=lambda info: info.file_size)
        data: bytes = archive.read(largest)
    assert is_sf2(data), (
        f"Archive member {largest.filename!r} lacks a RIFF/sfbk header; it is "
        f"not a SoundFont."
    )
    return data


def install_sf2_bytes(data: bytes, dest: Path) -> None:
    """Write ``data`` to ``dest`` atomically; refuse anything that is not a .sf2."""
    assert is_sf2(data), "Refusing to install: data is not a SoundFont (no RIFF/sfbk)."
    dest.parent.mkdir(parents=True, exist_ok=True)
    temp: Path = dest.with_name(dest.name + ".part")
    temp.write_bytes(data)
    os.replace(temp, dest)


def _print_progress(received: int, total: int) -> None:
    pct: float = 100.0 * received / total
    sys.stderr.write(f"\r  {received / 1048576:6.1f} / {total / 1048576:.1f} MB ({pct:5.1f}%)")
    sys.stderr.flush()


def download_bytes(url: str, expected_size: int) -> bytes:
    """Download ``url`` into memory, streaming with a progress meter."""
    request: urllib.request.Request = urllib.request.Request(
        url, headers={"User-Agent": USER_AGENT},
    )
    buffer: io.BytesIO = io.BytesIO()
    received: int = 0
    with urllib.request.urlopen(request, timeout=NETWORK_TIMEOUT_S) as response:
        assert response.status == 200, f"Download failed: HTTP {response.status} for {url}"
        while True:
            chunk: bytes = response.read(CHUNK_BYTES)
            if not chunk:
                break
            buffer.write(chunk)
            received += len(chunk)
            _print_progress(received, expected_size)
    sys.stderr.write("\n")
    return buffer.getvalue()


def install(source: SoundfontSource, target_dir: Path, force: bool) -> Path:
    """Download, verify, extract and install ``source`` into ``target_dir``."""
    dest: Path = target_dir / f"{source.name}.sf2"
    if looks_like_sf2_file(dest) and not force:
        print(f"Already installed: {dest} (use --force to reinstall)")
        return dest
    print(f"Downloading {source.name} -- {source.license}\n  {source.url}")
    data: bytes = download_bytes(source.url, source.size)
    verify_download(data, source.size, source.sha256)
    sf2_bytes: bytes = sf2_from_download(data)
    install_sf2_bytes(sf2_bytes, dest)
    print(f"Installed {len(sf2_bytes) / 1048576:.1f} MB -> {dest}")
    print("HQ render is now available in the lab (restart serve.py if running).")
    return dest


def main(argv: list[str] | None = None) -> int:
    parser: argparse.ArgumentParser = argparse.ArgumentParser(
        description="Install a free soundfont for the S\u00e9renda lab's HQ render.",
    )
    parser.add_argument(
        "--source", default=DEFAULT_SOURCE, choices=sorted(SOURCES),
        help="which pinned soundfont to install",
    )
    parser.add_argument(
        "--dir", default="",
        help="install into this folder (overrides $SERENDA_FLUIDSYNTH_DIR)",
    )
    parser.add_argument(
        "--force", action="store_true",
        help="re-download even if the target .sf2 already exists",
    )
    args: argparse.Namespace = parser.parse_args(argv)
    install(
        source=SOURCES[args.source],
        target_dir=resolve_fluidsynth_dir(args.dir),
        force=args.force,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
