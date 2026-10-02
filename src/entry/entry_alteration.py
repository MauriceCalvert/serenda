"""A development entry's STORED ALTERATIONS (M3c.3: output/nvoice_parts/m3/m3c3/design.md; operator ruling
2026-10-02, Q-M3c-1).

The exposition sounds a row's stored per-note alterations (`exordium_span_events.event_notes`: the natural pitch of
each step, then `+ alteration`, then `spell_lines` over all voices). A development or peroration entry used to sound
the row's bare degrees and let the grid spell them, so the piece sounded notes the row was never certified with
(invention Am/1000 bar 3: a D013 fifth the certified row does not have). His ruling: *a development entry sounds the
row's stored alterations, mapped to the local key, ONLY when it is in the SAME mode as the row. A mode change takes
the local key's degrees.*

Mapped to the local key: the same semitone offsets on the same steps of the local key's natural scale (a raised 6/7
of A minor is a raised 6/7 of E minor). The row's mode is its pair's `home_key` mode (a drawn row is transposed to
the piece's home key in its own mode). Only lines that sound the row's OWN steps carry it (the statement's subject and
cs1, the stretto's two lines, the fragmentation's first cell); a line moved off the row's steps (the inversion, the
mirror stretto, a sequenced fragment) keeps the local key's degrees -- its callers pass no alteration.
"""
import dataclasses
from collections.abc import Sequence

from common.domain import GeneratedSubjectPair
from theory.harmony import parse_key


def unaltered(pair: GeneratedSubjectPair) -> GeneratedSubjectPair:
    """*pair* without its stored alterations: the UNALTERED frame the plan is made from (M3c.3 (b), ruled
    2026-10-02: "the episodes are planned from the entries' unaltered frame"). The entry planner's seat search
    and the register stamps read it, so a development entry's spelling never re-seats the entry or the episodes
    around it (measured: the altered render moved Dm/1004's entries at bars 3/16 an octave through the seat search,
    and the episodes beside them followed); the piece then SOUNDS the alterations at the planned seat."""
    return dataclasses.replace(pair, subject_alteration=None, cs1_alteration=None, cs2_alteration=None)


def in_mode_alteration(*, home_key: str, local_key: str, alteration: Sequence[int] | None) -> list[int] | None:
    """*alteration* (a row line's stored per-note semitones) for an entry in *local_key*, or None where the line is
    diatonic or the local key's mode is not the row's (*home_key*'s): the local key's degrees then stand."""
    if alteration is None:
        return None
    if parse_key(key=local_key)[1] != parse_key(key=home_key)[1]:
        return None
    return list(alteration)
