"""The WEAVE's promoted numbers (S4e, `docs/Tier3_Design/cello_prelude.md` S21): reading the model's own.

One source only, and it is the MODEL's. The family's shape vocabulary was the surface's generator through
S4d; under S21 the surface is the two strands placed at their own slots with the harmony filling the rest,
and every number that decides it was measured on one piece -- a slot's share of the bass, of the top and
of each chord function; how many slots a strand sounds in one window; and how much choice the filler has
once both are fixed. Pooling those would describe no prelude: BWV 1007 gives its bass the downbeat 0.524
of the time over eight slots, BWV 1009 0.392 over four.

The mine names a non-chord tone `nct` and the rest of the engine calls it `non_chord`; the model file
mirrors the mine and this is where the two meet, so a promoted table is never edited to suit the code.
A malformed promotion fails here, naming the entry.
"""
from __future__ import annotations

from common.domain_weave import PlanWeave, WEAVE_MEMBERS, WeaveSlot
from composition_model import solo_line_plan_parts as part

# What the mine calls a non-chord tone, against what the engine calls it.
_MINED_MEMBERS: dict[str, str] = {"root": "root", "third": "third", "fifth": "fifth",
                                  "seventh": "seventh", "nct": "non_chord"}
# The mine writes its last histogram bucket open-ended ("4+"); it counts windows at four slots or more.
_OPEN_ENDED = "+"


def model_weave(*, model: dict, where: str) -> PlanWeave:
    """The model file's `weave` block: its slots, its strike counts and the filler's freedom."""
    block = part.need(model, "weave", dict, where)
    rows = part.need(block, "rows", list, where)
    assert rows, f"{where}: weave.rows is empty; a figure window has slots"
    return PlanWeave(rows=tuple(_slot(row=row, where=where) for row in rows),
                     strikes_bass=_strikes(block=block, field="strikes_bass", where=where),
                     strikes_top=_strikes(block=block, field="strikes_top", where=where),
                     forced_share=part.need(block, "forced_share", float, where),
                     two_seats_lower_share=part.need(block, "two_seats_lower_share", float, where))


def _slot(*, row: dict, where: str) -> WeaveSlot:
    counts = {_MINED_MEMBERS[name]: part.need(row, name, int, where) for name in _MINED_MEMBERS}
    return WeaveSlot(slot=part.need(row, "slot", int, where), notes=part.need(row, "notes", int, where),
                     bass_share=part.need(row, "bass_share", float, where),
                     top_share=part.need(row, "top_share", float, where),
                     members=tuple((name, counts[name]) for name in WEAVE_MEMBERS))


def _strikes(*, block: dict, field: str, where: str) -> tuple[tuple[int, int], ...]:
    """A strand's `slots sounded -> windows` histogram, its open-ended last bucket read as its own floor."""
    raw = part.need(block, field, dict, where)
    found: dict[int, int] = {}
    for key, count in raw.items():
        text = str(key)
        digits = text.rstrip(_OPEN_ENDED)
        assert digits.isdigit() and type(count) is int and count > 0, (
            f"{where}: {field} {raw} must count windows by the slots a strand sounded, each count seen")
        found[int(digits)] = found.get(int(digits), 0) + count
    return tuple(sorted(found.items()))
