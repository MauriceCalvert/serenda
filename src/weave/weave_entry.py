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

from checker.fault_cost import cost
from checker.pair_scope import PAIR_DEFAULT
from checker.piece_checker import check_piece
from common.constants import FULL_MIDI_RANGE
from weave.weave_complex import FREE, WeaveComplex, certified_seating, certify_complex, home_order
from weave.weave_gate import gate_faults
from weave.weave_line import breathe_tail
from weave.weave_note import Placed, surface_sorted, to_notes
from weave.weave_place import realize_line, seat

_UNBOUNDED: dict[int, tuple[int, int]] = dict.fromkeys(range(8), FULL_MIDI_RANGE)
_ANSWER_ALTS: tuple[int, ...] = (1, -1)
Breaths = dict[int, tuple[int, int]]
FictaByLine = dict[int, dict[int, int]]
# Content-keyed memo of the deterministic tonal-answer/level-feasibility probe (recomputed per entry
# candidate otherwise, each a full check_piece run -- the realizer's hot path); L025 memoisation.
# Keyed on the material AND ``certified_seating`` (the centres), which is everything the band-cleared
# answer depends on -- NOT the compass or the apex, which the band-clear removes (#0379 point 3).
_REPAIR_MEMO: dict[tuple, FictaByLine | None] = {}


Displace = dict[int, Fraction]


def entry_notes(
    *, cx: WeaveComplex, order: tuple[int, ...], level: int, onset: Fraction, prov: str,
    ficta_by_line: FictaByLine | None = None, breaths: Breaths | None = None,
    displace: Displace | None = None, last: dict[int, int] | None = None,
) -> list[Placed]:
    """A full-complex statement: register position ``voice`` carries line ``order[voice]``
    transposed ``level`` steps, seated to that position's centre, at ``onset``. ``breaths`` rest
    notes off a voice's ends (a staggered entry); ``ficta_by_line`` colours named notes;
    ``displace`` enters a voice ``displace[voice]`` late (the certified DOVETAIL time-shift, the
    Displacement table) so the voices stagger instead of attacking in lockstep."""
    out: list[Placed] = []
    for voice, line_id in enumerate(order):
        if line_id == FREE:
            continue   # the free part carries no line of the complex; `weave_free` supports it
        line = cx.lines[line_id]
        where: int = seat(cx=cx, line=line, voice=voice, level=level, prev=(last or {}).get(voice))
        head, tail = (breaths or {}).get(voice, (0, 0))
        shift: Fraction = (displace or {}).get(voice, Fraction(0))
        # A displaced voice breathes at the bar: entering ``shift`` late, it drops the tail that
        # would overhang so it ends BY the bar line (weave_line.breathe_tail). The dovetail staggers
        # the ATTACK, not the exit -- an un-breathed overhang pushes the following fill a grid step
        # late and opens a leading general pause (the same discipline the stretto follower takes).
        tail = max(tail, breathe_tail(line, shift)) if shift else tail
        out += realize_line(
            line=line, key=cx.key, seat_octave=where, level=level, voice=voice, pace=cx.pace_for(voice, line.name),
            onset=onset + shift,
            role=line.name, prov=f"{prov}/v{voice}", ficta=(ficta_by_line or {}).get(line_id),
            drop_head=head, drop_tail=tail)
    return out


def _home(cx: WeaveComplex) -> tuple[int, ...]:
    return home_order(cx)


def _stmt_clean(cx: WeaveComplex, level: int, ficta_by_line: FictaByLine | None) -> bool:
    """Is the home-order statement at ``level`` COUNTERPOINT-clean? Realised on the BAND-CLEARED
    copy (``certify_complex``: unbounded bands, no apex, centres kept), exactly as the orbit and
    displacement tables are -- so the question is the level's counterpoint and nothing else.

    Before #0379 it realised on the complex it was handed, which at a development station is the
    DEPLOYMENT complex: the consort compass and the plan's apex. It therefore answered "is this
    level clean WHEN EACH LINE IS SEATED TO THE APEX INSIDE THE CONSORT COMPASS", not what its
    name, its docstring and weaver_algorithm.md sec 4 all say -- and a home-order line that fits no
    octave of its voice's compass tripped ``seat_to_apex``'s assert (`no compass seat for CS1@-1 in
    (53, 76) (F)`), crashing the compose where the table should simply have answered."""
    wide: WeaveComplex = certify_complex(cx)
    placed = entry_notes(cx=wide, order=_home(cx), level=level, onset=Fraction(0), prov="c",
                         ficta_by_line=ficta_by_line)
    return not gate_faults(notes=to_notes(surface_sorted(placed), cx.key),
                           metre=cx.metre, compass=_UNBOUNDED)


