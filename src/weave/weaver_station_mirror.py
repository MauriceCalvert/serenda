# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""The woven MIRROR stretto station (`weaver_station.entry_candidates` dispatches a planned `mirror_stretto` here).

The device is the stretto's (`weave_stretto.stretto_parts`: the foundation leads, the first part answers, the parts
between hold), the answer being the subject's melodic inversion (`weave_stretto.mirror_line`) at the plan's CERTIFIED
delay. Its own module because `weaver_station` stands at the M008 cap; it reads that module's level table and
coordinate type, so `weaver_station` imports it where it dispatches.
"""
from collections.abc import Iterator
from fractions import Fraction

from common.domain import EntrySpec
from weave.weave_complex import WeaveComplex
from weave.weave_note import Placed
from weave.weave_place import seatable
from weave.weave_stretto import mirror_line, stretto_notes, stretto_parts
from weave.weaver_key import level_for_key
from weave.weaver_station import StrettoCoord, _levels


def mirror_candidates(*, cx: WeaveComplex, entry: EntrySpec, onset: Fraction, used: frozenset,
                       last: dict[int, int]) -> Iterator[tuple[list[Placed], StrettoCoord]]:
    """The MIRROR stretto device: the foundation leads the subject, the first part answers with its melodic inversion
    (``weave_stretto.mirror_line``) at the plan's CERTIFIED delay (``entry.delay``, one of the subject's
    `inversion_stretto_offsets`, which the library certified for exactly this transform -- never re-derived here),
    the parts between holding (``stretto_parts``). Deployed at each level of the table whose lines seat, the gate
    deciding; else nothing (the station has no candidate and the weave refuses the subject: his R1). The coordinate records the parts, as a stretto's."""
    assert entry.delay is not None and entry.delay > 0, (
        f"bar {entry.bar}: a mirror_stretto entry carries its certified delay (EntrySpec.delay), got {entry.delay}")
    lead_v, follow_v, dwell_v = stretto_parts(cx.parts)
    answer = mirror_line(cx.lines[0])
    for level in _levels(cx, level_for_key(cx.key, entry.local_key)):
        if not (seatable(line=cx.lines[0], key=cx.key, level=level, band=cx.bands[lead_v])
                and seatable(line=answer, key=cx.key, level=level, band=cx.bands[follow_v])):
            continue
        coord: StrettoCoord = StrettoCoord("mirror_stretto", level, entry.delay, lead_v, follow_v)
        if coord in used:
            continue
        block = stretto_notes(cx=cx, delta=entry.delay, lead_voice=lead_v, follow_voice=follow_v, dwell_voice=dwell_v,
                              level=level, onset=onset, prov=f"mst.b{entry.bar}", prev=last.get(dwell_v), last=last,
                              follower_line=answer)
        if block is not None:
            yield block, coord
