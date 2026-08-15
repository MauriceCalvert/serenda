"""Chromatic-warrant and cross-relation checks for the piece checker.

Amended L007/L010 and R014 class 4: a sounded pitch outside its slot's
natural scale must carry a harmonic or figural warrant, and a raised
diatonic must not sound against its natural form in another voice. Split
out of piece_checker (M008); re-exported from checker.piece_checker.
"""

from annotation.vocab import key_words, pc_name

from common.constants import FIGURAL_CHROMATIC_MAX_DURATION
from common.domain import HarmonicGrid, HarmonicSlot, Note
from theory.grid_harmony import natural_scale_pcs, slot_at

from checker.piece_checker_faults import PieceFault
from checker.piece_checker_render import at, midi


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
    for i, va in enumerate(voices):
        for vb in voices[i + 1:]:
            for na in by_voice[va]:
                slot = slot_at(grid=harmonic_grid, onset=na.onset)
                scale: tuple[int, ...] = natural_scale_pcs(key=slot.local_key)
                pc: int = na.pitch % 12
                if pc in scale:
                    continue
                # Which natural this pitch alters comes from the slot, not from `pc - 1`
                # (see `_natural_form`). Reading it the old way pointed the search at the
                # wrong pitch class on the flat side: Bb was compared against A, so the real
                # clash with B natural went unreported while an ordinary major second was
                # reported as a false relation.
                altered: int | None = _natural_form(pc=pc, slot=slot)
                if altered is None:
                    continue  # the slot declares no alteration here; unwarranted_chromatic's case
                natural: int = altered
                for nb in by_voice[vb]:
                    if not (slot.start <= nb.onset < slot.end):
                        continue
                    if nb.pitch % 12 == natural:
                        faults.append(PieceFault(
                            kind="cross_relation",
                            onset=max(na.onset, nb.onset),
                            voices=(va, vb),
                            detail=(
                                f"{'raised' if natural in slot.raised_natural_pcs else 'lowered'}"
                                f" {midi(na.pitch)} against its natural "
                                f"{midi(nb.pitch)} inside the {slot.numeral} slot at "
                                f"{at(onset=slot.start, metre=metre)} "
                                f"(R014 class 4 false relation)"
                            ),
                        ))
                        break
    return faults


def _natural_form(pc: int, slot: HarmonicSlot) -> int | None:
    """The natural pitch class *pc* is the ALTERATION OF, according to the slot's
    own declaration -- or None when the slot declares no alteration that reaches it.

    **Which natural a chromatic pc alters cannot be inferred from the pc.** The old
    code took `(pc - 1) % 12` and called the answer "the raised diatonic"; that
    inference is never false and never informative, because the diatonic step pattern
    2,2,1,2,2,2,1 puts EVERY chromatic pc a semitone above a diatonic one, in every
    key and every mode (the proof S10.3b records for `raised_from_chord`). So Bb in C
    read as a raised A, and the flat side was described -- and checked -- as if it
    were the sharp side.

    The slot declares both directions, so it is asked rather than guessed."""
    raised_from: int = (pc - 1) % 12
    if raised_from in slot.raised_natural_pcs:
        return raised_from
    lowered_from: int = (pc + 1) % 12
    if lowered_from in slot.lowered_natural_pcs:
        return lowered_from
    return None


def _pitch_is_licit(pitch: int, slot: HarmonicSlot) -> bool:
    """A pitch licensed by its slot's HARMONIC warrant (amended L007/L010):
    diatonic to the slot's natural scale, an altered diatonic the slot requires
    (raised_natural_pcs or lowered_natural_pcs), or the melodic-minor 6th in a
    slot that raises the 7th.

    **MODAL MIXTURE IS A WARRANT, not an exemption** (planner_authority.md S10.3).
    This knew only the raised warrant, because raises were the only chromatic
    channel that existed when it was written; every declared lowering therefore
    read as unwarranted. Lowered-6 and lowered-7 are 61% of Bach's major-mode
    chromatic content and mixture is 75.9% of it, so the omission blinded the
    check exactly where the corpus is busiest. A lowering the slot did NOT
    declare is still a fault -- the warrant licenses what the planner asked for,
    never chromaticism at large."""
    scale: tuple[int, ...] = natural_scale_pcs(key=slot.local_key)
    pc: int = pitch % 12
    if pc in scale:
        return True
    if _natural_form(pc=pc, slot=slot) is not None:
        return True
    # The melodic-minor 6th: licensed by the slot RAISING the 7th, not by any
    # declaration reaching the 6th itself, so it sits outside `_natural_form`.
    lower_neighbour: int = (pc - 1) % 12
    return lower_neighbour == scale[5] and scale[6] in slot.raised_natural_pcs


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
