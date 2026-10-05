# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""P1-P4, the plan-fidelity REGISTER checks (output/fortspinnung/plan_fidelity_spec.md S6, rows [33]-[36]): the
players' planned register -- the arc's apex, the formation's compass and veto, its pace, the drawn homes -- holds on
the final notes. They live in ``weave/`` because L017 makes them read the engine's own register definitions
(``planned_apex``, ``apex_perforations``, ``min_apex_excursion``, ``veto_faults``) on the piece's ``WeaveComplex``,
which the caller builds (``complex_from_scoring``) with the drawn ``PartHomes`` (``planner.part_home_draw``: weave/
may not import planner/, so both arrive as arguments).

- **P1 entries under the apex.** Each recorded entry's S/CS1/CS2 line tops out at or under its part's planned apex.
  Above it, a line the arc's PERFORATIONS name (a line no part seats under the arch, ruling 2026-08-31) is lawful
  only up to the excursion its best seat at this station must take (``min_apex_excursion`` on the line as the row
  says it sounded: its axis, its level, its key); a home-apex part (fugue4) is ABOVE_APEX_HOME, pending R6; anything
  else is UNRECORDED. A FREE or DWELL part is not a line of the complex and is not seated to the apex.
- **P2 compass and veto.** The final notes of the body plus the first close bar (the body-to-close seam) carry no
  ``veto_faults`` hit, and no body note leaves its part's compass. A hit starting inside the retrieved close is the
  cadence stage's, skipped.
- **P3 paced material on the pace grid.** Every body note of a paced part whose role is not a full subject (``S``,
  ``Sinv*``) nor a stamp attacks on that part's pace grid; the close is exempt.
- **P4 drawn-home median (REPORT, R16).** Each drawn part's body median lies within its drawn window widened by
  ``HOME_TOLERANCE`` on each side.
"""
from fractions import Fraction
from statistics import median

from checker.woven_fidelity_types import FidelityBreach, FidelityInput, bar_of, classify, report
from common.domain import Note
from common.domain_deviation import Deviation
from common.domain_part_homes import PartHomes
from common.domain_realisation import STAMP_ROLE, SUBJECT_ROLE, BodyNote, EntryOwner, is_full_subject
from common.domain_realisation_entry import EntryRealisation, LineRealisation
from weave.weave_complex import WeaveComplex
from weave.weave_line import WeaveLine, inverted
from weave.weave_place import min_apex_excursion
from weave.weave_register import planned_apex
from weave.weave_register_check import apex_perforations
from weave.weave_stretto import mirror_line
from weave.weave_veto import veto_faults

# P4: a part's body median may sit this many semitones outside its drawn window (R16 rules the real figure). One
# semitone: a median a half step past the window's edge is the edge itself, sounded through a raise.
HOME_TOLERANCE: int = 1
_OCTAVE: int = 12


def _line_of(role: str) -> str:
    """The complex line a body role states: the subject, prime or inverted (never a cell ``S[a:b]``), or itself."""
    return SUBJECT_ROLE if is_full_subject(role) else role


def _sounded_line(cx: WeaveComplex, row: EntryRealisation, ln: LineRealisation) -> WeaveLine:
    """The complex line *ln* states under *row*, transformed as the row says it sounded."""
    line: WeaveLine = cx.lines[cx.roles.index(ln.line)]
    if ln.line == SUBJECT_ROLE and row.kind == "inversion":
        return inverted(line, row.axis)
    return mirror_line(line) if ln.line == SUBJECT_ROLE and row.kind == "mirror_stretto" and ln.part == row.follower else line


def _apex_member(cx: WeaveComplex, row: EntryRealisation, ln: LineRealisation, line_notes: list[BodyNote],
                 over: int, apex: int, perforating: set[str]) -> Deviation | None:
    """The member an entry line *over* semitones above its *apex* is (module docstring, P1)."""
    if ln.part in cx.home_apex:
        return Deviation.ABOVE_APEX_HOME
    if ln.line not in perforating:
        return None
    best: int = min_apex_excursion(line=_sounded_line(cx, row, ln), key=line_notes[0].local_key, level=row.level,
                                   compass=cx.compass[ln.part], apex=apex)
    return Deviation.PERFORATION if over <= best else None


def apex_breaches(inp: FidelityInput, cx: WeaveComplex) -> list[FidelityBreach | None]:
    """P1 (module docstring): each recorded entry line's top against its part's planned apex."""
    apex: dict[int, int] = planned_apex(cx=cx, register_apex=inp.plan.arc.register_apex)
    perforating: set[str] = {p.line for p in apex_perforations(cx=cx, apex=apex)}
    final: dict[tuple[int, Fraction], int] = {(n.voice, n.onset): n.pitch for n in inp.notes}
    out: list[FidelityBreach | None] = []
    for row in inp.record.entries:
        for ln in (ln for ln in row.lines if ln.line in cx.roles):
            mine: list[BodyNote] = [b for b in inp.record.body if b.voice == ln.part and b.owner == EntryOwner(row.bar)
                                    and _line_of(b.role) == ln.line]
            keys = [(b.voice, b.onset) for b in mine if (b.voice, b.onset) in final]
            heard: list[int] = [final[k] - (_OCTAVE if k in inp.reading.lifts else 0) for k in keys]
            if not heard or max(heard) <= apex[ln.part]:
                continue
            over: int = max(heard) - apex[ln.part]
            member = _apex_member(cx, row, ln, mine, over, apex[ln.part], perforating)
            out.append(classify(fact="P1", bar=row.bar, part=ln.part, member=member, detail=(
                f"entry {row.kind} {ln.line} tops at {max(heard)}, {over} above the planned apex {apex[ln.part]}")))
    return out


def _hit_onset(hit: object) -> Fraction:
    """Where a veto hit starts: a ruler's hit carries its ``start``, the tuple hits lead with their onset."""
    return hit.start if hasattr(hit, "start") else hit[0]


