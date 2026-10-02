"""The two PLAN-versus-SURFACE part kinds (docs/Tier3_Design/nvoice_parts.md S5.4; T1d.2g, output/nvoice_parts/t1/design.md
S6): a planned mark or turn must be REALISED, not only labelled -- the #0113 loop closed on the notes.

- `unmarked_handoff`: a planned `entry` mark (a `PresenceRest` of cause `entry`: the incoming owner silent the beat
  before its turn) that the surface does not keep -- a note of that part sounds inside the planned rest. Only planned
  marks are read: a hand-off planned seamless (his ruling (B), 2026-10-02: only `entry` is drawn on the woven trio,
  otherwise seamless) owes no mark and is never charged.
- `part_never_leads`: on a rotation-law plan (`FormalPlan.rotation_owners`, whose every-part guarantee is hard), a part
  with no TENURE on the surface by the census's onset proxy (NPC S5: a bar's lead is the part with strictly the most
  onsets; a turn is a run of one lead, shared bars between the same lead absorbed; a tenure is a turn of >= 2 bars).

Both are WARNINGS for good: the onset proxy is blind to a subject in long notes (NPC S5), and Bach's own trio sonatas
leave a part without a tenure in 3 of 8 movements (data/mined/nvoice/parts_census/census.yaml) -- a warning to read,
never a gate.
"""
from collections import Counter
from collections.abc import Mapping, Sequence
from fractions import Fraction

from common.domain import Note
from common.domain_presence import PRESENCE_CAUSE_ENTRY, PresenceRest
from theory.metre import bar_length

from checker.piece_checker_faults import PieceFault
from checker.piece_checker_render import at, window

_TENURE_BARS: int = 2   # NPC S5: a turn of two bars or more


def unmarked_handoffs(*, notes: Sequence[Note], metre: tuple[int, int], rests: Sequence[PresenceRest]
                      ) -> list[PieceFault]:
    """An `unmarked_handoff` for each planned `entry` rest a note of its part sounds inside (module docstring)."""
    out: list[PieceFault] = []
    for rest in (r for r in rests if r.cause == PRESENCE_CAUSE_ENTRY):
        heard = [n for n in notes if n.voice == rest.part and n.onset < rest.end and n.onset + n.duration > rest.start]
        if heard:
            out.append(PieceFault(kind="unmarked_handoff", onset=rest.end, voices=(rest.part,), detail=(
                f"part {rest.part}'s planned entry mark at {at(onset=rest.end, metre=metre)} is not on the surface: it "
                f"sounds inside its planned rest ({window(start=rest.start, end=rest.end, metre=metre)}) -- the "
                f"hand-off reads unmarked (nvoice_parts.md S4.3, S5.4)")))
    return out


def leads_by_bar(*, notes: Sequence[Note], metre: tuple[int, int]) -> dict[int, int | None]:
    """Each bar's lead by the onset proxy (NPC S5), 1-based: the part with strictly the most onsets, else None."""
    bar: Fraction = bar_length(metre=metre)
    counts: dict[int, Counter] = {}
    for n in notes:
        counts.setdefault(int(n.onset // bar) + 1, Counter())[n.voice] += 1
    out: dict[int, int | None] = {}
    for b in range(1, max(counts) + 1):
        ranked = counts.get(b, Counter()).most_common(2)
        out[b] = ranked[0][0] if ranked and (len(ranked) == 1 or ranked[0][1] > ranked[1][1]) else None
    return out


def tenured_parts(leads: Mapping[int, int | None]) -> set[int]:
    """The parts holding a tenure: a run of one lead >= `_TENURE_BARS` bars, shared bars BETWEEN the same lead
    absorbed into its turn and shared bars between two different leads belonging to neither (NPC S5)."""
    bars = sorted(leads)
    seq: list[int | None] = [leads[b] for b in bars]
    for i, lead in enumerate(seq):
        if lead is None:
            before = next((x for x in reversed(seq[:i]) if x is not None), None)
            after = next((x for x in seq[i + 1:] if x is not None), None)
            seq[i] = before if before is not None and before == after else None
    out: set[int] = set()
    run: int = 0
    for i, lead in enumerate(seq):
        run = run + 1 if lead is not None and i > 0 and seq[i - 1] == lead else (1 if lead is not None else 0)
        if lead is not None and run >= _TENURE_BARS:
            out.add(lead)
    return out


def parts_never_leading(*, notes: Sequence[Note], metre: tuple[int, int], owners: Mapping[int, int]
                        ) -> list[PieceFault]:
    """A `part_never_leads` for each part with no surface tenure, on a rotation-law plan only (module docstring)."""
    if not owners or not notes:
        return []
    tenured: set[int] = tenured_parts(leads_by_bar(notes=notes, metre=metre))
    return [PieceFault(kind="part_never_leads", onset=Fraction(0), voices=(part,), detail=(
        f"part {part} holds no tenure on the surface (no run of {_TENURE_BARS} bars as the part with the most onsets, "
        f"the census's proxy): the plan's every-part turn is not heard as a lead (nvoice_parts.md S4.2, S5.4); the "
        f"proxy is blind to a subject in long notes"))
        for part in sorted({n.voice for n in notes}) if part not in tenured]


def handoff_faults(*, notes: Sequence[Note], metre: tuple[int, int], rests: Sequence[PresenceRest],
                   owners: Mapping[int, int]) -> list[PieceFault]:
    """Both kinds (module docstring)."""
    return unmarked_handoffs(notes=notes, metre=metre, rests=rests) + parts_never_leading(
        notes=notes, metre=metre, owners=owners)
