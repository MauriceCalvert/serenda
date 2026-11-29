# Degree convention: 1-based (tonic=1, leading tone=7)
# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""The LIBRARY's ending draws from J.S. Bach's measured SUBJECT ENDINGS: the final DEGREE, and the CLOSE that
reaches it (the interval into the last note and the last two note values).

OPERATOR RULING 2026-09-29 (E1): the final degree of a library subject is drawn from Bach's measured subject
endings conditioned on the opening degree, over the degrees the caller passes -- the library passes ALL SEVEN, so
a subject may end off the final chord and run on into the countersubject as Bach's do. It supersedes his
2026-09-15 uniform arrival draw FOR THE LIBRARY PATH ONLY: the canons' close (counterpoint.gesture_close,
TONIC_ARRIVAL) and every other caller of the uniform draw are untouched.

THE ENDINGS are the `endings` section of data/mined/_corpus/subject_spin.yaml
(analysis.device.subject_endings_census, written by tools/research/mine_subject_openings.py): `by_opening[d0][d]` counts
Bach's imitated subjects that open on scale degree d0 and whose last note before the answer is degree d.
`ending_weights(arrival, opening)` is the row of the subject's own opening degree, restricted to the ARRIVAL
degrees and renormalised to sum to 1, in degree order so a draw over it is a pure function of the rng. A
restricted set on which Bach puts NO weight is refused, never defaulted to uniform: the weights would be invented.

THE CLOSE (subject_quality_first.md addendum A5) is the `close` section beside it
(analysis.device.subject_close_census), over the same subjects: `approach[steps][semitones]` counts the signed
diatonic interval from the second-last note INTO the last, with the semitones Bach wrote, and
`values[lead][final]` the two notes' speed-normalised note-value classes. `close_approaches()` serves every
measured approach but the unison, which is MEASURED and never offered (R1); a caller weighs a candidate lead by
the count of the (steps, semitones) its own realisation makes, so an interval Bach never wrote into a last note
weighs nothing. `close_value_pairs(admissible)` serves Bach's (lead, final) value pairs whose BOTH values the
caller admits, the irregular bucket never; an empty result means Bach closed with none of them, and the caller
refuses its draft (D008), never widening the set.

The loaders refuse a table without their section, without a cell of the 7 x 7 endings grid, with a negative or
non-integer count, a malformed key, a total that does not sum its cells, an approach whose semitones run against
its steps, or a close that offers nothing, naming the regenerate command.
"""
import re
from collections.abc import Callable, Hashable, Iterable, Mapping
from dataclasses import dataclass
from fractions import Fraction
from common.ticks import Ticks
from functools import lru_cache
from pathlib import Path

import yaml

from common.constants import DIATONIC_DEGREE_COUNT, MINED_DIR, NOTE_VALUE_IRREGULAR

_TABLE: Path = MINED_DIR / "_corpus" / "subject_spin.yaml"
_REGENERATE: str = (
    r"regenerate it: .venv\Scripts\python.exe tools\research\mine_subject_openings.py "
    r"--db <main checkout>\corpus\canonical.db")
_DEGREES: frozenset[int] = frozenset(range(1, DIATONIC_DEGREE_COUNT + 1))

# A note-value class name as the close section writes it (analysis.device.note_value_class): a positive
# whole-note fraction, 'n' or 'n/d', or NOTE_VALUE_IRREGULAR.
_VALUE_NAME: re.Pattern[str] = re.compile(r"[1-9][0-9]*(/[1-9][0-9]*)?")

EndingTable = dict[int, dict[int, int]]


@dataclass(frozen=True)
class CloseTable:
    """Bach's subject closes, as the `close` section holds them (the unison and the irregular bucket kept)."""
    approach: dict[int, dict[int, int]]     # signed diatonic steps into the last note -> semitones -> count
    values: dict[str, dict[str, int]]       # the lead's note-value class -> the final's -> count

    def approaches(self) -> dict[tuple[int, int], int]:
        """Every measured approach but the unison (R1: measured, never offered), as (steps, semitones) ->
        count, counts above zero, in (steps, semitones) order."""
        return {(steps, semitones): n for steps, row in sorted(self.approach.items()) if steps != 0
                for semitones, n in sorted(row.items()) if n}

    def value_pairs(self, admissible: Iterable[Fraction]) -> dict[tuple[Fraction, Fraction], int]:
        """Bach's (lead value, final value) pairs whose BOTH values are *admissible*, counts above zero, in
        value order; never the irregular bucket. Empty when Bach closed with none of them."""
        allowed: frozenset[Fraction] = frozenset(admissible)
        assert allowed and all(isinstance(v, (Fraction, Ticks)) and v > 0 for v in allowed), (
            f"admissible close values {sorted(map(repr, allowed))} must be a non-empty set of positive whole-note "
            f"Fractions: pass the values the metric state admits at the lead's and the final's onsets")
        pairs: dict[tuple[Fraction, Fraction], int] = {
            (Fraction(lead), Fraction(final)): n for lead, row in self.values.items()
            if lead != NOTE_VALUE_IRREGULAR for final, n in row.items() if final != NOTE_VALUE_IRREGULAR and n}
        return {pair: pairs[pair] for pair in sorted(pairs) if pair[0] in allowed and pair[1] in allowed}


