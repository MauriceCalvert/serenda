"""Encode the distribution audio from the tagged lossless publish master."""
import subprocess
from pathlib import Path

import imageio_ffmpeg

_MP3_QUALITY: str = "2"  # LAME variable bitrate, around 190 kbps for stereo.


def encode_mp3(flac: Path, *, destination: Path | None = None) -> Path:
    """Write the matching MP3 for a FLAC staged for publishing."""
    mp3: Path = destination if destination is not None else flac.with_suffix(".mp3")
    completed = subprocess.run(
        [imageio_ffmpeg.get_ffmpeg_exe(), "-nostdin", "-hide_banner", "-loglevel", "error",
         "-y", "-i", str(flac), "-map", "0:a:0", "-map_metadata", "0",
         "-c:a", "libmp3lame", "-q:a", _MP3_QUALITY, str(mp3)],
        capture_output=True, text=True,
    )
    assert completed.returncode == 0 and mp3.is_file() and mp3.stat().st_size, (
        f"Could not encode MP3 from {flac}: {completed.stderr.strip()}")
    return mp3
