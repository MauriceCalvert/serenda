"""The LilyPond score frame: version, header, paper, the \\global spine
(notation_output.md S6.1, S6.2, S10).

`\\global` splices key / time / tempo / pickup / barlines into every staff
from ONE definition, so the hands cannot drift; span double bars and the
final light-heavy barline live here (they are emitted, never assumed).
Emmentaler and the bundled Edwin text face are LilyPond's own defaults from
the pinned 2.24 line -- the engraved look ships with the version pin.
"""

from fractions import Fraction

from common.constants import NOTATION_TEXT_FONT
from output.bar_geometry import BarGeometry
from output.key_notation import mode_of
from output.ly_pitch import duration_token, note_name
from output.rhythm_split import split_symbols
from output.score_types import ScoreHeader
from theory.tempo_notation import metronome_per_minute, metronome_unit

VERSION: str = "2.24.0"

# The left-aligned rehearsal mark is an ANNOTATION concern (annotation.md S5):
# the boundary `\mark` reads from the barline rightward, never centred/overhung
# (operator 2026-07-08). The clean urtext (no marks) omits the override.
_MARK_LEFT_OVERRIDE: str = "    \\override RehearsalMark.self-alignment-X = #LEFT"


# The Score `\\midi` block, written after `\\layout` only when asked for (`write_lilypond(midi=True)`):
# the publisher's score video (`publisher.score_video`) needs LilyPond's own MIDI of the engraving,
# and ly2video refuses a `.ly` without one. The PDF's `.ly` never carries it.
MIDI_BLOCK: str = "\\midi { }"


def layout_block(*, mark_left: bool = False) -> str:
    """The Score `\\layout` block: uniform 1/16 spacing, and -- only when an
    annotation is engraved -- left-aligned rehearsal marks."""
    overrides: list[str] = [
        "    \\override SpacingSpanner.common-shortest-duration = #(ly:make-moment 1/16)",
        "    \\override SpacingSpanner.uniform-stretching = ##t",
        # Open horizontal air: the uniform-stretching pair fixes the PROPORTION,
        # not the density. shortest-duration-space widens the per-note allotment
        # (default 2.0) so a wall of running 16ths breathes instead of cramming
        # the maximum bars into each justified line (operator 2026-07-10).
        "    \\override SpacingSpanner.shortest-duration-space = #2.6",
    ]
    if mark_left:
        overrides.append(_MARK_LEFT_OVERRIDE)
    body: str = "\n".join(overrides)
    return "\\layout {\n  \\context {\n    \\Score\n" + body + "\n  }\n}"

# Per-voice input discipline: manual beams only, and A5 as the sole glyph
# authority (the automatic accidental engraver is disabled -- the concrete
# mechanism realising S6.6's "suppress the engraver").
VOICE_PREAMBLE: tuple[str, ...] = (
    "\\autoBeamOff",
    "\\set Staff.autoAccidentals = #'()",
    "\\set Staff.autoCautionaries = #'()",
)


def key_token(key: str) -> str:
    root: str = key[:-1] if key.endswith("m") and len(key) > 1 else key
    alter: int = (1 if "#" in root else 0) - (1 if root[1:] == "b" else 0)
    return f"\\key {note_name(root[0], alter)} \\{mode_of(key)}"


def tempo_line(header: ScoreHeader) -> str:
    """The page always carries a tempo (operator ruling 2026-07-03): the
    word plus the metronome mark when the affect names a term, the
    metronome mark alone when it does not (the WORD is never fabricated,
    #0065; the number is playable fact either way)."""
    unit, dots = metronome_unit(header.metre)
    token: str = {"eighth": "8", "quarter": "4", "half": "2"}[unit] + "." * dots
    count: int = metronome_per_minute(header.metre, header.tempo_bpm)
    if header.tempo_term is None:
        return f"\\tempo {token} = {count}"
    return f'\\tempo "{header.tempo_term}" {token} = {count}'


def skip_tokens(length: Fraction) -> str:
    return " ".join(f"s{duration_token(piece)}" for piece in split_symbols(length))


def file_preamble(header: ScoreHeader) -> list[str]:
    """One score's title block and page setup (``book_preamble``), read off its header."""
    return book_preamble(title=header.display_title(), composer=header.composer,
                         instrument=header.instrument_label())


