"""The serial/curve validation rules (S6.2 rule 10) and the population gate.

R4d: `Y` says how many; it says nothing about arrangement. Every axis realised bar by bar
therefore needs a temporal figure alongside its rate -- not only the curves -- and this
module is where the artefact is held to that.
"""
from axis_draw.axis_artefact import AxisDecl, MovementRow
from axis_draw.axis_artefact_axes import assert_population
from common.constants import HULL_MAX_WORK_SHARE, SERIAL_KINDS

_LEAD_CLASS: str = "lead_class"


def _floats(*, raw: object, span: str, source: str) -> dict[str, float]:
    assert isinstance(raw, dict), f"{source}: {span} must be a mapping"
    assert all(isinstance(v, (int, float)) for v in raw.values()), (
        f"{source}: {span} values must be numbers")
    return {str(k): float(v) for k, v in raw.items()}


def _assert_work_share(*, movements: tuple[MovementRow, ...], slice_name: str,
                       source: str) -> None:
    """S6.7: bound the largest work's share so the quote gate's loop cannot exhaust.

    "At least two distinct works" is arithmetically insufficient -- a slice where one work
    holds 30 of 31 movements passes it and still fails the draw most of the time.
    """
    counts: dict[str, int] = {}
    for row in movements:
        counts[row.work] = counts.get(row.work, 0) + 1
    share = max(counts.values()) / len(movements)
    assert share <= HULL_MAX_WORK_SHARE, (
        f"{source}: {slice_name}'s largest work holds {share:.3f} of the population, "
        f"above HULL_MAX_WORK_SHARE ({HULL_MAX_WORK_SHARE}); histogram "
        f"{sorted(counts.items(), key=lambda kv: -kv[1])}")


def _assert_in_range(*, autocorrelation: dict[str, float], within_sd: dict[str, float],
                     source: str) -> None:
    """Rule 8: every serial statistic in range.

    NOT redundant against `walk_curve`'s own asserts, and the reason is the half nobody
    walks: SERIAL_KINDS is {probability, curve}, so `autocorrelation` carries a rho for
    every PROBABILITY axis too -- and those never reach `walk_curve`, they feed S7's
    density-class serial structure. A rho of 1.0 on a probability axis therefore has no
    consumer-side guard at all. Catching it at load names the FILE and the axis;
    catching it at draw names neither.
    """
    for name, rho in sorted(autocorrelation.items()):
        assert 0.0 <= rho < 1.0, (
            f"{source}: autocorrelation for {name!r} is {rho}, outside [0.0, 1.0); a rho "
            f"outside that turns the AR(1) into a random walk or an oscillator")
    for name, sd in sorted(within_sd.items()):
        assert sd > 0.0, (
            f"{source}: within_sd for {name!r} is {sd}, not positive; it is the AR(1) "
            f"walk's stationary sd and a non-positive one is not a measurement")


def parse_stats(*, data: dict, axes: tuple[AxisDecl, ...],
                movements: tuple[MovementRow, ...], population: int, slice_name: str,
                source: str) -> tuple[dict[str, float], dict[str, float]]:
    """Rules 7, 10 and 11, returning the (autocorrelation, within_sd) pair.

    `autocorrelation` is `>=` and `lead_class` is PERMITTED but not required, and that is
    load-bearing: an equality demanding `lead_class` would reject every artefact lacking
    it, so the file could never load and S7.8's ValueError -- the whole mechanism by which
    step 5 is blocked LOUDLY rather than silently -- would be unreachable. The loader's job
    is to reject a MALFORMED file; announcing a missing measurement is S7.8's job, at the
    point of use, with the measurement named.
    """
    assert_population(movements=movements, population=population, slice_name=slice_name,
                      source=source)
    _assert_work_share(movements=movements, slice_name=slice_name, source=source)
    autocorrelation = _floats(raw=data["autocorrelation"], span="autocorrelation",
                              source=source)
    within_sd = _floats(raw=data["within_sd"], span="within_sd", source=source)
    _assert_in_range(autocorrelation=autocorrelation, within_sd=within_sd, source=source)
    names = {a.name for a in axes}
    serial = {a.name for a in axes if a.kind in SERIAL_KINDS}
    curves = {a.name for a in axes if a.kind == "curve"}
    assert serial <= set(autocorrelation), (
        f"{source}: serial axes {sorted(serial - set(autocorrelation))} carry no "
        f"autocorrelation figure; R4d requires one per axis realised bar by bar, and the "
        f"mine omits an axis whose i.i.d. null it could not beat")
    assert set(within_sd) == curves, (
        f"{source}: within_sd must cover exactly the curve axes {sorted(curves)}, have "
        f"{sorted(within_sd)}; it is the AR(1) walk's parameter and only a curve is walked")
    assert set(autocorrelation) - names <= {_LEAD_CLASS}, (
        f"{source}: autocorrelation carries non-axis key(s) "
        f"{sorted(set(autocorrelation) - names - {_LEAD_CLASS})}; the only permitted one "
        f"is {_LEAD_CLASS!r}")
    return (autocorrelation, within_sd)
