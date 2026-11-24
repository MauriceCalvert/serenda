# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""The stretto STATION of a woven plan: a planned stretto or mirror stretto, as planned or not at all (his R19, R2
and R3 on R1, 2026-10-05; docs/Tier3_Design/fortspinnung/plan_fidelity_spec.md S25).

Every candidate is the plan's lead (``EntrySpec.lead_voice``), at the plan's certified delay (``EntrySpec.delay``,
one of the subject's `stretto_offsets` or, for a mirror stretto, its `inversion_stretto_offsets`), the follower's
WHOLE line (``weave_stretto_plan``). Production plans carry their certified blocks
(``weave_stretto_certificate``). The executor chooses among those blocks for the incoming seam, with
novel coordinates before repeats. Bare itineraries without a register certificate build candidates here.

ROOM (``StrettoRoom``, the search's): every part ends by the HARD horizon (the next interior stamp, the body's end, or
the next entry when that entry cannot start a part late); the next STATEMENT or INVERSION entry may instead start one
part late -- the follower's, never the entry's lead, by a certified dovetail of at least the overhang
(``weave_displace.displacements``) -- so a follower overhanging into it is admitted there, the entry's monophony check
(``weave_note.overlaps``) taking the displaced seating that clears the tail (a pile entry a bar after the stretto, the
late entry #0500's `start_offset` planned and his R5 removed from woven plans; plan_fidelity_spec.md S25). A
candidate without room is not yielded, so a stretto that has none leaves its station empty, which the subject
certificate reads before the subject is taken (``weave_certificate``; #0376). No candidate at all: the subject is not
certified for the plan (R1).
"""
from collections.abc import Iterator
from dataclasses import dataclass
from fractions import Fraction

from common.domain import EntrySpec
from weave.weave_complex import WeaveComplex
from weave.weave_displace import displacements
from weave.weave_dwell import within_dwell_reach
from weave.weave_line import WeaveLine
from weave.weave_note import Placed
from weave.weave_place import seatable
from weave.weave_stretto import mirror_line
from weave.weave_stretto_plan import planned_stretto_notes, stretto_followers
from weave.weaver_key import level_for_key
from weave.weaver_station import StrettoCoord, _levels

STRETTO_KINDS: frozenset[str] = frozenset({"stretto", "mirror_stretto"})
# The entries that can start one part late (``weaver_station._seat_candidates``' dovetail): a plain statement and an
# inversion. A stretto or mirror stretto seats no dovetail, so it is a hard horizon.
LATE_START_KINDS: frozenset[str] = frozenset({"statement", "inversion"})


@dataclass(frozen=True)
class StrettoOption:
    """One complete registered block certified by the planner."""
    coord: StrettoCoord
    notes: tuple[Placed, ...]
    support: tuple[Placed, ...]  # first note of each supporting part, for the incoming reach


@dataclass(frozen=True)
class StrettoRoom:
    """Where a planned stretto must have ended (module docstring): every part by *hard*; every part but one by
    *soft*, the next entry's onset when it is a ``LATE_START_KINDS`` entry led by *soft_lead* (None: no such entry)."""
    hard: Fraction
    soft: Fraction | None = None
    soft_lead: int | None = None

    def admits(self, cx: WeaveComplex, block: list[Placed], follower: int) -> bool:
        """Does *block* leave the next stations room: every part ends by ``hard``, and by ``soft`` every part but the
        follower, which may run on only when it is not the next entry's lead and a certified dovetail of at least its
        overhang can start it late?"""
        ends: dict[int, Fraction] = {}
        for p in block:
            ends[p.voice] = max(ends.get(p.voice, Fraction(0)), p.off)
        if max(ends.values()) > self.hard:
            return False
        if self.soft is None or all(end <= self.soft for end in ends.values()):
            return True
        if any(end > self.soft for v, end in ends.items() if v != follower) or follower == self.soft_lead:
            return False
        return any(v == follower and d >= ends[follower] - self.soft for v, d in displacements(cx))


def planned_stretto_candidates(*, cx: WeaveComplex, entry: EntrySpec, onset: Fraction, used: frozenset,
                               last: dict[int, int], room: StrettoRoom | None) -> Iterator[tuple[list[Placed], StrettoCoord]]:
    """The planned stretto's candidate stream (module docstring); ``last`` gives each support its own previous pitch."""
    assert entry.treatment in STRETTO_KINDS, f"bar {entry.bar}: {entry.treatment!r} is not a stretto"
    assert entry.delay is not None and entry.delay > 0, (
        f"bar {entry.bar}: a planned {entry.treatment} carries its certified delay (EntrySpec.delay), got {entry.delay}")
    assert entry.lead_voice in cx.parts.order, (
        f"bar {entry.bar}: the planned lead part {entry.lead_voice} is not one of the weave's parts {cx.parts.order}")
    if entry.stretto_options:
        for option in sorted(entry.stretto_options, key=lambda option: option.coord in used):
            if all(within_dwell_reach(p.pitch, last.get(p.voice)) for p in option.support):
                yield list(option.notes), option.coord
        return
    subject: WeaveLine = cx.lines[0]
    answer: WeaveLine = mirror_line(subject) if entry.treatment == "mirror_stretto" else subject
    tag: str = "mst" if entry.treatment == "mirror_stretto" else "st"
    for prefer_novel in (True, False):
        for level in _levels(cx, level_for_key(cx.key, entry.local_key)):
            if not seatable(line=subject, key=cx.key, level=level, band=cx.bands[entry.lead_voice]):
                continue
            for follower in stretto_followers(cx.parts, entry.lead_voice):
                coord: StrettoCoord = StrettoCoord(entry.treatment, level, entry.delay, entry.lead_voice, follower)
                if (coord in used) == prefer_novel or not seatable(line=answer, key=cx.key, level=level,
                                                                   band=cx.bands[follower]):
                    continue
                block: list[Placed] | None = planned_stretto_notes(
                    cx=cx, delta=entry.delay, lead=entry.lead_voice, follower=follower, level=level, onset=onset,
                    prov=f"{tag}.b{entry.bar}", last=last, follower_line=None if answer is subject else answer)
                if block is None or (room is not None and not room.admits(cx, block, follower)):
                    continue
                yield block, coord
