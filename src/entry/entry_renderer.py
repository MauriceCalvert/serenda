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
    FRAGMENT_FOLLOWER_DELAY,
    FRAGMENT_NOTES,
    FRAGMENT_SEQUENCE_SHIFT,
    _emit_line,
    _emit_treatment,
    _inverted_degrees,
)
from theory.grid_harmony import natural_scale_pcs, slot_at

_logger: logging.Logger = logging.getLogger(__name__)

# Nearest-pitch search order when snapping a straddled chromatic back into the
# slot's scale: a semitone up first (a lowered/flat chromatic usually wants the
# leading-tone resolution), then down, then whole tones.
_SNAP_DELTAS: tuple[int, ...] = (1, -1, 2, -2)


def _refit_counter_voice(
    items: list[tuple[Fraction, Fraction, int, int]],
    harmonic_grid: HarmonicGrid,
    entry_key: str,
) -> list[tuple[Fraction, Fraction, int, int]]:
    """Re-fit the entry's FREE counter-voice to each bar's active key.

    The whole entry -- subject AND counter-subject -- is emitted in one
    ``spec.local_key``. When an entry STRADDLES a key change (its span crosses a
    journey arrival -- common once continuous_flow removes the interior cadences
    that used to sit at those seams, D017), the counter-voice keeps sounding the
    entry-key scale against the NEW key's grid slots, dragging that key's
    chromatics across the joint (unwarranted_chromatic). The SUBJECT is a fixed
    transposed statement and is left untouched. The free counter-voice, in any bar
    whose slot key differs from the entry key, snaps a note that is NOT licit in
    that slot (not in its scale, chord, or raised naturals) to the nearest scale
    pitch -- register and contour preserved, the wrong note gone. A degree re-key
    would transpose the whole line by the key interval; this only nudges the
    genuinely-chromatic notes. An entry that stays in its own key is byte-identical
    (every slot key equals the entry key, so nothing is touched)."""
    out: list[tuple[Fraction, Fraction, int, int]] = []
    for onset, dur, deg, midi in items:
        slot = slot_at(grid=harmonic_grid, onset=onset)
        if slot.local_key == entry_key:
            out.append((onset, dur, deg, midi))
            continue
        scale: frozenset[int] = frozenset(natural_scale_pcs(key=slot.local_key))
        licit: frozenset[int] = scale | slot.chord_pcs | slot.raised_natural_pcs
        if midi % 12 in licit:
            out.append((onset, dur, deg, midi))
            continue
        snapped: int = midi
        for delta in _SNAP_DELTAS:
            if (midi + delta) % 12 in scale:
                snapped = midi + delta
                break
        out.append((onset, dur, deg, snapped))
    return out


def render_entry(
    spec: EntrySpec,
    pair: GeneratedSubjectPair,
    bar_length: Fraction,
    harmonic_grid: HarmonicGrid | None = None,
    anacrusis: Fraction = Fraction(0),
    scoring: Scoring | None = None,
) -> list[Note]:
    """Render a development/peroration EntrySpec into Notes.

    anacrusis applies to SUBJECT-bearing lines only (the entrance
    gesture); the counter-subject keeps flowing."""
    start: Fraction = (spec.bar - 1) * bar_length
    end: Fraction = start + spec.entry_bars * bar_length
    key: str = spec.local_key
    lead: int = spec.lead_voice
    other_voices: list[int] = [v for v in spec.octaves if v != lead]
    assert len(other_voices) <= 1, "v1 renders at most one counter voice"
    cs_voice: int | None = other_voices[0] if other_voices else None

    raw_by_voice: dict[int, list[tuple[Fraction, Fraction, int, int]]] = (
        _emit_treatment(
            spec=spec, pair=pair, lead=lead, cs_voice=cs_voice,
            key=key, start=start, end=end, anacrusis=anacrusis,
        )
    )

    # An entry that straddles a key change drags its (single-key) counter-voice
    # scale across the joint; re-fit the FREE counter-voice to each bar's slot key
    # so it cannot sound the old key's chromatics against the new key (the subject
    # is left as its transposed statement). No-op when the entry stays in one key.
    if (cs_voice is not None and harmonic_grid is not None
            and cs_voice in raw_by_voice):
        raw_by_voice[cs_voice] = _refit_counter_voice(
            items=raw_by_voice[cs_voice], harmonic_grid=harmonic_grid,
            entry_key=key,
        )

    seat_into_compass(raw_by_voice=raw_by_voice, scoring=scoring)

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
    return notes
