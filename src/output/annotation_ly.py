"""LilyPond annotation sink (annotation.md S2, S4, S5).

The engraved PDF gets two annotation channels, optional and OFF by default
(S2.1): the plan header as a left-aligned top-level ``\\markup`` block below the
title, and the Tonal/Rhetorical boundary marks as ``\\mark`` rehearsal marks
spliced into the ``\\global`` spine at the barline. Accidentals are upgraded to
glyphs here (LilyPond is UTF-8). The per-voice span lyric lines are the
MusicXML sink's job (S5) -- the PDF stays the clean urtext the operator
auditions, so its running detail lives in the ``.mxl`` and the timeline.
"""

from annotation import vocab
from annotation.model import Annotation, PlanHeader
from annotation.render import header_lines, marks_by_bar


def _quote(text: str) -> str:
    """A LilyPond markup string literal: backslash and quote are escaped."""
    return '"' + text.replace("\\", "\\\\").replace('"', '\\"') + '"'


def header_block(header: PlanHeader) -> list[str]:
    """The plan header as a top-level left-aligned markup column (S4)."""
    lines: list[str] = ["\\markup \\left-column {", "  \\override #'(baseline-skip . 2.2)"]
    for line in header_lines(header):
        lines.append(f"  \\line {{ \\fontsize #-3 {_quote(vocab.to_glyphs(line))} }}")
    lines.append("}")
    lines.append("")
    return lines


def mark_tokens(annotation: Annotation) -> dict[int, str]:
    """Bar -> the ``\\mark`` token for that bar's joined boundary marks (S5)."""
    return {
        bar: f"\\mark \\markup \\small {_quote(text)}"
        for bar, text in marks_by_bar(annotation).items()
    }
