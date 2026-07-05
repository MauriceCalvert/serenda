"""Chromatic-warrant and cross-relation checks for the piece checker.

Amended L007/L010 and R014 class 4: a sounded pitch outside its slot's
natural scale must carry a harmonic or figural warrant, and a raised
diatonic must not sound against its natural form in another voice. Split
out of piece_checker (M008); re-exported from checker.piece_checker.
"""

from common.constants import FIGURAL_CHROMATIC_MAX_DURATION
from common.domain import HarmonicGrid, HarmonicSlot, Note
from theory.grid_harmony import natural_scale_pcs, slot_at

from checker.piece_checker_faults import PieceFault


def _check_cross_relations(
    by_voice: dict[int, list[Note]],
    harmonic_grid: HarmonicGrid,
) -> list[PieceFault]:
    """R014 class 4 (v1_3_plan item 6): a raised diatonic in one voice
    against its natural form in another voice inside the same slot
    window -- the false-relation class the third listening flagged.
    Generation prevents these (spell_lines coordination); this guard
    proves it (a validator that has never failed proves nothing)."""
    faults: list[PieceFault] = []
    voices: list[int] = sorted(by_voice.keys())
    for i, va in enumerate(voices):
        for vb in voices[i + 1:]:
            for na in by_voice[va]:
                slot = slot_at(grid=harmonic_grid, onset=na.onset)
                scale: tuple[int, ...] = natural_scale_pcs(key=slot.local_key)
                pc: int = na.pitch % 12
                if pc in scale:
                    continue
                natural: int = (pc - 1) % 12
                if natural not in scale:
                    continue  # not a raised diatonic; unwarranted_chromatic's case
                for nb in by_voice[vb]:
                    if not (slot.start <= nb.onset < slot.end):
                        continue
                    if nb.pitch % 12 == natural:
                        faults.append(PieceFault(
                            kind="cross_relation",
                            onset=max(na.onset, nb.onset),
                            voices=(va, vb),
                            detail=(
                                f"raised pitch {na.pitch} (voice {va}) against "
                                f"its natural {nb.pitch} (voice {vb}) inside "
                                f"the {slot.numeral} slot at {slot.start} "
                                f"(R014 class 4 false relation)"
                            ),
                        ))
                        break
    return faults


def _pitch_is_licit(pitch: int, slot: HarmonicSlot) -> bool:
    """A pitch licensed by its slot's HARMONIC warrant (amended L007/L010):
    diatonic to the slot's natural scale, a raised diatonic the slot
    requires (raised_natural_pcs), or the melodic-minor 6th in a slot that
    raises the 7th."""
    scale: tuple[int, ...] = natural_scale_pcs(key=slot.local_key)
    pc: int = pitch % 12
    if pc in scale:
        return True
    natural: int = (pc - 1) % 12
    return (
        natural in slot.raised_natural_pcs
        or (natural == scale[5] and scale[6] in slot.raised_natural_pcs)
    )


def _check_chromatic_warrant(
    by_voice: dict[int, list[Note]],
    harmonic_grid: HarmonicGrid,
) -> list[PieceFault]:
    """Amended L007/L010 (OD-1/B2; figural amendment 2026-06-22): a sounded
    pitch outside its slot's natural scale is licensed as a raised diatonic
    the slot requires (raised_natural_pcs -- leading tones under functioning
    dominants) or the melodic-minor 6th (the HARMONIC warrant), OR as a brief
    FIGURAL chromatic tone -- a passing/neighbour note that steps by a semitone
    to a harmonically licit pitch in the adjacent same-voice note (the
    chromatic passing tone / chromatic neighbour the prelude figure idiom
    needs, prelude_probe.md S5.2). A sustained chromatic note
    (> FIGURAL_CHROMATIC_MAX_DURATION) is a harmonic member, not figuration,
    and still requires the harmonic warrant. Anything else is unwarranted
    chromaticism."""
    faults: list[PieceFault] = []
    for voice in sorted(by_voice):
        vnotes: list[Note] = by_voice[voice]
        for i, n in enumerate(vnotes):
            slot = slot_at(grid=harmonic_grid, onset=n.onset)
            if _pitch_is_licit(pitch=n.pitch, slot=slot):
                continue
            # Figural warrant: a brief chromatic note stepping by a semitone
            # to a licit neighbour (its resolution) is a passing/neighbour
            # tone, licensed without a grid warrant.
            if n.duration <= FIGURAL_CHROMATIC_MAX_DURATION and (
                _steps_to_licit(vnotes, i + 1, n, harmonic_grid)
                or _steps_to_licit(vnotes, i - 1, n, harmonic_grid)
            ):
                continue
            scale: tuple[int, ...] = natural_scale_pcs(key=slot.local_key)
            pc: int = n.pitch % 12
            natural: int = (pc - 1) % 12
            if natural in scale:
                detail: str = (
                    f"raised pitch {n.pitch} (pc {pc}) lacks dominant-function "
                    f"warrant in slot {slot.numeral} {slot.function} "
                    f"of {slot.local_key}"
                )
            else:
                detail = (
                    f"pitch {n.pitch} (pc {pc}) is neither diatonic to "
                    f"{slot.local_key} nor a raised diatonic, and is not a "
                    f"figural chromatic (no semitone resolution to a licit tone)"
                )
            faults.append(PieceFault(
                kind="unwarranted_chromatic",
                onset=n.onset,
                voices=(n.voice,),
                detail=detail,
            ))
    return faults


def _steps_to_licit(
    vnotes: list[Note],
    j: int,
    n: Note,
    harmonic_grid: HarmonicGrid,
) -> bool:
    """True iff vnotes[j] exists, sits a semitone from *n*, and is itself a
    harmonically licit pitch at its own slot -- i.e. *n* resolves (or is
    approached) by a semitone to a licit tone (the figural-chromatic warrant)."""
    if not 0 <= j < len(vnotes):
        return False
    nbr: Note = vnotes[j]
    if abs(n.pitch - nbr.pitch) != 1:
        return False
    nbr_slot = slot_at(grid=harmonic_grid, onset=nbr.onset)
    return _pitch_is_licit(pitch=nbr.pitch, slot=nbr_slot)
