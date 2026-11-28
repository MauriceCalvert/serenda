"""Requirements for a fresh subject sweep, saved with the frame plan."""
from argparse import ArgumentParser, ArgumentTypeError, Namespace
from collections.abc import Callable

from common.domain import GeneratedSubjectPair, Subject
from counterpoint.answer import derive_answer_type
from counterpoint.certify import INTERVAL_NUMBER
from subject_generator.subject_dcp_stretto_screen import may_stretto

_FLAGS: tuple[str, ...] = ("tonal", "cs", "cs2", "octave", "nooctave", "tenth", "twelfth", "double", "triple")
DEVICES: str = "devices"   # a count: the least number of distinct clean devices a pair must certify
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
    for name in ("stretto", "mirror", DEVICES):
        parser.add_argument(f"--{name}", type=_count, default=0, metavar="N")


def filters_of(args: Namespace) -> dict[str, int]:
    selected = {name: int(getattr(args, name)) for name in (*_FLAGS, "stretto", "mirror", DEVICES) if getattr(args, name)}
    if selected.get(DEVICES):
        selected["cs"] = 1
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


def subject_select(filters: dict[str, int]) -> Callable[[Subject], bool] | None:
    """The subject-only screen a sweep applies before any countersubject is solved: the tonal answer when asked,
    and the strettos the bare subject can never earn (subject_dcp_stretto_screen). None when nothing is asked."""
    tonal = bool(filters.get("tonal"))
    strettos = bool(filters.get("stretto") or filters.get("mirror"))
    if not (tonal or strettos):
        return None
    return lambda subject: (not tonal or tonal_match(subject)) and (not strettos or may_stretto(subject, filters=filters))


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


def pair_filter_order(filters: dict[str, int]) -> tuple[str, ...]:
    return tuple(name for name in ("double", "triple", "octave", "nooctave", "tenth", "twelfth",
                                    "stretto", "mirror") if filters.get(name))


def pair_filter_results(*, pair: GeneratedSubjectPair, filters: dict[str, int],
                        intervals: set[int], double_intervals: set[int] | None = None) -> dict[str, bool]:
    duo = intervals if double_intervals is None else double_intervals
    checks = {
        "double": bool(duo),
        "triple": bool(intervals),
        "octave": _INTERVALS["octave"] in intervals,
        "nooctave": _INTERVALS["octave"] not in intervals,
        "tenth": _INTERVALS["tenth"] in intervals,
        "twelfth": _INTERVALS["twelfth"] in intervals,
        "stretto": len(pair.stretto_offsets) >= filters.get("stretto", 0),
        "mirror": len(pair.inversion_stretto_offsets) >= filters.get("mirror", 0),
    }
    return {name: checks[name] for name in pair_filter_order(filters)}


def matches(*, pair: GeneratedSubjectPair, filters: dict[str, int],
            intervals: set[int], double_intervals: set[int] | None = None) -> bool:
    return all(pair_filter_results(pair=pair, filters=filters, intervals=intervals,
                                   double_intervals=double_intervals).values())
