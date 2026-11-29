r"""Build the Philharmonia cello patch: a short bow and a sustained one, calibrated.

    .venv\Scripts\python.exe tools\build_philharmonia_cello_patch.py --notes P:\Philharmonia\Cello [--write]
    .venv\Scripts\python.exe tools\build_philharmonia_cello_patch.py --notes P:\Philharmonia\Cello --measure [--write]

Writes ``cello-philharmonia.sfz`` beside the decoded samples ``tools/prepare_philharmonia_cello.py``
wrote, FROM the committed calibration record ``data/tuning/calibration/cello_philharmonia.yaml``
(``--record`` names another). Without ``--measure`` it first measures the samples again and
refuses unless they answer the record exactly, so a rebuild on any machine reproduces the patch
the certificates were measured on. ``--measure`` takes a fresh record instead (a library change,
or a changed rule): it carries no render reading, so re-probe the patch after it
(``tools/research/probe_patch_intonation.py --write``), rebuild, and re-certify every consort that loads
it. Without ``--write`` it is a dry run.

The library records the same pitch at four LENGTHS, so the patch holds two articulations and
the render picks per note: the SHORT bow (the 0.25 s takes, falling back to 0.5 s) for a note
the performance plays short, and the SUSTAINED bow (1 s, falling back to 1.5 s) for one it
holds. That is the thing the VPO cello it replaced could not do -- its every note was a long
one, and a figure of 100 ms notes heard only the front of it.

Within each articulation, the dynamics the library recorded for that key are laid across the
dynamic CC as crossfaded bands, so loudness moves timbre. Every region is levelled to its own
dynamic slot's level (across both articulations, so a switch never jumps in level) and tuned
to cancel its sample's pitch as the render plays it (``publisher.patch_calibration``).
"""
import argparse
import hashlib
import logging
import math
from pathlib import Path

import numpy as np
import soundfile as sf
import yaml

from publisher.patch_calibration import (
    Articulation, PatchCalibration, RegionPlace, RegionTrim, SampleReading, clamped, placement,
    region_trims, slot_levels, slot_median)
from publisher.patch_calibration_io import disagreements, read_calibration, write_calibration
from publisher.sample_level import played_level, speaks_at
from publisher.sfz_build import Band, Region, bands, patch_text

_RECORD: Path = (Path(__file__).resolve().parent.parent / "data" / "tuning" / "calibration"
                 / "cello_philharmonia.yaml")
_PATCH: str = "cello-philharmonia.sfz"
_SAMPLE_NAME: str = "cello-{key}-{length}-{dynamic}.wav"
# The two articulations, and which recorded lengths serve each, best first. The sustained bow is
# the patch's `sw_default`, so it plays without a switch as well: the writer sends one before
# every note, but an instrument that falls silent when nothing has been sent is a trap.
_ARTICULATIONS: tuple[Articulation, ...] = (
    Articulation(name="short bow", switch=25, lengths=("025", "05")),
    Articulation(name="sustained", switch=24, lengths=("1", "15")),
)
_DEFAULT: str = "sustained"
# The dynamic SLOTS, quietest first: the same four on every key, so one CC value means one
# dynamic everywhere. The library also recorded `piano`, for 30 of 738 samples; it is left out
# on purpose. Taken as a fifth slot it appeared on 18 keys and not the rest, which both moved
# the band boundaries from key to key and -- because a level taken from a subset of keys is a
# level for those keys, not for that dynamic -- landed 3 dB LOUDER than mezzo-piano, so the
# loudness went up, down, up as a phrase swept the controller. Operator, hearing it: "ghastly,
# the note volumes are all over the place".
_DYNAMICS: tuple[str, ...] = ("pianissimo", "mezzo-piano", "forte", "fortissimo")
# The least a slot must stand above the one below it: a dynamic ladder that does not ascend is
# not a dynamic ladder, so a slot median that fails this is lifted to it, and the lift reported.
_MIN_SLOT_STEP_DB: float = 2.0
# The most a calibration may move one sample. Past this it is not a level outlier but a
# different recording (a note played as a slow swell, say), and the build names it.
_MAX_TRIM_DB: float = 12.0
_DYNAMIC_CC: int = 1
# Where the dynamic bands sit on that CC, and how far they overlap. The humanised curve rides
# CC1 between 54 and 85 on this genre, so the bands are placed across a span it actually
# visits rather than across the nominal 0..127.
_BAND_SPAN: tuple[int, int] = (20, 110)
_BAND_OVERLAP: int = 12
_LOW, _HIGH = 36, 76
_GROUP: tuple[str, ...] = (
    # The recorded attack is left alone -- a bowed note's first 20-100 ms is what names the
    # instrument (bowed_string_dynamics.md section 3) and these takes were played at the
    # length they are used at, so there is nothing to skip past.
    "ampeg_attack=0",
    "ampeg_release=0.4",
    "amp_veltrack=0",
    "loop_mode=no_loop",
    "volume=-12",
)
# Where a region starts: a fixed PRE-ROLL before the note reaches full tone
# (``publisher.sample_level``). Both ends of this were tried and both are wrong. Starting where
# the note has fully spoken gives an onset of loudness and nothing else -- operator: "the attack
# is volume only, no bow bite" -- because the bow's noise lives in the rise, not at the top of
# it. Starting where the sound first leaves the room floor keeps the bite but not a usable
# instrument: these takes rise over anything from 10 ms to 300 ms, so the same played window
# catches a different part of a different shape on every key, and the corrections ran past
# 20 dB. A fixed pre-roll aligns them: every note arrives with the same short rise into its body,
# whatever the take did before. Measured over 80 takes at 0/40/80/120/200 ms, 80 ms is the
# knee -- it buys +7 dB of attack noise over starting at the body, for 1.7 dB of extra level
# spread; 120 ms buys 2 dB more bite for 3 dB more spread.
_PRE_ROLL_S: float = 0.08
# And the level is read over the FRONT of a note. The window was sized on 2026-09-19 under the
# 0.38 staccato fill then in force (the approved fill of the earlier cello patches), when a
# sixteenth sounded 96 ms of its 254 and the median note 104 ms. The shipped fills (staccato
# and default 0.85, data/humanisation/mix/cello.yaml) sound a 59 bpm sixteenth for ~215 ms,
# so 150 ms now reads its first two-thirds -- the stroke and the early body. The patch on
# disk, and the certificates that hash it, were built with it.
_PLAYED_WINDOW_S: float = 0.15
logger: logging.Logger = logging.getLogger("build_philharmonia_cello_patch")


