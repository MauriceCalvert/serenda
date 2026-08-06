"""The axis, row and multiplier parsers (S6.2 validation rules 4-7, 11, 12).

Split from `axis_artefact` under M008. Every failure names *source* and the legal shape:
external YAML is assumed faulty, and a message that does not make the fix obvious is a
defect in itself.
"""
from axis_draw.axis_artefact import AxisDecl, ClassMultiplier, MovementRow
from common.constants import AXIS_DRAWS, AXIS_KINDS, DENSITY_AXIS, HULL_MIN_POPULATION


def parse_axes(*, raw: object, source: str) -> tuple[AxisDecl, ...]:
    """Rules 4 and 12: legal kind/draw, each name once, DENSITY_AXIS present for curves."""
    assert isinstance(raw, list) and raw, f"{source}: axes must be a non-empty list"
    out: list[AxisDecl] = []
    for entry in raw:
        assert isinstance(entry, dict), f"{source}: each axis must be a mapping, got {entry!r}"
        kind, draw = str(entry["kind"]), str(entry["draw"])
        assert kind in AXIS_KINDS, f"{source}: axis kind {kind!r} not in {sorted(AXIS_KINDS)}"
        assert draw in AXIS_DRAWS, f"{source}: axis draw {draw!r} not in {sorted(AXIS_DRAWS)}"
        out.append(AxisDecl(
            name=str(entry["name"]), kind=kind, draw=draw,
            condition=str(entry.get("condition", "")),
            lo=float(entry["lo"]), hi=float(entry["hi"])))
    names = [d.name for d in out]
    assert len(set(names)) == len(names), f"{source}: duplicate axis name in {names}"
    assert not any(d.kind == "curve" for d in out) or DENSITY_AXIS in names, (
        f"{source}: a curve axis is declared but {DENSITY_AXIS!r} is not among {names}")
    return tuple(out)


def parse_movements(*, raw: object, axes: tuple[AxisDecl, ...], slice_name: str,
                    source: str) -> tuple[MovementRow, ...]:
    """Rules 5, 6 and 13: one value per declared axis, in bounds, each id exactly once.

    Rule 13 is a real gap rather than a tidiness rule: rule 7 checks `population ==
    len(movements)` and rule 5 checks each row's width, so a file carrying one movement
    twice passes both -- and a duplicated row silently double-weights that movement in
    the hull blend, in the quantile draw and in HULL_MAX_WORK_SHARE, which is exactly the
    single-point identity R5 forbids, arrived at by arithmetic instead of by declaration.
    """
    assert isinstance(raw, list) and raw, f"{source}: movements must be a non-empty list"
    out: list[MovementRow] = []
    for entry in raw:
        assert isinstance(entry, dict), f"{source}: each movement must be a mapping"
        vector = tuple(float(v) for v in entry["vector"])
        movement_id = int(entry["movement_id"])
        assert len(vector) == len(axes), (
            f"{source}: movement {movement_id} carries {len(vector)} values for "
            f"{len(axes)} declared axes")
        for value, decl in zip(vector, axes):
            assert decl.lo <= value <= decl.hi, (
                f"{source}: movement {movement_id} has {decl.name}={value} outside its "
                f"mined bounds [{decl.lo}, {decl.hi}]; the file was hand-edited")
        metre = tuple(int(n) for n in entry["metre"])
        assert len(metre) == 2, f"{source}: movement {movement_id} metre must be [num, den]"
        out.append(MovementRow(movement_id=movement_id, work=str(entry["work"]),
                               metre=(metre[0], metre[1]), vector=vector))
    ids = [r.movement_id for r in out]
    repeated = sorted({i for i in ids if ids.count(i) > 1})
    assert not repeated, (
        f"{source}: {slice_name} repeats movement_id(s) {repeated}; a duplicated row "
        f"double-weights that movement in the hull blend, the quantile draw and the work "
        f"share -- the single-point identity R5 forbids, arrived at by arithmetic")
    return tuple(out)


def assert_population(*, movements: tuple[MovementRow, ...], population: int,
                      slice_name: str, source: str) -> None:
    """Rules 7 and 11: the floor, the declared count, and at least two witness groups."""
    assert population == len(movements), (
        f"{source}: meta.population is {population} but {len(movements)} movements follow")
    assert population >= HULL_MIN_POPULATION, (
        f"{source}: {slice_name} has {population} movements, below HULL_MIN_POPULATION "
        f"({HULL_MIN_POPULATION}); R5 calls a census this size unsafe")
    works = {r.work for r in movements}
    assert len(works) >= 2, (
        f"{source}: {slice_name} draws every movement from the single work "
        f"{sorted(works)[0]!r}; S6.7's quote gate could never succeed and its bounded "
        f"loop would exhaust")


def parse_multipliers(*, raw: object, contexts: frozenset[str],
                      source: str) -> dict[str, ClassMultiplier]:
    """Rule 9: the context_multipliers keys are exactly BAR_CONTEXTS."""
    assert isinstance(raw, dict) and raw, (
        f"{source}: context_multipliers must be a non-empty mapping")
    assert set(raw) == contexts, (
        f"{source}: context_multipliers keys must be exactly {sorted(contexts)}, have "
        f"{sorted(raw)}")
    return {name: ClassMultiplier(upper=float(v["upper"]), lower=float(v["lower"]),
                                  equal=float(v["equal"])) for name, v in raw.items()}
