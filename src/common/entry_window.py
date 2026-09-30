"""The time an imitative entry SOUNDS (docs/Tier3_Design/nvoice_parts.md S10.6 item 165; the parts core's WS2).

An entry CLAIMS whole bars (`EntrySpec.entry_bars`), but its material need not fill exactly those: an entry the one
before it overhangs is entered late by `start_offset` (#0526), and a delayed entry's follower still owes its whole
subject past the claimed bars, which `overhang` grants (#0500). This is the statement of that window (A007), read by
the entry renderer (what it stamps), the checker's span grid (`driver_spans._plan_spans`) and the mix's
subject-statement exemption (`mix_resolve_timeline.entry_lead_intervals`): a part stating the subject stays un-ducked
for as long as it states it, the stretto's answer included. (`checker.entry_attest.span_shortfalls` measures the same
end as a GRANT from the claimed bar, `entry_bars * bar_length + overhang`, the quantity its breach report prints.) It
lives in `common/` because the mix may import neither the entry renderer nor the driver (A009).
"""
from fractions import Fraction

from common.domain import EntrySpec


def entry_window(spec: EntrySpec, bar_length: Fraction) -> tuple[Fraction, Fraction]:
    """``[start, end)`` in whole notes: from the entry's claimed start, entered late by ``start_offset``, to the end of
    its claimed bars plus ``overhang``. The end is measured from the CLAIMED bar, never from the slid start, so
    ``overhang`` keeps its one definition -- time past the bars this entry OWNS (a slid entry's own overhang grows by
    its slide, `EntrySpec.start_offset`). Zero offsets give the claimed bars exactly, which is every entry off the
    delayed path."""
    claimed: Fraction = (spec.bar - 1) * bar_length
    start: Fraction = claimed + spec.start_offset
    end: Fraction = claimed + spec.entry_bars * bar_length + spec.overhang
    assert start < end, (
        f"the entry at bar {spec.bar} sounds over [{start}, {end}): it is entered {spec.start_offset} late into "
        f"{spec.entry_bars} claimed bar(s) of {bar_length} with an overhang of {spec.overhang}, so it has no time left "
        f"to sound in; a slid entry pays its slide on as overhang (#0526) -- fix the planner that slid it "
        f"(stretto_tail.slide_chain_admissible, pile_waves.entry_handoff)")
    return start, end
