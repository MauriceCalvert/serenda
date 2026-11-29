r"""Decode the Philharmonia solo-cello samples into one WAV per note, measured.

    .venv\Scripts\python.exe tools\prepare_philharmonia_cello.py \
        --archive P:\Philharmonia\Strings.zip --out P:\Philharmonia\Cello

The Philharmonia Orchestra's sample library (recorded by members of the orchestra, free to
use) publishes the cello as one MP3 per note, and -- uniquely among the free sources -- per
NOTE LENGTH as well: the same pitch played for 0.25 s, 0.5 s, 1 s and 1.5 s, at up to six
dynamics. A short note therefore plays a recording of a short bow instead of the front of a
long one, which is the thing the VPO cello it replaced could not do.

Each file is decoded, trimmed of the silence the MP3 encoder pads it with, checked to sound
the key its name gives it, and written as 16-bit WAV beside a `pitch.yaml` of the measured
offsets -- a naming check, and the patch's starting tune (the patch then cancels each sample's
pitch as the render plays it: tools/research/probe_patch_intonation.py). A file whose pitch does not
match its name is reported and dropped, never renamed to fit: the patch built from these is only
as honest as this step.

Output: ``cello-<midi>-<length>-<dynamic>.wav`` plus ``pitch.yaml``.
"""
import argparse
import logging
import re
import zipfile
from pathlib import Path

import numpy as np
import soundfile as sf

from publisher.sample_note_name import midi_of
from publisher.sample_pitch import pitch_cents

_NAME: re.Pattern[str] = re.compile(
    r"cello_([A-G]s?\d)_(025|05|1|15)_([a-z-]+)_arco-normal\.mp3$")
_A4_HZ: float = 440.0
_A4_KEY: int = 69
# A decoded sample must sound the key its name gives it, within the intonation of real
# playing (measured 2026-09-19, the takes kept reach -71 cents) and well inside the semitone
# a naming error would be (the four mezzo-piano F3/F#3 takes dropped read about -120).
_MAX_OFFSET_CENTS: float = 80.0
_SILENCE_BELOW_PEAK_DB: float = 40.0
_LEAD_IN_S: float = 0.010
_FRAME_S: float = 0.005
logger: logging.Logger = logging.getLogger("prepare_philharmonia_cello")


def _trimmed(mono: np.ndarray, rate: int) -> np.ndarray:
    """*mono* from where it starts sounding, keeping a short lead-in. An MP3 begins with
    encoder padding and these takes begin with room tone; both would otherwise be baked into
    the front of every note, where the bow's own start belongs."""
    frame: int = int(_FRAME_S * rate)
    levels: np.ndarray = np.array(
        [float(np.sqrt(np.mean(mono[i:i + frame] ** 2)))
         for i in range(0, len(mono) - frame, frame)])
    assert len(levels), "sample too short to trim"
    db: np.ndarray = 20.0 * np.log10(np.maximum(levels, 1e-12))
    speaks: np.ndarray = np.flatnonzero(db > db.max() - _SILENCE_BELOW_PEAK_DB)
    assert len(speaks), "sample never rises above its own floor"
    start: int = max(0, int(speaks[0]) * frame - int(_LEAD_IN_S * rate))
    return mono[start:]


def _one(archive: zipfile.ZipFile, name: str, out_dir: Path) -> tuple[str, float] | None:
    """Decode, trim, check and write one sample; its file name and measured offset."""
    match: re.Match[str] | None = _NAME.search(name)
    assert match is not None, f"{name} is not an arco-normal cello sample"
    key: int = midi_of(match[1].replace("s", "#"))
    raw: Path = out_dir / "_decoding.mp3"
    raw.write_bytes(archive.read(name))
    samples, rate = sf.read(raw, dtype="float32", always_2d=True)
    raw.unlink()
    mono: np.ndarray = _trimmed(samples.mean(axis=1), rate)
    expect: float = _A4_HZ * 2.0 ** ((key - _A4_KEY) / 12.0)
    cents: float = pitch_cents(mono, rate, expect)
    if abs(cents) > _MAX_OFFSET_CENTS:
        logger.warning("DROPPED %s: named %s (MIDI %d) but sounds %+.0f cents from it",
                       Path(name).name, match[1], key, cents)
        return None
    out: str = f"cello-{key}-{match[2]}-{match[3]}.wav"
    sf.write(out_dir / out, mono, rate, subtype="PCM_16")
    return out, round(cents, 1)


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, required=True, help="the Strings.zip")
    parser.add_argument("--out", type=Path, required=True, help="folder for the WAVs")
    args = parser.parse_args()
    assert args.archive.is_file(), f"no such archive: {args.archive}"
    args.out.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(args.archive) as archive:
        wanted: list[str] = sorted(n for n in archive.namelist() if _NAME.search(n))
        assert wanted, f"no arco-normal cello samples in {args.archive}"
        logger.info("%d arco-normal cello samples", len(wanted))
        written: list[tuple[str, float]] = [
            done for done in (_one(archive, name, args.out) for name in wanted)
            if done is not None]
    offsets: dict[str, float] = dict(written)
    lines: list[str] = [
        "# The measured pitch of each Philharmonia cello sample over its body, in cents from",
        "# A440 equal temperament, written by tools/prepare_philharmonia_cello.py. Measurements,",
        "# not intentions: the patch built from these starts its intonation loop from them, then",
        "# cancels each sample's pitch as the render plays it (tools/research/probe_patch_intonation.py).",
        "# Never edit by hand -- re-prepare instead.",
        *(f"{name}: {cents}" for name, cents in sorted(offsets.items())),
    ]
    (args.out / "pitch.yaml").write_text("\n".join(lines) + "\n", encoding="utf-8")
    logger.info("%d samples written to %s (%d dropped)", len(offsets), args.out,
                len(wanted) - len(offsets))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
