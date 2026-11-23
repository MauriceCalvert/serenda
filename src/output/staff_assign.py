"""A1 -- staff assignment by register, not voice identity (S3.3, #0064).

Grand staff: each voice has a HOME staff -- the one its body declares
(`BodySpec.staff_of`, R18's {S, A} / {T, B} at keyboard_4_hands; nvoice_parts.md
S10.6 item 90), else, for a texture preset, the one from its plan
(`staff_home_planned`, prelude_voices.md S4.10, S1.0 C20), passed in and never
re-derived here, else its median register; a committed excursion (staff_excursion) MOVES the run to the other staff --
always (amended 2026-07-03, operator: the earlier occupied-destination
clef-change realisation read horribly). When the destination is occupied
the two voices SHARE the staff with opposed stems and the S3.3 voice
numbers -- exactly the invertible-counterpoint engraving the numbering
scheme exists for; the vacated staff shows its whole-bar rests (which
never migrate). `one_per_voice` (distinct bodies) is trivial: one staff
per voice, the clef from the voice's own register, no migration.
"""

from fractions import Fraction

from common.constants import (NOTATION_MAX_NATIVES, NOTATION_POLICY_GRAND_STAFF, NOTATION_POLICY_ONE_PER_VOICE,
                              NOTATION_POLICY_SINGLE_STAFF, NOTATION_STAFF_LOWER, NOTATION_STAFF_UPPER)
from common.domain import Scoring
from output.bar_geometry import BarGeometry
from output.score_types import NotatedNote
from output.layout_types import StaffAssignment
from output.part_staff import voice_home
from output.staff_clef import solo_assignment
from output.staff_excursion import committed_excursions, home_staff
from output.staff_geometry import default_clef


def _one_per_voice(notes: tuple[NotatedNote, ...], split: int) -> StaffAssignment:
    clefs: dict[int, str] = {}
    firsts: dict[int, int] = {}
    for voice in sorted({n.voice for n in notes}):
        midis: list[int] = [n.midi for n in notes if n.voice == voice and not n.is_rest]
        clefs[voice] = "treble" if not midis or home_staff(midis, split, NOTATION_STAFF_UPPER) == 1 else "bass"
        first: int | None = next(
            (i for i, n in enumerate(notes) if n.voice == voice and not n.is_rest),
            None,
        )
        if first is not None:
            firsts[voice] = first
    clef_here: list[str | None] = [None] * len(notes)
    for voice, first in firsts.items():
        clef_here[first] = clefs[voice]  # the part's OPENING clef (writers consume)
    return StaffAssignment(
        staff_index=[1] * len(notes),
        clef=[clefs[n.voice] for n in notes],
        clef_here=clef_here,
        voice_number=[n.voice + 1 for n in notes],
        homes={v: 1 for v in clefs},
    )


def _numbering(homes: dict[int, int], midis_by_voice: dict[int, list[int]]) -> dict[int, list[int]]:
    """staff -> its native voices, upper-register first."""
    natives: dict[int, list[int]] = {1: [], 2: []}
    for voice in sorted(homes, key=lambda v: (-max(midis_by_voice[v], default=0), v)):
        natives[homes[voice]].append(voice)
    for staff, voices in natives.items():
        assert len(voices) <= NOTATION_MAX_NATIVES, (
            f"{len(voices)} voices are native to staff {staff}: distributing "
            f"3+ simultaneous voices on one staff is rung-4 polish (S12); "
            f"re-register the piece"
        )
    return natives


def _destination_free(
    notes: tuple[NotatedNote, ...], exc, dest: int, homes: dict[int, int],
    voice: int,
) -> bool:
    """True when NO other voice sounds on the destination staff across the
    excursion's time span. Migrating onto an occupied staff puts two dense --
    often crossing -- lines in one staff, which no \\voiceOne/\\voiceTwo can
    make legible (finding 0143); an occupied destination keeps the run HOME on
    ledger lines, the way two-hand keyboard music is engraved."""
    start: Fraction = notes[exc.first].onset
    end: Fraction = notes[exc.last].onset + notes[exc.last].duration
    for n in notes:
        if n.voice == voice or n.is_rest or homes.get(n.voice) != dest:
            continue
        if n.onset < end and n.onset + n.duration > start:
            return False
    return True


