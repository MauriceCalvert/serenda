"""Regenerate `docs/Tier6_Reference/baroque_tessiture.svg` from
`data/instruments/*.yaml` -- the derived tessiture chart.

The chart is one horizontal range bar per Baroque instrument on a MIDI pitch
axis, sorted highest-first, coloured by family (wind blue, string red, keyboard
green). Its companion `baroque_tessiture.md` says "regenerate the SVG rather
than hand-editing it" -- this is that regenerator, so the derived snapshot always
tracks the YAMLs (a range change is one `python tools/tessiture_chart.py` away).

Ranges come straight from each instrument's playability actuator range; a
keyboard's bar is the union of both hands. The modern piano is excluded -- it is
not a Baroque instrument (`baroque_tessiture.md` source-of-truth note).

    python tools/tessiture_chart.py            # rewrite the committed SVG
    python tools/tessiture_chart.py --check    # exit 1 if the SVG is stale

Layout is a pure function of the row ranges (x = X0 + midi*PX_PER_SEMITONE), so
the output is deterministic and diff-stable across regenerations.
"""
import argparse
import logging
import sys
from dataclasses import dataclass
from pathlib import Path

_ROOT: Path = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_ROOT / "src"))

from playability.playability_schema_loader import load_instrument_reach  # noqa: E402

logger: logging.Logger = logging.getLogger("tessiture_chart")

_INSTRUMENTS_DIR: Path = _ROOT / "data" / "instruments"
_SVG_PATH: Path = _ROOT / "docs" / "Tier6_Reference" / "baroque_tessiture.svg"

# The modern piano is in the registry for playability but is not a Baroque
# instrument, so it is off the chart (baroque_tessiture.md source-of-truth note).
_EXCLUDED_STEMS: frozenset[str] = frozenset({"piano"})

# Flat spelling: a tessiture reads its low register with flats (Bb1, not A#1),
# the convention the chart has always used. ASCII 'b' matches the committed SVG.
_FLAT_NAMES: tuple[str, ...] = (
    "C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B")

# Irregular display names (a multi-word instrument whose words do NOT simply
# reverse, e.g. an "oboe da caccia"). Empty for the current library; every
# present stem is a plain word or a two-word compound that reads reversed.
_DISPLAY_OVERRIDES: dict[str, str] = {}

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
class _Row:
    """One chart row: an instrument's display name, family, and MIDI compass."""

    name: str
    family: str
    lo: int
    hi: int


def _display_name(stem: str) -> str:
    """A friendly label: an override, else a two-word compound read reversed
    (`recorder_soprano` -> "soprano recorder", `viol_bass` -> "bass viol"), else
    the single word verbatim."""
    if stem in _DISPLAY_OVERRIDES:
        return _DISPLAY_OVERRIDES[stem]
    return " ".join(reversed(stem.split("_")))


def _note_name(midi: int) -> str:
    """Flat-spelled note name, e.g. 34 -> 'Bb1', 60 -> 'C4'."""
    return f"{_FLAT_NAMES[midi % 12]}{midi // 12 - 1}"


def _family_of(actuator_count: int, first_method: str) -> str:
    """Chart family from the playability shape: two actuators is a keyboard (two
    hands), a single monophonic actuator is a wind, anything else (bowed
    `strings`, plucked `span`) is a string."""
    if actuator_count == 2:
        return "keyboard"
    if first_method == "monophonic":
        return "wind"
    return "string"


def collect_rows() -> list[_Row]:
    """Every charted instrument as a `_Row`, sorted highest-first: by lowest note
    descending, then highest note descending, then name (a stable, deterministic
    order). Reads the YAMLs through the validating loader, so a malformed file
    throws rather than charting garbage."""
    rows: list[_Row] = []
    for path in sorted(_INSTRUMENTS_DIR.glob("*.yaml")):
        if path.stem in _EXCLUDED_STEMS:
            continue
        reach = load_instrument_reach(path)
        acts = reach.actuators
        assert acts, f"{path}: an instrument needs at least one actuator to chart"
        rows.append(_Row(
            name=_display_name(path.stem),
            family=_family_of(len(acts), acts[0].method),
            lo=min(a.lo for a in acts),
            hi=max(a.hi for a in acts),
        ))
    rows.sort(key=lambda r: (-r.lo, -r.hi, r.name))
    return rows


def _x(midi: float) -> float:
    return _X0 + midi * _PX_PER_SEMITONE


def _n(value: float) -> str:
    """One-decimal coordinate, matching the chart's number style."""
    return f"{value:.1f}"


def _row_svg(row: _Row, index: int) -> list[str]:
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


def build_svg(rows: list[_Row]) -> str:
    """Assemble the whole SVG from the rows -- pure, deterministic, and framed so
    the height grows with the row count."""
    assert rows, "no instruments to chart"
    axis_y: float = _FIRST_BAR_Y + _ROW_H * (len(rows) - 1) + _AXIS_GAP
    height: float = axis_y + _BOTTOM_PAD
    n: int = len(rows)
    lines: list[str] = [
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
        f'<line x1="14" y1="56" x2="845" y2="56" stroke="#e7e5df" stroke-width="1"/>',
    ]
    for midi in _octave_ticks():
        lines.append(
            f'<line x1="{_n(_x(midi))}" y1="{_n(_GRID_TOP)}" x2="{_n(_x(midi))}" '
            f'y2="{_n(axis_y)}" stroke="#e7e5df" stroke-width="1" opacity="0.55"/>')
    lines.append('<g font-size="13">')
    for index, row in enumerate(rows):
        lines.extend(_row_svg(row, index))
    lines.append('</g>')
    lines.append(
        f'<line x1="{_n(_X0)}" y1="{_n(axis_y)}" x2="{_n(_x(_MIDI_MAX))}" '
        f'y2="{_n(axis_y)}" stroke="#cfcdc4" stroke-width="1"/>')
    lines.append('<g font-size="11.5">')
    for midi in _octave_ticks():
        cx: float = _x(midi)
        lines.append(
            f'<line x1="{_n(cx)}" y1="{_n(axis_y)}" x2="{_n(cx)}" '
            f'y2="{_n(axis_y + 5)}" stroke="#cfcdc4" stroke-width="1"/>')
        lines.append(f'<text x="{_n(cx)}" y="{_n(axis_y + 17)}" text-anchor="middle" '
                     f'class="ts">{_note_name(midi)}</text>')
        lines.append(f'<text x="{_n(cx)}" y="{_n(axis_y + 30)}" text-anchor="middle" '
                     f'class="tm">{midi}</text>')
    lines.append('</g>')
    lines.append('</svg>')
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true",
                        help="exit 1 if the committed SVG differs from a fresh "
                             "render (the YAMLs changed but the chart was not "
                             "regenerated); write nothing")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    rows: list[_Row] = collect_rows()
    svg: str = build_svg(rows)
    if args.check:
        current: str = _SVG_PATH.read_text(encoding="utf-8") if _SVG_PATH.exists() else ""
        if current == svg:
            logger.info("up to date: %s", _SVG_PATH)
            return
        logger.error("STALE: %s is out of date; run `python tools/tessiture_chart.py`",
                     _SVG_PATH)
        sys.exit(1)
    _SVG_PATH.write_text(svg, encoding="utf-8")
    logger.info("wrote %s (%d instruments)", _SVG_PATH, len(rows))


if __name__ == "__main__":
    main()
