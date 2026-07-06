"""Render a performance ``.human.mid`` to a tuned FLAC via portable FluidSynth.

The published render is the audition listening condition: Werckmeister III,
A4 = 415 Hz, the Christian Zell harpsichord soundfont, at the humanisation the
piece was performed with (0.35). Tuning is injected through a FluidSynth ``-f``
command file (see ``tuning``); the audio is FLAC (lossless, emitted natively by
FluidSynth's libsndfile -- no external encoder).

FluidSynth lives in the gitignored ``fluidsynth/`` folder (a junction in a
worktree), located by the same ``SERENDA_FLUIDSYNTH_DIR`` env contract the lab
uses. This is edge IO (A006/A008): defensive, and it throws -- never silently
degrades -- when the binary, soundfont, or a non-silent render is missing.
"""

import os
import struct
import subprocess
import tempfile
import wave
from pathlib import Path

import mido

from publisher import tuning

# FluidSynth discovery: the same env knob and default the lab honours
# (tools/lab/lab_core.py). Not a shared Python constant -- both edge tools read
# the one documented environment contract.
_FLUIDSYNTH_DIR: Path = Path(
    os.environ.get("SERENDA_FLUIDSYNTH_DIR", str(Path(__file__).resolve().parent.parent / "fluidsynth"))
)
_FLUIDSYNTH_EXE: Path = _FLUIDSYNTH_DIR / "bin" / "fluidsynth.exe"
DEFAULT_SOUNDFONT: str = "Harpsichord_Zell"

_SAMPLE_RATE: int = 44100
_GAIN: float = 0.7                 # master gain, matching the lab HQ render
_SILENCE_PEAK: int = 100           # 16-bit peak at/below which a render is silent
_RENDER_TIMEOUT_S: int = 300


def _fluidsynth(*, sf2: Path, mid: Path, out: Path, tuning_file: Path, fmt: str) -> None:
    """Fast-render ``mid`` through ``sf2`` to ``out`` in ``fmt`` (wav|flac),
    applying the tuning command file. ``-ni`` = batch, no shell, no MIDI-in."""
    proc = subprocess.run(
        [
            str(_FLUIDSYNTH_EXE), "-ni",
            "-g", str(_GAIN),
            "-r", str(_SAMPLE_RATE),
            "-f", str(tuning_file),
            "-T", fmt,
            "-F", str(out),
            str(sf2), str(mid),
        ],
        capture_output=True,
        text=True,
        timeout=_RENDER_TIMEOUT_S,
    )
    assert proc.returncode == 0 and out.exists(), (
        f"fluidsynth render failed (exit {proc.returncode}): {proc.stderr[-500:]}"
    )


def _wav_is_silent(path: Path) -> bool:
    """Peak-amplitude test on a 16-bit PCM wav (the lab's probe, sans audioop)."""
    with wave.open(str(path), "rb") as wf:
        assert wf.getsampwidth() == 2, "expected 16-bit PCM from fluidsynth"
        remaining: int = wf.getnframes()
        while remaining > 0:
            chunk: bytes = wf.readframes(min(remaining, 65536))
            remaining -= 65536
            if not chunk:
                break
            samples = struct.unpack(f"<{len(chunk) // 2}h", chunk)
            if max(abs(s) for s in samples) > _SILENCE_PEAK:
                return False
    return True


def _remap_to_program0(mid_path: Path, dest: Path) -> Path:
    """Copy ``mid_path`` with every program_change set to 0. Single-instrument
    soundfonts (the Zell harpsichord) keep their preset at program 0, but
    serenda .mids select program 6 -- so an unremapped render is silent."""
    mid = mido.MidiFile(str(mid_path))
    for track in mid.tracks:
        for msg in track:
            if msg.type == "program_change":
                msg.program = 0
    mid.save(str(dest))
    return dest


def fluidsynth_available() -> bool:
    return _FLUIDSYNTH_EXE.exists() and (_FLUIDSYNTH_DIR / f"{DEFAULT_SOUNDFONT}.sf2").exists()


def render_flac(
    *,
    human_mid: Path,
    out_flac: Path,
    degree_cents: list[float],
    a4_hz: float = tuning.DEFAULT_A4_HZ,
    soundfont: str = DEFAULT_SOUNDFONT,
) -> Path:
    """Render ``human_mid`` to ``out_flac`` under the ``degree_cents`` tuning at
    ``a4_hz``, with ``soundfont``. Returns ``out_flac``."""
    assert human_mid.exists(), f"no performance MIDI to render: {human_mid}"
    sf2: Path = _FLUIDSYNTH_DIR / f"{soundfont}.sf2"
    assert _FLUIDSYNTH_EXE.exists(), (
        f"FluidSynth not found at {_FLUIDSYNTH_EXE}; set SERENDA_FLUIDSYNTH_DIR "
        f"or restore the fluidsynth/ folder (a junction in a worktree)"
    )
    assert sf2.exists(), f"soundfont not found: {sf2}"

    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir: Path = Path(tmp)
        tuning_file: Path = tuning.write_tuning_file(
            tmp_dir / "werck3.tune", degree_cents, a4_hz,
        )
        # Probe with a WAV render to detect the single-instrument silent case;
        # remap program->0 when silent. Then re-probe whatever source we settle
        # on and assert it is NOT silent -- the FLAC uses the same source, synth
        # and tuning, so a non-silent probe guarantees a non-silent FLAC (never
        # ship silence undetected).
        probe: Path = tmp_dir / "probe.wav"
        _fluidsynth(sf2=sf2, mid=human_mid, out=probe, tuning_file=tuning_file, fmt="wav")
        source: Path = human_mid
        if _wav_is_silent(probe):
            source = _remap_to_program0(human_mid, tmp_dir / "program0.mid")
            reprobe: Path = tmp_dir / "reprobe.wav"
            _fluidsynth(sf2=sf2, mid=source, out=reprobe, tuning_file=tuning_file, fmt="wav")
            assert not _wav_is_silent(reprobe), (
                f"{human_mid.name} renders silent even after program->0 remap; "
                f"it has no audible notes for soundfont {sf2.stem}"
            )
        out_flac.parent.mkdir(parents=True, exist_ok=True)
        _fluidsynth(sf2=sf2, mid=source, out=out_flac, tuning_file=tuning_file, fmt="flac")
    assert out_flac.stat().st_size > 0, f"empty FLAC render: {out_flac}"
    return out_flac
