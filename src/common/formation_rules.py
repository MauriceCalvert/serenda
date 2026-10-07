"""The structural rules every FORMATION obeys (docs/Tier3_Design/nvoice_parts.md S2.2), refused by name.

Called by `common.formation_load` on every loaded formation, and by tests on a hand-built one, so a formation
reaches the engine only valid. Each refusal names the formation, the offending field and the fix (E007: each
has a must-reject fixture in `tests/formation_load_test.py`).
"""
from common.constants_formation import (
    ACCOMPANY_KINDS, GAP_BOUND, GAP_KINDS, GAP_MINED, HAND_SPAN_MIN_PARTS, HOME_ARTEFACT_ROW, HOME_BOUND, HOME_KINDS,
    HOME_KINDS_CENTRE_ONLY, HOME_MINED, PART_BANDS, PART_FUNCTION_FOUNDATION, PART_FUNCTIONS, STAVES_GRAND,
    STAVES_KINDS, TACET_CAUSES,
)
from common.constants_notation import NOTATION_MAX_NATIVES, NOTATION_STAFF_LOWER, NOTATION_STAFF_UPPER
from common.constants_texture import HANDOFF_MARK_ENTRY, HANDOFF_MARKS
from common.domain_formation import BodySpec, Formation, GapSource, HomeSource


def validate(*, f: Formation, where: str) -> None:
    """Refuse a formation that breaks any rule of nvoice_parts.md S2.2."""
    names = [p.name for p in f.parts]
    body_names = [b.name for b in f.bodies]
    assert len(set(body_names)) == len(body_names), f"{where}: body names must be unique, got {body_names}"
    assert names and len(set(names)) == len(names), f"{where}: part names must be unique and present, got {names}"
    for p in f.parts:
        assert p.body in body_names, f"{where}: part {p.name!r} names body {p.body!r}, not in {sorted(body_names)}"
        assert p.function in PART_FUNCTIONS and p.band in PART_BANDS and p.label, (
            f"{where}: part {p.name!r}: function in {sorted(PART_FUNCTIONS)}, band in {sorted(PART_BANDS)}, "
            f"a non-empty label")
        _home(src=p.home, where=f"{where}: part {p.name!r} home")
    foundations = [p.name for p in f.parts if p.function == PART_FUNCTION_FOUNDATION]
    assert len(foundations) == 1, (
        f"{where}: exactly one part must be the foundation (the root pin and the floors read it), got {foundations}")
    for body in f.bodies:
        _body(body=body, names=names, members=[p.name for p in f.parts if p.body == body.name], where=where)
        _staff_of(body=body, only=len(f.bodies) == 1, here=f"{where}: body {body.name!r}")
    home = next(b for b in f.bodies if b.name == next(p.body for p in f.parts if p.name == foundations[0]))
    assert f.parts[-1].name == foundations[0] and home.order[-1] == foundations[0], (
        f"{where}: the foundation {foundations[0]!r} must be the LAST part, and the last of its body's order: a close "
        f"maps its lines onto the parts with the foundation last, and the template close sounds its soprano on the "
        f"first part and its bass on the foundation (nvoice_parts.md S9.1 S02, S51; the parts core's K6)")
    _groups(f=f, where=where)
    _policy(f=f, names=names, where=where)
    _trades(f=f, names=names, where=where)
    _accompany(f=f, where=where)


def _trades(*, f: Formation, names: list[str], where: str) -> None:
    """A trade pair (`mix.duo_trades`) is two parts on DIFFERENT two-part bodies at the SAME place in their bodies'
    order (both right hands, or both left), and each part trades with one partner at most."""
    traded: list[str] = [p for pair in f.trades for p in pair]
    assert len(traded) == len(set(traded)) and set(traded) <= set(names), (
        f"{where}: trades {list(f.trades)} must name parts of {names}, each in one pair at most")
    for a, b in f.trades:
        body_a, body_b = f.body(f.parts[names.index(a)].body), f.body(f.parts[names.index(b)].body)
        assert body_a.name != body_b.name and len(body_a.order) == len(body_b.order) == 2, (
            f"{where}: trade pair ({a}, {b}) must join two DIFFERENT two-part bodies (one line per hand), got "
            f"{body_a.name} {list(body_a.order)} and {body_b.name} {list(body_b.order)}")
        assert body_a.order.index(a) == body_b.order.index(b), (
            f"{where}: trade pair ({a}, {b}) must sit at the same place in their bodies' order (both right hands or "
            f"both left), so an exchange keeps each player a right-hand line over a left-hand line")


