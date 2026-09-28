"""Test builders for a Scoring built the way production builds one (docs/Tier3_Design/nvoice_parts.md S2.3).

A keyboard of two to four parts through the binding production scores (the default binding, or the keyboard
consort of that part count: the foundation on the left hand, every other part on the right); any shipped consort
by name; and single-line players from instrument stems, for a fixture no consort binds. No instrument is named
here (M011): the keyboard is the default binding's, and the consorts are named by their own stems.
"""
from common import voice_layout
from common.domain import Scoring
from common.formation_binding import load_default_binding
from driver_capability import part_instrument
from driver_scoring import scoring_from_formation
from mix.consort import consort_voice_count, load_consort_binding

# The one-keyboard consort of each part count past the default binding's two (formations keyboard_3_rh and
# keyboard_4_rh: the parts above the foundation all seated on the right hand).
_KEYBOARD_CONSORTS: dict[int, str] = {3: "harpsichord3", 4: "harpsichord4"}
_DEFAULT_PARTS: int = 2


def a_consort_scoring(*, consort: str) -> Scoring:
    """The scoring of the shipped consort `data/consorts/<consort>.yaml`, as production resolves it."""
    return scoring_from_formation(load_consort_binding(consort, voice_count=consort_voice_count(consort)))


def a_keyboard_scoring(*, voice_count: int = _DEFAULT_PARTS) -> Scoring:
    """One keyboard of *voice_count* parts: the default binding at two, else its keyboard consort."""
    if voice_count == _DEFAULT_PARTS:
        return scoring_from_formation(load_default_binding(voice_count=voice_count))
    assert voice_count in _KEYBOARD_CONSORTS, (
        f"a keyboard scoring has {_DEFAULT_PARTS} or {sorted(_KEYBOARD_CONSORTS)} parts, got {voice_count}")
    return a_consort_scoring(consort=_KEYBOARD_CONSORTS[voice_count])


def a_lines_scoring(*, stems: tuple[str, ...]) -> Scoring:
    """Single-line players on the instruments *stems* (part i on stems[i]), for a fixture no consort binds. Parts
    on one stem share its body, as the retired `instrumentation:` scoring grouped them; each plans in its own
    body's band."""
    assert stems, "a lines scoring needs at least one instrument stem"
    return Scoring(
        assignments={i: part_instrument(stem=stem, actuators=(), body=stem, planning_body="")
                     for i, stem in enumerate(stems)},
        preferences=voice_layout.dense(voice_count=len(stems)).preferences(),
    )