def _migrating(notes, indices: list[int], exc, geometry: BarGeometry) -> list[int]:
    """The excursion span's indices minus whole-bar rests (those stay home:
    the vacated staff shows them)."""
    out: list[int] = []
    for i in indices:
        if not exc.first <= i <= exc.last:
            continue
        if notes[i].is_rest and notes[i].duration == geometry.bar_length_of(notes[i].bar):
            continue
        out.append(i)
    return out


def _grand_staff(
    *, notes: tuple[NotatedNote, ...], scoring: Scoring, split: int, hysteresis: int,
    min_dwell, ledger_limit: int, geometry: BarGeometry, planned_homes: dict[int, int] | None,
) -> StaffAssignment:
    """The braced two-staff assignment: a HOME per voice plus committed
    excursions onto the other staff (module docstring). Split from assign_staves (M008).
    The home is the staff the part's body DECLARES where it declares `staff_of`
    (`part_staff.declared_staff`, nvoice_parts.md S10.6 item 90, 2026-10-07), else the
    PLANNED one where the plan states it (`staff_home_planned`, S1.0 C20), else the
    realised median (a genre with no texture preset); a median exactly on the split, and
    a voice that only rests, take the staff the part's body seats it on (`part_staff.voice_home`)."""
    voices: list[int] = sorted({n.voice for n in notes})
    midis_by_voice: dict[int, list[int]] = {
        v: [n.midi for n in notes if n.voice == v and not n.is_rest] for v in voices
    }
    assert planned_homes is None or all(v in planned_homes for v in voices if midis_by_voice[v]), (
        f"voices {[v for v in voices if midis_by_voice[v] and v not in planned_homes]} sound but have no planned "
        f"home in {planned_homes}: plan a home for every sounding voice")
    # A voice that only RESTS has no register to home it: its rests sit on its declared or planned home, else on
    # the staff its body seats it on. A1 states that home too, so every voice of the stream is homed here and no
    # writer re-derives one (S1.0 C23).
    every: dict[int, int] = {v: voice_home(scoring=scoring, voice=v, midis=midis_by_voice[v], split=split,
                                           planned_homes=planned_homes)
                             for v in voices}
    homes: dict[int, int] = {v: every[v] for v in voices if midis_by_voice[v]}
    staff: list[int] = [every[n.voice] for n in notes]
    clef: list[str] = [default_clef(s) for s in staff]
    clef_here: list[str | None] = [None] * len(notes)
    natives = _numbering(homes, midis_by_voice)
    for voice in voices:
        if voice not in homes:
            continue
        indices: list[int] = [i for i, n in enumerate(notes) if n.voice == voice]
        sounding: list[int] = [i for i in indices if not notes[i].is_rest]
        for exc in committed_excursions(
            notes=notes, sounding=sounding, home=homes[voice], split=split,
            hysteresis=hysteresis, min_dwell=min_dwell, ledger_limit=ledger_limit,
        ):
            dest: int = 3 - homes[voice]
            if len(natives[dest]) == NOTATION_MAX_NATIVES or not _destination_free(notes, exc, dest, homes, voice):
                continue  # keep home if the destination sounds or has no spare voice number
            for i in _migrating(notes, indices, exc, geometry):
                staff[i] = dest
                clef[i] = default_clef(dest)
    numbers: list[int] = []
    for i, n in enumerate(notes):
        base: int = 1 if staff[i] == 1 else 3
        own: list[int] = natives[staff[i]]
        numbers.append(base + (own.index(n.voice) if n.voice in own else len(own)))
    assert all(num <= 4 for num in numbers), "more than four engraving voices"
    return StaffAssignment(
        staff_index=staff, clef=clef, clef_here=clef_here,
        voice_number=numbers, homes=every,
    )


def assign_staves(
    *, notes: tuple[NotatedNote, ...], scoring: Scoring, policy: str,
    split: int, hysteresis: int, min_dwell, ledger_limit: int,
    geometry: BarGeometry, planned_homes: dict[int, int] | None,
) -> StaffAssignment:
    if policy == NOTATION_POLICY_ONE_PER_VOICE:
        return _one_per_voice(notes, split)
    if policy == NOTATION_POLICY_SINGLE_STAFF:
        return solo_assignment(notes, split)
    assert policy == NOTATION_POLICY_GRAND_STAFF, f"unknown layout policy {policy!r}"
    return _grand_staff(
        notes=notes, scoring=scoring, split=split, hysteresis=hysteresis,
        min_dwell=min_dwell, ledger_limit=ledger_limit, geometry=geometry,
        planned_homes=planned_homes,
    )
