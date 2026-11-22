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

PACKS = json.loads(Path(__file__).with_name("preview_packs.json").read_text(encoding="utf-8"))
CACHE = ROOT / "render_samples"
LOCKS = {key: Lock() for key in PACKS}
DOWNLOAD_TIMEOUT = 12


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


def install_pack(stem: object) -> list[dict]:
    assert isinstance(stem, str) and stem in PACKS, (
        "No preview pack is available for this instrument. Choose Flute and Harpsichord or Harpsichord.")
    pack = PACKS[stem]
    label = pack["label"]
    try:  # lawcheck: L001 turn network and cache failures into actionable UI messages
        with LOCKS[stem]:
            CACHE.mkdir(parents=True, exist_ok=True)
            for sample in pack["samples"]:
                _download(pack, sample)
    except HTTPError as error:
        assert False, (f"{label} samples are unavailable (HTTP {error.code}). Retry in a moment. "
                       "If the source still refuses the download, update S\u00e9renda.")
    except (URLError, TimeoutError, HTTPException) as error:
        assert False, (f"Could not reach the {label} sample source. Check your connection and "
                       f"access to raw.githubusercontent.com, then retry. ({error.reason if isinstance(error, URLError) else str(error)})")
    except OSError as error:
        detail = "Free some disk space" if error.errno == errno.ENOSPC else "Check the sample cache folder permissions"
        assert False, f"Could not prepare the {label} samples. {detail} at {CACHE}, then retry."
    return [{"pitch": row["pitch"], "blob": row["blob"]} for row in pack["samples"]]


SAMPLES = {sample["blob"]: sample for pack in PACKS.values() for sample in pack["samples"]}


def pack_sample(path: str) -> bytes | None:
    sample = SAMPLES.get(path.removeprefix("/preview-wave/"))
    if sample is None or not path.startswith("/preview-wave/"):
        return None
    cached = _cache_path(sample)
    if not cached.is_file():
        return None
    body = cached.read_bytes()
    return body if _verified(body, sample) else None
