"""The score video of a published piece (publish ``--video``): the engraved score scrolling under a
cursor that follows the bundle's own FLAC, letterboxed to the band the staves use.

Four steps, all in a throwaway work dir; only ``<stem>.mp4`` reaches the staging dir:

1. engrave the SAME score the PDF shows (``score_pdf.engrave_ly``) with a ``\\midi`` block --
   ly2video reads the ``.ly`` and refuses one without;
2. build the beatmap that re-times LilyPond's MIDI to the ``.human.mid`` the FLAC was rendered
   from (``video_beatmap``);
3. run the vendored ly2video (``src/vendor/ly2video``, a GPL-3 fork) as a SEPARATE PROCESS -- it is
   never imported, so Serenda's own code stays outside the GPL -- with the FLAC as its soundtrack,
   then refuse a video whose engraving does not keep the score's time;
4. letterbox it and mux it over the FLAC (``video_letterbox``).

Any failure throws, and the publisher writes no bundle: a video that was asked for is never
skipped. Edge IO (A008).
"""

import logging
import os
import subprocess
import sys
import tempfile
from fractions import Fraction
from pathlib import Path

import imageio_ffmpeg

from common.constants import QUARTERS_PER_WHOLE, VIDEO_HEIGHT_PX, VIDEO_WIDTH_PX
from output.ornament_realise import realise_ornaments
from output.pdf_compile import find_lilypond
from publisher import score_pdf, video_beatmap, video_letterbox

_logger: logging.Logger = logging.getLogger("publisher")

_LY2VIDEO: str = "vendor.ly2video.cli"
_DPI: int = 165               # the score image's resolution: staves legible at 1080p
_AVI_QUALITY: int = 2         # ly2video's intermediate, ffmpeg -q:v (1 best .. 31 worst)
_LY2VIDEO_TIMEOUT_S: int = 3600
_LY: str = "score"            # the work dir's stem: no '#' (an internal sharp key) reaches LilyPond


def render_video(
    *, result: object, staging: Path, trace_name: str, composer: str, composed_on: str,
    annotate: bool,
) -> Path:
    """Write ``staging/<trace_name>.mp4`` from ``result`` (a driver.ComposeResult) and the staged
    ``.mid``, ``.human.mid`` and ``.flac``; returns its path. ``composer``, ``composed_on`` and
    ``annotate`` are the PDF's, so the video engraves the PDF's score."""
    mid, human_mid, flac = (staging / f"{trace_name}{suffix}" for suffix in (".mid", ".human.mid", ".flac"))
    missing: list[str] = [p.name for p in (mid, human_mid, flac) if not p.is_file()]
    assert not missing, f"the score video needs the staged {missing}: render the FLAC before the video"
    ffmpeg: str = imageio_ffmpeg.get_ffmpeg_exe()
    out: Path = staging / f"{trace_name}.mp4"
    with tempfile.TemporaryDirectory() as tmp:
        work: Path = Path(tmp)
        video, band = render_motion(result=result, work=work, mid=mid, human_mid=human_mid, flac=flac,
                                    composer=composer, composed_on=composed_on, annotate=annotate)
        _logger.info("score video %s: letterbox top %d height %d", out.name, *band)
        video_letterbox.mux(ffmpeg=ffmpeg, video=video, flac=flac, band=band, out=out)
    return out


def render_motion(*, result: object, work: Path, mid: Path, human_mid: Path, flac: Path,
                  composer: str, composed_on: str, annotate: bool) -> tuple[Path, tuple[int, int]]:
    """Render one movement's scrolling score against its own performance timeline."""
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    score_pdf.engrave_ly(result=result, out_stem=work / _LY, composer=composer,
                         composed_on=composed_on, annotate=annotate, midi=True)
    video_beatmap.write_beatmap(mid=mid, human_mid=human_mid, out=work / f"{_LY}.beatmap")
    _run_ly2video(work=work, audio=flac, ffmpeg=ffmpeg)
    written = {Fraction(note.onset) * QUARTERS_PER_WHOLE for note in result.notes}
    sounded = realise_ornaments(notes=result.notes, grid=result.plan.harmonic_grid)
    ornament_attacks = {Fraction(note.onset) * QUARTERS_PER_WHOLE for note in sounded} - written
    video_beatmap.assert_same_timeline(
        mid=mid, lilypond_midi=work / f"{_LY}.lilypond.midi", ornament_attacks=ornament_attacks,
    )
    crop: tuple[int, int, int, int] = video_letterbox.detect_crop(ffmpeg=ffmpeg, video=work / "notes.avi")
    band: tuple[int, int] = video_letterbox.score_band(crop)
    return work / "notes.avi", band


def _run_ly2video(*, work: Path, audio: Path, ffmpeg: str) -> None:
    """Run the vendored ly2video on ``work/score.ly`` in its own process, writing ``work/notes.avi``
    and LilyPond's MIDI of the score to ``work/score.lilypond.midi``. Its temp files go under
    ``work`` too (TEMP/TMP point there), so a failed run leaves nothing behind."""
    cmd: list[str] = [
        sys.executable, "-m", _LY2VIDEO, "-i", f"{_LY}.ly", "-o", "notes.avi",
        "-b", f"{_LY}.beatmap", "--save-midi", f"{_LY}.lilypond.midi", "--audio", str(audio),
        "--ffmpeg", ffmpeg, "--lilypond", str(find_lilypond()),
        "-x", str(VIDEO_WIDTH_PX), "-y", str(VIDEO_HEIGHT_PX), "-r", str(_DPI), "-q", str(_AVI_QUALITY),
        "-p", "0,0",
    ]
    env: dict[str, str] = {**os.environ, "TEMP": str(work), "TMP": str(work), "TMPDIR": str(work)}
    proc = subprocess.run(cmd, cwd=work, env=env, capture_output=True, timeout=_LY2VIDEO_TIMEOUT_S)
    log: str = (proc.stdout + proc.stderr).decode("utf-8", errors="replace")
    _logger.debug("ly2video:\n%s", log)
    assert proc.returncode == 0 and (work / "notes.avi").is_file(), (
        f"ly2video failed (exit {proc.returncode}); the publish is refused. Its output ends:\n{log[-1500:]}")
