# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""The weave's side of the REALISATION RECORD (output/fortspinnung/plan_fidelity_spec.md S4): who owns each note, and
what each accepted block and each later stage did to the notes.

The search accepts a block in ``weaver_search._try``; its notes are stamped with their OWNER there (``owned``: the
coordinate names the planned fact -- an entry, a march chunk, an interior cadence -- and a four-part weave's free part
under an entry is that entry's ``FreeOwner``). On the way back up a successful assembly (``weaver_search_steps.
recorded``) each accepted block adds its rows: its spelling as drawn (``spelling_row``), the cuts and drops its planned
presence rests made (``silence_edits``), and its entry or stamp row. After the search, the demud's lifts and the rest
pass's clips are read off as edits by comparing the surface before and after the stage (``stage_edits``): both stages
move no onset and keep their order, so the comparison is exact. Nothing here decides anything: every row describes a
choice the producer already made, and the surface is byte-identical with or without it.
"""
from collections.abc import Sequence
from dataclasses import replace
from fractions import Fraction

from common.domain import HarmonicGrid
from common.domain_realisation import (
    BodyNote, EditKind, EntryOwner, FreeOwner, MarchOwner, NoteEdit, Owner, StampOwner)
from common.domain_deviation import Deviation
from common.domain_realisation_entry import BlockSpelling, Recorded, StampRealisation
from theory.harmony_scale import parse_key
from weave.weave_alteration import sounded
from weave.weave_note import Placed
from weave.weave_stamp import WovenStamp
from weave.weave_stamp_chord import STAMP_ROLE

_ENTRY_KINDS: frozenset[str] = frozenset({"exp", "stmt", "inv"})
_PCS: int = 12
_MINOR_THIRD: int = 3
_MAJOR_THIRD: int = 4
_FREE_ROLE: str = "dwell"   # a four-part weave's free part (``weave_free``) under an exposition step or a statement


def body_note(p: Placed) -> BodyNote:
    return BodyNote(voice=p.voice, onset=p.onset, pitch=p.pitch, duration=p.duration, degree=p.degree,
                    local_key=p.local_key, role=p.role, ficta=p.ficta, owner=p.owner)


def _owner(coord: tuple, bar: int, onset: Fraction, role: str) -> Owner:
    if coord[0] == "march":
        return MarchOwner(onset=onset)
    if coord[0] == "stamp":
        return StampOwner(bar=coord[1])
    return FreeOwner(bar=bar) if coord[0] in _ENTRY_KINDS and role == _FREE_ROLE else EntryOwner(bar=bar)


def owned(heard: Sequence[Placed], coord: tuple, *, bar: int, block: Sequence[Placed]) -> list[Placed]:
    """*heard* with each note's OWNER: the fact the accepted coordinate places (``bar`` is the entry's, read only by an
    entry coordinate); a march chunk is owned from its drawn block's first onset."""
    onset: Fraction = min((p.onset for p in block), default=Fraction(0))
    return [replace(p, owner=_owner(coord, bar, onset, p.role)) for p in heard]


def spelling_row(block: Sequence[Placed], heard: Sequence[Placed]) -> BlockSpelling:
    """The block's woven notes as DRAWN, before their slots' raises, owned as *heard* (the spelling check re-runs the
    engine's own ``sounded`` on them)."""
    owner_at: dict[tuple[int, Fraction], Owner | None] = {(p.voice, p.onset): p.owner for p in heard}
    pre: tuple[BodyNote, ...] = tuple(body_note(replace(p, owner=owner_at.get((p.voice, p.onset))))
                                      for p in block if p.role != STAMP_ROLE)
    return BlockSpelling(start=min((p.onset for p in block), default=Fraction(0)),
                         end=max((p.off for p in block), default=Fraction(0)), pre=pre)


