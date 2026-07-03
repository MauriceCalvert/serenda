"""A2 -- stem direction by physical position, never voice identity (S3.4, D011).

Two engraving voices sharing a staff oppose their stems by who is HIGHER at
that onset -- so an intended crossing keeps its stems pointing outward; an
exact unison takes two stems on one head, split by engraving voice number
(1/3 up, 2/4 down -- a layout property, not generator identity). A single
voice stems against its clef's middle line; a beamed group takes ONE
direction (groups read from the SHARED beam_units authority, so A3 never
revises A2), and a group spanning both staves gets its stems forced toward
the between-staves beam here, so A4 only flags.
"""

from output.pitch_letters import staff_step
from output.rhythm_split import symbol_for
from output.score_types import NotatedNote
from output.staff_geometry import middle_step


def _others_at(notes, i: int, staff: list[int]) -> list[int]:
    """Other-voice notes sounding on note i's staff at note i's onset."""
    n = notes[i]
    return [
        j for j, m in enumerate(notes)
        if m.voice != n.voice and not m.is_rest and staff[j] == staff[i]
        and m.onset <= n.onset < m.onset + m.duration
    ]


def _opposed(notes, i: int, others: list[int], voice_number: list[int]) -> str:
    """The physical-position rule: higher stems up; a unison splits by
    engraving voice number so the shared head carries both stems."""
    other_top: int = max(notes[j].midi for j in others)
    if notes[i].midi > other_top:
        return "up"
    if notes[i].midi < other_top:
        return "down"
    return "up" if voice_number[i] in (1, 3) else "down"


def _solo(notes, i: int, clef: list[str]) -> str:
    step: int = staff_step(notes[i].letter, notes[i].octave)
    return "down" if step >= middle_step(clef[i]) else "up"


def _group_direction(notes, members, staff, clef, voice_number) -> dict[int, str]:
    """One direction for a whole beamed group (per member index)."""
    if len({staff[i] for i in members}) > 1:
        # Cross-staff: stems point toward the between-staves beam (S9).
        return {i: ("down" if staff[i] == 1 else "up") for i in members}
    shared: list[tuple[int, list[int]]] = [
        (i, _others_at(notes, i, staff)) for i in members
    ]
    overlapped = next(((i, o) for i, o in shared if o), None)
    if overlapped is not None:
        direction: str = _opposed(notes, overlapped[0], overlapped[1], voice_number)
        return {i: direction for i in members}
    reach: int = 0
    direction = "down"
    for i in members:
        delta: int = staff_step(notes[i].letter, notes[i].octave) - middle_step(clef[i])
        if abs(delta) > abs(reach):
            reach, direction = delta, ("down" if delta > 0 else "up")
    return {i: direction for i in members}


def assign_stems(
    *,
    notes: tuple[NotatedNote, ...],
    staff: list[int],
    clef: list[str],
    group_of: list[int | None],
    member_of: list[int | None],
    voice_number: list[int],
    shared_staff_opposition: bool,
) -> list[str]:
    members_by_group: dict[int, list[int]] = {}
    for i, g in enumerate(group_of):
        if g is not None and member_of[i] is None and not notes[i].is_rest:
            members_by_group.setdefault(g, []).append(i)
    grouped: dict[int, dict[int, str]] = {
        g: _group_direction(notes, m, staff, clef, voice_number)
        for g, m in members_by_group.items()
    }
    stems: list[str] = []
    for i, n in enumerate(notes):
        if n.is_rest or symbol_for(n.duration)[0] == "whole":
            stems.append("none")
        elif member_of[i] is not None:
            stems.append("")  # chord members: filled from the head below
        elif group_of[i] is not None:
            stems.append(grouped[group_of[i]][i])
        else:
            others: list[int] = (
                _others_at(notes, i, staff) if shared_staff_opposition else []
            )
            if others:
                stems.append(_opposed(notes, i, others, voice_number))
            else:
                stems.append(_solo(notes, i, clef))
    for i, head in enumerate(member_of):
        if head is not None:
            stems[i] = stems[head]
    return stems
