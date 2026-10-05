# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""The STRETTO half of the device-fidelity family (output/fortspinnung/plan_fidelity_spec.md S6, checks E7, E8, E10)
and the subject reads both halves share.

A planned stretto or mirror stretto sounds the subject in its lead at the entry's bar line and again in its follower
a delay later. The plan states the delay (``EntrySpec.delay``, the certified ledger offset); the record states the
delay, follower and kept count the weave chose; the notes say what sounded. So:

- **E7** the recorded delay is the planned one, else DELAY_RECHOSEN (pending R2); and the follower's subject really
  enters that delay after the lead -- measured on the notes, the first follower onset where the subject's head reads
  (a lying record is UNRECORDED).
- **E8** the follower states the whole subject, else HEAD_STRETTO (pending R3) -- and then the record's kept count,
  the count of follower subject notes the notes sound (the longest head ``statement_at`` reads with one reference)
  and the weave's own breathing rule (``woven_line_read.breathed_tail``) all agree.
- **E10** a mirror stretto's follower moves by the NEGATED intervals of the subject (read from pitch).

Identity always comes from pitch through ``checker.subject_statement_scan`` (E0): a part SOUNDS the subject from an
onset when its head note attacks there, the kept notes hold one reference position, and their levels differ (so the
direction is measured, never assumed from a repeated head).
"""
from fractions import Fraction

from checker.subject_statement_scan import Statement, statement_at
from checker.woven_line_read import breathed_tail
from checker.woven_fidelity_types import FidelityBreach, FidelityInput, classify
from common.domain_deviation import Deviation
from common.domain_plan import EntrySpec
from common.domain_realisation_entry import EntryRealisation

MIRROR: str = "mirror_stretto"
STRETTOS: frozenset[str] = frozenset({"stretto", MIRROR})


def entry_onset(inp: FidelityInput, bar: int) -> Fraction:
    """The 1-based *bar*'s line: where a planned entry's lead attacks (the weave does not honour ``start_offset``
    today -- START_OFFSET_IGNORED, R5)."""
    return (bar - 1) * inp.bar


def read(inp: FidelityInput, voice: int, onset: Fraction, inverted: bool, count: int | None = None) -> Statement:
    """The played pair's subject (its first *count* notes, all when None) read on part *voice* from *onset*."""
    stop: int = len(inp.pair.subject_durations) if count is None else count
    return statement_at(voice_notes=inp.voice_notes(voice), onset=onset, durations=inp.pair.subject_durations[:stop],
                        levels=inp.pair.subject_pitch_levels[:stop], inverted=inverted, reading=inp.reading)


def sounds(inp: FidelityInput, st: Statement) -> bool:
    """The read states the subject (module docstring): head attacked, one reference, a measured direction."""
    levels: list[int] = inp.pair.subject_pitch_levels
    return 0 in st.kept and st.reference is not None and len({levels[i] for i in st.kept}) > 1


def recorded(row: EntryRealisation, member: Deviation) -> Deviation | None:
    """*member* when the row records it, else None (nothing explains the difference)."""
    return member if any(r.member == member for r in row.deviations) else None


def planned_rows(inp: FidelityInput, treatments: frozenset[str]) -> list[tuple[EntrySpec, EntryRealisation]]:
    """Each planned entry whose treatment is one of *treatments*, with its record row (E1 reports a missing row)."""
    rows: dict[int, EntryRealisation] = {r.bar: r for r in inp.record.entries}
    return [(e, rows[e.bar]) for e in inp.plan.entries if e.treatment in treatments and e.bar in rows]


def _found(inp: FidelityInput, voice: int, onset: Fraction, inverted: bool) -> int:
    """The longest head of the subject the notes sound on *voice* from *onset* with one reference position."""
    kept: tuple[int, ...] = read(inp, voice, onset, inverted).kept
    count: int = next((i for i in range(len(inp.pair.subject_durations)) if i not in kept),
                      len(inp.pair.subject_durations))
    while count and read(inp, voice, onset, inverted, count).reference is None:
        count -= 1
    return count


def _entered(inp: FidelityInput, row: EntryRealisation) -> Fraction | None:
    """How long after the lead's onset the follower's subject first sounds on the notes, or None if it never does."""
    onset: Fraction = entry_onset(inp, row.bar)
    span: Fraction = sum(inp.pair.subject_durations, Fraction(0))
    assert row.follower is not None
    starts: list[Fraction] = sorted({n.onset for n in inp.voice_notes(row.follower) if onset <= n.onset < onset + span})
    heard: Fraction | None = next((t for t in starts if sounds(inp, read(inp, row.follower, t, row.kind == MIRROR))),
                                  None)
    return None if heard is None else heard - onset


def _e7(inp: FidelityInput, entry: EntrySpec, row: EntryRealisation) -> list[FidelityBreach | None]:
    entered: Fraction | None = _entered(inp, row)
    return [classify(fact="E7", bar=row.bar, part=row.follower, detail=f"delay {row.delay}, planned {entry.delay}",
                     member=recorded(row, Deviation.DELAY_RECHOSEN)) if row.delay != entry.delay else None,
            classify(fact="E7", bar=row.bar, part=row.follower, member=None,
                     detail=f"the record says delay {row.delay}; the follower's subject enters {entered} after the "
                            f"lead on the notes") if entered is not None and entered != row.delay else None]


def _e8(inp: FidelityInput, row: EntryRealisation) -> list[FidelityBreach | None]:
    assert row.follower is not None and row.delay is not None
    n: int = len(inp.pair.subject_durations)
    found: int = _found(inp, row.follower, entry_onset(inp, row.bar) + row.delay, row.kind == MIRROR)
    rule: int = n - breathed_tail(inp.pair.subject_durations, row.delay)
    return [classify(fact="E8", bar=row.bar, part=row.follower, member=None,
                     detail=f"the record says follower kept {row.kept}/{n}; the notes sound {found}/{n}")
            if row.kept != found else None,
            classify(fact="E8", bar=row.bar, part=row.follower, member=None,
                     detail=f"the follower sounds {found}/{n}; the breathing rule keeps {rule}/{n} at delay "
                            f"{row.delay}") if found != rule else None,
            classify(fact="E8", bar=row.bar, part=row.follower, detail=f"follower kept {found}/{n}",
                     member=recorded(row, Deviation.HEAD_STRETTO)) if found < n else None]


def _e10(inp: FidelityInput, row: EntryRealisation) -> list[FidelityBreach | None]:
    assert row.follower is not None and row.delay is not None
    at: Fraction = entry_onset(inp, row.bar) + row.delay
    if row.kind != MIRROR or sounds(inp, read(inp, row.follower, at, True)):
        return []
    detail: str = ("moves in the subject's direction" if sounds(inp, read(inp, row.follower, at, False))
                   else "sounds no inverted subject")
    return [classify(fact="E10", bar=row.bar, part=row.follower, member=None,
                     detail=f"the mirror follower at {at} {detail}")]


def stretto_breaches(inp: FidelityInput) -> list[FidelityBreach]:
    """E7, E8, E10 over every planned stretto or mirror stretto the record says deployed with a follower and delay
    (E6 reports one that did not)."""
    found: list[FidelityBreach | None] = []
    for entry, row in planned_rows(inp, STRETTOS):
        if row.kind not in STRETTOS or row.follower is None or row.delay is None:
            continue
        found += _e7(inp, entry, row) + _e8(inp, row) + _e10(inp, row)
    return [b for b in found if b is not None]
