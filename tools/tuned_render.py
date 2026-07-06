"""Render a .mid to .wav through FluidSynth under a Scala temperament.

The operator's audition listening condition (2026-07-05): Werckmeister III
(data/tuning/werck3.scl, centred on C) at A4 = 415 Hz, on the sampled
harpsichord. The temperament + pitch standard are compiled to one MTS key
table (tuning_scl.key_cents) and installed via a FluidSynth command file
(-f) before playback; the WAV lands next to the .mid as
``<stem>.<scl>-a<hz>.wav``. FluidSynth discovery and the silent-preset
fallback reuse tools/lab/lab_core (the repo's one FluidSynth home).

Usage:
    python tools/tuned_render.py --mid D:\\Downloads\\piece.human.mid
        [--scl data/tuning/werck3.scl] [--a4 415] [--sf2 Harpsichord_Zell]
"""

import argparse
import logging
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "lab"))

from lab_core import (  # noqa: E402  (the repo's FluidSynth home)
    FLUIDSYNTH_DIR,
    FLUIDSYNTH_EXE,
    SF2_PREFERRED_DEFAULT,
    _wav_is_silent,
    list_soundfonts,
)
from tuning_scl import key_cents, parse_scl, tuning_commands  # noqa: E402

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
_logger: logging.Logger = logging.getLogger("tuned_render")

_ROOT: Path = Path(__file__).resolve().parent.parent
_DEFAULT_SCL: Path = _ROOT / "data" / "tuning" / "werck3.scl"
_GAIN: str = "0.7"        # the lab's HQ render gain (peaks ~ -12 dBFS, no clipping)
_RATE: str = "44100"
_RENDER_TIMEOUT_S: int = 300
# A gentle chamber around the dry close-miked harpsichord (operator verdict
# 2026-07-05: the near-dry default render reads "harsh, lacks fluidity" -- the
# .human.mid carries no reverb sends, so the room lives here). FluidSynth
# defaults: room-size 0.2, damp 0.0, width 0.5, level 0.9.
_REVERB: tuple[str, ...] = (
    "-o", "synth.reverb.room-size=0.55",
    "-o", "synth.reverb.damp=0.35",
    "-o", "synth.reverb.width=1.0",
    "-o", "synth.reverb.level=0.75",
)


def _fluidsynth(sf2: Path, mid: Path, wav: Path, cmd_file: Path) -> None:
    proc = subprocess.run(
        [str(FLUIDSYNTH_EXE), "-ni", "-g", _GAIN, "-r", _RATE, *_REVERB,
         "-f", str(cmd_file), "-F", str(wav), str(sf2), str(mid)],
        capture_output=True, text=True, timeout=_RENDER_TIMEOUT_S,
    )
    assert proc.returncode == 0 and wav.exists(), (
        f"fluidsynth render failed (exit {proc.returncode}): {proc.stderr[-500:]}"
    )
    assert "Unknown setting" not in proc.stderr and "Unknown setting" not in proc.stdout, (
        f"fluidsynth rejected a setting: {proc.stderr[-300:] or proc.stdout[-300:]}"
    )


def render_tuned(*, mid: Path, scl: Path, a4_hz: float, sf2_name: str) -> Path:
    """Render ``mid`` under the ``scl`` temperament anchored at ``a4_hz`` and
    return the WAV path. Mirrors lab_core.render_wav's silent-preset fallback
    (single-instrument fonts keep their preset at program 0 while serenda
    .mids select program 6): a silent first render is re-run with every
    program_change remapped to 0."""
    assert mid.exists(), f"no such midi file: {mid}"
    assert scl.exists(), f"no such .scl file: {scl}"
    fonts: list[str] = list_soundfonts()
    assert FLUIDSYNTH_EXE.exists() and fonts, (
        f"FluidSynth not available (exe: {FLUIDSYNTH_EXE}, fonts: {fonts}); "
        f"set SERENDA_FLUIDSYNTH_DIR or restore the fluidsynth/ folder"
    )
    assert sf2_name in fonts, f"soundfont {sf2_name!r} not in {fonts}"
    sf2: Path = FLUIDSYNTH_DIR / f"{sf2_name}.sf2"
    cents = key_cents(parse_scl(scl.read_text(encoding="ascii")), a4_hz)
    wav: Path = mid.with_suffix(f".{scl.stem}-a{a4_hz:g}.wav")
    cmd_file: Path = wav.with_suffix(".fscmd")
    cmd_file.write_text(tuning_commands(cents), encoding="ascii")
    _fluidsynth(sf2=sf2, mid=mid, wav=wav, cmd_file=cmd_file)
    if _wav_is_silent(path=wav):
        import mido
        remapped: Path = mid.with_suffix(".p0.mid")
        m = mido.MidiFile(str(mid))
        for track in m.tracks:
            for msg in track:
                if msg.type == "program_change":
                    msg.program = 0
        m.save(str(remapped))
        _fluidsynth(sf2=sf2, mid=remapped, wav=wav, cmd_file=cmd_file)
        remapped.unlink()
    cmd_file.unlink()
    return wav


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Render a .mid to .wav under a Scala temperament.")
    parser.add_argument("--mid", required=True, nargs="+", metavar="MID",
                        help="one or more .mid files to render")
    parser.add_argument("--scl", default=str(_DEFAULT_SCL), metavar="SCL",
                        help="Scala temperament file (default werck3.scl)")
    parser.add_argument("--a4", type=float, default=415.0, metavar="HZ",
                        help="master pitch: A4 frequency (default 415)")
    parser.add_argument("--sf2", default=SF2_PREFERRED_DEFAULT,
                        help="soundfont stem in the fluidsynth folder")
    args = parser.parse_args()
    for mid in args.mid:
        wav = render_tuned(mid=Path(mid), scl=Path(args.scl),
                           a4_hz=args.a4, sf2_name=args.sf2)
        _logger.info("wrote %s", wav)


if __name__ == "__main__":
    main()
