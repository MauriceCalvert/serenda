"""Install exact upstream VCSL patches with the repository's measured adjustments."""

import json
from collections.abc import Callable
from pathlib import Path, PurePosixPath
from urllib.parse import quote
from urllib.request import urlopen

from composer_inputs import ROOT
from sample_archive import atomic_asset, blob_id
from publisher.regulation_record import read_regulation_record
from publisher.sfz_extend import extend_downward, extend_upward
from publisher.sfz_regions import sfz_regions
from sample_region import preview_region
from publisher.sfz_regulate import RELEASE_TRIGGERS, regulate

_INDEX = json.loads(Path(__file__).with_name("vcsl_packs.json").read_text(encoding="utf-8"))
VCSL = _INDEX["packs"]
_REGULATION = {
    "harpsichord": "harpsichord_english_normal",
    "harpsichord_lute": "harpsichord_english_lute",
    "clavichord": "harpsichord_italian",
    "organ": "renaissance_organ",
    **{key: "vcsl_" + key for key in VCSL if key.startswith("recorder_")},
}
_DOWN = {"harpsichord": 29, "harpsichord_lute": 29, "recorder_great_bass": 48}
_UP = {"organ": 96}
_NOTE = "Prepared by Serenda from the pinned VCSL SFZ release."


def _asset(relative: str, local: Path, size: int, blob: str, report: Callable[[], None]) -> bytes:
    current = local.read_bytes() if local.is_file() else b""
    if len(current) == size and blob_id(current) == blob:
        return current
    report()
    url = f"https://raw.githubusercontent.com/sgossner/VCSL/{_INDEX['revision']}/{quote(relative, safe='/')}"
    with urlopen(url, timeout=15) as source:
        data = source.read(size + 1)
    assert len(data) == size and blob_id(data) == blob, (
        f"VCSL asset {relative} failed integrity verification. Retry, or update Serenda if it persists.")
    atomic_asset(local, data)
    return data


def vcsl_patch(cache: Path, stem: str) -> Path:
    pack = VCSL[stem]
    source = PurePosixPath(pack["path"])
    if stem not in _REGULATION:
        return cache / "vcsl" / source
    name = source.stem
    if stem in _DOWN:
        name += f" (down to key {_DOWN[stem]})"
    if stem in _UP:
        name += f" (up to key {_UP[stem]})"
    return cache / "vcsl" / source.parent / f"{name} (regulated).sfz"


def adjusted_patch(stem: str, text: str) -> str:
    if stem in _DOWN:
        text = extend_downward(text, _DOWN[stem], _NOTE)
    if stem in _UP:
        text = extend_upward(text, _UP[stem], _NOTE)
    if stem in _REGULATION:
        record = ROOT / "data" / "tuning" / "regulation" / (_REGULATION[stem] + ".yaml")
        text = regulate(text, read_regulation_record(record).trims_db, _NOTE)
    return text


def build_vcsl(cache: Path, stem: str, report: Callable[[str, bool], None]) -> list[dict]:
    pack = VCSL[stem]
    relative = PurePosixPath(pack["path"])
    source = _asset(str(relative), cache / "vcsl" / relative, pack["size"], pack["blob"],
                    lambda: report(f"Downloading the {stem} SFZ mapping.", True))
    text = adjusted_patch(stem, source.decode("utf-8-sig"))
    samples = pack["samples"]
    rows = {}
    for index, (name, (size, blob)) in enumerate(samples.items(), 1):
        path = relative.parent / name
        local = cache / "vcsl" / path
        _asset(str(path), local, size, blob,
               lambda: report(f"Downloading {stem} sample {index} of {len(samples)}.", True))
        rows[name] = {"file": str(local), "size": size, "blob": blob}
    patch = vcsl_patch(cache, stem)
    if stem in _REGULATION and (not patch.is_file() or patch.read_text(encoding="utf-8") != text):
        report(f"Building the {stem} pack.", True)
        atomic_asset(patch, text.encode("utf-8"))
    attacks = [preview_region(region, rows[region["sample"].replace(chr(92), "/")])
               for region in sfz_regions(text)
               if region.get("trigger") not in RELEASE_TRIGGERS and int(region.get("locc64", "0")) == 0]
    assert attacks, f"No playable VCSL regions for {stem}."
    return attacks
