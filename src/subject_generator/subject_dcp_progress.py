"""A dependency-free progress meter for the DCP subject sweep.

On a TTY it redraws an in-place bar -- count/percent/elapsed/ETA plus a live postfix
(invertible/tenth/twelfth/stretto counts). Detached (a --log-file sweep watched with
tail), stdout is not a TTY, so the bar stays silent and the caller's throttled milestone
log carries progress to the file instead. No tqdm dependency (it is not declared in
pyproject, and the repo stays self-contained)."""

import sys
import time

_BAR_WIDTH: int = 28


def _hms(seconds: float) -> str:
    """seconds -> H:MM:SS (or MM:SS under an hour)."""
    total: int = int(seconds)
    hours, rem = divmod(total, 3600)
    minutes, secs = divmod(rem, 60)
    return f"{hours}:{minutes:02d}:{secs:02d}" if hours else f"{minutes:02d}:{secs:02d}"


class ProgressMeter:
    """An in-place progress bar. `update` advances one step and (on a TTY) redraws;
    `close` ends the line. `on` reports whether the bar is live, so the caller can fall
    back to milestone logging when it is not."""

    def __init__(self, total: int, desc: str, stream=None) -> None:
        self._total: int = max(1, total)
        self._desc: str = desc
        self._stream = stream if stream is not None else sys.stderr
        self._tty: bool = bool(getattr(self._stream, "isatty", lambda: False)())
        self._n: int = 0
        self._start: float = time.monotonic()

    @property
    def on(self) -> bool:
        return self._tty

    def update(self, postfix: str = "") -> None:
        self._n += 1
        if self._tty:
            self._draw(postfix=postfix)

    def _draw(self, postfix: str) -> None:
        frac: float = self._n / self._total
        filled: int = int(_BAR_WIDTH * frac)
        bar: str = "#" * filled + "-" * (_BAR_WIDTH - filled)
        elapsed: float = time.monotonic() - self._start
        rate: float = self._n / elapsed if elapsed > 0 else 0.0
        eta: float = (self._total - self._n) / rate if rate > 0 else 0.0  # lawcheck: L028 unit counts / (units/sec) = seconds, not musical units
        self._stream.write(
            f"\r{self._desc} [{bar}] {self._n}/{self._total} ({frac * 100:4.1f}%) "
            f"{_hms(elapsed)}<{_hms(eta)} {postfix}"
        )
        self._stream.flush()

    def close(self) -> None:
        if self._tty:
            self._stream.write("\n")
            self._stream.flush()