def _count(value: object, where: str) -> int:
    """A cell: a non-negative integer count."""
    assert isinstance(value, int) and not isinstance(value, bool) and value >= 0, (
        f"{where} is {value!r}, not a non-negative count; {_REGENERATE}")
    return value


def read_endings(path: Path) -> EndingTable:
    """The checked `endings.by_opening` grid of the table at *path*: opening degree -> ending degree -> count."""
    assert path.is_file(), f"missing {path}; {_REGENERATE}"
    endings = yaml.safe_load(path.read_text(encoding="utf-8")).get("endings")
    assert isinstance(endings, Mapping) and isinstance(endings.get("by_opening"), Mapping), (
        f"{path} has no endings.by_opening section (Bach's subject endings); {_REGENERATE}")
    grid: Mapping = endings["by_opening"]
    assert set(grid) == _DEGREES and all(isinstance(row, Mapping) and set(row) == _DEGREES for row in grid.values()), (
        f"{path}: endings.by_opening must hold every opening degree 1..7, each with every ending degree 1..7; "
        f"{_REGENERATE}")
    table: EndingTable = {d0: {d: _count(grid[d0][d], f"{path.name}: endings.by_opening.{d0}.{d}")
                               for d in sorted(_DEGREES)} for d0 in sorted(_DEGREES)}
    assert _count(endings.get("subjects"), f"{path.name}: endings.subjects") == sum(
        sum(row.values()) for row in table.values()), (
        f"{path}: endings.subjects is not the sum of by_opening's cells; {_REGENERATE}")
    return table


def weights_over(table: EndingTable, arrival_degrees: frozenset[int], opening_degree: int) -> dict[int, Fraction]:
    """Bach's ending shares of *opening_degree*'s subjects, restricted to *arrival_degrees* and renormalised."""
    assert arrival_degrees and arrival_degrees <= _DEGREES and opening_degree in _DEGREES, (
        f"arrival degrees {sorted(arrival_degrees)} must be a non-empty set of degrees 1..7 and the opening "
        f"degree {opening_degree!r} a degree 1..7; pass the degrees the close admits (the library admits all "
        f"seven, ruling E1) and the subject's first degree")
    counts: dict[int, int] = {d: table[opening_degree][d] for d in sorted(arrival_degrees)}
    mass: int = sum(counts.values())
    assert mass > 0, (
        f"Bach's subjects opening on degree {opening_degree} never end on any of {sorted(arrival_degrees)} "
        f"(their endings: {table[opening_degree]}), so there is no measured share to draw by (operator ruling "
        f"E1, 2026-09-29). Admit more degrees -- the library admits all seven -- never a subset invented to fit; "
        f"if all seven are already admitted, the table is empty or stale -- {_REGENERATE}")
    return {d: Fraction(c, mass) for d, c in counts.items()}


