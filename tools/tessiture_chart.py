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

The drawing itself lives in tessiture_svg.py, imported as a flat sibling (a
script's own directory is sys.path[0], so no path setup is needed); this file
collects the rows and owns the read/write of the committed document.
"""
import argparse
import logging
import sys
from pathlib import Path

from playability.playability_schema_loader import load_instrument_reach

from tessiture_svg import Row, build_svg

logger: logging.Logger = logging.getLogger("tessiture_chart")

_ROOT: Path = Path(__file__).resolve().parent.parent
_INSTRUMENTS_DIR: Path = _ROOT / "data" / "instruments"
_SVG_PATH: Path = _ROOT / "docs" / "Tier6_Reference" / "baroque_tessiture.svg"

# The modern piano is in the registry for playability but is not a Baroque
# instrument, so it is off the chart (baroque_tessiture.md source-of-truth note).
_EXCLUDED_STEMS: frozenset[str] = frozenset({"piano"})

# Irregular display names (a multi-word instrument whose words do NOT simply
# reverse, e.g. an "oboe da caccia"). Empty for the current library; every
# present stem is a plain word or a two-word compound that reads reversed.
_DISPLAY_OVERRIDES: dict[str, str] = {}

# The playability shapes the chart families are read off: a keyboard has one
# actuator per hand, a wind has a single monophonic one.
_KEYBOARD_ACTUATORS: int = 2
_WIND_METHOD: str = "monophonic"


def _display_name(stem: str) -> str:
    """A friendly label: an override, else a two-word compound read reversed
    (`recorder_soprano` -> "soprano recorder", `viol_bass` -> "bass viol"), else
    the single word verbatim."""
    if stem in _DISPLAY_OVERRIDES:
        return _DISPLAY_OVERRIDES[stem]
    return " ".join(reversed(stem.split("_")))


def _family_of(actuator_count: int, first_method: str) -> str:
    """Chart family from the playability shape: two actuators is a keyboard (two
    hands), a single monophonic actuator is a wind, anything else (bowed
    `strings`, plucked `span`) is a string."""
    if actuator_count == _KEYBOARD_ACTUATORS:
        return "keyboard"
    if first_method == _WIND_METHOD:
        return "wind"
    return "string"


def collect_rows() -> list[Row]:
    """Every charted instrument as a `Row`, sorted highest-first: by lowest note
    descending, then highest note descending, then name (a stable, deterministic
    order). Reads the YAMLs through the validating loader, so a malformed file
    throws rather than charting garbage."""
    rows: list[Row] = []
    for path in sorted(_INSTRUMENTS_DIR.glob("*.yaml")):
        if path.stem in _EXCLUDED_STEMS:
            continue
        reach = load_instrument_reach(path)
        acts = reach.actuators
        assert acts, f"{path}: an instrument needs at least one actuator to chart"
        rows.append(Row(
            name=_display_name(path.stem),
            family=_family_of(len(acts), acts[0].method),
            lo=min(a.lo for a in acts),
            hi=max(a.hi for a in acts),
        ))
    rows.sort(key=lambda r: (-r.lo, -r.hi, r.name))
    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true",
                        help="exit 1 if the committed SVG differs from a fresh "
                             "render (the YAMLs changed but the chart was not "
                             "regenerated); write nothing")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    rows: list[Row] = collect_rows()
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
