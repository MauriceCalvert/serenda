# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""One PLANNED entry's realisation row (docs/Tier3_Design/fortspinnung/plan_fidelity_spec.md S4), written where the search accepts
the entry's block (``weaver_search_steps.recorded``).

The accepted COORDINATE is the producer's own word on what it placed: an exposition step (``exp``), a plain
statement (``stmt``: level, seat order, breaths, dovetail; a varied one then ``VARIED_TAG`` and the variant's
rank, recorded as the row's ``variant``), an inversion (``inv``: level, axis, order, dovetail) or a
stretto / mirror stretto (``StrettoCoord``: level, delay, lead, follower). The row states what SOUNDED and records,
from the closed vocabulary, only the measured deltas from the plan: a device the plan scheduled that sounded as a
statement, a level other than the station's, a stretto delay other than the plan's, a follower kept short of the
subject, an exposition answer the plan keyed tonally but the weave stated real, and an inversion seated against the
plain countersubjects rather than the counter-line inversion_counter certifies (every woven inversion, R22). Each part's line is recorded with
its breath, dovetail and pace; the fidelity checks read every claim against the notes.
"""
from collections.abc import Sequence
from fractions import Fraction

from common.domain import EntrySpec
from common.domain_deviation import Deviation
from common.domain_realisation import SUBJECT_ROLE, is_full_subject
from common.domain_realisation_entry import EntryRealisation, LineRealisation, Recorded
from weave.weave_complex import WeaveComplex
from weave.weave_note import Placed
from weave.weaver_station import VARIED_TAG

_DEVICES: frozenset[str] = frozenset({"stretto", "inversion", "mirror_stretto"})
_KIND: dict[str, str] = {"stmt": "statement", "inv": "inversion"}


def _line_name(role: str, kind: str) -> str:
    """The record's line for a note role: the subject (prime or inverted), a countersubject, or the held part -- a
    four-part statement's FREE part, a stretto's DWELL."""
    if is_full_subject(role):
        return SUBJECT_ROLE
    if role == "dwell":
        return "DWELL" if kind in ("stretto", "mirror_stretto") else "FREE"
    return role


def _lines(cx: WeaveComplex, heard: Sequence[Placed], kind: str, breaths: dict[int, tuple[int, int]],
           displace: dict[int, Fraction]) -> tuple[LineRealisation, ...]:
    first: dict[int, Placed] = {}
    for p in sorted(heard, key=lambda p: p.onset, reverse=True):
        first[p.voice] = p
    return tuple(LineRealisation(part=v, line=_line_name(p.role, kind), breath=breaths.get(v, (0, 0)),
                                 displacement=displace.get(v, Fraction(0)),
                                 paced=cx.pace_for(v, p.role) is not None) for v, p in sorted(first.items()))


def _free_rests(cx: WeaveComplex, entry: EntrySpec, heard: Sequence[Placed], lines: tuple[LineRealisation, ...]
                ) -> tuple[Recorded, ...]:
    """FREE_REST for each FREE part that rests a half bar of the subject's span (``weave_free``: no lawful tone)."""
    half: Fraction = Fraction(cx.metre[0], cx.metre[1]) / 2
    start: Fraction = (entry.bar - 1) * 2 * half
    halves: range = range(int(sum(cx.lines[0].durations, Fraction(0)) / half))
    out: list[Recorded] = []
    for part in (ln.part for ln in lines if ln.line == "FREE"):
        mine = [p for p in heard if p.voice == part]
        silent = [h for h in halves if not any(p.onset < start + (h + 1) * half and start + h * half < p.off for p in mine)]
        if silent:
            out.append(Recorded(Deviation.FREE_REST, f"part {part} rests the half bars {silent} of the entry"))
    return tuple(out)


def _shape(coord: tuple, entry: EntrySpec) -> tuple[str, int, int | None, int, int | None, Fraction | None]:
    """(kind, lead, follower, level, axis, delay) the coordinate placed."""
    if coord[0] == "exp":
        return entry.treatment, entry.lead_voice, None, 0, None, None
    if coord[0] in _KIND:
        return _KIND[coord[0]], entry.lead_voice, None, coord[1], coord[2] if coord[0] == "inv" else None, None
    return coord.kind, coord.lead, coord.follower, coord.level, None, coord.delay


def _deviations(entry: EntrySpec, kind: str, level: int, want: int, delay: Fraction | None, kept: int | None,
                n: int, exposition: bool) -> tuple[Recorded, ...]:
    found: list[Recorded] = []
    if entry.treatment in _DEVICES and kind == "statement":
        found.append(Recorded(Deviation.DEVICE_SUBSTITUTED, f"planned {entry.treatment}, sounded a statement"))
    if level != want:
        found.append(Recorded(Deviation.LEVEL_SUBSTITUTED, f"level {level:+d}, the station's {want:+d}"))
    if delay is not None and entry.delay is not None and delay != entry.delay:
        found.append(Recorded(Deviation.DELAY_RECHOSEN, f"delay {delay}, planned {entry.delay}"))
    if kept is not None and kept < n:
        found.append(Recorded(Deviation.HEAD_STRETTO, f"follower kept {kept}/{n}"))
    if kind == "inversion":
        found.append(Recorded(Deviation.INVERSION_UNCERTIFIED, "seated against the plain countersubjects "
                              "(weaver_station.inversion_candidates), never inversion_counter's certified counter-line"))
    if exposition and entry.key_windows:
        found.append(Recorded(Deviation.TONAL_HEAD_REAL, f"planned key windows {entry.key_windows}, stated real"))
    return tuple(found)


def entry_row(coord: tuple, *, entry: EntrySpec, heard: Sequence[Placed], want: int, cx: WeaveComplex
              ) -> EntryRealisation:
    """The row for the planned *entry* the accepted *coord* placed, its notes *heard* (module docstring); *want* is the
    level the station asks (0 in the station's own key)."""
    kind, lead, follower, level, axis, delay = _shape(coord, entry)
    kept: int | None = None if follower is None else sum(
        1 for p in heard if p.voice == follower and _line_name(p.role, kind) == SUBJECT_ROLE)
    breaths: dict[int, tuple[int, int]] = (dict(coord[2]) if coord[0] == "exp" else
                                           {v: (h, t) for v, h, t in coord[3]} if coord[0] == "stmt" else {})
    displace: dict[int, Fraction] = dict(coord[4]) if coord[0] in _KIND else {}
    want = 0 if coord[0] == "exp" else want
    lines: tuple[LineRealisation, ...] = _lines(cx, heard, kind, breaths, displace)
    return EntryRealisation(
        bar=entry.bar, planned_treatment=entry.treatment, kind=kind, lead=lead, follower=follower, level=level,
        want=want, axis=axis, delay=delay, kept=kept, lines=lines,
        deviations=_deviations(entry, kind, level, want, delay, kept, len(cx.lines[0].durations), coord[0] == "exp")
        + _free_rests(cx, entry, heard, lines),
        variant=coord[-1] if coord[0] in ("stmt", "inv") and VARIED_TAG in coord else None)
