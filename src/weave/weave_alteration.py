# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""The weave's ALTERATION channel: a drawn block sounds the raise its plan warrants (#0411).

``weave_place`` mints every note through the NATURAL scale of the block's station key
(``MINOR_SCALE_ST`` in a minor one). That is the first half of a two-part design, and the weave
never had the second: ``HarmonicSlot.raised_natural_pcs`` -- "the only alteration channel", the
natural pcs of a slot's ``local_key`` that sound a semitone higher in it, which the planner stamps
on every slot through ``alterations_from_chord`` -- was read by eleven modules and by no module
under ``src/weave/``. So the planner wrote the applied dominant's leading tone into the slot's
warrant and the woven body never sounded it. Measured (#0411 fourth pass, re-measured on this
branch): four sinfonias sound 8, 9, 9 and 10 distinct pitch classes across whole movements, against
Bach's 15 Sinfonias at 11-12 (median 12, thirteen of the fifteen sounding all twelve) -- our WHOLE
piece at or below his SIXTEEN-BAR minimum, and ``monotone_pitch_field`` firing on two of the four.

**It is the engine's own raise component, not a second one** (L017/A007). ``spell_lines`` IS the
L025 raise: every other renderer -- ``emission.emit``, ``episode.render_finalise``,
``entry.entry_renderer_register``, ``exordium.exordium_span_assembly``, ``canon_bass`` -- mints
natural-scale MIDI and finishes through it. The weave alone stopped at ``to_notes``. Nothing new is
invented here: the block is handed to the same function, with the same grid, at the same
per-note/pitch-class granularity (``spun_cell._sounding_pc``: a pitch-class lookup against
``raised_natural_pcs``, deliberately NOT a degree lookup in ``local_key``, so it reads correctly
even where the block's station key and the slot's local key differ).

**Why per BLOCK, and not per surface.** The granularity was the open question
(``fingerprints_w8_weave.md`` sec 4). It is settled by the GATE, not by taste: ``weaver_search``
certifies every candidate block against the surface before it, and a raise moves an interval, so a
raise applied after that gate would certify one surface and sound another. Applied to the block as
it is drawn, the search sees what sounds, faults on it honestly and backtracks. The STATION KEY
stays per block (``weave_station_key``: a transposition inside one line would re-key the material);
the ALTERATION is per note within the block, which is what an alteration is.

This is not a repair pass. It never reads a fault, never asks whether anything is wrong, and
changes nothing outside a slot whose warrant the planner itself wrote: with no grid, or with every
warrant empty, it returns the block unchanged and the surface is byte-identical.
"""
from dataclasses import replace
from fractions import Fraction

from common.domain import HarmonicGrid
from theory.grid_harmony import spell_lines

from weave.weave_note import Placed


def _lines_by_voice(block: list[Placed]) -> list[tuple[int, list[int]]]:
    """``(voice, indices into ``block`` in onset order)`` per voice, voices in ascending order --
    the per-voice LINE ``spell_lines`` needs, with the way back to the block's own order kept."""
    by_voice: dict[int, list[int]] = {}
    for i, p in enumerate(block):
        by_voice.setdefault(p.voice, []).append(i)
    for indices in by_voice.values():
        indices.sort(key=lambda i: block[i].onset)
    return sorted(by_voice.items())


def sounded(*, block: list[Placed], grid: HarmonicGrid | None) -> list[Placed]:
    """``block`` with every note RAISED that its plan slot warrants raised -- the block as the plan
    sounds it, in the block's own order.

    ``grid`` ``None`` -- the frame/prototype and demonstration paths, which carry no plan -- returns
    the block unchanged, as does a block none of whose slots warrants an alteration. Degrees and
    provenance are untouched: a raise is a PITCH, and the degree it alters is the degree it stays
    (``grid_harmony.degree_of_pc``, and the speller downstream letters it from ``local_key``)."""
    if grid is None or not block:
        return block
    ordered: list[tuple[int, list[int]]] = _lines_by_voice(block)
    lines: list[tuple[list[int], list[Fraction]]] = [
        ([block[i].pitch for i in indices], [block[i].onset for i in indices])
        for _voice, indices in ordered]
    spelled: list[list[int]] = spell_lines(lines=lines, grid=grid)
    out: list[Placed] = list(block)
    for (_voice, indices), pitches in zip(ordered, spelled):
        for i, pitch in zip(indices, pitches):
            if pitch != block[i].pitch:
                out[i] = replace(block[i], pitch=pitch)
    return out
