"""Reject fixtures for the L025 checker (E007: a validator that has never failed proves nothing).

The first fixture IS the code that landed and survived seven weeks of review -- the body of
`figuration_spun_bar._thread_bar_octave` as it stood before #0229 removed it.
"""
import sys
from pathlib import Path

_LAWCHECK = Path(__file__).resolve().parents[1] / "workflow" / "tools" / "lawcheck"
if str(_LAWCHECK) not in sys.path:
    sys.path.insert(0, str(_LAWCHECK))

import check_l025                                          # noqa: E402

# The real thing: measure the gap in octaves, clamp it by register bounds, transpose by it.
_THREAD_BAR_OCTAVE = '''
def _thread_bar_octave(*, fig_notes, prev_last_midi, inst_low, inst_high):
    first_midi = fig_notes[0][2]
    lo = min(m for _o, _d, m, _g in fig_notes)
    hi = max(m for _o, _d, m, _g in fig_notes)
    diff = prev_last_midi - first_midi
    k_ideal = (diff + 6) // 12 if diff >= 0 else -((-diff + 6) // 12)
    k_min = -((lo - inst_low) // 12)
    k_max = (inst_high - hi) // 12
    k = max(k_min, min(k_max, k_ideal))
    shift = 12 * k
    return [(o, d, m + shift, g) for o, d, m, g in fig_notes]
'''

# Legal: an octave COUNT converted to semitones, with no distance measured in octaves.
_EXPLICIT_OCTAVE = '''
def degree_and_octave_to_midi(*, degree, octave, scale):
    return 12 * octave + scale[degree - 1]
'''

# Legal: folding a pitch to its pitch class -- a floor-division with no transposition by a count.
_PITCH_CLASS = '''
def pitch_class(midi):
    octave = midi // 12
    return midi - octave * 12 + 0 * octave
'''


def check_the_removed_repair_is_rejected():
    """The exact shape L025 forbids must be flagged, and the message must name the function."""
    found = check_l025.check(path="x.py", source=_THREAD_BAR_OCTAVE)
    assert len(found) == 1, f"expected 1 violation, got {found}"
    assert found[0].law == "L025"
    assert "_thread_bar_octave" in found[0].message, found[0].message


def check_an_explicit_octave_is_accepted():
    """Converting a CALLER-OWNED octave to semitones is the sanctioned form -- never flagged."""
    assert check_l025.check(path="x.py", source=_EXPLICIT_OCTAVE) == []


def check_a_pitch_class_fold_is_accepted():
    """`midi // 12` then `* 12` on the SAME derived octave is a pitch-class fold, not a
    proximity shift. It is the nearest legal neighbour of the illegal shape, so it pins the
    checker's scope: if this ever starts failing the rule has become a false-positive machine."""
    assert check_l025.check(path="x.py", source=_PITCH_CLASS) == []


# One site in the live tree matches the pattern and is NOT settled as a violation. Its own
# docstring cites L025 as its justification: it picks the anchor octave nearest a target and
# derives every other note's octave explicitly from the line's pitch levels ("Contour is
# exactly the pair's -- never re-derived (L025: explicit)"). That is the same shape as
# _skeleton._voice_octave and is pervasive. Whether L025 forbids choosing an ANCHOR octave by
# proximity, or only forbids re-deriving per-note octaves from prior pitch, is an operator
# reading -- referred in #0229, not decided by this checker. Listed here so the test stays
# honest and green while the question is open; removing a name from this list must make the
# test fail, so nothing new can hide behind it.
# figuration_spun_bar.py holds `_thread_bar_octave`, the OPEN #0229 violation: the repair is
# still in the tree because removing it without a replacement regressed the register (measured:
# v0 bar-seam faults 2 -> 9 over a 60-piece sweep, and the shipped
# check_figure_has_no_gross_register_leap guard went red). It is listed so this checker can ship
# and keep watch while #0229 is open, NOT to excuse it.
_REFERRED_TO_OPERATOR: frozenset[str] = frozenset({
    "entry_planner_octaves.py",     # interpretive question -- see the note above
    "figuration_spun_bar.py",       # the OPEN #0229 violation
})


def check_the_live_tree_carries_no_unrecorded_violation():
    """No NEW site may match the illegal shape. The two recorded sites are allowed by name
    only -- anything else names the file that introduced it."""
    src = Path(__file__).resolve().parents[1] / "src"
    offenders: list[str] = []
    for py in src.rglob("*.py"):
        if py.name in _REFERRED_TO_OPERATOR:
            continue
        for v in check_l025.check(path=str(py), source=py.read_text(encoding="utf-8")):
            offenders.append(f"{py}:{v.line} {v.message}")
    assert not offenders, "L025 violations:\n" + "\n".join(offenders)


def check_the_referred_site_still_matches():
    """The referred site must KEEP matching: if it stops, the question it raises has been
    answered by a code change and this list entry (and #0229's note) must be updated rather
    than left as a silent permanent exemption."""
    src = Path(__file__).resolve().parents[1] / "src"
    hits = [
        v for py in src.rglob("*.py") if py.name in _REFERRED_TO_OPERATOR
        for v in check_l025.check(path=str(py), source=py.read_text(encoding="utf-8"))
    ]
    assert hits, (
        "the referred L025 site no longer matches -- update _REFERRED_TO_OPERATOR and #0229")
