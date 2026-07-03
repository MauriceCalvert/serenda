"""MusicXML arithmetic and vocabulary (notation_output.md S5.3, S5.4).

Divisions per quarter = 96: the LCM keeping every engravable duration
integral including triplets and 32nds (2^5 * 3) -- derived from the duration
set, not cargo-culted from MIDI PPQ. Supersedes the old 16-divisions /
reject-32nds rule.
"""

from fractions import Fraction
from xml.etree.ElementTree import Element, SubElement

DIVISIONS_PER_QUARTER: int = 96
_DIVISIONS_PER_WHOLE: int = DIVISIONS_PER_QUARTER * 4


def duration_to_divisions(duration: Fraction) -> int:
    """Whole-note duration -> integral divisions; a fractional result is an
    upstream grid fault, never rounded."""
    ticks: Fraction = duration * _DIVISIONS_PER_WHOLE
    assert ticks.denominator == 1 and ticks > 0, (
        f"duration {duration} is not integral at {DIVISIONS_PER_QUARTER} "
        f"divisions per quarter -- off the engravable grid"
    )
    return int(ticks)


def sub(parent: Element, tag: str, text: str | None = None, **attrs: str) -> Element:
    """SubElement with text -- the one construction idiom every builder uses."""
    el: Element = SubElement(parent, tag, dict(attrs))
    if text is not None:
        el.text = text
    return el


def clef_element(parent: Element, clef: str, number: int | None, cue: bool) -> None:
    """<clef>: G2 treble / F4 bass; `number` binds it to a grand-staff staff."""
    attrs: dict[str, str] = {}
    if number is not None:
        attrs["number"] = str(number)
    if cue:
        attrs["size"] = "cue"
    el: Element = SubElement(parent, "clef", attrs)
    sub(el, "sign", "G" if clef == "treble" else "F")
    sub(el, "line", "2" if clef == "treble" else "4")