def _accompany(*, f: Formation, where: str) -> None:
    """A part outside `eligible` names what accompanies it; an eligible part names nothing (trio_continuo.md S3):
    the thematic set is `eligible`, and every other part has exactly one producer."""
    for p in f.parts:
        thematic: bool = p.name in f.eligible
        assert thematic == (p.accompany is None), (
            f"{where}: part {p.name!r} is {'eligible (thematic) and names' if thematic else 'not eligible and names no'} "
            f"`accompany`; a part outside `eligible` takes exactly one of {sorted(ACCOMPANY_KINDS)}, an eligible part none")
        assert p.accompany is None or p.accompany in ACCOMPANY_KINDS, (
            f"{where}: part {p.name!r} `accompany: {p.accompany}` is not one of {sorted(ACCOMPANY_KINDS)}")


def _home(*, src: HomeSource, where: str) -> None:
    assert src.kind in HOME_KINDS, f"{where}: kind {src.kind!r} not in {sorted(HOME_KINDS)}"
    assert (src.half_width is not None) == (src.kind in HOME_KINDS_CENTRE_ONLY), (
        f"{where}: a {src.kind} home {'needs' if src.kind in HOME_KINDS_CENTRE_ONLY else 'takes no'} "
        f"`half_width` (the window of a centre-only home, nvoice_parts.md S3.1)")
    assert src.half_width is None or src.half_width >= 1, f"{where}: half_width must be >= 1"
    assert (src.kind == HOME_ARTEFACT_ROW) == bool(src.row), f"{where}: `row` exactly for an artefact_row home"
    assert (src.kind == HOME_MINED) == bool(src.artefact), f"{where}: `artefact` exactly for a mined home"
    assert (src.kind == HOME_BOUND) == (src.position is not None), f"{where}: `position` exactly for a bound home"
    lo, hi = src.position or (0.0, 1.0)
    assert 0.0 <= lo <= hi <= 1.0, f"{where}: position [{lo}, {hi}] must lie in [0, 1], low first"


def _body(*, body: BodySpec, names: list[str], members: list[str], where: str) -> None:
    here = f"{where}: body {body.name!r}"
    assert sorted(body.order) == sorted(members) and len(set(body.order)) == len(body.order), (
        f"{here}: `order` must list exactly its parts {members}, got {list(body.order)}")
    at = sorted(names.index(m) for m in members)
    assert at == list(range(at[0], at[0] + len(at))), (
        f"{here}: its parts must be contiguous in part order (a brace spans a run of staves), got indices {at}")
    assert body.staves in STAVES_KINDS, f"{here}: staves {body.staves!r} not in {sorted(STAVES_KINDS)}"
    assert body.hand_span is None or (body.hand_span >= 1 and len(members) >= HAND_SPAN_MIN_PARTS), (
        f"{here}: a ruled hand_span belongs only to a body of {HAND_SPAN_MIN_PARTS}+ parts (R8), got "
        f"{body.hand_span} on {len(members)}")