def compass_breaches(inp: FidelityInput, cx: WeaveComplex) -> list[FidelityBreach | None]:
    """P2 (module docstring): the veto over the body and the seam, the compass over the body."""
    end: Fraction = inp.plan.body_bars * inp.bar
    window: list[Note] = [n for n in inp.notes if n.onset < end + inp.bar]
    hits = [h for h in veto_faults(notes=window, metre=cx.metre, veto=cx.veto) if _hit_onset(h) < end]
    out: list[FidelityBreach | None] = [classify(fact="P2", bar=bar_of(_hit_onset(h), inp.bar), part=None, member=None,
                                                 detail=f"veto hit {h}") for h in hits]
    for n in (n for n in window if n.onset < end and not cx.compass[n.voice][0] <= n.pitch <= cx.compass[n.voice][1]):
        out.append(classify(fact="P2", bar=bar_of(n.onset, inp.bar), part=n.voice, member=None, detail=(
            f"v{n.voice} {n.pitch} at {n.onset} outside its compass {cx.compass[n.voice]}")))
    return out


def _paced_role(role: str) -> bool:
    """A role a paced part sounds on its pace: anything but a full subject statement and a stamp."""
    return role != STAMP_ROLE and not is_full_subject(role)


def pace_breaches(inp: FidelityInput, cx: WeaveComplex) -> list[FidelityBreach | None]:
    """P3 (module docstring): the paced parts' non-subject body notes on their pace grid."""
    end: Fraction = inp.plan.body_bars * inp.bar
    role: dict[tuple[int, Fraction], str] = {(b.voice, b.onset): b.role for b in inp.record.body}
    out: list[FidelityBreach | None] = []
    for n in inp.notes:
        pace: Fraction | None = cx.pace.get(n.voice)
        mine: str | None = role.get((n.voice, n.onset))
        if pace is None or mine is None or n.onset >= end or not _paced_role(mine) or n.onset % pace == 0:
            continue
        out.append(classify(fact="P3", bar=bar_of(n.onset, inp.bar), part=n.voice, member=None, detail=(
            f"v{n.voice} {mine} note at {n.onset} (bar offset {n.onset % inp.bar}) off its pace grid {pace}")))
    return out


def home_breaches(inp: FidelityInput, homes: PartHomes) -> list[FidelityBreach | None]:
    """P4 (module docstring, REPORT): each drawn part's body median against its drawn window."""
    end: Fraction = inp.plan.body_bars * inp.bar
    out: list[FidelityBreach | None] = []
    for home in homes.homes:
        pitches: list[int] = [n.pitch for n in inp.notes if n.voice == home.part and n.onset < end]
        lo, hi = home.window
        if not pitches or lo - HOME_TOLERANCE <= median(pitches) <= hi + HOME_TOLERANCE:
            continue
        out.append(report(fact="P4", bar=1, part=home.part, detail=(
            f"part {home.part} body median {median(pitches)} outside its drawn window {lo}-{hi} "
            f"(+-{HOME_TOLERANCE})")))
    return out


def register_breaches(inp: FidelityInput, *, cx: WeaveComplex, homes: PartHomes) -> list[FidelityBreach]:
    """Every P1-P4 breach of *inp* on the piece's complex *cx* and drawn *homes* (module docstring)."""
    found = apex_breaches(inp, cx) + compass_breaches(inp, cx) + pace_breaches(inp, cx) + home_breaches(inp, homes)
    return [b for b in found if b is not None]