def _reading(path: Path, cents: float) -> SampleReading:
    """One sample as measured: where its region starts, how loud it plays from there."""
    samples, rate = sf.read(path, dtype="float32", always_2d=True)
    mono: np.ndarray = samples.mean(axis=1)
    offset: int = speaks_at(mono, rate, pre_roll_s=_PRE_ROLL_S)
    return SampleReading(
        cents=cents, offset=offset,
        loudness_db=played_level(mono, rate, offset=offset, window_s=_PLAYED_WINDOW_S),
        sha256=hashlib.sha256(path.read_bytes()).hexdigest())


def _measure(notes_dir: Path) -> PatchCalibration:
    """A fresh calibration: every region placed over the prepared samples, every sample it
    places measured once. Its pitch is the one prepare measured; nothing here has been probed."""
    pitch_file: Path = notes_dir / "pitch.yaml"
    assert pitch_file.is_file(), f"no pitch.yaml in {notes_dir}; prepare the samples first"
    pitch: dict[str, float] = yaml.safe_load(pitch_file.read_text(encoding="utf-8"))
    assert isinstance(pitch, dict), f"{pitch_file} is not a mapping of sample -> cents; re-prepare"
    regions: tuple[RegionPlace, ...] = placement({p.name for p in notes_dir.glob("*.wav")}, template=_SAMPLE_NAME,
                        articulations=_ARTICULATIONS, slots=_DYNAMICS, low=_LOW, high=_HIGH)
    used: list[str] = sorted({r.sample for r in regions})
    assert not set(used) - set(pitch), f"{sorted(set(used) - set(pitch))} have no measured pitch"
    return PatchCalibration(
        patch=_PATCH, sample_name=_SAMPLE_NAME, low=_LOW, high=_HIGH, window_s=_PLAYED_WINDOW_S,
        pre_roll_s=_PRE_ROLL_S, slot_step_db=_MIN_SLOT_STEP_DB, max_trim_db=_MAX_TRIM_DB,
        slots=_DYNAMICS, articulations=_ARTICULATIONS, played={}, regions=regions,
        samples={name: _reading(notes_dir / name, float(pitch[name])) for name in used})


