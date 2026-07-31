"""Reading decoration back, with the melodic-doubt decision forced on the caller.

Operator ruling 2026-07-30: *"decorate everything, flag the doubt AND ensure later
consumers actually make the decision."* A flag a consumer MAY read is a flag it will not
read, so the decision is made structurally rather than documented:

  * `policy` is keyword-only and has **no default**. Omitting it is a TypeError at the
    call site, not a silent choice of someone else's policy. `decorate_read_test`
    asserts the absence of a default, so the forcing function cannot be quietly restored
    later by adding one back.
  * `'strict'` reads `vNoteDecoStrict`, where `mel_interval`/`leap_or_step`/`contour` are
    NULL for every doubtful note -- a consumer that ignores the doubt then gets nothing
    to misread rather than a wrong number.
  * `'flagged'` reads `vNoteDeco`, every field populated, `mel_doubt` alongside. This is
    the honest choice only for a consumer that actually branches on `mel_doubt`.

Neither policy is a filter: both return every note. What differs is whether a melodic
claim the corpus cannot support is served or withheld (see `decorate_rows.melodic_doubt`
for what makes one doubtful).
"""
from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from typing import Literal

Policy = Literal["strict", "flagged"]
_VIEW: dict[str, str] = {"strict": "vNoteDecoStrict", "flagged": "vNoteDeco"}

_SQL = """
    SELECT note_id, actuator, midiNote, offset, duration, duration_doubt, bar, beat,
           mel_interval, leap_or_step, contour,
           mel_doubt, beat_strength, on_beat, degree, inflection, pitch_class
    FROM {view} WHERE movement = :movement ORDER BY offset, midiNote
"""


@dataclass(frozen=True)
class DecoNote:
    """One decorated note. The three melodic fields are None either because the note ends
    its line or -- under `strict` -- because `mel_doubt` says the successor is not a
    melodic one. `mel_doubt` is always present, so the two cases stay distinguishable.

    `duration`/`bar`/`beat` come from `tNote` and are carried here because Tier 2 needs them
    (key profiles are duration-weighted; key areas, cadences and sections are bar-keyed) and
    the alternative -- a second note read alongside this one -- is how two consumers end up
    on two different axes (A007). `beat_strength`, `on_beat`, `degree` and `inflection` are
    None exactly where the corpus refused a metre or the catalogue refused a key: withheld
    Tier-1 layers, not gaps, and invariant 13 gates that they are withheld uniformly.
    """
    note_id:        int
    actuator:       int
    midi:           int
    offset:         float
    duration:       float
    duration_doubt: int
    bar:            int | None
    beat:           float | None
    mel_interval:   int | None
    leap_or_step:   str | None
    contour:        str | None
    mel_doubt:      int
    beat_strength:  float | None
    on_beat:        int | None
    degree:         int | None
    inflection:     int | None
    pitch_class:    int


def read_movement(conn: sqlite3.Connection, movement: int, *, policy: Policy) -> list[DecoNote]:
    """A movement's decorated notes under an EXPLICIT melodic-doubt policy.

    `policy` has no default on purpose: see the module docstring. Passing an unknown one
    fails here rather than resolving to a view name that does not exist.
    """
    assert policy in _VIEW, (
        f"policy must be one of {sorted(_VIEW)}, got {policy!r}. 'strict' withholds the "
        f"melodic fields of doubtful notes; 'flagged' serves them with mel_doubt beside "
        f"them, and is honest only if you branch on it."
    )
    rows = conn.execute(_SQL.format(view=_VIEW[policy]), {"movement": movement}).fetchall()
    assert rows, (
        f"movement {movement}: no decoration rows. Run the decorate pass over this "
        f"corpus first (canonical_decorate); an undecorated movement is not an empty one."
    )
    return [DecoNote(note_id=int(r[0]), actuator=int(r[1]), midi=int(r[2]),
                     offset=float(r[3]), duration=float(r[4]),
                     duration_doubt=int(r[5]),
                     bar=None if r[6] is None else int(r[6]),
                     beat=None if r[7] is None else float(r[7]),
                     mel_interval=None if r[8] is None else int(r[8]),
                     leap_or_step=r[9], contour=r[10], mel_doubt=int(r[11]),
                     beat_strength=None if r[12] is None else float(r[12]),
                     on_beat=None if r[13] is None else int(r[13]),
                     degree=None if r[14] is None else int(r[14]),
                     inflection=None if r[15] is None else int(r[15]),
                     pitch_class=int(r[16]))
            for r in rows]
