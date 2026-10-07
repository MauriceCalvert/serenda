# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""The STAGE family of the plan-fidelity checks (docs/Tier3_Design/fortspinnung/plan_fidelity_spec.md S6, checks S1, S2, S3,
S5): every stage after the search edits the woven body only as its record says, and the final surface is the body
plus the final cadence, nothing else.

- **S1 rest_pass_shortens_only.** Every recorded CLIP keeps its note's pitch and shortens it, and the body note it
  names carries the clipped (pitch, duration); a CLIP on a full subject (role ``S``/``Sinv*``) or a stamp note is
  CLIP_THEMATIC (unlawful), any other is CLIP (lawful). A body note shorter than the block drew it
  (``BlockSpelling.pre``) with no CLIP, SILENCE_CUT or FRAGEN_CUT recorded is an unrecorded clip.
- **S2 demud_recorded_never_thematic.** Every recorded LIFT is +12 from a pitch under the muddy floor, its duration
  kept, and the body note carries the lifted pitch; on a full subject or a stamp note it is LIFT_THEMATIC (unlawful, his R8),
  else LIFT (lawful). A body note an octave or more from its drawn pitch with no LIFT recorded is an unrecorded lift
  (a semitone is the spelling's, H2's). The compass half of the demud rule is P2's (the compass is the scoring's).
- **S3 breath_never_deletes_planned.** The breath edits (derived by the attestation as a pure diff): a BREATH_SHORT
  keeps its pitch and shortens (lawful, R21); every BREATH_DELETE deletes planned material -- a body note or a note of
  the planned final cadence -- and is unlawful since R9.
- **S5 body_survives_and_nothing_added.** Every body note sounds on the final notes at its (voice, onset) with its
  pitch and its duration or the one a recorded edit left (a BREATH_DELETE'd note is S3's, never reported twice). Every
  final note joins a body note (the interior stamps are body notes, role ``stamp``), or a note of the recomputed FINAL
  cadence past body_bars * bar (``FidelityInput.cadences``, the cadence stage rendered independently) at ONE octave
  seat per part with its duration or an edited one; any other final note is ADDED (unrecorded).

