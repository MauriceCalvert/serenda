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


def decided_faults(*, faults: list, notes: list[Note], open_at: tuple[Fraction, ...]) -> list:
    """*faults* (check_piece's, over *notes*) without the struck 2nds still OPEN where unwritten material begins
    (*open_at*; plan_execute.md S7.4.1 (A)): a clash on a span's last notes whose voice sounds up to an episode the
    planner has not yet written is that episode's to settle (`episode.render_seam_clash`), never a fault of the span.
    The test is the checker's own (`unresolved_struck_second`'s *open_at*, L017), so a clash only a resting voice could
    treat is decided now and stays."""
    from checker.piece_checker_struck_second import KIND, unresolved_struck_second

    decided: set[tuple] = {(f.onset, f.voices) for f in unresolved_struck_second(notes=notes, open_at=open_at)}
    return [f for f in faults if f.kind != KIND or (f.onset, f.voices) in decided]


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