def _groups(cal: PatchCalibration) -> list[tuple[list[str], list[Region]]]:
    """One group per articulation, every region as the record calibrates it. The SAME bands on
    every key: one CC value must mean one dynamic across the instrument."""
    spread: list[Band] = bands(len(cal.slots), _BAND_SPAN, _BAND_OVERLAP)
    trims: tuple[RegionTrim, ...] = region_trims(cal)
    groups: list[tuple[list[str], list[Region]]] = []
    for articulation in cal.articulations:
        default: list[str] = ([f"sw_default={articulation.switch}"]
                              if articulation.name == _DEFAULT else [])
        groups.append(([*_GROUP, *default], [
            Region(sample=t.place.sample, key=t.place.key, tune_cents=t.tune_cents,
                   volume_db=t.volume_db, fade_in=spread[cal.slots.index(t.place.slot)][0],
                   fade_out=spread[cal.slots.index(t.place.slot)][1],
                   switch_key=t.place.switch, offset=cal.samples[t.place.sample].offset)
            for t in trims if t.place.switch == articulation.switch]))
    return groups


def _report(cal: PatchCalibration) -> None:
    """Each slot's level, every lift and every bound, and whether the pitch has been probed."""
    levels: dict[str, float] = slot_levels(cal)
    for slot in cal.slots:
        loudness: list[float] = [cal.samples[r.sample].loudness_db
                                 for r in cal.regions if r.slot == slot]
        if levels[slot] != slot_median(cal, slot):
            logger.warning("  %-13s measures %+.1f, at or under the slot below it; lifted to "
                           "%+.1f so the ladder ascends", slot, slot_median(cal, slot),
                           levels[slot])
        logger.info("  %-13s %3d regions, recorded across %4.1f dB, levelled to %8.4f", slot,
                    len(loudness), max(loudness) - min(loudness), levels[slot])
    for place, wanted in clamped(cal):
        logger.warning("    %s (%s, switch %d) wanted %+.1f dB, bounded at %+.1f", place.sample,
                       place.slot, place.switch, wanted, math.copysign(cal.max_trim_db, wanted))
    if not cal.played:
        logger.warning("UNPROBED: tune is the pitch prepare read over each take's body, the "
                       "intonation loop's starting estimate; run tools/research/probe_patch_intonation.py "
                       "--write on the written patch, then build again")


def _patch_text(cal: PatchCalibration, record: Path) -> str:
    header: list[str] = [
        "GENERATED by tools/build_philharmonia_cello_patch.py -- do not edit.",
        "",
        "Solo cello, Philharmonia Orchestra sample library (recorded by members of the",
        "orchestra, free to use). Two articulations on switch keys -- "
        + ", ".join(f"{a.switch} {a.name}" for a in cal.articulations) + " --",
        "because the library recorded the same pitch at several LENGTHS: a short note plays a",
        "short bow, not the front of a long one. Within each, the dynamics recorded for that",
        f"key are crossfaded across CC{_DYNAMIC_CC}, so loudness moves timbre. Every region is",
        "levelled to its dynamic slot's level and tuned to cancel its sample's pitch as played:",
        f"every value is from the calibration record {record.name} (data/tuning/calibration/).",
    ]
    return patch_text(header=header, groups=_groups(cal), dynamic_cc=_DYNAMIC_CC,
                      switch_range=(min(a.switch for a in cal.articulations) - 1,
                                    max(a.switch for a in cal.articulations) + 1))


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--notes", type=Path, required=True, help="the decoded-sample folder")
    parser.add_argument("--record", type=Path, default=_RECORD, help="the calibration record")
    parser.add_argument("--measure", action="store_true",
                        help="take a fresh record (it carries no render reading: re-probe)")
    parser.add_argument("--write", action="store_true", help="write (default: a dry run)")
    args = parser.parse_args()
    cal: PatchCalibration = _measure(args.notes)
    if not args.measure:
        record: PatchCalibration = read_calibration(args.record)
        wrong: list[str] = disagreements(record, cal)
        assert not wrong, (
            f"{args.record} is not what the samples in {args.notes} measure:\n  "
            + "\n  ".join(wrong[:20]) + f"\n({len(wrong)} in all) re-measure deliberately "
            "(--measure --write), re-probe, rebuild, and re-certify every consort that loads it")
        cal = record
    _report(cal)
    text: str = _patch_text(cal, args.record)
    out: Path = args.notes / cal.patch
    logger.info("%s: %d regions, %s", out, len(cal.regions), "already current" if (
        out.is_file() and out.read_text(encoding="utf-8") == text)
        else "WRITTEN" if args.write else "would change")
    if args.write:
        out.write_text(text, encoding="utf-8", newline="\n")
        if args.measure:
            write_calibration(cal, args.record)
            logger.info("wrote %s", args.record)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
