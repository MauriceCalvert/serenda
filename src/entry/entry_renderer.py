"""Entry renderer -- stamps an EntrySpec into absolute-time Notes.

Renders development and peroration entries (the exposition is rendered
by the exordium recipe machinery). Pitch realisation is L025-explicit:
the planner stored one octave per note per active voice
(EntrySpec.octaves); MIDI comes from (degree, octave) arithmetic only.

Treatments rendered in v1: statement, inversion, stretto,
fragmentation. R016 is enforced: notes crossing the entry's end are
truncated, notes starting on or after it are dropped, and the
invariant is asserted before returning.

This module is a facade (M008 size): the per-voice line/treatment
emission lives in entry_renderer_treatments, and the compass-seating +
chromatic-spelling passes live in entry_renderer_register. render_entry
and the public _emit_treatment stay importable from this original path.

Spec: docs/Tier4_Specs/entry_renderer.md.
"""

import logging
from dataclasses import replace
from fractions import Fraction

from common.domain import (
    EntrySpec,
    GeneratedSubjectPair,
    HarmonicGrid,
    Note,
    Scoring,
)
from entry.entry_renderer_register import (
    seat_into_compass,
    spell_to_notes,
)
from entry.entry_renderer_treatments import (
    RawByVoice,
    FRAGMENT_FOLLOWER_DELAY,
    FRAGMENT_NOTES,
    FRAGMENT_SEQUENCE_SHIFT,
    _emit_line,
    _emit_treatment,
    _inverted_degrees,
)
_logger: logging.Logger = logging.getLogger(__name__)


def entry_raw(
    spec: EntrySpec,
    pair: GeneratedSubjectPair,
    bar_length: Fraction,
    scoring: Scoring | None = None,
) -> RawByVoice:
    """What a development/peroration entry SOUNDS before the grid spells it: the per-voice raw
    (onset, duration, degree, natural midi) lines, seated into compass. The one statement of it --
    `render_entry` spells these, and the harmonic planner reads them to choose each window's chord
    (#0462). A restatement carries no accidental of its own: the grid spells it, one mode per slot."""
    claimed: Fraction = (spec.bar - 1) * bar_length
    # The entry is ENTERED LATE by `start_offset` when the entry before it overhangs this bar
    # (#0526) -- the yield the episode already had and the entry did not. The end is measured
    # from the CLAIMED bar either way, never from the slid start, so `overhang` keeps its one
    # definition: time past the bars this entry OWNS.
    start: Fraction = claimed + spec.start_offset
    # The entry's material outlives its CLAIMED bars by `overhang` when a follower opens at
    # `delay` and still owes the whole subject (#0500), or when the entry itself was slid
    # (#0526). Zero off both, so every other treatment's window is unchanged to the tick.
    end: Fraction = claimed + spec.entry_bars * bar_length + spec.overhang
    lead: int = spec.lead_voice
    # The counter voice is the part the entry plan seats besides the lead: `spec.octaves`' keys in insertion
    # order, the lead then its companion (common.imitative_parts.companion; nvoice_parts.md S10.6 item 122).
    seated_besides: list[int] = [v for v in spec.octaves if v != lead]
    assert len(seated_besides) <= 1, (
        f"the entry plan seats at most one companion part beside the lead; entry at bar {spec.bar} seats "
        f"{seated_besides} beside lead {lead}")
    cs_voice: int | None = seated_besides[0] if seated_besides else None

    raw_by_voice: RawByVoice = _emit_treatment(
        spec=spec, pair=pair, lead=lead, cs_voice=cs_voice,
        key=spec.local_key, start=start, end=end,
    )

    # No key-straddle re-fit here: an entry is harmonised in its own key across
    # its whole span (harmonic_planner._bar_protos keys entry bars by
    # spec.local_key), so the counter-voice's entry-key scale always matches its
    # slots -- there is no foreign chromatic to snap. The modulation lands at the
    # following span boundary (the episode), not inside the statement.

    seat_into_compass(raw_by_voice=raw_by_voice, scoring=scoring)
    return raw_by_voice


def render_entry(
    spec: EntrySpec,
    pair: GeneratedSubjectPair,
    bar_length: Fraction,
    harmonic_grid: HarmonicGrid | None = None,
    scoring: Scoring | None = None,
) -> list[Note]:
    """Render a development/peroration EntrySpec into Notes."""
    claimed: Fraction = (spec.bar - 1) * bar_length
    # Entered late by `start_offset` (#0526), ending past the CLAIMED bars by `overhang`
    # (#0500) -- the same two-sided window `entry_raw` above computes, from the same fields.
    start: Fraction = claimed + spec.start_offset
    end: Fraction = claimed + spec.entry_bars * bar_length + spec.overhang
    key: str = spec.local_key
    raw_by_voice: RawByVoice = entry_raw(
        spec=spec, pair=pair, bar_length=bar_length, scoring=scoring,
    )

    notes: list[Note] = spell_to_notes(
        raw_by_voice=raw_by_voice, harmonic_grid=harmonic_grid,
    )

    # Tie suspensions (#0037, A007): the CS may carry a re-articulated
    # suspension repeat; merge it into the sustained note here -- the same
    # shared tie the statement realiser (the CS gate) and the episode
    # renderer use -- so the rendered entry shows the suspension the gate
    # approved, not an R015 re-articulation. Off the suspension path no
    # equal-pitch strong-beat repeat exists, so this is byte-identical.
    from theory.harmony import tie_suspensions
    notes = tie_suspensions(notes=notes, metre=pair.metre)

    # R016 invariant.
    for n in notes:
        assert start <= n.onset < end, (
            f"R016: entry note onset {n.onset} outside [{start}, {end})"
        )
        assert n.onset + n.duration <= end, (
            f"R016: entry note {n.onset}+{n.duration} crosses {end}"
        )
    notes.sort(key=lambda n: (n.onset, n.voice))
    _logger.debug(
        "rendered %s entry at bar %d (%s): %d notes",
        spec.treatment, spec.bar, key, len(notes),
    )
    # An entry is harmonised in its own key across its whole span (spec.local_key ==
    # key), so every entry note's degree is in that key -- stamp it so the speller reads
    # the frame off the note, never re-deriving it from the grid (finding 0179).
    return [replace(n, local_key=key) for n in notes]
