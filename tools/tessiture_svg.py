"""SVG rendering for the derived tessiture chart: chart rows -> the whole
document.

Split from tessiture_chart.py (finding #0216, M008): the CLI keeps the YAML
collection and the read/write of the committed file, the pure drawing -- the
row type, the pitch-to-note-name spelling, the layout geometry and the SVG
assembly -- lives here. Behaviour-preserving: byte-for-byte the same document.

Imported by tessiture_chart.py as a flat sibling: a script's own directory is
sys.path[0], so `import tessiture_svg` needs no path setup.

Layout is a pure function of the row ranges (x = X0 + midi*PX_PER_SEMITONE), so
the output is deterministic and diff-stable across regenerations.
"""
from dataclasses import dataclass

# Flat spelling: a tessiture reads its low register with flats (Bb1, not A#1),
# the convention the chart has always used. ASCII 'b' matches the committed SVG.
_FLAT_NAMES: tuple[str, ...] = (
    "C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B")

# Family -> (fill, stroke). Wind blue, string red, keyboard green.
_FAMILY_FILL: dict[str, str] = {
    "wind": "#B5D4F4", "string": "#F7C1C1", "keyboard": "#C0DD97"}
_FAMILY_STROKE: dict[str, str] = {
    "wind": "#185FA5", "string": "#A32D2D", "keyboard": "#3B6D11"}

# --- layout geometry (px), reverse-engineered from the committed chart ---
_WIDTH: int = 861
_X0: float = 312.0             # x of MIDI 0
_PX_PER_SEMITONE: float = 4.2  # 50.4 px per octave
_MIDI_MAX: int = 127           # the axis runs to the top of MIDI
_ROW_H: float = 18.0
_BAR_H: float = 12.0
_FIRST_BAR_Y: float = 67.0
_TEXT_DY: float = 10.5         # text baseline below the bar top
_ZEBRA_DY: float = -3.0        # zebra band top relative to the bar top
_AXIS_GAP: float = 21.0        # last bar top -> axis baseline
_BOTTOM_PAD: float = 40.0      # axis baseline -> viewBox bottom
_GRID_TOP: float = 62.0
# fixed column x positions (labels are right-anchored at their number column)
_COL_NAME_X: int = 14
_COL_LO_NAME_X: int = 184
_COL_LO_NUM_X: int = 220
_COL_HI_NAME_X: int = 260
_COL_HI_NUM_X: int = 296


@dataclass(frozen=True)
class Row:
    """One chart row: an instrument's display name, family, and MIDI compass."""

    name: str
    family: str
    lo: int
    hi: int


def _note_name(midi: int) -> str:
    """Flat-spelled note name, e.g. 34 -> 'Bb1', 60 -> 'C4'."""
    return f"{_FLAT_NAMES[midi % 12]}{midi // 12 - 1}"


def _x(midi: float) -> float:
    return _X0 + midi * _PX_PER_SEMITONE


def _n(value: float) -> str:
    """One-decimal coordinate, matching the chart's number style."""
    return f"{value:.1f}"


def _row_svg(row: Row, index: int) -> list[str]:
    """The SVG fragment for one row: an optional zebra band (odd rows), the five
    text columns, and the range bar."""
    bar_y: float = _FIRST_BAR_Y + _ROW_H * index
    text_y: float = bar_y + _TEXT_DY
    out: list[str] = []
    if index % 2 == 1:
        out.append(
            f'<rect x="8" y="{_n(bar_y + _ZEBRA_DY)}" width="837.0" '
            f'height="{_n(_ROW_H)}" fill="#1a1a19" opacity="0.05"/>')
    out.append(f'<text x="{_COL_NAME_X}" y="{_n(text_y)}" class="t">{row.name}</text>')
    out.append(f'<text x="{_COL_LO_NAME_X}" y="{_n(text_y)}" text-anchor="end" '
               f'class="ts">{_note_name(row.lo)}</text>')
    out.append(f'<text x="{_COL_LO_NUM_X}" y="{_n(text_y)}" text-anchor="end" '
               f'class="tm">{row.lo}</text>')
    out.append(f'<text x="{_COL_HI_NAME_X}" y="{_n(text_y)}" text-anchor="end" '
               f'class="ts">{_note_name(row.hi)}</text>')
    out.append(f'<text x="{_COL_HI_NUM_X}" y="{_n(text_y)}" text-anchor="end" '
               f'class="tm">{row.hi}</text>')
    out.append(
        f'<rect x="{_n(_x(row.lo))}" y="{_n(bar_y)}" width="{_n((row.hi - row.lo) * _PX_PER_SEMITONE)}" '
        f'height="{_n(_BAR_H)}" rx="3" fill="{_FAMILY_FILL[row.family]}" '
        f'stroke="{_FAMILY_STROKE[row.family]}" stroke-width="1"/>')
    return out


def _octave_ticks() -> range:
    """The MIDI numbers of every C on the axis (C-1 = 0 .. the last C <= 127)."""
    return range(0, _MIDI_MAX + 1, 12)


