"""An entry the anchor grid seats FUSED is decided again as ONE register decision for the pair.

#0414. The grid places the counter-voice from the lead's OPENING note, and a subject that climbs from
that note leaves its partner on its own peak: blind Bob, invention G/1000 bar 7, the countersubject
"a third above the bass's G3", the two hands "tangled into a single band". The corpus says what a
fused entry must become, and who yields (canonical.db, BWV 772-786, exact entries, one bar each):
at a lower-voice-led entry Bach's partner HOLDS its home (median deviation 0.0 semitones) while his
bass sits LOW for its entry (median -1.5, p10 -7.8), and 1 entry in 33 sounds any vertical within a
major third. Master's partner sank onto the lead (median -3.5) and 10 entries in 18 fused.

So when the grid's seat sounds any vertical within a major third (`FUSION_MIN_SEPARATION`), three
seats are judged by the grid's own judge (`entry_seat_judge`) and one is kept:

  rank 0  the seat as the grid chose it;
  rank 1  the LEAD one octave AWAY from its partner -- a lower lead down to the genre's mined ENTRY
          FLOOR (`entry_register_load`; the lowest note Bach's bass strikes opening a statement),
          never below its instrument; an upper lead up to its planning ceiling;
  rank 2  the PARTNER one octave away from the lead, inside its own planning band.

Ranked (errors, role inversion, FUSION, warnings, crossing, seat reuse, rank): a fused seat never
wins back over a clean one, a repeated seat never wins over a fresh one of equal quality, and
between fresh clean seats Bach's order decides -- the lead yields first, the partner leaves its
home only when the lead cannot. An entry the grid seated clean is returned untouched, so every
entry that never fused is byte-identical.

The lead's floor is the OD-C ruling of 2026-09-23 (the coordinator's, delegated by the operator):
`tessitura_low` is a SOFT planning hint (L003, `playability.md` S5), so a lead that visits below it
at an entry is within the ruling; the floor to allow is Bach's own, read from the corpus.

Refuted and not re-proposed (#0414, 2026-09-23): seating the partner by line clearance, or widening
the grid's collision band -- each raised the PARTNER an octave where Bach drops the LEAD, and the
episodes either side paid for it in octave joints.
"""
from __future__ import annotations

import logging
from dataclasses import replace

from common.domain import EntrySpec, Note, Scoring
from planner.entry_planner_octaves import MIDI_OCTAVE_MAX, MIDI_OCTAVE_MIN
from planner.entry_seat_judge import SeatContext, SeatVerdict, judge_seat

_logger: logging.Logger = logging.getLogger(__name__)

_RANK_AS_SEATED: int = 0
_RANK_LEAD_YIELDS: int = 1
_RANK_PARTNER_YIELDS: int = 2


def _moved(*, spec: EntrySpec, voice: int, step: int) -> EntrySpec | None:
    """*spec* with *voice* shifted *step* whole octaves, or None when an octave leaves the grid."""
    octaves: list[int] = [o + step for o in spec.octaves[voice]]
    if min(octaves) < MIDI_OCTAVE_MIN or max(octaves) > MIDI_OCTAVE_MAX:
        return None
    return replace(spec, octaves={**spec.octaves, voice: octaves})


def _bounds(*, voice: int, scoring: Scoring, entry_floor: int | None) -> tuple[int, int]:
    """(lowest, highest) MIDI *voice* may sound once it yields.

    Its planning band (`Scoring.voice_planning_band`), except that *entry_floor* -- given for a
    LOWER lead only, and only when the genre declares one -- replaces the band's floor; never
    below the instrument's own sounding range."""
    band_floor, band_ceiling = scoring.voice_planning_band()[voice]
    floor: int = band_floor if entry_floor is None else entry_floor
    return max(floor, scoring.assignments[voice].sounding_low), band_ceiling


def _inside(*, notes: list[Note], voice: int, bounds: tuple[int, int]) -> bool:
    """True when every note *voice* sounds lies inside *bounds*."""
    pitches: list[int] = [n.pitch for n in notes if n.voice == voice]
    return bool(pitches) and bounds[0] <= min(pitches) and max(pitches) <= bounds[1]


def _choice_key(item: tuple[EntrySpec, SeatVerdict, int]) -> tuple[int, ...]:
    """The pair decision's ranking (module docstring): fusion right after the hard terms."""
    _spec, verdict, rank = item
    return (len(verdict.errors), verdict.inverted, verdict.fusion, verdict.warnings,
            verdict.crossing, verdict.reused, rank)


def yield_fused_seat(*, spec: EntrySpec, verdict: SeatVerdict, ctx: SeatContext, cs_voice: int,
                     scoring: Scoring, entry_floor: int | None
                     ) -> tuple[EntrySpec, SeatVerdict]:
    """The grid's (spec, verdict) if it is not fused, else the pair decision's choice."""
    if verdict.fusion == 0:
        return spec, verdict
    lead: int = spec.lead_voice
    lower_role: int = max(lead, cs_voice)
    tried: list[tuple[EntrySpec, SeatVerdict, int]] = [(spec, verdict, _RANK_AS_SEATED)]
    for voice, rank in ((lead, _RANK_LEAD_YIELDS), (cs_voice, _RANK_PARTNER_YIELDS)):
        step: int = -1 if voice == lower_role else 1
        moved: EntrySpec | None = _moved(spec=spec, voice=voice, step=step)
        if moved is None:
            continue
        judged: SeatVerdict = judge_seat(candidate=moved, ctx=ctx, cs_voice=cs_voice)
        bounds = _bounds(voice=voice, scoring=scoring,
                         entry_floor=entry_floor if voice == lead == lower_role else None)
        if _inside(notes=judged.notes, voice=voice, bounds=bounds):
            tried.append((moved, judged, rank))
    chosen, chosen_verdict, chosen_rank = min(tried, key=_choice_key)
    _logger.info(
        "entry at bar %d (%s, lead voice %d): the grid's seat sounds %d vertical(s) within a "
        "major third; the pair decision keeps rank %d of %s (0 as seated, 1 lead yields, "
        "2 partner yields; #0414)",
        spec.bar, spec.treatment, lead, verdict.fusion, chosen_rank, [t[2] for t in tried])
    return chosen, chosen_verdict