def book_preamble(*, title: str, composer: str, instrument: str) -> list[str]:
    """Title block -- title over the instrument line and composer credit
    (operator ruling 2026-07-03) -- and page setup: the text face is
    NOTATION_TEXT_FONT at NORMAL weight (the stock bold-serif titling was
    ruled ghastly), and the title block gets air below it before the first
    system (markup-system-spacing). A multi-movement work's book takes the WORK's title
    (``output.engrave_book``), each score its movement heading."""
    assert not any('"' in s for s in (title, composer, instrument)), (
        f"a LilyPond header string may not hold a quote: {(title, composer, instrument)!r}")
    return [
        f'\\version "{VERSION}"',
        "\\header {",
        f'  title = "{title}"',
        f'  composer = "{composer}"',
        f'  instrument = "{instrument}"',
        "  tagline = ##f",
        "}",
        "\\paper {",
        "  ragged-right = ##f",
        "  ragged-last = ##t",
        "  markup-system-spacing.basic-distance = #16",
        "  markup-system-spacing.padding = #4",
        "  top-system-spacing.basic-distance = #16",
        "  top-system-spacing.padding = #5",
        # Between-system air (was missing: systems 2..n stacked tight) and a
        # natural ragged bottom so a short prelude keeps its open gaps instead
        # of being vertically justified to fill the page (operator 2026-07-10).
        "  system-system-spacing.basic-distance = #18",
        "  system-system-spacing.padding = #3",
        "  ragged-bottom = ##t",
        "  #(define fonts",
        "    (set-global-fonts",
        f'     #:roman "{NOTATION_TEXT_FONT}"',
        "     #:factor (/ staff-height pt 20)))",
        "  % Normal-weight titling (the stock markup sets the title bold).",
        "  bookTitleMarkup = \\markup \\column {",
        "    \\fill-line { \\fontsize #5 \\fromproperty #'header:title }",
        "    \\vspace #0.6",
        "    \\fill-line {",
        "      \\null",
        "      \\fontsize #1.5 \\fromproperty #'header:instrument",
        "      \\fromproperty #'header:composer",
        "    }",
        "  }",
        # The running head of pages 2 and on is the PIECE title, not LilyPond's default (the instrument, which is the
        # consort), with the page number at the outer edge (operator 2026-11-29).
        "  oddHeaderMarkup = \\markup \\fill-line {",
        "    \"\"",
        "    \\unless \\on-first-page-of-part \\fromproperty #'header:title",
        "    \\if \\should-print-page-number \\fromproperty #'page:page-number-string",
        "  }",
        "  evenHeaderMarkup = \\markup \\fill-line {",
        "    \\if \\should-print-page-number \\fromproperty #'page:page-number-string",
        "    \\unless \\on-first-page-of-part \\fromproperty #'header:title",
        "    \"\"",
        "  }",
        "}",
        "",
    ]


def global_spine(
    header: ScoreHeader, geometry: BarGeometry,
    marks_by_bar: dict[int, str] | None = None,
) -> list[str]:
    """The \\global spine. When *marks_by_bar* is given (annotation.md S5) each
    bar's boundary marks are spliced in as a `\\mark` at the barline; None
    leaves the spine the clean urtext."""
    lines: list[str] = ["global = {", f"  {key_token(header.key_at_bar(1))}",
                        f"  \\time {header.metre[0]}/{header.metre[1]}"]
    lines.append(f"  {tempo_line(header)}")
    if header.anacrusis > 0:
        pieces: list[Fraction] = split_symbols(header.anacrusis)
        token: str = duration_token(pieces[0]) if len(pieces) == 1 else (
            f"16*{int(header.anacrusis * 16)}"
        )
        lines.append(f"  \\partial {token}")
    region_starts: dict[int, str] = {r.start_bar: r.key for r in header.key_regions[1:]}
    for bar in range(geometry.first_bar, geometry.total_bars + 1):
        if bar in region_starts:
            lines.append(f"  {key_token(region_starts[bar])}")
        if marks_by_bar is not None and bar in marks_by_bar:
            lines.append(f"  {marks_by_bar[bar]}")
        lines.append(f"  {skip_tokens(geometry.bar_length_of(bar))} |")
        if bar in header.span_marks and bar != geometry.total_bars:
            lines.append('  \\bar "||"')
    lines.append('  \\bar "|."')
    lines.append("}")
    return lines
