# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""Entry blocks and their certified tables (design nvoice_weave_realizer, Step 1/2).

An entry is a full-complex statement: register position ``voice`` carries line ``order[voice]``
transposed ``level`` steps, seated to that position's centre. The transposition table is the set
of whole-complex levels whose statement is counterpoint-clean; the tonal-answer repair is the
minimal one-note ficta that recertifies a level that faults (the dominant answer's leading tone).
Tables certify COUNTERPOINT (unbounded ranges, one statement -- the ``counterpoint.certify``
recipe); register fit is a deployment concern gated on the assembled surface.
"""
from fractions import Fraction

from weave.weave_complex import WeaveComplex
from weave.weave_gate import gate_faults
from weave.weave_note import Placed, surface_sorted, to_notes
from weave.weave_place import realize_line, seat_octave_for

_UNBOUNDED: dict[int, tuple[int, int]] = {0: (0, 127), 1: (0, 127), 2: (0, 127)}
_ANSWER_ALTS: tuple[int, ...] = (1, -1)
Breaths = dict[int, tuple[int, int]]
FictaByLine = dict[int, dict[int, int]]


def entry_notes(
    *, cx: WeaveComplex, order: tuple[int, ...], level: int, onset: Fraction, prov: str,
    ficta_by_line: FictaByLine | None = None, breaths: Breaths | None = None,
) -> list[Placed]:
    """A full-complex statement: register position ``voice`` carries line ``order[voice]``
    transposed ``level`` steps, seated to that position's centre, at ``onset``. ``breaths`` rest
    notes off a voice's ends (a staggered entry); ``ficta_by_line`` colours named notes."""
    out: list[Placed] = []
    for voice, line_id in enumerate(order):
        line = cx.lines[line_id]
        seat: int = seat_octave_for(
            line=line, key=cx.key, level=level, band=cx.bands[voice], centre=cx.centres[voice])
        head, tail = (breaths or {}).get(voice, (0, 0))
        out += realize_line(
            line=line, key=cx.key, seat_octave=seat, level=level, voice=voice, onset=onset,
            role=line.name, prov=f"{prov}/v{voice}", ficta=(ficta_by_line or {}).get(line_id),
            drop_head=head, drop_tail=tail)
    return out


def _home(cx: WeaveComplex) -> tuple[int, ...]:
    return tuple(range(len(cx.lines)))


def _stmt_clean(cx: WeaveComplex, level: int, ficta_by_line: FictaByLine | None) -> bool:
    placed = entry_notes(cx=cx, order=_home(cx), level=level, onset=Fraction(0), prov="c",
                         ficta_by_line=ficta_by_line)
    return not gate_faults(notes=to_notes(surface_sorted(placed), cx.key),
                           metre=cx.metre, compass=_UNBOUNDED)


def transposition_levels(cx: WeaveComplex, lo: int = -3, hi: int = 4) -> tuple[int, ...]:
    """The whole-complex diatonic levels whose home-order statement is counterpoint-clean."""
    return tuple(level for level in range(lo, hi + 1) if _stmt_clean(cx, level, None))


def tonal_answer_ficta(cx: WeaveComplex, level: int) -> FictaByLine:
    """The minimal one-note ficta that recertifies the home statement at ``level`` (the tonal
    answer's leading-tone repair). Empty if the level is already clean; asserts a <=1-note repair
    exists -- the Step-0 admission contract (an inadmissible complex is refused upstream)."""
    if _stmt_clean(cx, level, None):
        return {}
    for line_id in range(len(cx.lines)):
        for idx in range(len(cx.lines[line_id].degrees)):
            for alt in _ANSWER_ALTS:
                repair: FictaByLine = {line_id: {idx: alt}}
                if _stmt_clean(cx, level, repair):
                    return repair
    assert False, f"no one-note tonal-answer repair for level {level:+d} ({cx.key})"
