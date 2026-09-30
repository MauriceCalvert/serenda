# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""The spin census's PER-OPERATION tables: how each of Bach's spin operations enters and what shape it takes
(subject_quality_first.md P4; operator ruling R4, 2026-09-29). The chain-level tables (roles, distinct operations,
holds, rhythm) are `spin_census`; the parse is `spin_parse`.

Every table is a DISTRIBUTION of counts, one marginal per parameter, from which the library composer draws a
operation's parameters (D018: drawn, never a mined target). None stores an interval list, a level list or an operation
sequence: a fresh cell is recorded by its kind, length and step, never as the cell Bach wrote, which keeps
the table off template copying (sg_engaging_subjects_solution.md section 10).

- entry[operation]: the signed diatonic interval from the note before the operation into its first note. The unison
  stays a measured count; the loader never offers it (counterpoint.spin_table).
- run {length, direction}; neigh {form, direction}: form neighbour / turn4 / turn5, direction its first step;
- arp {length, shape, root, quality}: root the chord's scale degree (1-7) in the subject's own key;
- leap_fill {leap, direction, fill, at}: the leap's size in diatonic steps (3 = a fourth), the steps back;
- osc {form, length, direction}: form pedal or alternation (an alternation is counted and never drawn,
  D006), length and the moving voice's direction of the pedals only;
- seq {step, restatements}: every restatement's transposition (from the head, then between statements);
- seq_new {kind, length, step, statements}: length in intervals; seq_mod {how}; retro {form}.
The restatement and statement counts are measured as Bach writes them; the composer's draw is bounded by
SEQUENCE_STATEMENTS_MAX, never by these.
"""
from collections import Counter
from collections.abc import Callable, Iterator, Sequence
from fractions import Fraction
from typing import NamedTuple

from analysis.device.spin_parse import OTHER, Segment
from analysis.device.spin_parse_figures import Params
from common.constants import DIATONIC_DEGREE_COUNT, SPIN_OPERATIONS


class SpinSubject(NamedTuple):
    """One imitated subject as the census reads it: its notes to the answer."""
    levels: tuple[int, ...]         # diatonic positions in C major / A minor letters (C = 0)
    values: tuple[Fraction, ...]    # the notes' speed-normalised Duration values
    tonic: int                      # the key's tonic letter: C (0) in a major key, A (5) in a minor one


Parsed = tuple[SpinSubject, list[Segment]]
_Keys = Callable[[SpinSubject, Params], list[object]]


def _field(name: str) -> _Keys:
    """The segment's own parameter *name*."""
    return lambda subject, params: [params[name]]


def _pedal(name: str) -> _Keys:
    """A pedal's parameter *name*; an alternation has none."""
    return lambda subject, params: [params[name]] if params["form"] == "pedal" else []


def _degree(subject: SpinSubject, params: Params) -> list[object]:
    """The chord root's scale degree in the subject's key."""
    return [(int(params["root"]) - subject.tonic) % DIATONIC_DEGREE_COUNT + 1]


def _steps(subject: SpinSubject, params: Params) -> list[object]:
    """Every restatement's transposition: the first from the head, each later one from the one before."""
    later: int = int(params["statements"]) - 1
    return [params["step"]] + ([params["then"]] * later if later else [])


_SECTIONS: dict[str, tuple[tuple[str, _Keys], ...]] = {
    "run": (("length", _field("length")), ("direction", _field("direction"))),
    "neigh": (("form", _field("form")), ("direction", _field("direction"))),
    "arp": (("length", _field("length")), ("shape", _field("shape")), ("root", _degree),
            ("quality", _field("quality"))),
    "leap_fill": (("leap", _field("leap")), ("direction", _field("direction")), ("fill", _field("fill")),
                  ("at", _field("at"))),
    "osc": (("form", _field("form")), ("length", _pedal("length")), ("direction", _pedal("direction"))),
    "seq": (("step", _steps), ("restatements", _field("statements"))),
    "seq_new": (("kind", _field("kind")), ("length", _field("length")), ("step", _field("step")),
                ("statements", _field("statements"))),
    "seq_mod": (("how", _field("how")),),
    "retro": (("form", _field("form")),),
}


def operation_segments(parsed: Sequence[Parsed]) -> Iterator[tuple[SpinSubject, Segment]]:
    """Every operation segment of every parse, with its subject (OTHER notes left out)."""
    return ((subject, s) for subject, segments in parsed for s in segments if s.kind != OTHER)


def entries(parsed: Sequence[Parsed]) -> dict[str, dict[int, int]]:
    """entry[operation]: the signed diatonic interval into each operation's first note, counted."""
    table: dict[str, Counter[int]] = {operation: Counter() for operation in SPIN_OPERATIONS}
    for subject, s in operation_segments(parsed):
        table[s.kind][subject.levels[s.first] - subject.levels[s.first - 1]] += 1
    return {operation: dict(sorted(counts.items())) for operation, counts in table.items()}


def parameters(parsed: Sequence[Parsed]) -> dict[str, dict[str, dict[object, int]]]:
    """Each operation's parameter marginals, counted over its segments."""
    tables: dict[str, dict[str, Counter]] = {
        operation: {section: Counter() for section, _ in sections} for operation, sections in _SECTIONS.items()}
    for subject, s in operation_segments(parsed):
        for section, keys in _SECTIONS.get(s.kind, ()):
            tables[s.kind][section].update(keys(subject, s.params))
    return {operation: {section: dict(sorted(counts.items())) for section, counts in sections.items()}
            for operation, sections in tables.items()}