def silence_edits(block: Sequence[Placed], heard: Sequence[Placed], grid: HarmonicGrid | None) -> tuple[NoteEdit, ...]:
    """The cuts and drops the block's planned presence rests made (``weave_stamp.as_heard`` = sounded, then silenced):
    the sounded woven notes against what was heard."""
    after: dict[tuple[int, Fraction], Placed] = {(p.voice, p.onset): p for p in heard}
    out: list[NoteEdit] = []
    for p in sounded(block=[q for q in block if q.role != STAMP_ROLE], grid=grid):
        kept: Placed | None = after.get((p.voice, p.onset))
        if kept is None:
            out.append(NoteEdit(p.voice, p.onset, EditKind.SILENCE_DROP, (p.pitch, p.duration), None))
        elif kept.duration != p.duration:
            out.append(NoteEdit(p.voice, p.onset, EditKind.SILENCE_CUT, (p.pitch, p.duration), (kept.pitch, kept.duration)))
    return tuple(out)


def stamp_row(coord: tuple, heard: Sequence[Placed], stamps: Sequence[WovenStamp], parts: Sequence[int]
              ) -> StampRealisation:
    """The interior cadence the stamp coordinate placed: each stamped part's octave seat (its first sounding pitch
    against the stamp as rendered), the chord support's notes, and the parts the support left resting."""
    stamp: WovenStamp = next(s for s in stamps if s.bar == coord[1])
    written: dict[int, int] = {p.voice: p.pitch for p in sorted(stamp.notes, key=lambda p: p.onset, reverse=True)}
    sounded_at: dict[int, int] = {p.voice: p.pitch for p in sorted(
        (p for p in heard if p.role == STAMP_ROLE), key=lambda p: p.onset, reverse=True)}
    support: tuple[BodyNote, ...] = tuple(body_note(p) for p in heard if p.role != STAMP_ROLE)
    voiced: set[int] = {p.voice for p in heard}
    return StampRealisation(bar=stamp.bar, seats=tuple(sorted((v, sounded_at[v] - written[v]) for v in written)),
                            support=support, rests=tuple(v for v in parts if v not in voiced),
                            deviations=_thirdless(stamp, heard))


def _thirdless(stamp: WovenStamp, heard: Sequence[Placed]) -> tuple[Recorded, ...]:
    """THIRDLESS_I when nothing sounding from the stamp's ARRIVAL (its bass's final pitch-class run) to its end is a third of its key's tonic --
    the stamp as rendered with the support the weave filled (R7: may a PAC's I omit its third?)."""
    root: int = parse_key(key=stamp.key)[0]
    bass: int = min((p for p in stamp.notes), key=lambda p: p.pitch).voice
    basses: list[Placed] = sorted((p for p in heard if p.voice == bass and p.role == STAMP_ROLE), key=lambda p: p.onset)
    first: int = len(basses) - 1
    while first and basses[first - 1].pitch % _PCS == basses[-1].pitch % _PCS:   # a re-struck tonic is one arrival
        first -= 1
    arrival: Fraction = basses[first].onset
    thirds: set[int] = {(root + _MINOR_THIRD) % _PCS, (root + _MAJOR_THIRD) % _PCS}
    if any(p.pitch % _PCS in thirds for p in heard if p.onset < stamp.end and arrival < p.off):
        return ()
    return (Recorded(Deviation.THIRDLESS_I, f"the bar-{stamp.bar} resolution from {arrival} sounds no third"),)


def stage_edits(before: Sequence[Placed], after: Sequence[Placed], kind: EditKind) -> tuple[NoteEdit, ...]:
    """The edits a stage that moves no onset made (the demud's LIFT, the rest pass's CLIP): every note whose pitch or
    duration differs between *before* and *after*, matched by (voice, onset)."""
    was: dict[tuple[int, Fraction], Placed] = {(p.voice, p.onset): p for p in before}
    assert len(was) == len(before) == len(after) and all((p.voice, p.onset) in was for p in after), (
        f"a {kind} stage moved an onset or a note count ({len(before)} -> {len(after)}): it edits notes in place")
    pairs = ((was[(p.voice, p.onset)], p) for p in after)
    return tuple(NoteEdit(p.voice, p.onset, kind, (q.pitch, q.duration), (p.pitch, p.duration))
                 for q, p in pairs if (q.pitch, q.duration) != (p.pitch, p.duration))
