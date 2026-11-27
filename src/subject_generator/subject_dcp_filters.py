"""Requirements for a fresh subject sweep, saved with the frame plan."""
from argparse import ArgumentParser, ArgumentTypeError, Namespace

from common.domain import GeneratedSubjectPair, Subject
from counterpoint.answer import derive_answer_type
from counterpoint.certify import INTERVAL_NUMBER

_FLAGS: tuple[str, ...] = ("tonal", "cs", "cs2", "octave", "nooctave", "tenth", "twelfth", "double", "triple")
_INTERVALS: dict[str, int] = dict(zip(("octave", "tenth", "twelfth"), INTERVAL_NUMBER.values(), strict=True))


def _count(value: str) -> int:
    number = int(value)
    if number < 0:
        raise ArgumentTypeError("use a nonnegative count")
    return number


def add_filters(parser: ArgumentParser) -> None:
    exclusive = parser.add_mutually_exclusive_group()
    for name in _FLAGS:
        group = exclusive if name in ("octave", "nooctave") else parser
        names = ("--twelfth", "--twelth") if name == "twelfth" else (f"--{name}",)
        group.add_argument(*names, action="store_true")
    for name in ("stretto", "mirror"):
        parser.add_argument(f"--{name}", type=_count, default=0, metavar="N")


def filters_of(args: Namespace) -> dict[str, int]:
    selected = {name: int(getattr(args, name)) for name in (*_FLAGS, "stretto", "mirror") if getattr(args, name)}
    if selected.get("triple"):
        selected["cs2"] = 1
    if selected.get("cs2"):
        selected["cs"] = 1
    return selected


CLEAN_COUNTERPOINT: str = "clean_counterpoint"


def needs_cs(filters: dict[str, int]) -> bool:
    return any(name not in ("tonal", CLEAN_COUNTERPOINT) for name in filters)


def tonal_match(subject: Subject) -> bool:
    return derive_answer_type(
        list(subject.degrees), list(subject.pitch_levels), subject.zones.kopfmotiv_end) == "tonal"


def required_intervals(filters: dict[str, int]) -> set[int]:
    return {interval for name, interval in _INTERVALS.items() if filters.get(name)}


def required_clean_exchanges(filters: dict[str, int]) -> tuple[int, ...]:
    if not filters.get(CLEAN_COUNTERPOINT):
        return ()
    required = required_intervals(filters)
    return tuple(steps for steps, named in INTERVAL_NUMBER.items() if named in required)


def layer_distances(filters: dict[str, int]) -> tuple[int, ...]:
    allowed = required_intervals(filters) or set(INTERVAL_NUMBER.values())
    octave = _INTERVALS["octave"]
    return tuple(step for step, interval in INTERVAL_NUMBER.items()
                 if interval in allowed and (interval != octave or not filters.get("nooctave")))


def matches(*, pair: GeneratedSubjectPair, filters: dict[str, int],
            intervals: set[int], double_intervals: set[int] | None = None) -> bool:
    duo = intervals if double_intervals is None else double_intervals
    return ((not filters.get("double") or bool(duo))
            and (not filters.get("triple") or bool(intervals))
            and required_intervals(filters) <= intervals
            and not (filters.get("nooctave") and _INTERVALS["octave"] in intervals)
            and len(pair.stretto_offsets) >= filters.get("stretto", 0)
            and len(pair.inversion_stretto_offsets) >= filters.get("mirror", 0))
