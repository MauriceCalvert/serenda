"""Write a REGULATED copy of an SFZ rank: every sample's level set so every key sounds equally loud.

Measures each sample the way the sampler plays it -- from the region's ``offset``, at its
``volume=`` -- as ITU-R BS.1770 loudness (pyloudnorm, the meter the render's own loudness
normalise uses), over the pipe's steady speech after its onset. The trims that bring every sample
to the rank's median (publisher.sfz_regulate) are COMMITTED as a record in data/tuning/regulation/
(publisher.regulation_record), and the copy is written from that record BESIDE the source (so its
relative sample paths resolve) as ``<source stem> (regulated).sfz``; the source is untouched. An
fx_source .rpp is then pointed at the copy with tools/fix_rpp_sample_paths.py, and every consort
using it re-certified (tools/certify_temperament.py). Only for a velocity-flat patch
(``amp_veltrack=0``), where a sample's level is its whole dynamic.

Operator 2026-09-25, of the Renaissance Organ: "the high notes are very quiet compared to the bass
drone" -- its top octave sounded 5 dB under the tenor. "commit the trims as data too".

    python tools/regulate_sfz.py --source "P:/.../Renaissance Organ - Full (up to key 96).sfz" --record data/tuning/regulation/renaissance_organ.yaml --write
    python tools/regulate_sfz.py --source ... --record ... --measure --write

Without --measure the record must exist, and the samples are measured again and must agree with
it: a changed library, patch or window is refused, never regulated on stale numbers. --measure
writes the record from a fresh measurement (a deliberate re-regulation: commit the record and
re-certify). Dry-run by default: prints every sample's loudness and trim, writes nothing.
"""
import argparse
import hashlib
from pathlib import Path

import numpy as np
import pyloudnorm as pyln
import soundfile as sf

from publisher.regulation_record import (
    RegulationRecord, disagreements, read_regulation_record, regulation_record,
    write_regulation_record,
)
from publisher.sfz_blocks import sfz_blocks, sfz_opcodes
from publisher.sfz_regulate import regulate

_ROOT: Path = Path(__file__).resolve().parent.parent
# The steady speech of the pipe: past the onset transient, inside the shortest sample. The same
# window a render of each key was read over when this measure was checked against it
# (2026-09-25: offset 8.9 dB, scatter 0.46 dB across 28 samples).
_WINDOW_S: tuple[float, float] = (0.2, 0.95)
_SETTLED_DB: float = 0.01          # two regions of one sample agree within this
_REGULATED_SPREAD_DB: float = 0.02  # trims are rounded to a hundredth, so the copy spreads less
_FLAT_SCOPES: tuple[str, ...] = ("<group>",)   # where the VCSL patches declare amp_veltrack


def _regions(sfz: Path) -> list[dict[str, str]]:
    blocks: list[list[str]] = sfz_blocks(sfz.read_text(encoding="utf-8"))
    assert not any("default_path" in sfz_opcodes(b) for b in blocks[1:]), (
        f"{sfz} sets default_path; sample paths are read relative to the patch only")
    tracks: list[str] = [sfz_opcodes(b).get("amp_veltrack", "") for b in blocks[1:]
                         if b[0] in _FLAT_SCOPES]
    assert tracks and all(t == "0" for t in tracks), (
        f"{sfz} does not set amp_veltrack=0 on every group (SFZ's default is 100), so a sample's "
        f"level is not its whole dynamic: regulating its volume= alone would be wrong")
    return [sfz_opcodes(b) for b in blocks[1:] if b[0] == "<region>"]


def levels(sfz: Path) -> dict[str, float]:
    """Each sample's loudness as its regions play it: the sample from ``offset``, plus ``volume``."""
    out: dict[str, float] = {}
    for ops in _regions(sfz):
        sample: str = ops["sample"]
        audio, rate = sf.read(str(sfz.parent / sample))
        start: int = int(ops.get("offset", "0")) + int(_WINDOW_S[0] * rate)
        window: np.ndarray = audio[start:start + int((_WINDOW_S[1] - _WINDOW_S[0]) * rate)]
        level: float = (float(pyln.Meter(rate).integrated_loudness(window))
                        + float(ops.get("volume", "0")))
        assert sample not in out or abs(out[sample] - level) < _SETTLED_DB, (
            f"{sample} plays at two levels in {sfz.name} (two offsets or volumes); a sample is "
            f"regulated once, so its regions must agree")
        out[sample] = level
    return out


def _measured(source: Path) -> RegulationRecord:
    return regulation_record(source=source.name, window_s=_WINDOW_S, loudness=levels(source),
                             source_sha256=hashlib.sha256(source.read_bytes()).hexdigest())


def _applied(source: Path, record_path: Path, measure: bool) -> RegulationRecord:
    """The record to regulate by: the fresh measurement with --measure, else the committed
    record, which the fresh measurement must agree with."""
    fresh: RegulationRecord = _measured(source)
    if measure:
        return fresh
    assert record_path.is_file(), (
        f"{record_path} does not exist: measure the rank first (--measure --write) and commit it")
    record: RegulationRecord = read_regulation_record(record_path)
    differ: list[str] = disagreements(record, fresh)
    assert not differ, (
        f"the samples no longer measure as {record_path} records:\n  " + "\n  ".join(differ)
        + "\nRe-regulate deliberately (--measure --write), commit the record and re-certify")
    return record


def _write_copy(source: Path, record: RegulationRecord, record_path: Path) -> Path:
    out: Path = source.with_name(f"{source.stem} (regulated).sfz")
    note: str = (f"GENERATED by tools/regulate_sfz.py from \"{source.name}\" -- do not edit.\n"
                 f"Every sample's volume= moved by its trim in "
                 f"{record_path.resolve().relative_to(_ROOT).as_posix()}, so it sounds at the "
                 f"rank's median loudness.")
    out.write_text(regulate(source.read_text(encoding="utf-8"), record.trims_db, note),
                   encoding="utf-8", newline="\n")
    after: dict[str, float] = levels(out)
    left: float = max(after.values()) - min(after.values())
    assert left < _REGULATED_SPREAD_DB, f"{out} still spreads {left:.2f} dB; the copy is wrong -- delete it"
    print(f"wrote {out}: every sample within {left:.3f} dB")
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--source", type=Path, required=True, help="the source .sfz patch")
    parser.add_argument("--record", type=Path, required=True,
                        help="the committed regulation record, data/tuning/regulation/<name>.yaml")
    parser.add_argument("--measure", action="store_true",
                        help="re-measure and write the record (default: apply the committed one)")
    parser.add_argument("--write", action="store_true", help="write (default: dry-run)")
    args = parser.parse_args()
    source: Path = args.source
    assert source.is_file() and source.suffix == ".sfz", f"--source {source} is not an .sfz file"
    record: RegulationRecord = _applied(source, args.record, args.measure)
    for sample, level in record.loudness_lufs.items():
        print(f"  {Path(sample).name:40s} {level:8.3f} LUFS  trim {record.trims_db[sample]:+6.2f} dB")
    spread: float = max(record.loudness_lufs.values()) - min(record.loudness_lufs.values())
    print(f"{source.name}: {len(record.loudness_lufs)} samples, spread {spread:.2f} dB")
    if not args.write:
        print(f"dry run: would write {'the record and ' if args.measure else ''}the regulated copy "
              f"(pass --write)")
        return
    if args.measure:
        write_regulation_record(record, args.record)
        print(f"wrote {args.record}")
    _write_copy(source, record, args.record)


if __name__ == "__main__":
    main()
