"""Install and serve verified instrument samples on demand."""

import errno
from collections.abc import Callable
from http.client import HTTPException
from pathlib import Path
from threading import Lock
from urllib.error import HTTPError, URLError

from cello_pack import build_cello, cello_patch
from composer_inputs import ROOT
from preview_vpo_packs import VPO, build_vpo, vpo_patch
from sample_archive import blob_id
from sample_pack_lock import sample_pack_lock
from vcsl_packs import VCSL, build_vcsl, vcsl_patch

PACKS = frozenset((*VPO, *VCSL, "cello"))
CACHE = ROOT / "render_samples"
_LOCKS = {key: Lock() for key in PACKS}
_PROGRESS: dict[str, dict[str, object]] = {}
_SAMPLES: dict[str, dict] = {}


def pack_key(stem: object) -> str:
    assert isinstance(stem, str), "Choose a valid instrument."
    return "organ" if stem == "organ_two_manual" else stem


def progress_for(stem: str) -> dict:
    return _PROGRESS.get(pack_key(stem), {})


def patch_for(stem: str) -> Path:
    if stem in VPO:
        return vpo_patch(CACHE, stem)
    if stem in VCSL:
        return vcsl_patch(CACHE, stem)
    assert stem == "cello", f"Unknown instrument pack {stem!r}."
    return cello_patch(CACHE)


def _build(key: str, report: Callable[[str, bool], None]) -> list[dict]:
    if key in VPO:
        return build_vpo(CACHE, key, report)
    if key in VCSL:
        return build_vcsl(CACHE, key, report)
    return build_cello(CACHE, report)


def install_pack(stem: object, *, on_progress: Callable[[str], None] | None = None) -> list[dict]:
    key = pack_key(stem)
    assert key in PACKS, f"No sample source is configured for {stem}. Update Serenda."
    label = key.replace("_", " ").capitalize()

    def report(message: str, active: bool = True) -> None:
        _PROGRESS[key] = {"text": message, "active": active}
        if on_progress is not None:
            on_progress(message)

    try:  # lawcheck: L001 turn provider and disk failures into actionable UI messages
        with _LOCKS[key]:
            _PROGRESS[key] = {}
            source = next((stem for stem in VPO if VPO.get(key) == VPO[stem]), key)
            if key == "recorder_great_bass":
                source = "recorder_bass"
            try:  # lawcheck: L001 clear the activity indicator on a failed build
                CACHE.mkdir(parents=True, exist_ok=True)
                with sample_pack_lock(CACHE, source, lambda: report(f"Waiting for the active {label} build.")):
                    rows = _build(key, report)
                _SAMPLES.update({row["blob"]: row for row in rows})
                report(f"{label} samples ready", False)
            finally:
                _PROGRESS[key] = {**_PROGRESS[key], "active": False}
    except HTTPError as error:
        assert False, (f"{label} samples are unavailable (HTTP {error.code}). Retry in a moment. "
                       "If the source still refuses the download, update Serenda.")
    except (URLError, TimeoutError, ConnectionError, HTTPException) as error:
        assert False, (f"Could not reach the {label} sample provider. Check your Internet connection "
                       f"and firewall, then retry. ({error})")
    except OSError as error:
        detail = "Free some disk space" if error.errno == errno.ENOSPC else "Check the cache permissions"
        assert False, f"Could not prepare {label} samples. {detail} at {CACHE}, then retry. ({error})"
    return [{key: value for key, value in row.items() if key not in ("file", "size")} for row in rows]


def pack_sample(path: str) -> bytes | None:
    if not path.startswith("/preview-wave/"):
        return None
    sample = _SAMPLES.get(path.removeprefix("/preview-wave/"))
    if sample is None:
        return None
    cached = Path(sample["file"])
    if not cached.is_file():
        return None
    body = cached.read_bytes()
    return body if len(body) == sample["size"] and blob_id(body) == sample["blob"] else None
