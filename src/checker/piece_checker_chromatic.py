"""Chromatic-warrant and cross-relation checks for the piece checker.

Amended L007/L010 and R014 class 4: a sounded pitch outside its slot's
natural scale must carry a harmonic or figural warrant, and a raised
diatonic must not sound against its natural form in another voice. Split
out of piece_checker (M008); re-exported from checker.piece_checker.
"""

from fractions import Fraction

from annotation.vocab import key_words, pc_name

from common.constants import FIGURAL_CHROMATIC_MAX_DURATION
from common.domain import HarmonicGrid, HarmonicSlot, Note
from theory.grid_harmony import natural_scale_pcs, slot_at
from theory.grid_harmony_warrant import key_contract_licit, licit_raise_of, pitch_is_licit
from theory.harmony_scale import parse_key

from checker.piece_checker_faults import PieceFault
from checker.piece_checker_harmony import _in_spans
from checker.piece_checker_render import at, midi

_WHOLE_TONE: int = 2


def _ascent_slot(
    vnotes: list[Note], i: int, harmonic_grid: HarmonicGrid,
) -> HarmonicSlot | None:
    """The slot a melodic-minor ascent is HEADING INTO -- the next note's slot, when that note
    is a whole tone above this one -- or None.

    This is the LINE half of L010's 2026-09-22 amendment (#0411);
    `grid_harmony_warrant.licit_raise_of` holds the WARRANT half and documents the ruling and
    its corpus. Split this way because the warrant module is a pure function of a slot and knows
    nothing of lines, while the checker walks each voice in onset order and is the only place the
    step can be seen. Both of the checker's tests pass it, so a raise the warrant admits is
    visible to the false-relation test as well -- reading it in one and not the other is the
    exact bug `licit_raise_of`'s own docstring records."""
    if i + 1 >= len(vnotes):
        return None
    nxt: Note = vnotes[i + 1]
    if nxt.pitch - vnotes[i].pitch != _WHOLE_TONE:
        return None
    return slot_at(grid=harmonic_grid, onset=nxt.onset)



def _check_cross_relations(
    by_voice: dict[int, list[Note]],
    harmonic_grid: HarmonicGrid,
    metre: tuple[int, int],
) -> list[PieceFault]:
    """R014 class 4 (v1_3_plan item 6): a raised diatonic in one voice
    against its natural form in another voice inside the same slot
    window -- the false-relation class the third listening flagged.
    Generation prevents these (spell_lines coordination); this guard
    proves it (a validator that has never failed proves nothing)."""
    faults: list[PieceFault] = []
    voices: list[int] = sorted(by_voice.keys())
    # Every ORDERED pair: the raised note may sound in either voice. Reading only the lower-index
    # voice's raises left a raise in the bass against its natural above unreported.
    for va in voices:
        for vb in (v for v in voices if v != va):
            for ia, na in enumerate(by_voice[va]):
                slot = slot_at(grid=harmonic_grid, onset=na.onset)
                scale: tuple[int, ...] = natural_scale_pcs(key=slot.local_key)
                pc: int = na.pitch % 12
                if pc in scale:
                    continue
                # Which natural this pitch raises comes from the slot's warrant, not from `pc - 1`
                # (see `grid_harmony_warrant.natural_form`). Reading it the old way pointed the search at the
                # wrong pitch class on the flat side: Bb was compared against A, so the real
                # clash with B natural went unreported while an ordinary major second was
                # reported as a false relation. The warrant includes the melodic-minor 6th: reading
                # only the slot's declared raises left a raised 6th against its natural unreported.
                altered: int | None = licit_raise_of(
                    pc=pc, slot=slot,
                    into_slot=_ascent_slot(by_voice[va], ia, harmonic_grid),
                )
                if altered is None:
                    continue  # the slot licenses no raise here; unwarranted_chromatic's case
                natural: int = altered
                for nb in by_voice[vb]:
                    if not (slot.start <= nb.onset < slot.end):
                        continue
                    if nb.pitch % 12 == natural:  # lawcheck: L028 pitch-class wrap
                        faults.append(PieceFault(
                            kind="cross_relation",
                            onset=max(na.onset, nb.onset),
                            voices=(va, vb),
                            detail=(
                                f"raised {midi(na.pitch)} against its natural "
                                f"{midi(nb.pitch)} inside the {slot.numeral} slot at "
                                f"{at(onset=slot.start, metre=metre)} "
                                f"(R014 class 4 false relation)"
                            ),
                        ))
                        break
    return faults


