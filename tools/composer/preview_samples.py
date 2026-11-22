"""Serve the installed VCSL English harpsichord's regulated attack samples."""

import json
import os
import wave
from functools import lru_cache
from pathlib import Path

PATCH = "Harpsichord, English - Normal (down to key 29) (regulated).sfz"
DEFAULT_LIBRARY = Path("P:/VCSL-1.2.2-RC/Chordophones/Zithers")
STATIC = Path(__file__).parent
PACK = STATIC.parents[1] / "output" / "composer" / "preview-bank"


def bank_root() -> Path:
    default = PACK if (PACK / PATCH).is_file() else DEFAULT_LIBRARY
    return Path(os.environ.get("SERENDA_PREVIEW_SAMPLES", str(default))).resolve()


def read_attack(patch: Path) -> str:
    lines = patch.read_text(encoding="utf-8-sig").splitlines()
    active = "\n".join(line for line in lines if not line.lstrip().startswith("//"))
    return "<group>" + active.split("<group>")[1]


@lru_cache(maxsize=1)
def bank() -> tuple[list[Path], list[dict]]:
    root = bank_root()
    patch = root / PATCH
    if not patch.is_file():
        return [], []
    attack = read_attack(patch)
    files: list[Path] = []
    regions: list[dict] = []
    for region in attack.split("<region>")[1:]:
        fields = dict(line.split("=", 1) for line in region.splitlines() if "=" in line)
        sample = (root / fields["sample"]).resolve()
        assert sample.is_relative_to(root) and sample.suffix.lower() == ".wav", "Invalid preview sample."
        assert sample.is_file(), f"Preview sample missing: {sample}"
        if sample not in files:
            files.append(sample)
        values = {key: int(fields[key]) for key in ("pitch_keycenter", "lokey", "hikey")}
        with wave.open(str(sample), "rb") as wav:
            offset = int(fields.get("offset", "0")) / wav.getframerate()
        regions.append({**values, "file": files.index(sample), "offset": offset,
                        "db": float(fields.get("volume", "0"))})
    return files, regions


def local_asset(path: str) -> tuple[bytes, str] | None:
    if path in {"/", "/roll.js", "/app.js", "/sample_bank.js"}:
        name = "index.html" if path == "/" else path[1:]
        mime = "text/html" if name.endswith(".html") else "text/javascript"
        return (STATIC / name).read_bytes(), mime + "; charset=utf-8"
    if path == "/samples":
        return json.dumps(bank()[1]).encode(), "application/json"
    index = path.removeprefix("/sample/")
    if index == path or not index.isascii() or not index.isdecimal() or len(index) > 4:
        return None
    files, _ = bank()
    if int(index) >= len(files):
        return None
    return files[int(index)].read_bytes(), "audio/wav"
