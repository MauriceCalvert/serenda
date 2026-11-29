"""Compile an engraved LilyPond ``.ly`` to a PDF at the IO edge (A008).

``engrave_score`` writes the ``.ly``; this is the one place that turns it into a
PDF, shared by the compose path (``driver_outputs``) and the publisher
(``publisher/score_pdf``) so there is a single LilyPond-invocation implementation
(A007). Edge IO, defensive: it throws when LilyPond is absent or the compile
fails, with a message that names the fix.

The ``.ly`` is copied into a temp dir under a plain ``score`` stem before
compiling, so a source path carrying a ``#`` (an internal sharp home key, e.g.
``prelude_F#_42.ly``) never reaches LilyPond -- which reads ``#`` as the Scheme
prefix and mis-parses the filename. The destination ``out_pdf`` may carry the
``#`` freely; it is only a file copy, never a LilyPond argument.
"""

import glob
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

_COMPILE_TIMEOUT_S: int = 180
_WINDOWS_ACCESS_VIOLATION: int = 0xC0000005

# Where a Windows LilyPond installs when it is not on PATH. Newest install wins.
_LILYPOND_GLOBS: tuple[str, ...] = (
    r"C:\Program Files\lilypond-*\bin\lilypond.exe",
    r"C:\Program Files (x86)\lilypond-*\bin\lilypond.exe",
)


def _winget_lilypond(root: str | None, location: str) -> Path | None:
    if not root:
        return None
    winget = Path(root) / location / "WinGet"
    linked = winget / "Links" / "lilypond.exe"
    if linked.is_file():
        return linked.resolve()
    for path in sorted(winget.glob("Packages/LilyPond.LilyPond_*/**/bin/lilypond.exe"), reverse=True):
        if path.is_file():
            return path
    return None


def lilypond_path() -> Path | None:
    """The LilyPond binary if installed (PATH first, then WinGet and the standard glob), else
    None -- the non-raising probe a best-effort caller uses to skip the PDF when
    LilyPond is absent rather than fail the whole render."""
    on_path: str | None = shutil.which("lilypond")
    if on_path is not None:
        return Path(on_path)
    for root, location in (("LOCALAPPDATA", "Microsoft"), ("ProgramFiles", ""), ("ProgramW6432", "")):
        found = _winget_lilypond(os.environ.get(root), location)
        if found is not None:
            return found
    for pattern in _LILYPOND_GLOBS:
        hits: list[str] = sorted(glob.glob(pattern))
        if hits:
            return Path(hits[-1])
    return None


def find_lilypond() -> Path:
    """Locate the LilyPond binary: PATH first, then WinGet and standard install paths."""
    found: Path | None = lilypond_path()
    if found is not None:
        return found
    raise AssertionError(
        "LilyPond not found: put lilypond(.exe) on PATH or install it under "
        r"'C:\Program Files\lilypond-*' (the PDF step needs it). Pass --no-pdf "
        "to skip the PDF."
    )


def compile_pdf(*, ly_path: Path, out_pdf: Path) -> Path:
    """Compile ``ly_path`` to ``out_pdf`` with the installed LilyPond; returns
    ``out_pdf``. Compiles through a temp ``score`` stem (``#``-safe, see the
    module docstring), then copies the PDF to its destination."""
    assert ly_path.exists(), f"cannot compile a PDF: {ly_path} does not exist"
    lilypond: Path = find_lilypond()
    out_pdf.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        stem: Path = Path(tmp) / "score"
        safe_ly: Path = stem.with_suffix(".ly")
        shutil.copyfile(ly_path, safe_ly)
        command = [str(lilypond), "-dno-point-and-click", "-o", str(stem), str(safe_ly)]
        pdf_tmp = stem.with_suffix(".pdf")
        proc = subprocess.run(command, capture_output=True, text=True, timeout=_COMPILE_TIMEOUT_S)
        if os.name == "nt" and proc.returncode == _WINDOWS_ACCESS_VIOLATION:
            pdf_tmp.unlink(missing_ok=True)
            proc = subprocess.run(command, capture_output=True, text=True, timeout=_COMPILE_TIMEOUT_S)
        assert proc.returncode == 0 and pdf_tmp.exists(), (
            f"LilyPond compile failed (exit {proc.returncode}) for {ly_path.name}: "
            f"{(proc.stderr or proc.stdout)[-600:] or 'LilyPond produced no diagnostics.'}"
        )
        shutil.copyfile(pdf_tmp, out_pdf)
    return out_pdf
