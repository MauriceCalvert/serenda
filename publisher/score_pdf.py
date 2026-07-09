"""Engrave a composed piece to a LilyPond PDF, branded "Serenda" + a date.

The engine's notation edge (``output.engrave.engrave_score``) writes a ``.ly``
and a compressed ``.mxl``; it never compiles a PDF. The publisher does: it
engraves the SAME composed score to a throwaway ``.ly`` (with the publisher's own
header credit and Roman-month date), compiles it to PDF via
``output.pdf_compile.compile_pdf`` (the one LilyPond-invocation implementation,
shared with the compose path -- A007), keeps the ``.mxl`` as generator output,
and discards the ``.ly`` (it lives only in a temp dir). Edge IO (A008):
defensive. ``pdf=False`` (the CLI ``--no-pdf``) skips the compile but still
emits the ``.mxl`` and the operator timeline.
"""

import shutil
import tempfile
from pathlib import Path

from publisher import _paths  # noqa: F401  (bootstraps <root>/src before the engine import)
from output.engrave import engrave_score
from output.pdf_compile import compile_pdf


def engrave_pdf(
    *,
    result: object,
    out_pdf: Path,
    out_mxl: Path,
    composer: str,
    composed_on: str,
    pdf: bool = True,
) -> Path | None:
    """Engrave ``result`` (a driver.ComposeResult) to ``out_pdf`` (when ``pdf``)
    and copy the engraved compressed MusicXML to ``out_mxl``. The ``.ly`` is not
    kept. Returns the PDF path, or None when ``pdf`` is False (``--no-pdf``).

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
    out_mxl.parent.mkdir(parents=True, exist_ok=True)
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
        shutil.copyfile(mxl_path, out_mxl)
        timeline_tmp: Path = stem.parent / f"{stem.name}.timeline.txt"
        assert timeline_tmp.exists(), (
            f"the annotator did not write {timeline_tmp.name}; timeline=True was passed"
        )
        shutil.copyfile(timeline_tmp, out_mxl.parent / f"{out_mxl.stem}.timeline.txt")
        if not pdf:
            return None
        return compile_pdf(ly_path=ly_path, out_pdf=out_pdf)
