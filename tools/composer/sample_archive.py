"""Read selected members from a pinned public sample ZIP by HTTPS range."""

import hashlib
from dataclasses import dataclass
from io import SEEK_CUR, SEEK_END, SEEK_SET
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.request import Request, urlopen

_TIMEOUT = 15
_MAX_READ = 32 * 1024 * 1024


def blob_id(data: bytes) -> str:
    header = f"blob {len(data)}{chr(0)}".encode("ascii")
    return hashlib.sha1(header + data).hexdigest()


def atomic_asset(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=path.parent, suffix=".part", delete=False) as pending:
        temporary = Path(pending.name)
    try:  # lawcheck: L001 never publish or leave an incomplete asset if writing fails
        temporary.write_bytes(data)
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


@dataclass(frozen=True)
class ArchiveSource:
    url: str
    size: int
    index_start: int
    index_sha256: str
    index_name: str

def _range(source: ArchiveSource, start: int, stop: int) -> bytes:
    assert 0 <= start < stop <= source.size and stop - start <= _MAX_READ, "Sample archive member has unexpected bounds."
    request = Request(f"{source.url}?bytes={start}-{stop - 1}", headers={"Range":f"bytes={start}-{stop - 1}"})
    with urlopen(request, timeout=_TIMEOUT) as response:
        assert response.status == 206 and response.headers.get("Content-Range") == f"bytes {start}-{stop - 1}/{source.size}", (
            "The sample server did not return the requested archive section. Retry later. No full archive was downloaded.")
        data = response.read(stop - start + 1)
    assert len(data) == stop - start, "The sample server sent a partial sample. Retry the download."
    return data


class RemoteWaveArchive:
    """Seekable read-only view for the standard ZIP parser, with a pinned local index."""

    def __init__(self, cache: Path, source: ArchiveSource) -> None:
        self.source = source
        index = cache / source.index_name
        saved = index.read_bytes() if index.is_file() else b""
        if hashlib.sha256(saved).hexdigest() != source.index_sha256:
            saved = _range(source, source.index_start, source.size)
            assert hashlib.sha256(saved).hexdigest() == source.index_sha256, "The sample archive index changed. Update Serenda."
            atomic_asset(index, saved)
        self.index = saved
        self.position = 0
        self.window_start = 0
        self.window = b""

    def seekable(self) -> bool:
        return True

    def tell(self) -> int:
        return self.position

    def seek(self, offset: int, whence: int = SEEK_SET) -> int:
        base = {SEEK_SET:0, SEEK_CUR:self.position, SEEK_END:self.source.size}[whence]
        self.position = base + offset
        assert 0 <= self.position <= self.source.size, "Sample archive seek is outside the pinned archive."
        return self.position

    def prefetch(self, start: int, stop: int) -> None:
        if self.window_start <= start and stop <= self.window_start + len(self.window):
            return
        self.window = _range(self.source, start, stop)
        self.window_start = start

    def read(self, size: int = -1) -> bytes:
        start = self.position
        stop = self.source.size if size < 0 else min(self.source.size, start + size)
        if start == stop:
            return b""
        self.position = stop
        if start >= self.source.index_start:
            return self.index[start - self.source.index_start:stop - self.source.index_start]
        if self.window_start <= start and stop <= self.window_start + len(self.window):
            return self.window[start - self.window_start:stop - self.window_start]
        return _range(self.source, start, stop)