S4 (fragen_cut_recorded) belongs to the FRAGEN pass (S8.5): no FRAGEN cut is recorded on this tree, so it is not here.
"""
from collections import defaultdict
from fractions import Fraction

from checker.woven_fidelity_types import FidelityBreach, FidelityInput, bar_of, classify, unrecorded
from common.constants import MUDDY_FLOOR_MIDI
from common.constants_piece import PIECE_OCTAVE_SEMITONES
from common.domain import Note
from common.domain_deviation import Deviation
from common.domain_realisation import STAMP_ROLE, BodyNote, EditKind, NoteEdit, is_full_subject

_SHORTENING: frozenset[str] = frozenset(k.value for k in (EditKind.CLIP, EditKind.SILENCE_CUT, EditKind.FRAGEN_CUT))
Key = tuple[int, Fraction]


def _thematic(note: BodyNote | None) -> bool:
    return note is not None and (note.role == STAMP_ROLE or is_full_subject(note.role))


def _staged(inp: FidelityInput, e: NoteEdit, body: dict[Key, BodyNote]) -> FidelityBreach | None:
    """S1 for a CLIP, S2 for a LIFT (module docstring)."""
    b: BodyNote | None = body.get((e.voice, e.onset))
    clip: bool = e.kind == EditKind.CLIP
    lawful: bool = e.after is not None and (
        e.after[0] == e.before[0] and e.after[1] < e.before[1] if clip else
        e.before[0] < MUDDY_FLOOR_MIDI and e.after == (e.before[0] + PIECE_OCTAVE_SEMITONES, e.before[1]))
    true: bool = (b is not None and e.after is not None and b.pitch == e.after[0]
                  and (b.duration == e.after[1] or not clip))
    fact: str = "S1" if clip else "S2"
    if not (lawful and true):
        return unrecorded(fact, e.onset, e.voice, f"the recorded {e.kind.name} {e.before} -> {e.after} is not "
                          f"{'a same-pitch shortening' if clip else 'a +12 demud from under the floor'} the body note "
                          f"{None if b is None else (b.pitch, b.duration)} carries", inp.bar)
    member: Deviation = (Deviation.CLIP_THEMATIC if clip else Deviation.LIFT_THEMATIC) if _thematic(b) else (
        Deviation.CLIP if clip else Deviation.LIFT)
    return classify(fact=fact, bar=bar_of(e.onset, inp.bar), part=e.voice, member=member,
                    detail=f"the {e.kind.name} of the {b.role if b else '?'} note at {e.onset}: {e.before} -> {e.after}")


def _drawn(inp: FidelityInput, body: dict[Key, BodyNote]) -> list[FidelityBreach]:
    """The unrecorded clips and lifts: body notes against the blocks as drawn."""
    out: list[FidelityBreach] = []
    for q in (q for s in inp.record.spellings for q in s.pre if (q.voice, q.onset) in body):
        b: BodyNote = body[(q.voice, q.onset)]
        found = inp.edit_at((q.voice, q.onset))
        moved: int = b.pitch - q.pitch - (PIECE_OCTAVE_SEMITONES if EditKind.LIFT.value in found else 0)
        if b.duration < q.duration and not _SHORTENING & set(found):
            out.append(unrecorded("S1", q.onset, q.voice, f"the {q.role} note at {q.onset} drawn {q.duration} sounds "
                                  f"{b.duration} in the body with no edit recorded", inp.bar))
        if abs(moved) > 1:
            out.append(unrecorded("S2", q.onset, q.voice, f"the {q.role} note at {q.onset} drawn at pitch {q.pitch} "
                                  f"sounds {b.pitch} in the body with no LIFT recorded", inp.bar))
    return out


def _breath(inp: FidelityInput, e: NoteEdit, body: dict[Key, BodyNote]) -> FidelityBreach | None:
    """S3 for one breath edit (module docstring)."""
    role: str = body[(e.voice, e.onset)].role if (e.voice, e.onset) in body else "final cadence"
    if e.kind == EditKind.BREATH_DELETE:
        return classify(fact="S3", bar=bar_of(e.onset, inp.bar), part=e.voice, member=Deviation.BREATH_DELETE,
                        detail=f"the breath deleted the planned {role} note {e.before} at {e.onset}")
    if e.after is None or e.after[0] != e.before[0] or e.after[1] >= e.before[1]:
        return unrecorded("S3", e.onset, e.voice, f"the breath edit {e.before} -> {e.after} is no shortening", inp.bar)
    return classify(fact="S3", bar=bar_of(e.onset, inp.bar), part=e.voice, member=Deviation.BREATH_SHORT,
                    detail=f"the breath shortened the {role} note at {e.onset}")


def _survives(inp: FidelityInput, body: dict[Key, BodyNote], final: dict[Key, Note]) -> list[FidelityBreach]:
    deleted: set[Key] = {(e.voice, e.onset) for e in inp.edits if e.kind == EditKind.BREATH_DELETE}
    out: list[FidelityBreach] = []
    for key, b in body.items():
        n: Note | None = final.get(key)
        if key in deleted or (n is not None and n.pitch == b.pitch and n.duration in (
                b.duration, inp.reading.edited.get(key))):
            continue
        out.append(unrecorded("S5", b.onset, b.voice, f"the body's {b.role} note {(b.pitch, b.duration)} at {b.onset} "
                              f"sounds {None if n is None else (n.pitch, n.duration)} on the final notes", inp.bar))
    return out


def _added(inp: FidelityInput, body: dict[Key, BodyNote], final: dict[Key, Note]) -> list[FidelityBreach]:
    close: dict[Key, Note] = {(n.voice, n.onset): n for c in inp.plan.cadences if c.bar > inp.plan.body_bars
                              for n in inp.cadences[c.bar]}
    seats: dict[int, set[int]] = defaultdict(set)
    out: list[FidelityBreach] = []
    for key, n in sorted(final.items()):
        c: Note | None = close.get(key)
        if key in body:
            continue
        if c is None or (n.pitch - c.pitch) % PIECE_OCTAVE_SEMITONES or n.duration not in (
                c.duration, inp.reading.edited.get(key)):
            out.append(unrecorded("S5", n.onset, n.voice, f"the final note {(n.pitch, n.duration)} at {n.onset} "
                                  f"joins no body note and no note of the final cadence (added)", inp.bar))
            continue
        seats[n.voice].add(n.pitch - c.pitch)
    return out + [unrecorded("S5", inp.plan.body_bars * inp.bar, v, f"the final cadence sounds in this part at "
                             f"octave seats {sorted(s)}, one seat per part", inp.bar) for v, s in seats.items() if len(s) > 1]


def stage_breaches(inp: FidelityInput) -> list[FidelityBreach]:
    """S1, S2, S3, S5 on *inp* (module docstring)."""
    body: dict[Key, BodyNote] = {(b.voice, b.onset): b for b in inp.record.body}
    final: dict[Key, Note] = {(n.voice, n.onset): n for n in inp.notes}
    staged = [_staged(inp, e, body) for e in inp.edits if e.kind in (EditKind.CLIP, EditKind.LIFT)]
    breaths = [_breath(inp, e, body) for e in inp.edits if e.kind in (EditKind.BREATH_SHORT, EditKind.BREATH_DELETE)]
    return ([b for b in staged + breaths if b is not None] + _drawn(inp, body) + _survives(inp, body, final)
            + _added(inp, body, final))
