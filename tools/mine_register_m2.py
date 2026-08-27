# lawcheck: M008 analysis tool
"""M2 -- entry displacement (register-frame mine, S0).

At each thematic ENTRY (a restatement of the movement's subject head, detected by
interval-string match -- register-FREE, transposition-invariant, adapted from
`analysis.features.feature_calc._lag`), the displacement |first note - the same voice's
previous sounding note|, split by whether a BREATH (a long inter-onset gap, never
release_tick-derived) precedes it. The licensed curtain-up sizes (Bob Q2). Pre-registration:
`planner_authority_measurements.md` sec 11.2.

The detector is EXACT interval-string match: high precision (literal restatements), lower
recall -- which is what a precision-floored gold audit wants. The gold sample the audit
reads before the split is trusted is emitted by `mine_register_frame.py --gold`. The
>=0.90 precision audit and cadence-proximity stratification (sec 11.2) are owed at filing;
precision is subject-dependent (high for distinctive subjects, lower for scalar heads).
"""
from __future__ import annotations

from dataclasses import dataclass
from statistics import median

from mine_register_common import Row, TwoVoice

_HEAD = 6            # subject head length in notes (>=5 -> >=4 intervals, the _lag floor)
_MIN_IV = 4
_BREATH_IOI_MULT = 2.0    # a breath = a pre-entry IOI this many times the voice median IOI...
_BREATH_IOI_MIN = 0.25    # ...and at least this many whole notes (a quarter-rest scale)


def _intervals(rows: list[Row]) -> list[int]:
    ms = [r.midi for r in rows]
    return [b - a for a, b in zip(ms, ms[1:])]


def subject_head(tv: TwoVoice) -> list[int] | None:
    """The lead voice's opening interval string (the subject head), or None if too short."""
    lead = tv.upper if tv.upper[0].offset <= tv.lower[0].offset else tv.lower
    iv = _intervals(lead[:_HEAD])
    return iv if len(iv) >= _MIN_IV else None


def _median_ioi(rows: list[Row]) -> float:
    iois = [rows[i + 1].offset - rows[i].offset for i in range(len(rows) - 1)
            if rows[i + 1].offset > rows[i].offset]
    return median(iois) if iois else 0.0


@dataclass(frozen=True)
class Entry:
    voice: str          # "upper" | "lower"
    note_index: int
    displacement: int   # |entry first note - same voice's previous sounding note|
    breath: bool
    pre_ioi: float


def _entries_in(rows: list[Row], head: list[int], role: str, subject_start_offset: float,
                med_ioi: float) -> list[Entry]:
    """Every subject-head recurrence in one voice after the subject's own onset."""
    fiv = _intervals(rows)
    out: list[Entry] = []
    n = len(head)
    for s in range(1, len(fiv) - n + 1):        # s>=1 so a note has a predecessor
        if fiv[s:s + n] != head:
            continue
        if rows[s].offset <= subject_start_offset:
            continue
        pre_ioi = rows[s].offset - rows[s - 1].offset
        breath = pre_ioi >= _BREATH_IOI_MIN and (med_ioi == 0 or pre_ioi >= _BREATH_IOI_MULT * med_ioi)
        out.append(Entry(voice=role, note_index=s,
                         displacement=abs(rows[s].midi - rows[s - 1].midi),
                         breath=breath, pre_ioi=round(pre_ioi, 4)))
    return out


def measure(tv: TwoVoice) -> list[Entry]:
    """All entries (subject-head recurrences) in a movement, or [] if no subject head."""
    head = subject_head(tv)
    if head is None:
        return []
    lead = tv.upper if tv.upper[0].offset <= tv.lower[0].offset else tv.lower
    start = lead[0].offset
    return (_entries_in(tv.upper, head, "upper", start, _median_ioi(tv.upper))
            + _entries_in(tv.lower, head, "lower", start, _median_ioi(tv.lower)))
