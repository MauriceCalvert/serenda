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
    annotate: bool = False,
) -> Path | None:
    """Engrave ``result`` (a driver.ComposeResult) to ``out_pdf`` (when ``pdf``)
    and copy the engraved compressed MusicXML to ``out_mxl``. The ``.ly`` is not
    kept. Returns the PDF path, or None when ``pdf`` is False (``--no-pdf``).

    ``result`` must carry the resolved inputs (brief/scoring/tempo) the engine
    surfaces; ``composer``/``composed_on`` become the header credit and date.

    ``annotate`` off (default) engraves a CLEAN URTEXT PDF -- a publication carries
    no analysis marks (operator 2026-07-21). ``annotate=True`` makes the PDF
    self-describing: the running boundary marks (modulations, the final cadence)
    engrave into the ``.ly`` and so into the PDF. Either way the ``.mxl`` stays clean
    urtext -- annotations reach the ``.ly`` only, never the MusicXML (operator
    2026-07-10: "annotations in the pdf, not in the mxl")."""
    out_mxl.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        mxl_path, ly_path = engrave_ly(
            result=result, out_stem=Path(tmp) / "score", composer=composer,
            composed_on=composed_on, annotate=annotate,
        )
        shutil.copyfile(mxl_path, out_mxl)
        if not pdf:
            return None
        return compile_pdf(ly_path=ly_path, out_pdf=out_pdf)


def engrave_ly(
    *,
    result: object,
    out_stem: Path,
    composer: str,
    composed_on: str,
    annotate: bool,
    midi: bool = False,
) -> tuple[Path, Path]:
    """Engrave ``result`` (a driver.ComposeResult) to ``<out_stem>.mxl`` and ``<out_stem>.ly``: the ONE
    statement of the publish engraving, shared by the PDF and the score video
    (``publisher.score_video``), so the video shows exactly the PDF's score. ``midi`` adds the
    ``\\midi`` block the video needs (LilyPond's own MIDI of the engraving); the PDF never sets it."""
    assert result.brief is not None and result.scoring is not None and result.tempo is not None, (
        "publish engraving needs a ComposeResult carrying brief/scoring/tempo; "
        "compose() populates them"
    )
    return engrave_score(
        notes=result.notes,
        grid=result.plan.harmonic_grid,
        brief=result.brief,
        scoring=result.scoring,
        total_bars=result.plan.total_bars,
        tempo_bpm=result.tempo,
        out_stem=out_stem,
        composer=composer,
        composed_on=composed_on,
        plan=result.plan,
        scores=result.scores,
        annotate_lilypond=annotate,  # when on, annotations engrave into the PDF (.ly); MXL stays clean
        lilypond_midi=midi,
    )