def stmt_warnings(cx: WeaveComplex, level: int) -> int:
    """The WARNINGS the home-order statement at ``level`` carries, its lines against each other (every checker fault
    not of an error kind, `checker.fault_cost.cost`), realised as `_stmt_clean` realises it: the rank a station orders
    its screen-clean varied statements by, a cost and never a veto (toccata_implement.md S4s; operator ruling
    2026-10-07)."""
    placed = entry_notes(cx=certify_complex(cx), order=_home(cx), level=level, onset=Fraction(0), prov="c",
                         ficta_by_line=None)
    return block_warnings(placed, cx)


def block_warnings(block: list[Placed], cx: WeaveComplex) -> int:
    """The WARNINGS a placed *block* carries, its parts against each other (`checker.fault_cost.cost`): read on the
    seating the station DEPLOYS, not the certified one (toccata_implement.md S4s.1)."""
    return cost(check_piece(notes=to_notes(surface_sorted(block), cx.key), metre=cx.metre, voice_ranges=_UNBOUNDED,
                            pairs=PAIR_DEFAULT))


def transposition_levels(cx: WeaveComplex, lo: int = -3, hi: int = 4) -> tuple[int, ...]:
    """The whole-complex diatonic levels whose home-order statement is counterpoint-clean."""
    return tuple(level for level in range(lo, hi + 1) if _stmt_clean(cx, level, None))


def _answer_repair(cx: WeaveComplex, level: int) -> FictaByLine | None:
    """The minimal one-note ficta recertifying the home statement at ``level``: ``{}`` if the level
    is already clean, a single ``{line: {idx: alt}}`` if a one-note repair exists, else ``None``."""
    key: tuple = (cx.key, cx.metre, level, certified_seating(cx),
                  tuple((ln.degrees, ln.durations, ln.pitch_levels) for ln in cx.lines))
    if key in _REPAIR_MEMO:
        return _REPAIR_MEMO[key]
    _REPAIR_MEMO[key] = _compute_repair(cx, level)
    return _REPAIR_MEMO[key]


def _compute_repair(cx: WeaveComplex, level: int) -> FictaByLine | None:
    if _stmt_clean(cx, level, None):
        return {}
    for line_id in range(len(cx.lines)):
        for idx in range(len(cx.lines[line_id].degrees)):
            for alt in _ANSWER_ALTS:
                repair: FictaByLine = {line_id: {idx: alt}}
                if _stmt_clean(cx, level, repair):
                    return repair
    return None


def tonal_answer_ficta(cx: WeaveComplex, level: int) -> FictaByLine:
    """The minimal one-note ficta that recertifies the home statement at ``level`` (the tonal
    answer's leading-tone repair). Empty if the level is already clean; asserts a <=1-note repair
    exists -- the Step-0 admission contract (an inadmissible complex is refused upstream)."""
    repair: FictaByLine | None = _answer_repair(cx, level)
    assert repair is not None, f"no one-note tonal-answer repair for level {level:+d} ({cx.key})"
    return repair


def variant_feasible(varied: WeaveComplex, plain: WeaveComplex, level: int) -> bool:
    """True iff the VARIED statement at ``level`` is clean, or needs exactly the repair the PLAIN complex needs there
    (docs/Tier3_Design/toccata/toccata_implement.md S4ff). The one-note repair is the tonal answer's leading-tone fix on
    the plain complex; a variant passing only by a repair of its own sounds an unjustified chromatic note inside its
    line (Dm/1000 b17: A3 lowered to A-flat3, then G4; D/1010 b23: E4 raised to E#4 after F#4, then D5). At most two
    gate reads a variant -- clean as drawn, or clean under the plain complex's (memoised) repair -- never the search of
    every one-note alteration, which was half a fugue's compose time over its variants (S4ff)."""
    if _stmt_clean(varied, level, None):
        return True
    repair: FictaByLine | None = _answer_repair(plain, level)
    return bool(repair) and _stmt_clean(varied, level, repair)


def level_feasible(cx: WeaveComplex, level: int) -> bool:
    """True iff the home-order statement at ``level`` is counterpoint-clean or one-note-repairable
    -- a usable development-entry level. The caller still screens the deployed per-voice seating
    (``weave_place.seatable``) before committing the station."""
    return _answer_repair(cx, level) is not None
