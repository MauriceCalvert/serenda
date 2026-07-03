"""A1 -- staff assignment by register, not voice identity (S3.3, #0064).

Grand staff: each voice has a HOME staff from its median register; committed
excursions (staff_excursion) migrate a sustained run. A migration lands on
the other STAFF when it is free there, and stays home under a small CLEF
CHANGE when the other voice occupies it (S10.1) -- what an engraver does.
`one_per_voice` (distinct bodies) is trivial: one staff per voice, the clef
from the voice's own register, no migration.
"""

from dataclasses import dataclass

from common.domain import Scoring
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


def _occupied(
    notes: tuple[NotatedNote, ...], homes: dict[int, int], voice: int,
    dest: int, start, end,
) -> bool:
    return any(
        n.voice != voice and not n.is_rest and homes[n.voice] == dest
        and n.onset < end and n.onset + n.duration > start
        for n in notes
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


def assign_staves(
    *, notes: tuple[NotatedNote, ...], scoring: Scoring, policy: str,
    split: int, hysteresis: int, min_dwell, ledger_limit: int,
) -> StaffAssignment:
    if policy == "one_per_voice":
        return _one_per_voice(notes, split)
    assert policy == "grand_staff", f"unknown layout policy {policy!r}"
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
            span: list[int] = [i for i in indices if exc.first <= i <= exc.last]
            start = notes[exc.first].onset
            end = notes[exc.last].onset + notes[exc.last].duration
            if _occupied(notes, homes, voice, dest, start, end):
                for i in span:  # clef change on the home staff (S10.1)
                    clef[i] = default_clef(dest)
                clef_here[exc.first] = default_clef(dest)
                after: list[int] = [i for i in indices if i > exc.last]
                if after:
                    clef_here[after[0]] = default_clef(homes[voice])
            else:
                for i in span:  # the destination staff is free: migrate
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
