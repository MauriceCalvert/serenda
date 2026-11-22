"""Build the organ preview catalogue from the pinned VCSL tree when needed."""

import hashlib
import json
import re
from pathlib import Path
from collections.abc import Callable
from tempfile import NamedTemporaryFile
from urllib.request import urlopen

_VCSL_REVISION = "c1ea7bcc3c7309650ab0da9d15c9cd1fbc4a4c7e"
_ORGAN_TREE = "ece1ccd26c7626937d6a7f821a5800973b8bbbdd"
_DIRECTORY = "Aerophones/Edge-blown Aerophones/Renaissance Organ/Full"
_SAMPLE = re.compile(r"RenOrgan_Full_Room_([A-G])(#?)([1-5])_rr1\.wav")
_KEYS = {"C":0,"D":2,"E":4,"F":5,"G":7,"A":9,"B":11}
_MAX_INDEX = 128 * 1024
_MAX_SAMPLE = 8 * 1024 * 1024


def organ_source() -> dict:
    return {"label":"Organ", "repo":"VCSL", "revision":_VCSL_REVISION}


def _organ_samples(index: dict) -> list[dict]:
    assert index.get("sha") == _ORGAN_TREE and not index.get("truncated"), "Organ catalogue is incomplete."
    rows = index["tree"]
    assert rows and all(row["mode"] == "100644" and row["type"] == "blob" for row in rows), (
        "Organ catalogue contains an unexpected file type.")
    tree = b"".join(b"100644 " + row["path"].encode("utf-8") + b"\0" + bytes.fromhex(row["sha"])
                    for row in sorted(rows, key=lambda row: row["path"].encode("utf-8")))
    assert hashlib.sha1(f"tree {len(tree)}\0".encode("ascii") + tree).hexdigest() == _ORGAN_TREE, (
        "Organ catalogue failed verification. Retry the download.")
    samples: list[dict] = []
    for row in rows:
        match = _SAMPLE.fullmatch(row["path"])
        if match is None:
            continue
        note, sharp, octave = match.groups()
        assert type(row["size"]) is int and 0 < row["size"] <= _MAX_SAMPLE, "Organ sample size is invalid."
        pitch = (int(octave) + 2) * 12 + _KEYS[note] + bool(sharp)
        samples.append({"pitch":pitch, "size":row["size"], "blob":row["sha"],
                        "path":f"{_DIRECTORY}/{row['path']}"})
    assert samples, "Organ catalogue contains no matching recordings. Update Serenda before retrying."
    return sorted(samples, key=lambda row: row["pitch"])


def _read_catalogue(raw: bytes) -> list[dict]:
    assert len(raw) <= _MAX_INDEX, "Organ catalogue is larger than expected. Update Serenda before retrying."
    try:  # lawcheck: L001 unexpected upstream or damaged cached JSON needs a clear recoverable message
        return _organ_samples(json.loads(raw))
    except (ValueError, TypeError, KeyError, AttributeError) as error:
        assert False, f"Organ catalogue is unreadable. Retry the download. ({error})"


def organ_catalogue(cache: Path, timeout: int, report: Callable[[str, bool], None]) -> list[dict]:
    path = cache / f"{_ORGAN_TREE}.json"
    if path.is_file():
        try:  # lawcheck: L001 a damaged index is disposable and can be recovered from the pinned public tree
            return _read_catalogue(path.read_bytes())
        except AssertionError:
            pass
    report("Reading the VCSL organ catalogue\u2026", True)
    url = f"https://api.github.com/repos/sgossner/VCSL/git/trees/{_ORGAN_TREE}"
    with urlopen(url, timeout=timeout) as response:
        raw = response.read(_MAX_INDEX + 1)
    samples = _read_catalogue(raw)
    with NamedTemporaryFile(dir=cache, suffix=".part", delete=False) as pending:
        temporary = Path(pending.name)
    try:  # lawcheck: L001 atomic catalogue write may fail on a full or read-only cache
        temporary.write_bytes(raw)
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)
    return samples
