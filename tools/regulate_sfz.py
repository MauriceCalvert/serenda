"""Write a REGULATED copy of an SFZ rank: every sample's level set so the rank sounds even.

Measures each sample the way the sampler plays it -- from the region's ``offset``, at its
``volume=`` -- as ITU-R BS.1770 loudness (pyloudnorm, the meter the render's own loudness
normalise uses), over a window after its onset: the SUSTAINED window (the steady tone past the
attack) or the DECAYING one (a plucked string's attack, where its loudness is), common.constants
``SAMPLE_READ_*``. The trims that bring every sample to the rank's TARGET (publisher.sfz_regulate:
``median``, flat, for an organ; ``curve``, onto the rank's register curve, for anything
whose register may be its character) are COMMITTED as a record in data/tuning/regulation/
(publisher.regulation_record), and the copy is written from that record BESIDE the source (so its
relative sample paths resolve) as ``<source stem> (regulated).sfz``; the source is untouched. An
fx_source .rpp is then pointed at the copy with tools/fix_rpp_sample_paths.py, and every consort
using it re-certified (tools/certify_temperament.py).

Only for a patch whose struck regions all answer velocity alike -- one ``amp_veltrack`` for all,
no velocity or controller layering -- so a sample's ``volume=`` moves it equally at every
dynamic: the velocity-flat organ and harpsichords (``amp_veltrack=0``), and the single-layer
recorders. A release-triggered region (the harpsichord's damper) is its own recording: neither
measured nor trimmed.

Operator 2026-09-25, of the Renaissance Organ: "the high notes are very quiet compared to the bass
drone" -- its top octave sounded 5 dB under the tenor. "commit the trims as data too".

    python tools/regulate_sfz.py --source "P:/.../Renaissance Organ - Full (up to key 96).sfz" --record data/tuning/regulation/renaissance_organ.yaml --write
    python tools/regulate_sfz.py --source ... --record ... --measure --window sustained --target median --write

Without --measure the record must exist, and the samples are measured again (over the record's
window) and must agree with it: a changed library, patch or window is refused, never regulated on
stale numbers. --measure writes the record from a fresh measurement over --window to --target (a
deliberate re-regulation: commit the record and re-certify). Dry-run by default: prints every
sample's key, loudness and trim, writes nothing.
"""
import argparse
import hashlib
import re
from pathlib import Path

import numpy as np
import pyloudnorm as pyln
import soundfile as sf

from common.constants import SAMPLE_READ_DECAYING_S, SAMPLE_READ_SUSTAINED_S
from publisher.regulation_record import (
    RegulationRecord, disagreements, read_regulation_record, regulation_record,
    write_regulation_record,
)
from publisher.sfz_blocks import sfz_blocks, sfz_opcodes
from publisher.sfz_regions import sfz_key, sfz_regions
from publisher.sfz_regulate import RELEASE_TRIGGERS, REGULATION_TARGETS, Rise, regulate, regulation_trims

_ROOT: Path = Path(__file__).resolve().parent.parent
_WINDOWS: dict[str, tuple[float, float]] = {"sustained": SAMPLE_READ_SUSTAINED_S,
                                            "decaying": SAMPLE_READ_DECAYING_S}
_SETTLED_DB: float = 0.01          # two regions of one sample agree within this
_REGULATED_DB: float = 0.02        # trims are rounded to a hundredth, so the copy misses by less
_DEFAULT_VELTRACK: str = "100"     # SFZ's amp_veltrack when a patch sets none
# Where each target leaves a sample, as the regulated copy's header says it.
_LANDS: dict[str, str] = {"median": "at the rank's median loudness", "curve": "on the rank's register curve",
                          "rise": "on the rank's straight rise through its anchor"}
# An opcode that makes one region's level answer velocity or a controller unlike another's.
_LAYERING: re.Pattern[str] = re.compile(
    r"(?:lo|hi)vel|xf(?:in|out)_(?:lo|hi)vel|amp_velcurve_\d+|\w*cc\d+")


def _struck_regions(sfz: Path) -> list[dict[str, str]]:
    """The patch's struck regions, each with the opcodes it inherits; refuses a patch a
    ``volume=`` trim cannot move equally at every dynamic."""
    text: str = sfz.read_text(encoding="utf-8")
    blocks: list[list[str]] = sfz_blocks(text)
    assert not any("default_path" in sfz_opcodes(b) for b in blocks[1:]), (
        f"{sfz} sets default_path; sample paths are read relative to the patch only")
    assert not any("volume" in sfz_opcodes(b) for b in blocks[1:] if b[0] != "<region>"), (
        f"{sfz} sets volume= above a region, which a region's own volume= would override: the "
        f"regulated copy would lose it")
    struck: list[dict[str, str]] = [r for r in sfz_regions(text)
                                    if r.get("trigger", "attack") not in RELEASE_TRIGGERS]
    tracks: set[str] = {r.get("amp_veltrack", _DEFAULT_VELTRACK) for r in struck}
    layered: list[str] = sorted({op for r in struck for op in r if _LAYERING.fullmatch(op)})
    assert len(tracks) == 1 and not layered, (
        f"{sfz}'s struck regions answer velocity differently (amp_veltrack {sorted(tracks)}, "
        f"layering {layered}): a volume= trim would not move each sample equally at every dynamic")
    return struck


