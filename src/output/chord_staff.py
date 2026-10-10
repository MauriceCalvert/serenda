"""One staff per chord (notation_output.md S3.10; G3d design S7.2 item 3).

A1 (`staff_assign`) places notes by register, one by one, so a committed excursion or a member lying on the far
side of the split could put one pitch of a same-voice chord on the other staff -- a chord LilyPond cannot write
(`< ... >` is one event on one staff) and MusicXML prints as a broken `<chord/>`. A chord is one stemmed object:
every member takes its ANCHOR's staff, clef and engraving voice number, as A2/A3 already copy the anchor's stem
and beam. Runs in the resolver right after A1 (`staff_layout.resolve_layout`), so no later pass sees a split
chord. A score without chords returns its assignment unchanged.
"""

from dataclasses import replace

from output.layout_types import StaffAssignment


def align_chord_staves(*, staves: StaffAssignment, member_of: list[int | None]) -> StaffAssignment:
    """*staves* with every chord member (A0's `member_of`) on its anchor's staff, clef and voice number."""
    assert len(member_of) == len(staves.staff_index), (
        f"member_of has {len(member_of)} entries for {len(staves.staff_index)} notes: A0 and A1 read "
        f"different streams")
    if all(head is None for head in member_of):
        return staves
    anchor: list[int] = [i if head is None else head for i, head in enumerate(member_of)]
    return replace(
        staves,
        staff_index=[staves.staff_index[a] for a in anchor],
        clef=[staves.clef[a] for a in anchor],
        voice_number=[staves.voice_number[a] for a in anchor],
    )
