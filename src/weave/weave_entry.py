# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""Entry blocks and their certified tables (design nvoice_weave_realizer, Step 1/2).

An entry is a full-complex statement: register position ``voice`` carries line ``order[voice]``
transposed ``level`` steps, seated to that position's centre. The transposition table is the set
of whole-complex levels whose statement is counterpoint-clean AS WRITTEN: a level that faults is no
level, never one a chromatic alteration searched for until the gate is quiet makes pass (the
one-note "tonal-answer" repair is gone, operator 2026-10-10; toccata_implement.md S4gg).
Tables certify COUNTERPOINT (unbounded ranges, one statement -- the ``counterpoint.certify``
recipe); register fit is a deployment concern gated on the assembled surface.
"""
from fractions import Fraction

from checker.fault_cost import cost
from checker.pair_scope import PAIR_DEFAULT
from checker.piece_checker import check_piece
from common.constants import FULL_MIDI_RANGE
from weave.weave_complex import FREE, WeaveComplex, certified_seating, certify_complex, home_order
from weave.weave_gate import clean_tier
from weave.weave_line import breathe_tail
from weave.weave_note import Placed, surface_sorted, to_notes
from weave.weave_place import realize_line, seat

_UNBOUNDED: dict[int, tuple[int, int]] = dict.fromkeys(range(8), FULL_MIDI_RANGE)
Breaths = dict[int, tuple[int, int]]
# Content-keyed memo of the deterministic level-feasibility probe (recomputed per entry candidate
# otherwise, each a full check_piece run -- the realizer's hot path); L025 memoisation. Keyed on the
# material AND ``certified_seating`` (the centres), which is everything the band-cleared answer
# depends on -- NOT the compass or the apex, which the band-clear removes (#0379 point 3).
_CLEAN_MEMO: dict[tuple, int | None] = {}


Displace = dict[int, Fraction]


def entry_notes(
    *, cx: WeaveComplex, order: tuple[int, ...], level: int, onset: Fraction, prov: str,
    breaths: Breaths | None = None,
    displace: Displace | None = None, last: dict[int, int] | None = None,
) -> list[Placed]:
    """A full-complex statement: register position ``voice`` carries line ``order[voice]``
    transposed ``level`` steps, seated to that position's centre, at ``onset``. ``breaths`` rest
    notes off a voice's ends (a staggered entry);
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
            role=line.name, prov=f"{prov}/v{voice}",
            drop_head=head, drop_tail=tail)
    return out


def _home(cx: WeaveComplex) -> tuple[int, ...]:
    return home_order(cx)


def _stmt_tier(cx: WeaveComplex, level: int) -> int | None:
    """The COST TIER (``weave_gate.clean_tier``) of the home-order statement at ``level``: is it COUNTERPOINT-clean,
    strict (0) or only as the block gate reads it off a cadence (1)? Realised on the BAND-CLEARED
    copy (``certify_complex``: unbounded bands, no apex, centres kept), exactly as the orbit and
    displacement tables are -- so the question is the level's counterpoint and nothing else.

    Before #0379 it realised on the complex it was handed, which at a development station is the
    DEPLOYMENT complex: the consort compass and the plan's apex. It therefore answered "is this
    level clean WHEN EACH LINE IS SEATED TO THE APEX INSIDE THE CONSORT COMPASS", not what its
    name, its docstring and weaver_algorithm.md sec 4 all say -- and a home-order line that fits no
    octave of its voice's compass tripped ``seat_to_apex``'s assert (`no compass seat for CS1@-1 in
    (53, 76) (F)`), crashing the compose where the table should simply have answered."""
    wide: WeaveComplex = certify_complex(cx)
    placed = entry_notes(cx=wide, order=_home(cx), level=level, onset=Fraction(0), prov="c")
    return clean_tier(notes=to_notes(surface_sorted(placed), cx.key), metre=cx.metre, compass=_UNBOUNDED)


def stmt_warnings(cx: WeaveComplex, level: int) -> int:
    """The WARNINGS the home-order statement at ``level`` carries, its lines against each other (every checker fault
    not of an error kind, `checker.fault_cost.cost`), realised as `_stmt_tier` realises it: the rank a station orders
    its screen-clean varied statements by, a cost and never a veto (toccata_implement.md S4s; operator ruling
    2026-10-07)."""
    placed = entry_notes(cx=certify_complex(cx), order=_home(cx), level=level, onset=Fraction(0), prov="c")
    return block_warnings(placed, cx)


def block_warnings(block: list[Placed], cx: WeaveComplex) -> int:
    """The WARNINGS a placed *block* carries, its parts against each other (`checker.fault_cost.cost`): read on the
    seating the station DEPLOYS, not the certified one (toccata_implement.md S4s.1)."""
    return cost(check_piece(notes=to_notes(surface_sorted(block), cx.key), metre=cx.metre, voice_ranges=_UNBOUNDED,
                            pairs=PAIR_DEFAULT))


def transposition_levels(cx: WeaveComplex, lo: int = -3, hi: int = 4) -> tuple[int, ...]:
    """The whole-complex diatonic levels whose home-order statement is counterpoint-clean."""
    return tuple(level for level in range(lo, hi + 1) if level_feasible(cx, level))


def level_feasible(cx: WeaveComplex, level: int) -> bool:
    """True iff the home-order statement at ``level`` is counterpoint-clean as written, at either tier -- a usable
    entry level. The caller still screens the deployed per-voice seating (``weave_place.seatable``) before committing
    the station, which tries its levels cheapest tier first (``weaver_station._levels``)."""
    return level_tier(cx, level) is not None


def level_tier(cx: WeaveComplex, level: int) -> int | None:
    """The home-order statement's COST TIER at ``level`` (``_stmt_tier``), memoised on the material and the certified
    seating."""
    key: tuple = (cx.key, cx.metre, level, certified_seating(cx),
                  tuple((ln.degrees, ln.durations, ln.pitch_levels) for ln in cx.lines))
    if key not in _CLEAN_MEMO:
        _CLEAN_MEMO[key] = _stmt_tier(cx, level)
    return _CLEAN_MEMO[key]
