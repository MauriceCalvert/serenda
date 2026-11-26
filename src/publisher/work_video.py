"""Join movement scores on the same timeline as the rendered work."""

import logging
from pathlib import Path
import subprocess
import tempfile

import imageio_ffmpeg
import mido
import soundfile

from common.constants import VIDEO_WIDTH_PX
from driver import ComposeResult
from publisher.score_video import render_motion

_FPS = 30
_LOGGER = logging.getLogger("publisher")


def _frames(ffmpeg: str, videos: list[Path], bands: list[tuple[int, int]], starts: list[float], flac: Path, out: Path) -> None:
    top = min(y for y, _ in bands)
    height = max(y + h for y, h in bands) - top
    boundaries = [round(s * _FPS) for s in starts]
    filters = []
    inputs = []
    for i, path in enumerate(videos):
        inputs.extend(("-i", str(path)))
        frames = boundaries[i + 1] - boundaries[i]
        filters.append(f"[{i}:v]fps={_FPS},crop={VIDEO_WIDTH_PX}:{height}:0:{top},"
                       f"tpad=stop_mode=clone:stop={frames},trim=end_frame={frames},setpts=PTS-STARTPTS[v{i}]")
    joined = "".join(f"[v{i}]" for i in range(len(videos)))
    proc = subprocess.run(
        [ffmpeg, "-nostdin", "-loglevel", "error", "-n", *inputs, "-i", str(flac),
         "-filter_complex", ";".join([*filters, f"{joined}concat=n={len(videos)}:v=1:a=0[video]"]),
         "-map", "[video]", "-map", f"{len(videos)}:a", "-pix_fmt", "yuv420p",
         "-c:v", "libx264", "-crf", "16", "-tune", "stillimage", "-c:a", "aac", "-b:a", "320k",
         "-movflags", "+faststart", "-shortest", str(out)],
        capture_output=True, text=True, errors="replace")
    assert proc.returncode == 0 and out.is_file(), f"Assembly video mux failed: {proc.stderr[-1500:]}"


def render_work_video(*, results: tuple[ComposeResult, ...], flac: Path, out: Path, composer: str,
                      composed_on: str, gap_seconds: float, annotate: bool = False) -> None:
    """Render movement scrolls separately, then mux the original continuous FLAC under one video."""
    videos: list[Path] = []
    bands: list[tuple[int, int]] = []
    starts = [0.0]
    with tempfile.TemporaryDirectory() as tmp, soundfile.SoundFile(flac) as audio:
        for index, result in enumerate(results):
            _LOGGER.info("Creating score video for movement %d of %d", index + 1, len(results))
            assert result.mid_path and result.human_mid_path, "A movement video needs its score and performance MIDI."
            end = starts[-1] + mido.MidiFile(result.human_mid_path).length + gap_seconds
            if index == len(results) - 1:
                end = audio.frames / audio.samplerate
            work = Path(tmp) / str(index)
            work.mkdir()
            clip = work / "performance.flac"
            first, last = (round(s * audio.samplerate) for s in (starts[-1], end))
            audio.seek(first)
            soundfile.write(clip, audio.read(last - first), audio.samplerate, subtype=audio.subtype)
            video, band = render_motion(result=result, work=work, mid=result.mid_path,
                                        human_mid=result.human_mid_path, flac=clip,
                                        composer=composer, composed_on=composed_on, annotate=annotate)
            videos.append(video)
            bands.append(band)
            starts.append(end)
        _LOGGER.info("Joining the movement videos")
        _frames(imageio_ffmpeg.get_ffmpeg_exe(), videos, bands, starts, flac, out)
