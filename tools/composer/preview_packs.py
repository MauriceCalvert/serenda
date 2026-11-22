"""Download pinned preview recordings into a local, content-verified cache."""

import errno
import hashlib
import json
import os
from pathlib import Path
from http.client import HTTPException
from threading import Lock
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import urlopen

from composer_inputs import ROOT
from preview_organ_catalogue import organ_catalogue, organ_source
from preview_pack_sfz import build_sfz

PACKS = json.loads(Path(__file__).with_name("preview_packs.json").read_text(encoding="utf-8"))
PACKS["organ"] = organ_source()
CACHE = ROOT / "render_samples"
LOCKS = {key: Lock() for key in PACKS}
DOWNLOAD_TIMEOUT = 12
PROGRESS: dict[str, dict[str, object]] = {}


def pack_key(stem: object) -> str:
    assert isinstance(stem, str), "Choose a valid instrument."
    return "organ" if stem == "organ_two_manual" else stem


def progress_for(stem: str) -> dict:
    return PROGRESS.get(pack_key(stem), {})


def _verified(body: bytes, sample: dict) -> bool:
    header = f"blob {len(body)}\0".encode("ascii")
    return (len(body) == sample["size"] and body[:4] == b"RIFF" and body[8:12] == b"WAVE"
            and hashlib.sha1(header + body).hexdigest() == sample["blob"])


def _cache_path(sample: dict) -> Path:
    return CACHE / (sample["blob"] + ".wav")


def _download(pack: dict, sample: dict) -> None:
    path = _cache_path(sample)
    if path.is_file() and _verified(path.read_bytes(), sample):
        return
    relative = quote(sample["path"], safe="/")
    url = f"https://raw.githubusercontent.com/sgossner/{pack['repo']}/{pack['revision']}/{relative}"
    with urlopen(url, timeout=DOWNLOAD_TIMEOUT) as reply:
        body = reply.read(sample["size"] + 1)
    assert _verified(body, sample), (
        f"{pack['label']} sample failed verification. Retry the download. If it keeps failing, update S\u00e9renda.")
    pending = path.with_suffix(f".{os.getpid()}.part")
    try:  # lawcheck: L001 discard a partial download if writing or moving the cache entry fails
        pending.write_bytes(body)
        pending.replace(path)
    finally:
        pending.unlink(missing_ok=True)


def _prepare(key: str, pack: dict) -> list[dict]:
    def report(message: str, active: bool = True) -> None:
        PROGRESS[key] = {"text":message, "active":active}

    CACHE.mkdir(parents=True, exist_ok=True)
    rows = pack.get("samples")
    if rows is None:
        rows = organ_catalogue(CACHE, DOWNLOAD_TIMEOUT, report)
    for index, sample in enumerate(rows, 1):
        path = _cache_path(sample)
        if not path.is_file() or not _verified(path.read_bytes(), sample):
            report(f"Downloading {pack['label']} sample {index} of {len(rows)}\u2026")
            _download(pack, sample)
    if PROGRESS[key].get("active") or not (CACHE / f"serenda-{key}.sfz").is_file():
        report(f"Building the {pack['label']} pack\u2026")
    build_sfz(CACHE, key, rows)
    SAMPLES.update({row["blob"]: row for row in rows})
    report(f"{pack['label']} samples ready", False)
    return rows


def install_pack(stem: object) -> list[dict]:
    key = pack_key(stem)
    assert key in PACKS, f"No preview source configured for {stem}. Choose a supported consort."
    pack = PACKS[key]
    label = pack["label"]
    try:  # lawcheck: L001 turn network and cache failures into actionable UI messages
        with LOCKS[key]:
            PROGRESS[key] = {}
            try:  # lawcheck: L001 reset the status even when installing the pack fails
                rows = _prepare(key, pack)
            finally:
                PROGRESS[key] = {**PROGRESS[key], "active":False}
    except HTTPError as error:
        assert False, (f"{label} samples are unavailable (HTTP {error.code}). Retry in a moment. "
                       "If the source still refuses the download, update S\u00e9renda.")
    except (URLError, TimeoutError, HTTPException) as error:
        assert False, (f"Could not reach the {label} sample source. Check your connection and "
                       f"access to raw.githubusercontent.com, then retry. ({error.reason if isinstance(error, URLError) else str(error)})")
    except OSError as error:
        detail = "Free some disk space" if error.errno == errno.ENOSPC else "Check the sample cache folder permissions"
        assert False, f"Could not prepare the {label} samples. {detail} at {CACHE}, then retry."
    return [{"pitch": row["pitch"], "blob": row["blob"]} for row in rows]


SAMPLES = {sample["blob"]: sample for pack in PACKS.values() for sample in pack.get("samples", [])}


def pack_sample(path: str) -> bytes | None:
    sample = SAMPLES.get(path.removeprefix("/preview-wave/"))
    if sample is None or not path.startswith("/preview-wave/"):
        return None
    cached = _cache_path(sample)
    if not cached.is_file():
        return None
    body = cached.read_bytes()
    return body if _verified(body, sample) else None