def _staff_of(*, body: BodySpec, only: bool, here: str) -> None:
    """A declared `staff_of` is each part's HOME staff on a grand staff (nvoice_parts.md S10.6 item 90; read by
    `output.part_staff.declared_staff`): empty, or every part of a grand body that is its formation's only body (a
    grand staff engraves ONE body, `output.staff_layout.config_for`, so anywhere else it would never be read), on
    staff 1 or 2, never climbing back up a staff down the body's order, at most NOTATION_MAX_NATIVES per staff."""
    if not body.staff_of:
        return
    staves: dict[str, int] = dict(body.staff_of)
    assert len(staves) == len(body.staff_of) and sorted(staves) == sorted(body.order), (
        f"{here}: a declared staff_of names every part of its body {list(body.order)} once, got {staves}")
    assert only and body.staves == STAVES_GRAND, (
        f"{here}: staff_of is declared only on a formation's only body, on a grand staff (staves: {STAVES_GRAND}); "
        f"this body has staves {body.staves!r}{'' if only else ' and is one of several bodies'} -- empty it")
    assert all(s in (NOTATION_STAFF_UPPER, NOTATION_STAFF_LOWER) for s in staves.values()), (
        f"{here}: each part's staff is staff {NOTATION_STAFF_UPPER} (upper) or {NOTATION_STAFF_LOWER} (lower) of the "
        f"grand staff, got {staves}")
    down: list[int] = [staves[p] for p in body.order]
    assert down == sorted(down), (
        f"{here}: staff_of never climbs back up a staff down the body's order {list(body.order)} (its parts top to "
        f"bottom), got {down}")
    assert all(down.count(s) <= NOTATION_MAX_NATIVES for s in set(down)), (
        f"{here}: a staff holds at most {NOTATION_MAX_NATIVES} parts natively (R18; output.staff_assign._numbering), "
        f"got {staves}")


def _groups(*, f: Formation, where: str) -> None:
    seen: set[str] = set()
    for g in f.home_groups:
        here = f"{where}: home group {list(g.members)}"
        assert len(g.members) >= 2 and not seen & set(g.members), (
            f"{here}: needs 2+ members, none already in another group")
        seen |= set(g.members)
        bodies = [f.parts[f.index(m)].body for m in g.members]
        assert len(set(bodies)) == len(bodies), f"{here}: members must be on distinct bodies (a body keeps order)"
        _gap(src=g.max_gap, where=here)


def _gap(*, src: GapSource, where: str) -> None:
    assert src.kind in GAP_KINDS, f"{where}: max_gap kind {src.kind!r} not in {sorted(GAP_KINDS)}"
    assert (src.kind == GAP_MINED) == bool(src.artefact), f"{where}: `artefact` exactly for a mined max_gap"
    assert (src.kind == GAP_BOUND) == (src.semitones is not None and src.semitones >= 0), (
        f"{where}: a bound max_gap needs `semitones` >= 0, and only it")


def _policy(*, f: Formation, names: list[str], where: str) -> None:
    assert set(f.eligible) <= set(names), f"{where}: eligible {list(f.eligible)} names a part not in {names}"
    assert set(f.presence.tacet_causes) <= TACET_CAUSES, (
        f"{where}: tacet causes {list(f.presence.tacet_causes)} not in {sorted(TACET_CAUSES)}")
    lo, hi = f.presence.silent_bar_share or (0.0, 1.0)
    assert 0.0 <= lo <= hi <= 1.0, f"{where}: silent_bar_share [{lo}, {hi}] must lie in [0, 1], low first"
    assert f.fusion_max_bars >= 1 and f.collision_max_beats >= 1, (
        f"{where}: fusion_max_bars and collision_max_beats are veto bounds >= 1")
    marks = dict(f.handoff_marks)
    assert set(marks) <= HANDOFF_MARKS and all(0.0 <= s <= 1.0 for s in marks.values()) and sum(marks.values()) < 1.0, (
        f"{where}: handoff_marks {marks} must name marks in {sorted(HANDOFF_MARKS)}, each share in [0, 1], their sum "
        f"under 1 (the rest is seamless, S4.3)")
    assert HANDOFF_MARK_ENTRY not in marks or HANDOFF_MARK_ENTRY in f.presence.tacet_causes, (
        f"{where}: an `entry` share plans a rest before the incoming lead, so `presence.tacet_causes` must list "
        f"`entry` (S4.7)")
