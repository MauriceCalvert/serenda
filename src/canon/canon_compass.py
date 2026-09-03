# Duration convention: whole-note units.

"""The notional per-voice compass the canon solver seats and gates in (design section 6, Stage 3).

The draw cannot see the seated scoring, so the draw and the render derive ONE compass identically --
from the brief alone -- and it is a subset of the render gate's per-voice compass, so a solution clean
at the draw is clean at the render. Two cases:

- A distinct-body consort seats each voice in its OWN instrument's real sounding compass
  (`playability.voice_compasses`), the same band the render gate (`Scoring.voice_compass`) uses.
- A keyboard (one shared body) seats voice 0 in the keyboard's comfortable UPPER register and voice 1
  an octave below (the octave canon's two images seat an octave apart). The register is ANCHORED to the
  keyboard's right-hand tessitura, DERIVED from the instrument -- never a fixed absolute band: a fixed
  band tuned for a wide harpsichord would overflow a narrower keyboard (a clavichord, a small organ),
  the footgun this replaces. A narrower keyboard's lower tessitura simply drops the band with it.

The keyboard the render scores through is `driver_pipeline._resolve_scoring`'s: the consort's instrument
(a keyboard consort names one two-hand instrument for every voice), or the harpsichord default when the
genre declares no consort. Pure and deterministic.
"""

import yaml

from playability.playability_vertical_veto import voice_compasses
from common.constants import CONSORTS_DIR, INSTRUMENTS_DIR
from common.domain import ResolvedBrief
from weave.weave_gate import Band

_OCTAVE = 7 + 5   # semitones
# The dux's working span below the keyboard's comfortable top: an octave and a half, the register a
# keyboard canon's upper voice ranges over. A SPAN relative to the instrument's own tessitura, never an
# absolute register -- so the band tracks a tighter keyboard down instead of overflowing it.
_KEYBOARD_DUX_SPAN = 18
_KEYBOARD_DEFAULT = "harpsichord"   # the keyboard `driver_pipeline._resolve_scoring` defaults to


def _keyboard_instrument(*, brief: ResolvedBrief) -> str:
    """The two-hand keyboard the render scores through: the consort's instrument, or the harpsichord
    default when the genre names no consort (both per `_resolve_scoring`)."""
    if brief.consort is None:
        return _KEYBOARD_DEFAULT
    data = yaml.safe_load((CONSORTS_DIR / f"{brief.consort}.yaml").read_text(encoding="utf-8"))
    return str(data["voices"][0]["instrument"])


def _keyboard_bands(*, brief: ResolvedBrief) -> dict[int, Band]:
    """Voice 0 in the keyboard's upper tessitura, voice 1 an octave below -- both derived from the
    instrument's own hands so a tighter compass drops the band instead of overflowing it."""
    data = yaml.safe_load(
        (INSTRUMENTS_DIR / f"{_keyboard_instrument(brief=brief)}.yaml").read_text(encoding="utf-8"))
    hands = {a["name"]: a for a in data["actuators"]}
    right, left = hands["right_hand"], hands["left_hand"]
    top: int = int(right.get("tessitura_high") or right["range"][1])
    floor: int = int(left["range"][0])
    high: Band = (top - _KEYBOARD_DUX_SPAN, top)
    low: Band = (max(floor, high[0] - _OCTAVE), high[1] - _OCTAVE)
    return {0: high, 1: low}


def notional_compass(*, brief: ResolvedBrief) -> dict[int, Band]:
    """The per-voice seating/gating band, identical at the draw and the render (from the brief)."""
    if brief.instrumentation is None:
        return _keyboard_bands(brief=brief)
    return {v: band for v, band in enumerate(voice_compasses(brief.instrumentation))}
