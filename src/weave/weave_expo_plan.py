# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.
"""The EXPOSITION's facts (docs/Tier3_Design/plan_execute.md S7.3): the reading a step makes of the next before it
commits (``expo_plays``), and the certificate's whether the exposition assembles at all (``exposition_assembles``).
Split out of ``weaver_search`` at the M008 gate."""
from fractions import Fraction

from common.domain import EntrySpec, HarmonicGrid
from weave.weave_complex import WeaveComplex
from weave.weave_note import Placed, last_pitches
from weave.weave_record import owned
from weave.weave_stamp import WovenStamp, as_heard, stamp_spans
from weave.weave_station_key import station_at_key
from weave.weave_window_faults import added_faults
from weave.weaver_exposition import exposition_candidates

def expo_plays(cx: WeaveComplex, entries: list[EntrySpec], k: int, grid: HarmonicGrid | None,
                stamps: tuple[WovenStamp, ...], prefix: list[Placed], used: frozenset) -> bool:
    """Whether exposition step *k* still has a candidate whose sounded block adds no hard fault after *prefix*: the
    fact the step before it reads before it commits (plan_execute.md S7.3: F/1018's second step had two candidates,
    each struck an unresolved 2nd against the first step the executor had committed)."""
    bar: Fraction = Fraction(cx.metre[0], cx.metre[1])
    at: WeaveComplex = station_at_key(cx=cx, key=entries[k].local_key)
    known: dict[Fraction, frozenset[tuple]] = {}
    for block, _coord in exposition_candidates(cx=at, entries=entries, k=k, onset=(entries[k].bar - 1) * bar,
                                               used=used, last=last_pitches(prefix)):
        heard: list[Placed] = as_heard(block, grid=grid, rests=cx.rests)
        if not added_faults(cx, prefix, heard, known, stamp_spans(stamps), grid):
            return True
    return False


def exposition_assembles(*, cx: WeaveComplex, entries: list[EntrySpec], grid: HarmonicGrid | None,
                         stamps: tuple[WovenStamp, ...]) -> bool:
    """Whether the exposition assembles as the executor lays it -- each step the first candidate whose sounded block
    adds no hard fault and leaves the next step one (`expo_plays`) -- the piece opening on nothing: a fact of the
    subject and the plan alone, read by the certificate (`weave_certificate`)."""
    prefix: list[Placed] = []
    used: frozenset = frozenset()
    n: int = len(cx.parts.order)
    for k in range(n):
        if not expo_plays(cx, entries, k, grid, stamps, prefix, used):
            return False
        bar: Fraction = Fraction(cx.metre[0], cx.metre[1])
        at: WeaveComplex = station_at_key(cx=cx, key=entries[k].local_key)
        known: dict[Fraction, frozenset[tuple]] = {}
        chosen = next(((block, coord, heard) for block, coord in exposition_candidates(
            cx=at, entries=entries, k=k, onset=(entries[k].bar - 1) * bar, used=used, last=last_pitches(prefix))
            for heard in [as_heard(block, grid=grid, rests=cx.rests)]
            if not added_faults(cx, prefix, heard, known, stamp_spans(stamps), grid)
            and (k + 1 >= n or expo_plays(cx, entries, k + 1, grid, stamps,
                                           prefix + owned(heard, coord, bar=entries[k].bar, block=block),
                                           used | {coord}))), None)
        if chosen is None:
            return False
        block, coord, heard = chosen
        prefix, used = prefix + owned(heard, coord, bar=entries[k].bar, block=block), used | {coord}
    return True
