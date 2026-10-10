"""Chromatic-warrant and cross-relation checks for the piece checker.

Amended L007/L010 and R014 class 4: a sounded pitch outside its slot's
natural scale must carry a harmonic or figural warrant, and a raised
diatonic must not sound against its natural form in another voice. Both
are SONORITY kinds (G3d, `checker.piece_checker_sonority`): they read every
pitch a part strikes, the members struck with a line note as well as the
line. `_ascent_slot` is the one reading of a line's melodic-minor ascent,
which the grip search shares. Split out of piece_checker (M008);
re-exported from checker.piece_checker.
"""

from fractions import Fraction

from annotation.vocab import key_words, pc_name

from common.constants import FIGURAL_CHROMATIC_MAX_DURATION
from common.domain import HarmonicGrid, HarmonicSlot, Note
from theory.grid_harmony import slot_at
from theory.grid_harmony_warrant import key_contract_licit, pitch_is_licit
from theory.harmony_scale import parse_key

from checker.piece_checker_faults import PieceFault
from checker.piece_checker_harmony import _in_spans
from checker.piece_checker_render import at, midi
from checker.piece_checker_sonority import NO_MEMBERS, Members, raised_natural, sounding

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
    members: Members = NO_MEMBERS,
) -> list[PieceFault]:
    """R014 class 4 (v1_3_plan item 6): a raised diatonic in one voice
    against its natural form in another voice inside the same slot
    window -- the false-relation class the third listening flagged.
    Generation prevents these (spell_lines coordination); this guard
    proves it (a validator that has never failed proves nothing).

    A SONORITY kind (G3d, `checker.piece_checker_sonority`): the members struck with a line note
    (*members*) join both the raised and the natural candidates, across voices only -- a raised
    member takes its line note's ascent, as its warrant does."""
    faults: list[PieceFault] = []
    voices: list[int] = sorted(by_voice.keys())
    # Every ORDERED pair: the raised note may sound in either voice. Reading only the lower-index
    # voice's raises left a raise in the bass against its natural above unreported.
    for va in voices:
        for vb in (v for v in voices if v != va):
            for ia, na in enumerate(by_voice[va]):
                slot = slot_at(grid=harmonic_grid, onset=na.onset)
                into: HarmonicSlot | None = _ascent_slot(by_voice[va], ia, harmonic_grid)
                for pitch in sounding(na, members):
                    # Which natural this pitch raises comes from the slot's warrant, not from `pc - 1`
                    # (see `grid_harmony_warrant.natural_form`). Reading it the old way pointed the search at the
                    # wrong pitch class on the flat side: Bb was compared against A, so the real
                    # clash with B natural went unreported while an ordinary major second was
                    # reported as a false relation. The warrant includes the melodic-minor 6th: reading
                    # only the slot's declared raises left a raised 6th against its natural unreported.
                    # One predicate (`piece_checker_sonority.raised_natural`), which the grip search calls too.
                    altered: int | None = raised_natural(pitch=pitch, slot=slot, into_slot=into)
                    if altered is None:
                        continue  # diatonic, or the slot licenses no raise here (unwarranted_chromatic's case)
                    hit: tuple[Note, int] | None = _natural_against(
                        natural=altered, slot=slot, other=by_voice[vb], members=members)
                    if hit is None:
                        continue
                    faults.append(PieceFault(
                        kind="cross_relation",
                        onset=max(na.onset, hit[0].onset),
                        voices=(va, vb),
                        detail=(
                            f"raised {midi(pitch)} against its natural "
                            f"{midi(hit[1])} inside the {slot.numeral} slot at "
                            f"{at(onset=slot.start, metre=metre)} "
                            f"(R014 class 4 false relation)"
                        ),
                    ))
    return faults


def _natural_against(
    *, natural: int, slot: HarmonicSlot, other: list[Note], members: Members,
) -> tuple[Note, int] | None:
    """The first line note of the *other* voice attacked inside *slot*'s window that sounds pitch class *natural*
    (itself or a member struck with it), with that pitch; None when none does."""
    return next(((nb, pitch) for nb in other if slot.start <= nb.onset < slot.end
                 for pitch in sounding(nb, members)
                 if pitch % 12 == natural), None)  # lawcheck: L028 pitch-class wrap


