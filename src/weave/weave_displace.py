# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""The Displacement table: certified single-voice time-shifts (weave_solution_from_fable Step 1).

A displacement enters ONE voice a fraction late over the otherwise-aligned complex -- the certified
DOVETAIL candidate (Example A: CS2 +1/4 clean in the four perms where S is not the bass). Staggering
the voices this way is what makes the weave DOVETAILED rather than a lockstep block (sec 2.1): at the
entry downbeat only the un-shifted voices attack, the shifted voice joining a beat later. The table
is the shifts that stay counterpoint-clean at level 0 in the home order; the realizer deploys them as
an entry coordinate (``weave_entry.entry_notes``'s ``displace``), the gate disposing on the assembled
surface.
"""
from dataclasses import replace
from fractions import Fraction

from common.constants import FULL_MIDI_RANGE
from weave.weave_complex import WeaveComplex
from weave.weave_entry import entry_notes
from weave.weave_gate import gate_faults
from weave.weave_note import surface_sorted, to_notes

_UNBOUNDED: dict[int, tuple[int, int]] = dict.fromkeys(range(8), FULL_MIDI_RANGE)
# Sub-bar dovetail delays on the beat grid (the metre-anchoring law keeps a shift sub-bar).
_DELTAS: tuple[Fraction, ...] = (Fraction(1, 4), Fraction(1, 2), Fraction(3, 4))
# Content-keyed memo of the deterministic table (recomputed identically per candidate otherwise);
# keyed by the complex's own material, so it never returns another complex's table (L025).
_MEMO: dict[tuple, tuple] = {}


def _key(cx: WeaveComplex) -> tuple:
    return (cx.key, cx.metre, tuple((ln.degrees, ln.durations, ln.pitch_levels) for ln in cx.lines))


def certify_complex(cx: WeaveComplex) -> WeaveComplex:
    """The complex with UNBOUNDED seating bands (the register CENTRES kept, so the voices still seat
    spread top/mid/bass). Every Step-1 table certifies COUNTERPOINT under unbounded ranges (the
    design: register fit is a deployment concern gated later), so a wide line never asserts on a
    narrow consort band while the table is being computed. The register APEX is cleared too, so the
    table seats nearest the centre (not to the apex) -- register fit is a deployment concern, not the
    counterpoint certification's."""
    wide: dict[int, tuple[int, int]] = dict.fromkeys(range(len(cx.lines)), FULL_MIDI_RANGE)
    return replace(cx, bands=wide, apex=None)


def displacements(cx: WeaveComplex) -> tuple[tuple[int, Fraction], ...]:
    """The certified single-voice dovetail shifts ``(voice, delta)``: entering register position
    ``voice`` ``delta`` late over the aligned home complex (level 0) stays counterpoint-clean. The
    Displacement table -- the dovetail candidates a staggered entry draws from (ordered by voice then
    delta, the deterministic fixed order the first-fit repair walks)."""
    key: tuple = ("displace",) + _key(cx)
    if key in _MEMO:
        return _MEMO[key]
    wide: WeaveComplex = certify_complex(cx)
    home: tuple[int, ...] = tuple(range(len(cx.lines)))
    out: list[tuple[int, Fraction]] = []
    for voice in range(len(cx.lines)):
        for delta in _DELTAS:
            placed = entry_notes(cx=wide, order=home, level=0, onset=Fraction(0), prov="disp",
                                 displace={voice: delta})
            if not gate_faults(notes=to_notes(surface_sorted(placed), cx.key), metre=cx.metre,
                               compass=_UNBOUNDED):
                out.append((voice, delta))
    _MEMO[key] = tuple(out)
    return _MEMO[key]
