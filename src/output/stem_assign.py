"""A2 -- stem direction by physical position, never voice identity (S3.4, D011).

Two engraving voices sharing a staff oppose their stems by who is HIGHER at
that onset -- so an intended crossing keeps its stems pointing outward; an
exact unison takes two stems on one head, split by engraving voice number
(1/3 up, 2/4 down -- a layout property, not generator identity). A single
voice stems against its clef's middle line; a beamed group takes ONE
direction (groups read from the SHARED beam_units authority, so A3 never
revises A2), and a group spanning both staves gets its stems forced toward
the between-staves beam here, so A4 only flags.

Physical position cannot decide a single direction for a BEAMED run that
CROSSES the voice it shares the staff with (starts below it, rises above --
the 2.5-voice keyboard texture of a running line over a sustained inner tone):
a beam is one stem for the whole group, so no per-onset rule satisfies "higher
stems up" at both ends of the crossing. There the run and the voice it crosses
oppose by engraving voice number instead (the SAME identity fallback the exact
unison already uses, and the case the shared-staff voice numbering of S3.3
exists for). This changes nothing where the two voices do NOT cross: the
numbering is register-derived, so voice number and physical position agree
(finding 0154).

A same-voice CHORD (A0) is one stemmed object read at its sounding extremes,
never at its anchor alone: a lone chord and a beamed group stem from the
member FARTHEST from the middle line, and two voices sharing a staff are
opposed by each chord's TOP -- the reading layout_check_rules REJECT 2
asserts (notation_output.md S3.10; G3d design S7.2 item 2). Members copy
their anchor's direction. A note in no chord is its own chord, so a chordless
score stems exactly as before.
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


def _by_number(voice_number: list[int], i: int) -> str:
    """Oppose by engraving voice number: the upper-numbered voice (1/3) stems
    up, the lower (2/4) down. The layout fallback for when physical position
    cannot decide a single direction -- an exact unison, or a beamed run that
    crosses the voice it shares the staff with (finding 0154). Never generator
    identity: the numbering is register-derived (S3.3)."""
    return "up" if voice_number[i] in (1, 3) else "down"


def _chords(member_of: list[int | None]) -> dict[int, list[int]]:
    """chord anchor index -> every index of its chord, the anchor first (A0's member_of). A note in no chord is
    absent: it is its own chord (`chords.get(i, [i])`)."""
    out: dict[int, list[int]] = {}
    for i, head in enumerate(member_of):
        if head is not None:
            out.setdefault(head, [head]).append(i)
    return out


def _opposed(notes, i: int, others: list[int], voice_number: list[int], chord: list[int]) -> str:
    """The physical-position rule: higher stems up; a unison splits by
    engraving voice number so the shared head carries both stems. A chord is
    compared by its TOP, the reading layout_check_rules REJECT 2 asserts
    (each voice's highest pitch at the attack)."""
    other_top: int = max(notes[j].midi for j in others)
    top: int = max(notes[j].midi for j in chord)
    if top > other_top:
        return "up"
    if top < other_top:
        return "down"
    return _by_number(voice_number, i)


def _solo(notes, i: int, clef: list[str], chord: list[int]) -> str:
    """A lone voice stems against its clef's middle line, read at the chord member FARTHEST from it (a note
    in no chord is its own farthest member); equidistant members stem down, as a note on the line does."""
    deltas: list[int] = [staff_step(notes[j].letter, notes[j].octave) - middle_step(clef[i]) for j in chord]
    far: int = max(deltas, key=lambda d: (abs(d), d))
    return "down" if far >= 0 else "up"


def _group_direction(notes, members, staff, clef, voice_number, chords: dict[int, list[int]]) -> dict[int, str]:
    """One direction for a whole beamed group (per member index), from the pitch farthest from the middle line
    over every chord member of the group's notes."""
    if len({staff[i] for i in members}) > 1:
        # Cross-staff: stems point toward the between-staves beam (S9).
        return {i: ("down" if staff[i] == 1 else "up") for i in members}
    shared: list[tuple[int, list[int]]] = [
        (i, _others_at(notes, i, staff)) for i in members
    ]
    if any(o for _i, o in shared):
        # The run shares the staff with another voice. A beam is ONE direction,
        # so oppose by voice number, not per-onset position -- where the run
        # crosses the other voice inside the group, position is self-
        # contradictory (higher at one onset, lower at another). Where they do
        # NOT cross the numbering is register-derived, so this equals _opposed
        # (finding 0154).
        return {i: _by_number(voice_number, members[0]) for i in members}
    reach: int = 0
    direction = "down"
    for i in members:
        for j in chords.get(i, [i]):
            delta: int = staff_step(notes[j].letter, notes[j].octave) - middle_step(clef[i])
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
    chords: dict[int, list[int]] = _chords(member_of)
    members_by_group: dict[int, list[int]] = {}
    for i, g in enumerate(group_of):
        if g is not None and member_of[i] is None and not notes[i].is_rest:
            members_by_group.setdefault(g, []).append(i)
    grouped: dict[int, dict[int, str]] = {
        g: _group_direction(notes, m, staff, clef, voice_number, chords)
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
            if not others:
                stems.append(_solo(notes, i, clef, chords.get(i, [i])))
            elif any(group_of[j] is not None for j in others):
                # A beamed run shares this note's staff-onset: oppose the run by
                # voice number so this note stays opposite it across the run's
                # crossing (a beam cannot re-stem per onset). Non-crossing =>
                # same as _opposed (finding 0154).
                stems.append(_by_number(voice_number, i))
            else:
                stems.append(_opposed(notes, i, others, voice_number, chords.get(i, [i])))
    for i, head in enumerate(member_of):
        if head is not None:
            stems[i] = stems[head]
    return stems