@lru_cache(maxsize=1)
def _committed() -> EndingTable:
    return read_endings(_TABLE)


def ending_weights(arrival_degrees: frozenset[int], opening_degree: int) -> dict[int, Fraction]:
    """The library's final-degree draw weights (operator ruling 2026-09-29, library path only): Bach's measured
    subject endings for subjects opening on *opening_degree*, restricted to *arrival_degrees* -- all seven
    degrees for the library (E1) -- and renormalised, in degree order. Asserts when Bach puts no weight on that
    set."""
    return weights_over(_committed(), arrival_degrees, opening_degree)


def _value_name(name: object, where: str) -> str:
    """A note-value class name: a positive whole-note fraction or the irregular bucket."""
    assert isinstance(name, str) and (name == NOTE_VALUE_IRREGULAR or _VALUE_NAME.fullmatch(name) is not None), (
        f"{where}: {name!r} is no note-value class (a positive fraction such as '1/8', or "
        f"{NOTE_VALUE_IRREGULAR!r}); {_REGENERATE}")
    return name


def _step_key(key: object, where: str) -> int:
    """A signed interval key: an integer."""
    assert isinstance(key, int) and not isinstance(key, bool), (
        f"{where}: {key!r} is no signed interval; {_REGENERATE}")
    return key


def _joint(section: Mapping, name: str, key: Callable[[object, str], Hashable],
           where: str) -> dict[Hashable, dict[Hashable, int]]:
    """The checked two-level count grid *section[name]*, both levels' keys read by *key*."""
    grid = section.get(name)
    assert isinstance(grid, Mapping) and grid and all(isinstance(row, Mapping) for row in grid.values()), (
        f"{where}.{name} must be a non-empty mapping of mappings; {_REGENERATE}")
    return {key(outer, f"{where}.{name}"): {key(inner, f"{where}.{name}.{outer}"): _count(
        n, f"{where}.{name}.{outer}.{inner}") for inner, n in row.items()} for outer, row in grid.items()}


def read_close(path: Path) -> CloseTable:
    """The checked `close` section of the table at *path*."""
    assert path.is_file(), f"missing {path}; {_REGENERATE}"
    section = yaml.safe_load(path.read_text(encoding="utf-8")).get("close")
    where: str = f"{path.name}: close"
    assert isinstance(section, Mapping), f"{path} has no close section (Bach's subject closes); {_REGENERATE}"
    table = CloseTable(approach=_joint(section, "approach", _step_key, where),
                       values=_joint(section, "values", _value_name, where))
    subjects: int = _count(section.get("subjects"), f"{where}.subjects")
    totals = {name: sum(sum(row.values()) for row in grid.values())
              for name, grid in (("approach", table.approach), ("values", table.values))}
    assert set(totals.values()) == {subjects}, (
        f"{where}: subjects {subjects} must equal every total {totals}; {_REGENERATE}")
    assert all(steps == 0 or (semitones > 0) == (steps > 0)
               for steps, row in table.approach.items() for semitones, n in row.items() if n), (
        f"{where}.approach: an interval's semitones run against its diatonic steps ({table.approach}); {_REGENERATE}")
    assert table.approaches(), f"{where}: no approach but the unison, so the close offers nothing; {_REGENERATE}"
    return table


@lru_cache(maxsize=1)
def _committed_close() -> CloseTable:
    return read_close(_TABLE)


def close_approaches() -> dict[tuple[int, int], int]:
    """Bach's approaches into a subject's last note, the unison never offered: (signed diatonic steps, semitones)
    -> count, in that order (addendum A5). A caller weighs a candidate lead by the entry its realisation makes."""
    return _committed_close().approaches()


def close_value_pairs(admissible: Iterable[Fraction]) -> dict[tuple[Fraction, Fraction], int]:
    """Bach's (lead value, final value) pairs, whole notes, speed-normalised, whose both values are *admissible*:
    counts above zero, in value order (addendum A5). Empty when he closed with none of them: refuse the draft."""
    return _committed_close().value_pairs(admissible)
