"""Build portable SFZ patch assets from the verified on-demand sample cache."""

from pathlib import Path
from tempfile import NamedTemporaryFile
from wave import open as open_wav

from common.constants import _ROOT
from publisher.regulation_record import read_regulation_record
from publisher.sfz_extend import extend_downward, extend_upward
from publisher.sfz_regulate import regulate

_REGULATION = _ROOT / "data" / "tuning" / "regulation"
_PROFILES = {
    "harpsichord": (29, 89, "harpsichord_english_normal.yaml"),
    "organ": (36, 96, "renaissance_organ.yaml"),
    "flute_concert": (60, 96, None),
}
_HEADER = "Generated from pinned sample files by Serenda. CC0 recordings from Versilian Studios."


def _sustain(path: Path) -> str:
    with open_wav(str(path), "rb") as sample:
        frames, rate = sample.getnframes(), sample.getframerate()
    start = min(rate, frames // 3)
    end = min(3 * rate, frames * 7 // 10)
    return f"loop_mode=loop_continuous\nloop_start={start}\nloop_end={end}\n"


def _patch_text(cache: Path, stem: str, rows: list[dict]) -> str:
    low, high, record = _PROFILES[stem]
    trims = {}
    if record is not None:
        regs = read_regulation_record(_REGULATION / record)
        trims = {Path(name).name: trim for name, trim in regs.trims_db.items()}
        rows = [row for row in rows if Path(row["path"]).name in trims]
        assert len(rows) == len(trims), f"{stem} cache does not cover its measured registration."
    centres = [row["pitch"] for row in rows]
    assert centres == sorted(set(centres)), f"{stem} sample roots must be unique and ordered."
    splits = [(left + right) // 2 for left, right in zip(centres, centres[1:])]
    lower, upper = [centres[0], *(p + 1 for p in splits)], [*splits, centres[-1]]
    parts = [f"// {_HEADER}\n<group>\nampeg_release=0.08\n"]
    for row, lo, hi in zip(rows, lower, upper, strict=True):
        name = row["blob"] + ".wav"
        parts.append(f"<region>\nsample={name}\npitch_keycenter={row['pitch']}\nlokey={lo}\nhikey={hi}\n")
        if stem != "harpsichord":
            parts.append(_sustain(cache / name))
    text = "\n".join(parts)
    if low < centres[0]:
        text = extend_downward(text, low, _HEADER)
    if high > centres[-1]:
        text = extend_upward(text, high, _HEADER)
    if record is None:
        return text
    return regulate(text, {row["blob"] + ".wav": trims[Path(row["path"]).name] for row in rows}, _HEADER)


def build_sfz(cache: Path, stem: str, rows: list[dict]) -> Path:
    path = cache / f"serenda-{stem}.sfz"
    patch = _patch_text(cache, stem, rows)
    if path.is_file() and path.read_text(encoding="utf-8") == patch:
        return path
    with NamedTemporaryFile(dir=cache, suffix=".part", delete=False) as pending:
        temporary = Path(pending.name)
    try:  # lawcheck: L001 clean up the temporary SFZ when a write or replace fails
        temporary.write_text(patch, encoding="utf-8")
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)
    return path
