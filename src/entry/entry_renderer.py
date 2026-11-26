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

The parts an entry sounds on are `common.imitative_parts.entry_parts` (the
lead, then the companion the plan seats), its window is
`common.entry_window.entry_window`, and
`rendered_strettos` records each planned stretto's two parts onto its entry
for the mix -- the block path's record of what it sounded (nvoice_parts.md
S10.6 items 164-165; the woven path's is `driver_weave.sounded_strettos`).

Spec: docs/Tier4_Specs/entry_renderer.md.
"""

import logging
from dataclasses import replace
from fractions import Fraction

from common.domain import (
    GRAIL_DEVICE_TREATMENTS,
    EntrySpec,
    FormalPlan,
    GeneratedSubjectPair,
    HarmonicGrid,
    Note,
    Scoring,
)
from common.entry_window import entry_window
from entry.entry_alteration import unaltered
from common.imitative_parts import entry_parts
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


def _stretto_parts(spec: EntrySpec) -> EntrySpec:
    """*spec*, a planned stretto, with the two parts the renderer sounds its subject on recorded as its
    ``sounding_parts``: the lead's statement, then the companion's answer ``delay`` later (item 164)."""
    lead, companion = entry_parts(spec)
    assert companion is not None, (
        f"the {spec.treatment} entry at bar {spec.bar} seats only its lead {lead}, but a stretto states its subject "
        f"in two parts, the answer {spec.delay} after the lead; fix the entry planner, which seats the lead's "
        f"companion (entry_planner_build._best_candidate_for_treatment, common.imitative_parts.companion)")
    assert spec.sounding_parts is None, (
        f"the {spec.treatment} entry at bar {spec.bar} already records sounding parts {spec.sounding_parts}; a "
        f"block-path stretto's parts are written once, where the body is realised (driver._render_body_stages), "
        f"and a woven one's by the weave's record (driver_weave.sounded_strettos), never both")
    return replace(spec, sounding_parts=(lead, companion))


def rendered_strettos(plan: FormalPlan) -> FormalPlan:
    """The plan with each planned stretto's two sounding parts written onto its entry (nvoice_parts.md S10.6 items
    164-165), the block path's sibling of `driver_weave.sounded_strettos`: the block realizer renders every
    DEVELOPMENT entry -- every stretto; the exposition's are statements -- through `entry_raw`, which sounds a
    `stretto` or `mirror_stretto` EXACTLY on its planned lead and the companion the plan seats (`entry_parts`),
    the companion answering the subject -- or its inversion -- ``delay`` later. So each such entry's
    ``sounding_parts`` becomes ``(lead, companion)``, which only the mix reads (its lead timeline and its
    subject-statement exemption, which then holds the answering part un-ducked too). Every other treatment's
    companion plays cs1, the inversion's counter-line or cs1's head, never the subject, so its entry is the plan's
    own object; a plan with no stretto returns ``plan`` itself."""
    if not any(e.treatment in GRAIL_DEVICE_TREATMENTS for e in plan.entries):
        return plan
    return replace(plan, entries=[
        _stretto_parts(e) if e.treatment in GRAIL_DEVICE_TREATMENTS else e for e in plan.entries])


def entry_raw(
    spec: EntrySpec,
    pair: GeneratedSubjectPair,
    bar_length: Fraction,
    scoring: Scoring | None = None,
) -> RawByVoice:
    """What a development/peroration entry SOUNDS before the grid spells it: the per-voice raw
    (onset, duration, degree, natural midi) lines, seated into compass. The one statement of it --
    `render_entry` spells these, and the harmonic planner reads them to choose each window's chord
    (#0462). A restatement sounds the row's stored alterations where its key has the row's mode, as the
    exposition does (M3c.3, `entry.entry_alteration`) -- inside the bars the entry OWNS; what it sounds past them
    (the #0500 overhang) is the bare degree (rev 3) -- and the grid spells the rest, one mode per slot."""
    # The entry is ENTERED LATE by `start_offset` when the entry before it overhangs this bar (#0526),
    # and its material outlives its CLAIMED bars by `overhang` when a follower opens at `delay` and
    # still owes the whole subject (#0500): the entry's window, stated once (common.entry_window). Zero
    # off both, so every other treatment's window is the claimed bars to the tick.
    start, end = entry_window(spec, bar_length)
    # The lead and the companion the entry plan seated beside it (common.imitative_parts.entry_parts).
    lead, cs_voice = entry_parts(spec)

    raw_by_voice: RawByVoice = _emit_treatment(
        spec=spec, pair=pair, lead=lead, cs_voice=cs_voice,
        key=spec.local_key, start=start, end=end,
    )
    owned_end: Fraction = (spec.bar - 1 + spec.entry_bars) * bar_length
    if end > owned_end:
        raw_by_voice = _row_spelling_owned(
            altered=raw_by_voice, owned_end=owned_end,
            bare=_emit_treatment(spec=spec, pair=unaltered(pair), lead=lead, cs_voice=cs_voice,
                                 key=spec.local_key, start=start, end=end))

    # No key-straddle re-fit here: an entry is harmonised in its own key across
    # its whole span (harmonic_planner._bar_protos keys entry bars by
    # spec.local_key), so the counter-voice's entry-key scale always matches its
    # slots -- there is no foreign chromatic to snap. The modulation lands at the
    # following span boundary (the episode), not inside the statement.

    seat_into_compass(raw_by_voice=raw_by_voice, scoring=scoring)
    return raw_by_voice


def _row_spelling_owned(*, altered: RawByVoice, bare: RawByVoice, owned_end: Fraction) -> RawByVoice:
    """The row's stored alterations inside the bars the entry OWNS; past them (the #0500 overhang, under the NEXT
    span's harmony) the bare degree, which the grid spells (M3c.3 rev 3, output/nvoice_parts/m3/m3c3/design_v2.md
    S7). The two renders differ in pitch only, so they align note for note."""
    assert altered.keys() == bare.keys() and all(
        [n[:3] for n in altered[v]] == [n[:3] for n in bare[v]] for v in altered), (
        "the altered and bare renders of one entry must align note for note (an alteration moves a pitch only)")
    return {v: [a if a[0] < owned_end else b for a, b in zip(altered[v], bare[v])] for v in altered}


def render_entry(
    spec: EntrySpec,
    pair: GeneratedSubjectPair,
    bar_length: Fraction,
    harmonic_grid: HarmonicGrid | None = None,
    scoring: Scoring | None = None,
) -> list[Note]:
    """Render a development/peroration EntrySpec into Notes."""
    # The same window `entry_raw` renders into (common.entry_window), so the R016 invariant below holds.
    start, end = entry_window(spec, bar_length)
    key: str = spec.local_key
    raw_by_voice: RawByVoice = entry_raw(
        spec=spec, pair=pair, bar_length=bar_length, scoring=scoring,
    )

    notes: list[Note] = spell_to_notes(
        raw_by_voice=raw_by_voice, harmonic_grid=harmonic_grid, scoring=scoring,
    )

    # Tie suspensions (#0037, A007): the CS may carry a re-articulated
    # suspension repeat; merge it into the sustained note here -- the same
    # shared tie the statement realiser (the CS gate) and the episode
    # renderer use -- so the rendered entry shows the suspension the gate
    # approved, not an R015 re-articulation. It tests what a suspension IS
    # (held dissonance, stepwise resolution), so an ordinary equal-pitch
    # repeat -- a subject can hold one -- is left alone (see its docstring).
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
