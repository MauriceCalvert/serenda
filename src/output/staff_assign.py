"""A1 -- staff assignment by register, not voice identity (S3.3, #0064).

Grand staff: each voice has a HOME staff from its median register; a
committed excursion (staff_excursion) MOVES the run to the other staff --
always (amended 2026-07-03, operator: the earlier occupied-destination
clef-change realisation read horribly). When the destination is occupied
the two voices SHARE the staff with opposed stems and the S3.3 voice
numbers -- exactly the invertible-counterpoint engraving the numbering
scheme exists for; the vacated staff shows its whole-bar rests (which
never migrate). `one_per_voice` (distinct bodies) is trivial: one staff
per voice, the clef from the voice's own register, no migration.
"""

from dataclasses import dataclass
from fractions import Fraction

from common.domain import Scoring
from output.bar_geometry import BarGeometry
from output.score_types import NotatedNote
from output.staff_excursion import committed_excursions, home_staff
from output.staff_geometry import default_clef


@dataclass(frozen=True)
class StaffAssignment:
    staff_index:  list[int]         # 1 upper / 2 lower (1 for one_per_voice)
    clef:         list[str]         # clef in force at each note
    clef_here:    list[str | None]  # printed clef change AT this note
    voice_number: list[int]         # the ONE numbering scheme (S3.3)
    homes:        dict[int, int]    # voice -> home staff


def _one_per_voice(notes: tuple[NotatedNote, ...], split: int) -> StaffAssignment:
    clefs: dict[int, str] = {}
    firsts: dict[int, int] = {}
    for voice in sorted({n.voice for n in notes}):
        midis: list[int] = [n.midi for n in notes if n.voice == voice and not n.is_rest]
        clefs[voice] = "treble" if not midis or home_staff(midis, split, "high") == 1 else "bass"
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


def _single_staff(notes: tuple[NotatedNote, ...]) -> StaffAssignment:
    """single_staff (S3.2): every voice on ONE treble staff -- a solo melodic
    instrument, never a keyboard body. No migration and no clef change: low
    notes fall on treble ledger lines, and two voices SHARE staff 1 with the
    S3.3 voice numbers (voice v -> number v+1) so a run over a sustained tone
    opposes stems where they overlap (engrave_solo, operator 2026-08-20)."""
    return StaffAssignment(
        staff_index=[1] * len(notes),
        clef=["treble"] * len(notes),
        clef_here=[None] * len(notes),
        voice_number=[n.voice + 1 for n in notes],
        homes={v: 1 for v in {n.voice for n in notes}},
    )


def _numbering(homes: dict[int, int], midis_by_voice: dict[int, list[int]]) -> dict[int, list[int]]:
    """staff -> its native voices, upper-register first."""
    natives: dict[int, list[int]] = {1: [], 2: []}
    for voice in sorted(homes, key=lambda v: (-max(midis_by_voice[v], default=0), v)):
        natives[homes[voice]].append(voice)
    for staff, voices in natives.items():
        assert len(voices) <= 2, (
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
    min_dwell, ledger_limit: int, geometry: BarGeometry,
) -> StaffAssignment:
    """The braced two-staff assignment: a register HOME per voice plus committed
    excursions onto the other staff (module docstring). Split from assign_staves (M008)."""
    voices: list[int] = sorted({n.voice for n in notes})
    midis_by_voice: dict[int, list[int]] = {
        v: [n.midi for n in notes if n.voice == v and not n.is_rest] for v in voices
    }
    homes: dict[int, int] = {
        v: home_staff(midis_by_voice[v], split, scoring.preferences.get(v, "high"))
        for v in voices if midis_by_voice[v]
    }
    staff: list[int] = [
        homes.get(
            n.voice,
            1 if scoring.preferences.get(n.voice, "high") == "high" else 2,
        )
        for n in notes
    ]
    clef: list[str] = [default_clef(s) for s in staff]
    clef_here: list[str | None] = [None] * len(notes)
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
            if not _destination_free(notes, exc, dest, homes, voice):
                continue  # occupied: stay home on ledger lines, never share
            for i in _migrating(notes, indices, exc, geometry):
                staff[i] = dest
                clef[i] = default_clef(dest)
    natives: dict[int, list[int]] = _numbering(homes, midis_by_voice)
    numbers: list[int] = []
    for i, n in enumerate(notes):
        base: int = 1 if staff[i] == 1 else 3
        own: list[int] = natives[staff[i]]
        numbers.append(base + (own.index(n.voice) if n.voice in own else len(own)))
    assert all(num <= 4 for num in numbers), "more than four engraving voices"
    return StaffAssignment(
        staff_index=staff, clef=clef, clef_here=clef_here,
        voice_number=numbers, homes=homes,
    )


def assign_staves(
    *, notes: tuple[NotatedNote, ...], scoring: Scoring, policy: str,
    split: int, hysteresis: int, min_dwell, ledger_limit: int,
    geometry: BarGeometry,
) -> StaffAssignment:
    if policy == "one_per_voice":
        return _one_per_voice(notes, split)
    if policy == "single_staff":
        return _single_staff(notes)
    assert policy == "grand_staff", f"unknown layout policy {policy!r}"
    return _grand_staff(
        notes=notes, scoring=scoring, split=split, hysteresis=hysteresis,
        min_dwell=min_dwell, ledger_limit=ledger_limit, geometry=geometry,
    )
