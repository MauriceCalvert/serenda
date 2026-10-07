# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""The REST family of the plan-fidelity checks (docs/Tier3_Design/fortspinnung/plan_fidelity_spec.md S6, checks R1-R3): the
plan's silences sound silent, and its material is never silent.

- **R1 presence_rest_silent.** A planned presence rest (``FormalPlan.presence_rests``) is silent on the final notes:
  no note of its part overlaps [start, end) unless the note is a FULL SUBJECT's (role ``S`` or ``Sinv*`` on the body
  note it joins by (voice, onset): a stretto follower's subject held into the window). And every note the producer
  touched there is recorded: each drawn note of the part (the record's ``BlockSpelling.pre``, the blocks as drawn)
  overlapping the rest that the body lost carries a SILENCE_DROP, each it shortened a SILENCE_CUT (both lawful; a
  shortening the rest pass recorded as a CLIP is S1's). A SILENCE_* edit outside every planned rest of its part is a
  lying record.
- **R2 every_part_sounds_per_window.** On this tree it reads the ENTRY lines only: every part with a
  ``LineRealisation`` under a recorded entry attacks in each half bar where its line OWES an attack -- the line's
  written onsets from the played pair (subject, CS1, CS2), from the entry's bar line plus the follower's recorded delay
  and the line's recorded displacement, minus the notes its recorded breath rests off head and tail. A line with no
  written rhythm of its own SOUNDS (attacks or holds) in every half bar of its span instead: a PACED line (re-rhythmed
  to its part's pace, PACE lawful, R21 -- the organ pedal holds a CS2 as one semibreve) over its kept written span, a
  FREE or DWELL line over the entry's subject span. A silence a recorded
  deletion explains (SILENCE_DROP, lawful; BREATH_DELETE, reported by S3) is no R2 breach. One breach per line names
  every silent half bar. WAITS FOR THE FRAGEN RECORDS (S8.5): the episode roles (who must play in an episode window)
  and the free part's planned rests; the stamp parts are C1's (every stamp note survives).
- **R3 no_silent_half_bar.** No half bar of [0, body_bars * bar) has every part silent, and the last body bar sounds at
  least voice_count - 1 parts.

No recorded member excuses a sounding rest or a silent window: such a breach is UNRECORDED; a recorded lawful edit
passes (``classify``).
"""
from collections.abc import Iterable, Mapping
from fractions import Fraction
from itertools import accumulate
from math import ceil

from checker.woven_fidelity_types import FidelityBreach, FidelityInput, bar_of, classify, unrecorded
from checker.woven_line_read import breathed_tail
from common.domain import Note
from common.domain_deviation import Deviation
from common.domain_presence import PresenceRest
from common.domain_realisation import SUBJECT_ROLE, BodyNote, EditKind, is_full_subject
from common.domain_realisation_entry import EntryRealisation, LineRealisation

_SILENCING: frozenset[EditKind] = frozenset({EditKind.SILENCE_CUT, EditKind.SILENCE_DROP})
_DELETING: frozenset[EditKind] = frozenset({EditKind.SILENCE_DROP, EditKind.BREATH_DELETE})
_HALVES: int = 2   # half bars per bar: the R2/R3 window


def _overlaps(n: Note | BodyNote, lo: Fraction, hi: Fraction) -> bool:
    return n.onset < hi and n.onset + n.duration > lo


def _sounding(inp: FidelityInput, rest: PresenceRest, roles: Mapping[tuple[int, Fraction], str]) -> list[FidelityBreach]:
    return [unrecorded("R1", max(n.onset, rest.start), rest.part, f"pitch {n.pitch} at {n.onset} (to "
                       f"{n.onset + n.duration}) sounds inside the planned rest [{rest.start}, {rest.end})", inp.bar)
            for n in inp.voice_notes(rest.part) if _overlaps(n, rest.start, rest.end)
            and not is_full_subject(roles.get((n.voice, n.onset), ""))]


def _touched(inp: FidelityInput, rest: PresenceRest, body: Mapping[tuple[int, Fraction], BodyNote]
             ) -> list[FidelityBreach]:
    out: list[FidelityBreach] = []
    for q in (q for s in inp.record.spellings for q in s.pre if q.voice == rest.part and _overlaps(q, rest.start, rest.end)):
        kept: BodyNote | None = body.get((q.voice, q.onset))
        found: Mapping[str, object] = inp.edit_at((q.voice, q.onset))
        kind: EditKind = EditKind.SILENCE_DROP if kept is None else EditKind.SILENCE_CUT
        if is_full_subject(q.role) or (kept is not None and (kept.duration >= q.duration or (
                kind.value not in found and EditKind.CLIP.value in found))):
            continue
        breach = classify(fact="R1", bar=bar_of(q.onset, inp.bar), part=rest.part,
                          member=Deviation(kind.value) if kind.value in found else None,
                          detail=f"the drawn {q.role} note at {q.onset} was {'dropped' if kept is None else 'cut'} in "
                                 f"the planned rest [{rest.start}, {rest.end}) with no {kind.name} recorded")
        out += [breach] if breach is not None else []
    return out


def _stray(inp: FidelityInput) -> list[FidelityBreach]:
    return [unrecorded("R1", e.onset, e.voice, f"a recorded {e.kind.name} at {e.onset} lies in no planned rest of its "
                       f"part (a lying record)", inp.bar)
            for e in inp.edits if e.kind in _SILENCING and not any(
                r.part == e.voice and e.onset < r.end and e.onset + e.before[1] > r.start for r in inp.plan.presence_rests)]


def _cells(notes: Iterable[Note], half: Fraction, attack: bool) -> set[int]:
    """The half bars (by index) the notes attack in, or sound in when not *attack*."""
    if attack:
        return {int(n.onset // half) for n in notes}
    return {k for n in notes for k in range(int(n.onset // half), ceil((n.onset + n.duration) / half))}


def _owed(inp: FidelityInput, row: EntryRealisation, line: LineRealisation, half: Fraction) -> tuple[set[int], bool]:
    """The half bars *line* owes an attack in (True), or, for a line with no written rhythm, sounds in (False)."""
    written: list[Fraction] | None = {SUBJECT_ROLE: inp.pair.subject_durations, "CS1": inp.pair.cs1_durations,
                                      "CS2": inp.pair.cs2_durations}.get(line.line)
    late: Fraction = row.delay if line.part == row.follower and row.delay is not None else Fraction(0)
    start: Fraction = (row.bar - 1) * inp.bar + late + line.displacement
    if written is None:
        return _span(start, start + sum(inp.pair.subject_durations, Fraction(0)), half), False
    onsets: list[Fraction] = [start + s for s in accumulate([Fraction(0)] + list(written[:-1]))]
    head, tail = line.breath
    shift: Fraction = line.displacement   # a dovetailed line breathes at the bar (weave_line.breathe_tail); a stretto
    #                                       follower states its whole subject (his R3, plan_fidelity_spec.md S25)
    tail = max(tail, breathed_tail(written, shift)) if shift else tail
    kept: list[Fraction] = onsets[head:len(onsets) - tail]
    if not line.paced:
        return {int(o // half) for o in kept}, True
    return _span(kept[0], start + sum(written[:len(written) - tail], Fraction(0)), half) if kept else set(), False


def _span(lo: Fraction, hi: Fraction, half: Fraction) -> set[int]:
    return set(range(int(lo // half), ceil(hi / half)))


def _line(inp: FidelityInput, row: EntryRealisation, line: LineRealisation, half: Fraction) -> list[FidelityBreach]:
    owed, attack = _owed(inp, row, line, half)
    deleted: set[int] = _cells((e for e in inp.edits if e.voice == line.part and e.kind in _DELETING), half, True)
    silent: list[int] = sorted(owed - _cells(inp.voice_notes(line.part), half, attack) - deleted)
    if not silent:
        return []
    rested: bool = line.line == "FREE" and any(r.member == Deviation.FREE_REST for r in row.deviations)
    breach: FidelityBreach | None = classify(
        fact="R2", bar=bar_of(silent[0] * half, inp.bar), part=line.part, member=Deviation.FREE_REST if rested else None,
        detail=f"its {line.line} under the bar-{row.bar} entry {'attacks' if attack else 'sounds'} in no note of the half "
               f"bars at {[str(k * half) for k in silent]}, and no deletion is recorded there")
    return [] if breach is None else [breach]


def _body_fill(inp: FidelityInput, half: Fraction) -> list[FidelityBreach]:
    sounding: set[int] = _cells(inp.notes, half, False)
    out: list[FidelityBreach] = [unrecorded("R3", k * half, None, f"every part is silent in the half bar at {k * half}",
                                            inp.bar)
                                 for k in range(ceil(inp.plan.body_bars * inp.bar / half)) if k not in sounding]
    lo: Fraction = (inp.plan.body_bars - 1) * inp.bar
    parts: set[int] = {n.voice for n in inp.notes if _overlaps(n, lo, lo + inp.bar)}
    if len(parts) < inp.plan.voice_count - 1:
        out.append(unrecorded("R3", lo, None, f"the last body bar sounds parts {sorted(parts)}, fewer than "
                              f"{inp.plan.voice_count - 1} of {inp.plan.voice_count}", inp.bar))
    return out


def rest_breaches(inp: FidelityInput) -> list[FidelityBreach]:
    """R1-R3 on *inp* (module docstring)."""
    body: dict[tuple[int, Fraction], BodyNote] = {(b.voice, b.onset): b for b in inp.record.body}
    roles: dict[tuple[int, Fraction], str] = {k: b.role for k, b in body.items()}
    half: Fraction = inp.bar / _HALVES
    out: list[FidelityBreach] = _stray(inp)
    for rest in inp.plan.presence_rests:
        out += _sounding(inp, rest, roles) + _touched(inp, rest, body)
    for row in inp.record.entries:
        out += [b for line in row.lines for b in _line(inp, row, line, half)]
    return out + _body_fill(inp, half)
