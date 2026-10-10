"""A0 -- same-voice chord grouping (notation_output.md S3.10).

Two or more sounding notes at the same (onset, voice) form a chord; keyboard
voices hold equal-length simultaneities, so a duration mismatch is an
upstream fault, not a chord. The LOWEST member is the head (it carries the
stem, the beam, the cursor advance); the rest are members. Downstream passes
treat the chord as one stemmed object: every member on its head's staff
(chord_staff), the stem from the member farthest from the middle line
(stem_assign), each member's own accidental (ly_note_tokens.note_token).

The head is a NOTATION anchor, never the LINE: a scarlatti right-hand grip's
line note is its TOP member (`Note.grip`, theory.voice_line). The engraver
needs no line here -- a chord is one event -- and the spelling reads the line
upstream (output.score_spelling), so the anchor stays the lowest member for
every chord (G3d design S1.5, S7.2 item 4).
"""

from output.score_types import NotatedNote


def group_chords(
    notes: tuple[NotatedNote, ...],
) -> tuple[list[bool], list[bool], list[int | None]]:
    """(chord_head, chord_member, member_of) per note, positionally.

    `member_of[i]` is the stream index of note i's chord head (None for
    heads and unchorded notes) -- what lets A2/A3 copy the head's stem and
    beam onto members without re-deciding them."""
    head: list[bool] = [False] * len(notes)
    member: list[bool] = [False] * len(notes)
    member_of: list[int | None] = [None] * len(notes)
    by_slot: dict[tuple, list[int]] = {}
    for i, n in enumerate(notes):
        if n.is_rest:
            continue
        by_slot.setdefault((n.onset, n.voice), []).append(i)
    for indices in by_slot.values():
        if len(indices) < 2:
            continue
        ordered: list[int] = sorted(indices, key=lambda i: notes[i].midi)
        first = notes[ordered[0]]
        for prev, i in zip(ordered, ordered[1:]):
            assert notes[i].duration == first.duration, (
                f"voice {first.voice} at onset {first.onset}: simultaneous "
                f"notes with unequal durations ({first.duration} vs "
                f"{notes[i].duration}) -- not a chord; give the second line "
                f"its own voice upstream"
            )
            assert notes[i].midi != notes[prev].midi, (
                f"voice {first.voice} at onset {first.onset}: duplicated "
                f"chord member midi {notes[i].midi} -- an upstream duplicate "
                f"note, not a unison chord"
            )
        head[ordered[0]] = True
        for i in ordered[1:]:
            member[i] = True
            member_of[i] = ordered[0]
    return head, member, member_of
