"""The M3 lead timeline and the subject-statement exemption (render_mix spec
section 4).

The foreground follows whoever last took the subject (the lead timeline), and a
voice STATING the subject is never ducked (the exemption). ``_voice_lead_spans``
combines the two into a voice's merged LEAD spans, with a subject statement
winning the foreground outright over a non-subject function-lead.

Which parts stated an entry's subject is ``_subject_parts``: the entry's
``sounding_parts`` when its body recorded them -- a stretto, its lead then the
part that answered it: the weave's record for a woven stretto that deployed
(``driver_weave.sounded_strettos``, nvoice_parts.md S10.6 item 150), the lead and
its companion for a block-path stretto or mirror stretto
(``entry_renderer.rendered_strettos``, item 164) -- else its planned
``lead_voice`` alone. They are exempt for the entry's SOUNDING window
(``common.entry_window``, item 165): the answer of a delayed entry outlives its
claimed bars, and it stays un-ducked to its last note.
"""
from fractions import Fraction

from common.domain import EntrySpec
from common.entry_window import entry_window
from mix.mix_resolve_intervals import _merge_intervals, _subtract_intervals


def _subject_parts(e: EntrySpec) -> tuple[int, ...]:
    """The parts that SOUNDED the subject at entry *e*, the first its leader: the entry's
    ``sounding_parts`` when set (a stretto: written by ``driver_weave.sounded_strettos`` on the
    woven path, by ``entry_renderer.rendered_strettos`` on the block path), else its planned
    ``lead_voice`` alone. A recorded set names two or more distinct parts -- a stretto is a subject
    against itself in another part."""
    if e.sounding_parts is None:
        return (e.lead_voice,)
    assert len(e.sounding_parts) >= 2 and len(set(e.sounding_parts)) == len(e.sounding_parts), (
        f"the entry at bar {e.bar} records sounding parts {e.sounding_parts}: a recorded set names two "
        f"or more distinct parts (a stretto's lead, then the part that answered it); None means "
        f"lead_voice alone -- fix the writer (driver_weave.sounded_strettos on the woven path, "
        f"entry_renderer.rendered_strettos on the block path)")
    return e.sounding_parts


def lead_timeline(
    entries: list[EntrySpec],
    phrase_grid: list[tuple[Fraction, Fraction, bool]],
    bar_length: Fraction,
) -> list[tuple[Fraction, Fraction, int]]:
    """The lead timeline (spec section 4.1): ``(span_lo, span_hi, leader)`` per
    phrase. The leader of a phrase is the lead voice of the most recent subject
    ENTRY -- the foreground follows whoever last took the subject (#0108: track
    the active material, not a fixed function-lead). An entry's lead voice is the
    first part that SOUNDED its subject (``_subject_parts``): a stretto's recorded
    lead, else the planned ``lead_voice``. A plan with no entries is
    refused: a figure's leader is read from the owner schedule or the spans' carriers
    (``mix_resolve_carrier``), never defaulted to voice 0 (nvoice_parts.md A26). The
    outright subject-statement exemption is added on top in ``resolve_mix_plan``
    (``entry_lead_intervals``)."""
    assert entries, (
        "the lead timeline reads subject ENTRIES and this plan publishes none: a Form with an owner schedule "
        "reads it (mix_resolve_carrier.owner_timeline), one with figurations their carriers (carrier_timeline); "
        "no Form's leader defaults to voice 0 (nvoice_parts.md A26)")
    starts: list[tuple[Fraction, int]] = sorted(
        ((e.bar - 1) * bar_length, _subject_parts(e)[0]) for e in entries
    )
    out: list[tuple[Fraction, Fraction, int]] = []
    for lo, hi, _cad in phrase_grid:
        leader: int = starts[0][1]
        for start, lv in starts:
            if start > lo:
                break
            leader = lv
        out.append((lo, hi, leader))
    return out


def entry_lead_intervals(
    entries: list[EntrySpec],
    bar_length: Fraction,
) -> dict[int, tuple[tuple[Fraction, Fraction], ...]]:
    """The subject-statement exemption spans per voice (spec section 4.2): a voice
    STATING the subject is never ducked, even where the function schedule marks it
    non-lead (the stretto ruling -- the stretto is the point, so both subject
    voices stay un-ducked). Per entry, its SOUNDING window (``common.entry_window``:
    the claimed bars, entered late by ``start_offset`` and reaching ``overhang``
    past them) is exempt for EVERY part that sounded its subject
    (``_subject_parts``): the planned ``lead_voice`` alone, or both parts of a
    stretto, woven or block, so the stretto ruling holds for every stretto and for
    the whole of its answer, which a delayed entry's follower finishes past its
    claimed bars (nvoice_parts.md S10.6 item 165)."""
    by_voice: dict[int, list[tuple[Fraction, Fraction]]] = {}
    for e in entries:
        start, end = entry_window(e, bar_length)
        for part in _subject_parts(e):
            by_voice.setdefault(part, []).append((start, end))
    return {v: _merge_intervals(spans) for v, spans in by_voice.items()}


def _voice_lead_spans(
    voice: int,
    timeline: list[tuple[Fraction, Fraction, int]],
    exempt: tuple[tuple[Fraction, Fraction], ...],
    all_exempt: tuple[tuple[Fraction, Fraction], ...],
    total: Fraction,
) -> tuple[tuple[Fraction, Fraction], ...]:
    """A voice's merged LEAD spans. It leads where it STATES the subject (the
    stretto exemption -- always), UNION where the function schedule names it leader
    AND no voice is stating the subject. A subject statement wins the foreground
    OUTRIGHT (#0105, from Bob's audition): a non-subject function-lead is suppressed
    while another voice speaks the subject, so the subject is heard over -- not
    merely beside -- the lead. When TWO voices state the subject (a real stretto)
    both are exempt and both lead (the operator's stretto ruling is preserved,
    because each voice's own exempt span is added back after the subtraction)."""
    func: tuple[tuple[Fraction, Fraction], ...] = _merge_intervals([
        (max(lo, Fraction(0)), min(hi, total))
        for lo, hi, leader in timeline if leader == voice
    ])
    func_clear: tuple[tuple[Fraction, Fraction], ...] = _subtract_intervals(
        func, all_exempt)
    own_exempt: list[tuple[Fraction, Fraction]] = [
        (max(lo, Fraction(0)), min(hi, total)) for lo, hi in exempt
    ]
    return _merge_intervals(
        [s for s in func_clear if s[0] < s[1]]
        + [s for s in own_exempt if s[0] < s[1]])
