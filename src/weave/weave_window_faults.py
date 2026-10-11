# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.
"""The weave's local gate: the hard faults a block ADDS to the surface's window (weaver_algorithm.md sec 7), split out
of ``weaver_search`` at the M008 gate with the exposition's facts (``weave_expo_plan``) that read it too."""
from fractions import Fraction

from common.domain import HarmonicGrid
from weave.weave_complex import WeaveComplex
from weave.weave_gate import Span, gate_faults, relaxed_kinds
from weave.weave_leading_tone import dropped_slots
from weave.weave_note import Placed, overlaps, surface_sorted, to_notes
from weave.weave_veto import veto_faults

_GATE_WINDOW_BARS: int = 6   # every hard fault is local (parallels/masked/range within a bar or two;
#                              literal-repeat over <=4 consecutive bars), so a block can only fault
#                              against the last few bars -- the full surface is gated once at the end.


def added_faults(cx: WeaveComplex, prefix: list[Placed], block: list[Placed],
                  known: dict[Fraction, frozenset[tuple]], cadences: tuple[Span, ...],
                  grid: HarmonicGrid | None = None) -> frozenset[tuple]:
    """The hard faults ``block`` ADDS (empty == clean) to the surface at the DEPLOYMENT compass (counterpoint
    AND range -- the same gate ``weave_realise`` runs at the end). Gated over a local WINDOW: the new
    block against the last ``_GATE_WINDOW_BARS`` bars, since every hard fault is local (a block can
    only clash with nearby material). The full-surface gate at the end is the final authority.

    The block is judged by the faults it ADDS -- the window's with it, less the same window's without
    it -- because the window's cut is not music: it drops the note that approaches a dissonance at its
    left edge, so a prepared dissonance there reads as unprepared and was charged to every block judged
    against it. Sinfonia G seed 2004 (published B_007's brief): one pool subject's bar-13 stretto had 12
    candidates clean on their own, each refused for a bar-7 dissonance six bars back, and the search
    re-enumerated ~1460 prefixes until its 20000-node budget ran out (771 s). A fault the block causes,
    at the seam or earlier in the window, is new and still refuses.

    *known* holds the window's faults WITHOUT a block, by window start, for this one *prefix*: every
    candidate of a station opens its window at the same place, so the context's faults are the same
    for all of them and are read once (the caller owns one map per prefix). Organ trio C seed 4 gated
    ~20000 candidates at ~86 ms each, re-reading that same context every time (13% of the CPU).

    A block one of whose parts runs into a note the prefix still sounds in that part is refused outright
    (``weave_note.overlaps``): a part is monophonic, and no gate can read such a surface (fugue4 Dm 5 on one
    harpsichordist: a stretto follower entering on bar 17's last beat ran into the bar-18 entry in the same part)."""
    bar: Fraction = Fraction(cx.metre[0], cx.metre[1])
    since: Fraction = min((p.onset for p in block), default=Fraction(0)) - _GATE_WINDOW_BARS * bar
    context: list[Placed] = [p for p in prefix if p.off > since]
    if not block or overlaps(context, block):
        return overlaps(context, block)
    if since not in known:
        known[since] = window_faults(cx, context, cadences, grid)
    return window_faults(cx, context + block, cadences, grid) - known[since]


def window_faults(cx: WeaveComplex, window: list[Placed], cadences: tuple[Span, ...],
                  grid: HarmonicGrid | None = None) -> frozenset[tuple]:
    """The hard faults of *window*: the pair gate's, keyed (kind, onset, voices) -- every weave's admitting
    the piece standard's silent kinds off the interior *cadences* (``weave_gate.relaxed_kinds``) -- then the woven
    fusion / collision veto's hits on the complex's vetoed pairs (stage M4), keyed by the hit itself (its families
    report different records; the same notes give the same record) -- and every minor dominant slot of *grid* the
    window attacks that sounds its leading tone's natural and never the leading tone (his R23,
    ``weave_leading_tone``; none with no grid, the grid-free path's)."""
    if not window:
        return frozenset()
    notes = to_notes(surface_sorted(window), cx.key)
    gate = {(f.kind, f.onset, tuple(f.voices)) for f in gate_faults(
        notes=notes, metre=cx.metre, compass=cx.compass, relaxed=relaxed_kinds(),
        cadences=cadences)}
    veto = {("veto", repr(hit)) for hit in veto_faults(notes=notes, metre=cx.metre, veto=cx.veto)}
    return frozenset(gate | veto) | dropped_slots(notes=notes, grid=grid)   # his R23: a minor V's leading tone