def _check_chromatic_warrant(
    by_voice: dict[int, list[Note]],
    harmonic_grid: HarmonicGrid,
    retrieved_spans: tuple[tuple[Fraction, Fraction], ...] = (),
) -> list[PieceFault]:
    """Amended L007/L010 (OD-1/B2; figural amendment 2026-06-22): a sounded
    pitch outside its slot's natural scale is licensed as a raised diatonic
    the slot requires (raised_natural_pcs -- leading tones under functioning
    dominants) or the melodic-minor 6th (the HARMONIC warrant), OR as a brief
    FIGURAL chromatic tone -- a passing/neighbour note that steps by a semitone
    to a harmonically licit pitch in the adjacent same-voice note (the
    chromatic passing tone / chromatic neighbour of a figure surface: laws.md
    L010, figural amendment; first specified as prelude_probe.md S5.2, design
    doc retired at 6d27e2b8). A sustained chromatic note
    (> FIGURAL_CHROMATIC_MAX_DURATION) is a harmonic member, not figuration,
    and still requires the harmonic warrant. Anything else is unwarranted
    chromaticism.

    *retrieved_spans* ([lo, hi) onsets owned by a verbatim retrieved Bach final) adds L010's
    RETRIEVED-GESTURE warrant there and nowhere else: a note attacked inside one is ALSO licit when
    it keeps the key contract its draw certified it by (`_keeps_key_contract`). The grid over a
    retrieved final is a half-bar functional annotation, not the harmony the gesture sounds -- BWV
    945's V6 leading tone on beat 2 sits in its planned iv half -- so the annotation alone refuses
    Bach's own tones. The clause is additive: every warrant above still applies, so nothing it
    admitted is refused; and it is falsifiable: a tone outside the key contract (a gesture stamped
    in the wrong key or mode) is still reported. Default () admits nothing extra."""
    faults: list[PieceFault] = []
    for voice in sorted(by_voice):
        vnotes: list[Note] = by_voice[voice]
        for i, n in enumerate(vnotes):
            slot = slot_at(grid=harmonic_grid, onset=n.onset)
            if pitch_is_licit(
                pitch=n.pitch, slot=slot,
                into_slot=_ascent_slot(vnotes, i, harmonic_grid),
            ):
                continue
            # Figural warrant: a brief chromatic note stepping by a semitone
            # to a licit neighbour (its resolution) is a passing/neighbour
            # tone, licensed without a grid warrant.
            if n.duration <= FIGURAL_CHROMATIC_MAX_DURATION and (
                _steps_to_licit(vnotes, i + 1, n, harmonic_grid)
                or _steps_to_licit(vnotes, i - 1, n, harmonic_grid)
            ):
                continue
            if _in_spans(n.onset, retrieved_spans) and _keeps_key_contract(vnotes, i, slot):
                continue
            pc: int = n.pitch % 12
            # ONE message, because the branch that used to sit beside it could not fire.
            # It read "neither diatonic nor a raised diatonic", and that set is EMPTY: every
            # chromatic pc is a semitone above a diatonic one in every key and mode (S10.3b's
            # proof; `checker_mixture_is_a_warrant_test` pins the emptiness, since no fixture
            # can reject a branch nothing reaches). Its removal loses no report -- and the
            # message that survives no longer asserts a DIRECTION the pitch may not have.
            detail: str = (
                f"the chromatic {midi(n.pitch)} is unwarranted in the "
                f"{slot.numeral} ({slot.function}) slot of {key_words(slot.local_key)}: "
                f"it is not diatonic, the slot declares neither a raise of "
                f"{pc_name((pc - 1) % 12)} nor a lowering of {pc_name((pc + 1) % 12)}, "
                f"and it is not a figural chromatic (no semitone resolution to a "
                f"licit tone)"
            )
            faults.append(PieceFault(
                kind="unwarranted_chromatic",
                onset=n.onset,
                voices=(n.voice,),
                detail=detail,
            ))
    return faults


def _keeps_key_contract(vnotes: list[Note], i: int, slot: HarmonicSlot) -> bool:
    """True iff vnotes[i] keeps the retrieved gesture's key contract in the slot's key
    (`grid_harmony_warrant.key_contract_licit`, read by the two-voice draw too), its line's next
    note being vnotes[i + 1]. The slot's key IS the gesture's: a retrieved final is transposed
    into its cadence's local key, and that key is the one its slots carry
    (harmonic_planner_cadence)."""
    tonic_pc, mode = parse_key(key=slot.local_key)
    nxt: int | None = vnotes[i + 1].pitch if i + 1 < len(vnotes) else None
    return key_contract_licit(pitch=vnotes[i].pitch, next_pitch=nxt, tonic_pc=tonic_pc, mode=mode)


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
    return pitch_is_licit(pitch=nbr.pitch, slot=nbr_slot)
