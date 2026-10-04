# Degree convention: 1-based. Duration convention: whole-note units.

"""Where an accompanying line is solved: its KEY AREAS and its SEATS (docs/Tier3_Design/trio_continuo.md S3).

The core's lines are each minted in their own local key (an entry in its station's key, an episode in its from-key),
so a line spanning the duetto's journey is solved one key area at a time, each in that area's key frame -- solving it
in the home key would sound a G-major area's F# as F. A key area is a maximal run of harmonic slots sharing a
`local_key`, clipped to the span the line plays. The areas chain through their seams: each area's line opens on the
seat of its first harmony and closes on the seat of the next area's first harmony (a knot the next area emits), so
the joins agree by construction.

A SEAT is a chord member placed nearest the line's register anchor inside its compass: the root for the walking bass
(Bach's bass takes the root at the harmony change), the third for the support (it completes the triad over the bass).
"""
from dataclasses import dataclass
from fractions import Fraction

from common.domain import HarmonicGrid, Note
from common.domain_harmony import HarmonicSlot
from canon.canon_free_neighbours import nearest_pos
from register.skeleton import key_pos_midi
from theory.grid_harmony import natural_scale_pcs, slot_at
from weave.weave_note import Placed

_OCTAVE: int = 12
_DEGREES: int = 7


@dataclass(frozen=True)
class KeyArea:
    """One key area of an accompanying line: its key and its half-open span [start, end)."""
    key: str
    start: Fraction
    end: Fraction


def key_areas(*, grid: HarmonicGrid, start: Fraction, end: Fraction) -> tuple[KeyArea, ...]:
    """The grid's runs of one `local_key`, clipped to [start, end), in order."""
    assert start < end, f"an accompanying line plays [{start}, {end}): an empty span has no key area"
    areas: list[KeyArea] = []
    for slot in grid.slots:
        lo, hi = max(slot.start, start), min(slot.end, end)
        if lo >= hi:
            continue
        if areas and areas[-1].key == slot.local_key:
            areas[-1] = KeyArea(key=slot.local_key, start=areas[-1].start, end=hi)
        else:
            areas.append(KeyArea(key=slot.local_key, start=lo, end=hi))
    assert areas and areas[0].start == start and areas[-1].end == end, (
        f"the harmonic grid does not cover [{start}, {end}); every onset of the piece has a slot (HarmonicGrid)")
    return tuple(areas)


def placed(notes: list[Note]) -> list[Placed]:
    """The core's notes as the fixed lines a free line is solved against (pitch, onset, voice and key are read)."""
    return [Placed(pitch=n.pitch, onset=n.onset, duration=n.duration, voice=n.voice, degree=n.degree, role="fixed",
                   prov="core", local_key=n.local_key or "") for n in notes]


def median_pitch(notes: list[Note] | list[Placed]) -> int:
    """The median sounding pitch of *notes* (the upper median of an even count)."""
    assert notes, "a register anchor reads the median of a line that sounds; this line has no note"
    return sorted(n.pitch for n in notes)[len(notes) // 2]


def _members(*, slot: HarmonicSlot, third: bool) -> list[int]:
    """The slot chord's members in a line's seat order: the support's third, fifth, root; the walk's root, third,
    fifth (the third major or minor, the fifth perfect, diminished or augmented, as the chord holds them)."""
    root: int = slot.root_pc % _OCTAVE
    thirds: list[int] = [(root + s) % _OCTAVE for s in (4, 3) if (root + s) % _OCTAVE in slot.chord_pcs][:1]
    fifths: list[int] = [(root + s) % _OCTAVE for s in (7, 6, 8) if (root + s) % _OCTAVE in slot.chord_pcs][:1]
    assert thirds or not third, f"slot {slot.numeral} at {slot.start} ({sorted(slot.chord_pcs)}) has no third over {root}"
    return thirds + fifths + [root] if third else [root] + thirds + fifths


def _nearest(*, pc: int, near: int, band: tuple[int, int]) -> int:
    lo, hi = band
    pitches: list[int] = [m for m in range(lo, hi + 1) if m % _OCTAVE == pc]
    assert pitches, f"pitch class {pc} sounds nowhere in the compass {band}; the consort seats a wrong instrument"
    return min(pitches, key=lambda m: (abs(m - near), m))


def seat(*, slot: HarmonicSlot, third: bool, near: int, band: tuple[int, int]) -> int:
    """The MIDI pitch of the slot chord's root (or its third) nearest *near* inside the compass *band*."""
    return _nearest(pc=_members(slot=slot, third=third)[0], near=near, band=band)


def clear_seat(*, grid: HarmonicGrid, onset: Fraction, end: Fraction, over: list[Placed], key: str, third: bool,
               near: int, band: tuple[int, int]) -> int:
    """A KNOT's seat (an area's opening, the seat an area closes toward): the first chord member in the line's order,
    nearest *near*, whose degree of *key* no note of *over* sounding in [onset, end) holds in another form -- a knot is
    pinned before the solver's false-relation filter can reach it (trio_continuo.md S9; Bob 2026-10-03, the support's
    F4 opening under the soprano's F#6). A slot with no clear member refuses loudly."""
    forbid: frozenset[int] = false_relations(over=over, onset=onset, end=end, key=key, grid=grid)
    pm = key_pos_midi(key)
    slot: HarmonicSlot = slot_at(grid=grid, onset=onset)
    clear: list[int] = [m for m in (_nearest(pc=pc, near=near, band=band) for pc in _members(slot=slot, third=third))
                        if nearest_pos(pm=pm, midi=m) % _DEGREES + 1 not in forbid]
    assert clear, (f"slot {slot.numeral} at {onset} ({sorted(slot.chord_pcs)}): every chord member is a degree of {key} "
                   f"a line over it holds in another form ({sorted(forbid)}); the core's lines and its harmonic grid "
                   f"disagree here -- fix the grid or the lines, never the seat")
    return clear[0]


def seat_at(*, grid: HarmonicGrid, onset: Fraction, third: bool, near: int, band: tuple[int, int]) -> int:
    """`seat` of the slot sounding at *onset*."""
    return seat(slot=slot_at(grid=grid, onset=onset), third=third, near=near, band=band)


def false_relations(*, over: list[Placed], onset: Fraction, end: Fraction, key: str, grid: HarmonicGrid) -> frozenset[int]:
    """The degrees of *key* a line may not sound over [onset, end): each degree a note of *over* sounding then holds in
    ANOTHER form than the line would (the line sounds a degree as its natural, raised where the slot declares the raise;
    an F# over the walk forbids it F, a G natural over the support forbids it a declared G#) -- the false relation Bob
    named (2026-10-03), the accompaniment's form of the joint spelling's "one mode per slot" (spell_lines)."""
    pm = key_pos_midi(key)
    scale: tuple[int, ...] = natural_scale_pcs(key=key)
    raised: frozenset[int] = slot_at(grid=grid, onset=onset).raised_natural_pcs
    out: set[int] = set()
    for n in over:
        if n.onset >= end or n.onset + n.duration <= onset:
            continue
        degree: int = nearest_pos(pm=pm, midi=n.pitch) % _DEGREES + 1
        natural: int = scale[degree - 1]
        if n.pitch % _OCTAVE != ((natural + 1) % _OCTAVE if natural in raised else natural):
            out.add(degree)
    return frozenset(out)

