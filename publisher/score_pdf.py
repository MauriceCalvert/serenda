"""Engrave a composed piece to a LilyPond PDF, branded "Serenda" + a date.

The engine's notation edge (``output.engrave.engrave_score``) writes a ``.ly``
and a compressed ``.mxl``; it never compiles a PDF. The publisher does: it
engraves the SAME composed score to a throwaway ``.ly`` (with the publisher's own
header credit and Roman-month date), compiles it to PDF with the installed
LilyPond binary, keeps the ``.mxl`` as generator output, and discards the ``.ly``
(it lives only in a temp dir). Edge IO (A008): defensive, throws when LilyPond
is absent or the compile fails.
"""

import glob
import shutil
import subprocess
import tempfile
from pathlib import Path

from publisher import _paths  # noqa: F401  (bootstraps <root>/src before the engine import)
from output.engrave import engrave_score

_COMPILE_TIMEOUT_S: int = 180
# Where a Windows LilyPond installs when it is not on PATH (the notation tests
# use the same discovery). Newest install wins.
_LILYPOND_GLOBS: tuple[str, ...] = (
    r"C:\Program Files\lilypond-*\bin\lilypond.exe",
    r"C:\Program Files (x86)\lilypond-*\bin\lilypond.exe",
)


def find_lilypond() -> Path:
    """Locate the LilyPond binary: PATH first, then the standard install glob."""
    on_path: str | None = shutil.which("lilypond")
    if on_path is not None:
        return Path(on_path)
    for pattern in _LILYPOND_GLOBS:
        hits: list[str] = sorted(glob.glob(pattern))
        if hits:
            return Path(hits[-1])
    raise AssertionError(
        "LilyPond not found: put lilypond(.exe) on PATH or install it under "
        r"'C:\Program Files\lilypond-*' (the PDF step needs it)"
    )


def engrave_pdf(
    *,
    result: object,
    out_pdf: Path,
    out_mxl: Path,
    composer: str,
    composed_on: str,
) -> Path:
    """Engrave ``result`` (a driver.ComposeResult) to ``out_pdf`` and copy the
    engraved compressed MusicXML to ``out_mxl``. The ``.ly`` is not kept.

    ``result`` must carry the resolved inputs (brief/scoring/tempo) the engine
    surfaces; ``composer``/``composed_on`` become the header credit and date.

    The engraved PDF and ``.mxl`` stay the clean urtext the operator auditions,
    but the bundle always ships the operator timeline (annotation.md S8): a
    ``<out_mxl stem>.timeline.txt`` beside the MusicXML, generated from the same
    plan/scores. It is the operator's reading-order companion for a score he
    cannot read as notation."""
    assert result.brief is not None and result.scoring is not None and result.tempo is not None, (
        "publish PDF needs a ComposeResult carrying brief/scoring/tempo; "
        "compose() populates them"
    )
    lilypond: Path = find_lilypond()
    out_pdf.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        stem: Path = Path(tmp) / "score"
        mxl_path, ly_path = engrave_score(
            notes=result.notes,
            grid=result.plan.harmonic_grid,
            brief=result.brief,
            scoring=result.scoring,
            total_bars=result.plan.total_bars,
            tempo_bpm=result.tempo,
            out_stem=stem,
            composer=composer,
            composed_on=composed_on,
            plan=result.plan,
            scores=result.scores,
            timeline=True,          # the operator companion; PDF/MXL stay clean
        )
        # Compile to the plain temp stem (never a publish path, which may carry
        # a '#' from a sharp key), then copy the PDF to its destination.
        proc = subprocess.run(
            [str(lilypond), "-dno-point-and-click", "-o", str(stem), str(ly_path)],
            capture_output=True,
            text=True,
            timeout=_COMPILE_TIMEOUT_S,
        )
        pdf_tmp: Path = stem.with_suffix(".pdf")
        assert proc.returncode == 0 and pdf_tmp.exists(), (
            f"LilyPond compile failed (exit {proc.returncode}): {proc.stderr[-600:]}"
        )
        out_pdf.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(pdf_tmp, out_pdf)
        shutil.copyfile(mxl_path, out_mxl)
        timeline_tmp: Path = stem.parent / f"{stem.name}.timeline.txt"
        assert timeline_tmp.exists(), (
            f"the annotator did not write {timeline_tmp.name}; timeline=True was passed"
        )
        shutil.copyfile(timeline_tmp, out_mxl.parent / f"{out_mxl.stem}.timeline.txt")
    return out_pdf
