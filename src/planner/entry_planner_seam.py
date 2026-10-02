"""Seam-context helpers for the entry realisation gate (#0008).

Splits out of entry_planner.py under the M008 size law. Renders the
deterministic spans adjoining an entry window and reduces a candidate's
fault list to only what it ADDS over the seam-context baseline, so the
gate judges each candidate against the music that will actually surround
it.
"""

from collections import Counter
from fractions import Fraction

from common.constants import CADENCE_TEMPLATES_PATH
from common.domain import CadenceSpec, EntrySpec, GeneratedSubjectPair, Note
from common.domain_part_homes import PartHomes


def _adjacent_context_notes(
    bar: int,
    entry_bars: int,
    cadences: list[CadenceSpec],
    planned_entries: list[EntrySpec],
    exposition_count: int,
    pair: GeneratedSubjectPair,
) -> list[Note]:
    """Rendered notes of the deterministic spans adjoining the
    entry window (N6 seam contract, #0008): the cadence ending exactly
    at the entry's start, the already-planned development/peroration
    entry ending there, and the cadence starting exactly at the
    entry's end. Render-ahead is legal -- stamps depend only on their
    specs -- so the #0009 gate judges candidates against the music
    that will actually surround them (the C_13 18.4 class: a
    cadence-to-entry seam parallel no candidate-local check can see).
    Exposition entries are excluded: the exordium recipe, not
    render_entry, realises them."""
    from cadence.cadence_renderer import render_cadence
    from entry.entry_renderer import render_entry

    bl: Fraction = Fraction(pair.metre[0], pair.metre[1])
    notes: list[Note] = []
    for c in cadences:
        ends_at_start: bool = c.bar == bar - 1
        starts_at_end: bool = c.bar - c.bars + 1 == bar + entry_bars
        if ends_at_start or starts_at_end:
            notes.extend(render_cadence(
                spec=c, metre=pair.metre,
                templates_path=CADENCE_TEMPLATES_PATH,
                harmonic_grid=None,
                # No scoring here, so no retrieved final (it seats by the scoring): no home is read.
                homes=PartHomes(homes=()),
            ))
    for e in planned_entries[exposition_count:]:
        if e.bar + e.entry_bars == bar:
            notes.extend(render_entry(
                spec=e, pair=pair, bar_length=bl,
            ))
    return notes


def _new_faults(
    faults: list,
    baseline: Counter,
) -> list:
    """The faults not already present in the context-only baseline
    (count-aware): the gate judges candidates by what THEY add, so a
    fault the surrounding stamps carry on their own cannot disqualify
    every candidate equally."""
    seen: Counter = Counter()
    out: list = []
    for f in faults:
        key: tuple = (f.kind, f.onset, f.voices, f.detail)
        seen[key] += 1
        if seen[key] > baseline.get(key, 0):
            out.append(f)
    return out
