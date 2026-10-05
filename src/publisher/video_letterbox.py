"""Letterbox the score video and lay the bundle's FLAC under it (publish ``--video``).

ly2video renders the scrolling score in a ``VIDEO_WIDTH_PX`` x ``VIDEO_HEIGHT_PX`` frame, the
staves a band across a white page. The letterbox keeps the full width and crops the height to
that band plus a margin, so a score of any staff count fits. The band is read across EVERY frame
of the video by ffmpeg's ``cropdetect`` on the NEGATED video (the ink becomes the bright content
cropdetect keeps; ``reset=0`` never forgets a row once seen). Two measured facts (2026-10-05,
the 013 duetto) set the filter:

- the video is limited-range YUV, whose white is luma 235: negated, the page reads 20, not 0, and
  a low limit keeps every row. So the luma is first stretched to full range (``scale``), where the
  negated page is 0;
- cropdetect keeps a row whose MEAN luma exceeds its limit. At limit 1 a row with ~7 px of ink in
  1920 counts (a notehead, a ledger line) and the 2-px cursor alone does not: it found rows
  418..673 where the ink spans 405..673. The stock limit 40 keeps little more than the staff lines
  (432..663) and crops the notes above and below them. What it still misses is a bare stem tip
  (2 px wide: rows 405..417 there; at most ~3.5 staff spaces, ~40 px at 165 dpi), which the
  ``_MARGIN_PX`` covers.

The mux holds the last frame (``tpad``) until the FLAC ends, carries the FLAC as AAC and ends
with the audio (``-shortest``), so the reverb tail plays under the final bar. A score video that
runs LONGER than the FLAC is refused: the beatmap ends where the performance ends, so the cursor
outrunning the sound means the two are not in sync.

Edge IO (A008): runs the ffmpeg binary that ``imageio-ffmpeg`` ships, as a separate process.
"""

import re
import subprocess
from pathlib import Path

import imageio_ffmpeg
import soundfile

from common.constants import VIDEO_HEIGHT_PX, VIDEO_WIDTH_PX

_CROPDETECT: str = "scale=in_range=tv:out_range=pc,negate,cropdetect=limit=1:round=2:reset=0"
_CROP_LINE: re.Pattern[str] = re.compile(r"crop=(\d+):(\d+):(\d+):(\d+)")
_MARGIN_PX: int = 48          # a bare stem tip cropdetect cannot see (~40 px), plus air
_YUV420_STEP_PX: int = 2      # yuv420p subsamples chroma 2x2: a crop's top and height must be even
_HOLD_PAST_AUDIO_S: float = 1.0  # tpad past the audio's end; -shortest cuts it back to the audio
_MUX_ARGS: tuple[str, ...] = (
    "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-tune", "stillimage",
    "-c:a", "aac", "-b:a", "320k", "-movflags", "+faststart", "-shortest",
)


def parse_crop(log: str) -> tuple[int, int, int, int]:
    """The (width, height, x, y) of cropdetect's LAST report in ``log`` (with ``reset=0`` it covers
    every frame). Refuses a log with no report, or a band outside the frame."""
    found: list[tuple[str, str, str, str]] = _CROP_LINE.findall(log)
    assert found, "cropdetect reported no crop: the score video shows no score -- read ly2video's output"
    width, height, x, y = (int(v) for v in found[-1])
    assert 0 < height and y + height <= VIDEO_HEIGHT_PX and 0 < width and x + width <= VIDEO_WIDTH_PX, (
        f"cropdetect's band {width}x{height} at ({x}, {y}) does not fit the "
        f"{VIDEO_WIDTH_PX}x{VIDEO_HEIGHT_PX} frame")
    return width, height, x, y


def score_band(crop: tuple[int, int, int, int]) -> tuple[int, int]:
    """(top, height) of the letterbox: the detected band plus ``_MARGIN_PX`` each side, clipped
    to the frame, top and height even (yuv420p halves both)."""
    _width, height, _x, y = crop
    top: int = _even(max(0, y - _MARGIN_PX))
    bottom: int = min(VIDEO_HEIGHT_PX, y + height + _MARGIN_PX)
    return top, _even(bottom - top)


def _even(px: int) -> int:
    """``px`` rounded down to the yuv420p chroma step."""
    return px - px % _YUV420_STEP_PX


def detect_crop(*, ffmpeg: str, video: Path) -> tuple[int, int, int, int]:
    """Run cropdetect over every frame of ``video`` and parse its band."""
    proc = subprocess.run(
        [ffmpeg, "-nostdin", "-hide_banner", "-i", str(video), "-vf", _CROPDETECT, "-f", "null", "-"],
        capture_output=True, text=True, errors="replace",
    )
    assert proc.returncode == 0, f"ffmpeg cropdetect failed on {video.name}: {proc.stderr[-600:]}"
    return parse_crop(proc.stderr)


def mux(*, ffmpeg: str, video: Path, flac: Path, band: tuple[int, int], out: Path) -> None:
    """Write ``out``: ``video`` cropped to ``band`` full-width, its last frame held to the FLAC's
    end, over the FLAC's audio."""
    video_s: float = imageio_ffmpeg.count_frames_and_secs(str(video))[1]
    audio_s: float = soundfile.info(str(flac)).duration
    assert video_s <= audio_s, (
        f"the score video runs {video_s:.2f} s but the FLAC {audio_s:.2f} s: the cursor would outrun "
        f"the performance, so the beatmap does not match the FLAC")
    top, height = band
    hold: float = audio_s - video_s + _HOLD_PAST_AUDIO_S
    filters: str = (f"crop={VIDEO_WIDTH_PX}:{height}:0:{top},"
                    f"tpad=stop_mode=clone:stop_duration={hold:.3f},format=yuv420p")
    proc = subprocess.run(
        [ffmpeg, "-nostdin", "-hide_banner", "-loglevel", "error", "-n", "-i", str(video),
         "-i", str(flac), "-map", "0:v", "-map", "1:a", "-vf", filters, *_MUX_ARGS, str(out)],
        capture_output=True, text=True, errors="replace",
    )
    assert proc.returncode == 0 and out.is_file(), f"ffmpeg mux failed for {out.name}: {proc.stderr[-600:]}"