def _header_svg(*, rows: list[Row], height: float) -> list[str]:
    """The frame, the family legend and the column headings -- everything above
    the first range bar, and independent of the rows but for the row count."""
    n: int = len(rows)
    return [
        f'<svg viewBox="0 0 {_WIDTH} {int(height)}" width="{_WIDTH}" '
        f'height="{int(height)}" xmlns="http://www.w3.org/2000/svg" role="img" '
        f'aria-labelledby="ttl desc">',
        '<title id="ttl">Baroque instrument tessiture</title>',
        f'<desc id="desc">Horizontal range bars for {n} baroque instruments on a '
        f'MIDI 0 to 127 axis, sorted high to low, coloured by family: blue wind, '
        f'red string, green keyboard.</desc>',
        "<style>.t{fill:#1a1a19}.ts{fill:#52514e}.tm{fill:#898781}"
        "text{font-family:Inter, 'Segoe UI', Helvetica, Arial, sans-serif}</style>",
        f'<rect x="0" y="0" width="{_WIDTH}" height="{int(height)}" rx="6" '
        f'fill="#ffffff" stroke="#e1e0d9"/>',
        '<g font-size="12.5">',
        '<rect x="14" y="13" width="13" height="13" rx="3" fill="#B5D4F4" '
        'stroke="#185FA5" stroke-width="1"/>',
        '<text x="32" y="23.5" class="ts">wind</text>',
        '<rect x="83.8" y="13" width="13" height="13" rx="3" fill="#F7C1C1" '
        'stroke="#A32D2D" stroke-width="1"/>',
        '<text x="101.8" y="23.5" class="ts">string</text>',
        '<rect x="168.0" y="13" width="13" height="13" rx="3" fill="#C0DD97" '
        'stroke="#3B6D11" stroke-width="1"/>',
        '<text x="186.0" y="23.5" class="ts">keyboard</text>',
        '</g>',
        '<g font-size="12" font-weight="500">',
        f'<text x="{_COL_NAME_X}" y="50" class="ts">instrument</text>',
        f'<text x="{_COL_LO_NAME_X}" y="50" text-anchor="end" class="ts">low</text>',
        f'<text x="{_COL_LO_NUM_X}" y="50" text-anchor="end" class="ts">midi</text>',
        f'<text x="{_COL_HI_NAME_X}" y="50" text-anchor="end" class="ts">high</text>',
        f'<text x="{_COL_HI_NUM_X}" y="50" text-anchor="end" class="ts">midi</text>',
        '<text x="580.8" y="50" text-anchor="middle" class="tm">range (MIDI pitch)</text>',
        '</g>',
        '<line x1="14" y1="56" x2="845" y2="56" stroke="#e7e5df" stroke-width="1"/>',
    ]


def _axis_svg(*, axis_y: float) -> list[str]:
    """The pitch axis under the bars: the baseline, and a tick plus its note
    name and MIDI number at every C."""
    out: list[str] = [
        f'<line x1="{_n(_X0)}" y1="{_n(axis_y)}" x2="{_n(_x(_MIDI_MAX))}" '
        f'y2="{_n(axis_y)}" stroke="#cfcdc4" stroke-width="1"/>',
        '<g font-size="11.5">',
    ]
    for midi in _octave_ticks():
        cx: float = _x(midi)
        out.append(
            f'<line x1="{_n(cx)}" y1="{_n(axis_y)}" x2="{_n(cx)}" '
            f'y2="{_n(axis_y + 5)}" stroke="#cfcdc4" stroke-width="1"/>')
        out.append(f'<text x="{_n(cx)}" y="{_n(axis_y + 17)}" text-anchor="middle" '
                   f'class="ts">{_note_name(midi)}</text>')
        out.append(f'<text x="{_n(cx)}" y="{_n(axis_y + 30)}" text-anchor="middle" '
                   f'class="tm">{midi}</text>')
    out.append('</g>')
    return out


def build_svg(rows: list[Row]) -> str:
    """Assemble the whole SVG from the rows -- pure, deterministic, and framed so
    the height grows with the row count."""
    assert rows, "no instruments to chart"
    axis_y: float = _FIRST_BAR_Y + _ROW_H * (len(rows) - 1) + _AXIS_GAP
    height: float = axis_y + _BOTTOM_PAD
    lines: list[str] = _header_svg(rows=rows, height=height)
    for midi in _octave_ticks():
        lines.append(
            f'<line x1="{_n(_x(midi))}" y1="{_n(_GRID_TOP)}" x2="{_n(_x(midi))}" '
            f'y2="{_n(axis_y)}" stroke="#e7e5df" stroke-width="1" opacity="0.55"/>')
    lines.append('<g font-size="13">')
    for index, row in enumerate(rows):
        lines.extend(_row_svg(row, index))
    lines.append('</g>')
    lines.extend(_axis_svg(axis_y=axis_y))
    lines.append('</svg>')
    return "\n".join(lines) + "\n"