def levels(sfz: Path, window_s: tuple[float, float]) -> tuple[dict[str, float], dict[str, int]]:
    """Each struck sample's loudness as its regions play it (the sample from ``offset``, plus
    ``volume``), and its ``pitch_keycenter``."""
    loudness: dict[str, float] = {}
    keys: dict[str, int] = {}
    for ops in _struck_regions(sfz):
        sample: str = ops["sample"]
        audio, rate = sf.read(str(sfz.parent / sample))
        start: int = int(ops.get("offset", "0")) + int(window_s[0] * rate)
        window: np.ndarray = audio[start:start + int((window_s[1] - window_s[0]) * rate)]
        level: float = (float(pyln.Meter(rate).integrated_loudness(window))
                        + float(ops.get("volume", "0")))
        key: int = sfz_key(ops["pitch_keycenter"])
        assert sample not in loudness or (abs(loudness[sample] - level) < _SETTLED_DB
                                          and keys[sample] == key), (
            f"{sample} plays at two levels or two keycentres in {sfz.name}; a sample is regulated "
            f"once, so its regions must agree")
        loudness[sample], keys[sample] = level, key
    return loudness, keys


def _measured(source: Path, window_s: tuple[float, float], target: str, rise: Rise | None) -> RegulationRecord:
    loudness, keys = levels(source, window_s)
    return regulation_record(source=source.name, window_s=window_s, target=target, keys=keys,
                             loudness=loudness, rise=rise,
                             source_sha256=hashlib.sha256(source.read_bytes()).hexdigest())


def _applied(source: Path, record_path: Path, window: str | None, target: str | None,
             rise: Rise | None) -> RegulationRecord:
    """The record to regulate by: a fresh measurement over *window* to *target* (--measure), else
    the committed record, which a fresh measurement over its own window must agree with."""
    if window is not None:
        return _measured(source, _WINDOWS[window], target, rise)
    assert record_path.is_file(), (
        f"{record_path} does not exist: measure the rank first (--measure --window W --target T "
        f"--write) and commit it")
    record: RegulationRecord = read_regulation_record(record_path)
    differ: list[str] = disagreements(record, _measured(source, record.window_s, record.target, record.rise))
    assert not differ, (
        f"the samples no longer measure as {record_path} records:\n  " + "\n  ".join(differ)
        + "\nRe-regulate deliberately (--measure --write), commit the record and re-certify")
    return record


def _write_copy(source: Path, record: RegulationRecord, record_path: Path) -> Path:
    out: Path = source.with_name(f"{source.stem} (regulated).sfz")
    text: str = source.read_text(encoding="utf-8")
    released: bool = any(r.get("trigger") in RELEASE_TRIGGERS for r in sfz_regions(text))
    note: str = (f"GENERATED by tools/regulate_sfz.py from \"{source.name}\" -- do not edit.\n"
                 f"Every {'struck ' if released else ''}sample's volume= moved by its trim in "
                 f"{record_path.resolve().relative_to(_ROOT).as_posix()}, so it sounds "
                 f"{_LANDS[record.target]}.")
    out.write_text(regulate(text, record.trims_db, note), encoding="utf-8", newline="\n")
    after, keys = levels(out, record.window_s)
    left: float = max(abs(t) for t in regulation_trims(after, keys, record.target, record.rise).values())
    assert left < _REGULATED_DB, (
        f"{out} still misses its {record.target} by {left:.2f} dB; the copy is wrong -- delete it")
    print(f"wrote {out}: every sample within {left:.3f} dB of its {record.target}")
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--source", type=Path, required=True, help="the source .sfz patch")
    parser.add_argument("--record", type=Path, required=True,
                        help="the committed regulation record, data/tuning/regulation/<name>.yaml")
    parser.add_argument("--measure", action="store_true",
                        help="re-measure and write the record (default: apply the committed one)")
    parser.add_argument("--window", choices=sorted(_WINDOWS), default=None,
                        help="with --measure: read each sample's sustained tone or decaying attack")
    parser.add_argument("--target", choices=REGULATION_TARGETS, default=None,
                        help="with --measure: regulate to the rank's median, or onto its register curve")
    parser.add_argument("--rise-db", type=float, default=None,
                        help="with --target rise: the dB the rank rises from its lowest sample key to its highest")
    parser.add_argument("--anchor-lufs", type=float, default=None,
                        help="with --target rise: the absolute loudness at the rank's middle key")
    parser.add_argument("--write", action="store_true", help="write (default: dry-run)")
    args = parser.parse_args()
    source: Path = args.source
    assert source.is_file() and source.suffix == ".sfz", f"--source {source} is not an .sfz file"
    assert (args.measure == (args.window is not None) == (args.target is not None)
            and (args.target == "rise") == (args.rise_db is not None) == (args.anchor_lufs is not None)), (
        "--measure takes --window and --target, and only --measure does: a committed record "
        "already names its window and target; --target rise takes --rise-db and --anchor-lufs, and only it does")
    record: RegulationRecord = _applied(
        source, args.record, args.window, args.target,
        None if args.rise_db is None else Rise(rise_db=args.rise_db, anchor_lufs=args.anchor_lufs))
    for sample, level in record.loudness_lufs.items():
        print(f"  {Path(sample).name:44s} key {record.keys[sample]:3d} {level:8.3f} LUFS  "
              f"trim {record.trims_db[sample]:+6.2f} dB")
    spread: float = max(record.loudness_lufs.values()) - min(record.loudness_lufs.values())
    print(f"{source.name}: {len(record.loudness_lufs)} samples, spread {spread:.2f} dB, "
          f"regulated to its {record.target}")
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