def _check_chromatic_warrant(
    by_voice: dict[int, list[Note]],
    harmonic_grid: HarmonicGrid,
    retrieved_spans: tuple[tuple[Fraction, Fraction], ...] = (),
    members: Members = NO_MEMBERS,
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
    in the wrong key or mode) is still reported. Default () admits nothing extra.

    A SONORITY kind (G3d, `checker.piece_checker_sonority`): every member struck with a line note
    (*members*) must carry the HARMONIC warrant, with its line note's ascent (the gesture moves as
    one). A member has no figural warrant -- it has no stepwise neighbour of its own -- and no
    retrieved-gesture one (a retrieved final is stamped soprano plus bass)."""
    faults: list[PieceFault] = []
    for voice in sorted(by_voice):
        vnotes: list[Note] = by_voice[voice]
        for i, n in enumerate(vnotes):
            slot = slot_at(grid=harmonic_grid, onset=n.onset)
            into: HarmonicSlot | None = _ascent_slot(vnotes, i, harmonic_grid)
            if not _line_note_licit(vnotes=vnotes, i=i, slot=slot, into=into, harmonic_grid=harmonic_grid,
                                    retrieved_spans=retrieved_spans):
                faults.append(_unwarranted(pitch=n.pitch, note=n, slot=slot, member=False))
            faults.extend(_unwarranted(pitch=pitch, note=n, slot=slot, member=True)
                          for pitch in sounding(n, members)[1:]
                          if not pitch_is_licit(pitch=pitch, slot=slot, into_slot=into))
    return faults


def _line_note_licit(
    *, vnotes: list[Note], i: int, slot: HarmonicSlot, into: HarmonicSlot | None, harmonic_grid: HarmonicGrid,
    retrieved_spans: tuple[tuple[Fraction, Fraction], ...],
) -> bool:
    """vnotes[i] carries a warrant: the harmonic one (heading into *into*), the figural one, or inside a retrieved
    final the key contract (`_check_chromatic_warrant`'s docstring)."""
    n: Note = vnotes[i]
    if pitch_is_licit(pitch=n.pitch, slot=slot, into_slot=into):
        return True
    # Figural warrant: a brief chromatic note stepping by a semitone
    # to a licit neighbour (its resolution) is a passing/neighbour
    # tone, licensed without a grid warrant.
    if n.duration <= FIGURAL_CHROMATIC_MAX_DURATION and (
        _steps_to_licit(vnotes, i + 1, n, harmonic_grid)
        or _steps_to_licit(vnotes, i - 1, n, harmonic_grid)
    ):
        return True
    return _in_spans(n.onset, retrieved_spans) and _keeps_key_contract(vnotes, i, slot)


def _unwarranted(*, pitch: int, note: Note, slot: HarmonicSlot, member: bool) -> PieceFault:
    """The `unwarranted_chromatic` fault for *pitch*, sounded by *note*'s part at its onset (a member of its group
    when *member*)."""
    pc: int = pitch % 12
    # ONE message, because the branch that used to sit beside it could not fire.
    # It read "neither diatonic nor a raised diatonic", and that set is EMPTY: every
    # chromatic pc is a semitone above a diatonic one in every key and mode (S10.3b's
    # proof; `checker_mixture_is_a_warrant_test` pins the emptiness, since no fixture
    # can reject a branch nothing reaches). Its removal loses no report -- and the
    # message that survives no longer asserts a DIRECTION the pitch may not have.
    detail: str = (
        f"the chromatic {midi(pitch)} is unwarranted in the "
        f"{slot.numeral} ({slot.function}) slot of {key_words(slot.local_key)}: "
        f"it is not diatonic, the slot declares neither a raise of "
        f"{pc_name((pc - 1) % 12)} nor a lowering of {pc_name((pc + 1) % 12)}, "
        + (f"and a member struck with the line note {midi(note.pitch)} takes the harmonic warrant only"
           if member else
           f"and it is not a figural chromatic (no semitone resolution to a "
           f"licit tone)")
    )
    return PieceFault(
        kind="unwarranted_chromatic",
        onset=note.onset,
        voices=(note.voice,),
        detail=detail,
    )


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
