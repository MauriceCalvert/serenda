# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""Bach's subject CLOSES: how each imitated subject reaches its LAST note before the answer (subject_quality_first.md,
addendum A5, 2026-09-29). The library's close draws the interval into its final and the (lead, final) values from
this table through counterpoint.subject_endings (`read_close`, `close_approaches`, `close_value_pairs`); the miner is
tools/research/mine_subject_openings.py, which writes it as the `close` section of data/mined/_corpus/subject_spin.yaml, beside
the `endings` section of the same subjects.

POPULATION: the endings census's (analysis.device.subject_endings_census) -- the IMITATED openings whose single line
reaches the answer, each subject's last note read UNCAPPED before answer_onset -- each read by
extract_subject_close as its LEAD (the line's note before the last) and its FINAL (the last). A subject whose only
note before the answer is its first has no lead: skipped and counted, never defaulted.

THE TABLE:
- approach[steps][semitones]: the signed diatonic interval from the lead INTO the final (sharp spelling in C major /
  A minor), with the semitones Bach wrote, so a caller can tell a clean leap from a diminished or augmented one of
  the same step count. The unison (steps 0: a re-strike, or a same-letter chromatic pair the diatonic composer would
  sound as one) is MEASURED here and never offered (R1).
- values[lead][final]: the joint note-value classes of the lead and the final, speed-normalised as the heads are
  and snapped to the note-value classes (analysis.device.note_value_class); NOTE_VALUE_IRREGULAR is kept so the
  counts stay whole, and dropped at the draw.
- subjects: the closes counted; skipped: the counted skips.

`close_report` is the REPORT, printed and never written: how Bach reaches his last note (`close_kind`) -- by step,
by a skip between two tonic-triad tones, by another leap, by a repeat -- read beside the table as the library
loads it.
"""
from collections import Counter
from collections.abc import Callable, Hashable, Sequence
from fractions import Fraction
from pathlib import Path

from analysis.device.extract_countersubject_io import _flow, _quoted
from analysis.device.extract_subject_close import SubjectClose
from analysis.device.extract_subject_openings import SubjectOpening
from analysis.device.note_value_class import snap_duration
from analysis.device.subject_endings_census import _degree
from common.constants import HEAD_IMITATED, NOTE_VALUE_IRREGULAR
from counterpoint.gesture_close import TONIC_TRIAD
from counterpoint.subject_endings import read_close

_SKIP_NO_LEAD: str = "the subject's last note before the answer is its first"
# How a close reaches its final (the report): the kinds, in the order printed.
_KINDS: tuple[str, ...] = ("step", "tonic_triad_skip", "other_leap", "repeat")
_PAIRS_SHOWN: int = 12
_DIGITS: int = 3

CLOSE_POPULATION: str = (
    "the endings population (imitated subjects whose single line reaches the answer, the last note read uncapped "
    "before answer_onset): the last note is the final, the line's note before it the lead; a subject with no lead "
    "is skipped and counted; values speed-normalised like the heads")
CLOSE_HEADER: tuple[str, ...] = (
    "# close: J.S. Bach's SUBJECT CLOSES (subject_quality_first.md addendum A5) -- approach[steps][semitones]",
    "# counts the signed diatonic interval from each imitated subject's second-last note INTO its last note before",
    "# the answer, with the semitones he wrote; values[lead][final] counts the two notes' note-value classes. The",
    "# unison is measured and never offered (counterpoint.subject_endings).")


def _value_order(name: str) -> tuple[bool, Fraction]:
    """A note-value class name's table order: by value, the irregular bucket last."""
    return (name == NOTE_VALUE_IRREGULAR, Fraction(0) if name == NOTE_VALUE_IRREGULAR else Fraction(name))


def _nested(counts: Counter[tuple[Hashable, Hashable]],
            order: Callable[[Hashable], object]) -> dict[Hashable, dict[Hashable, int]]:
    """Joint counts as outer key -> inner key -> count, both levels in *order*."""
    outer = sorted({a for a, _ in counts}, key=order)
    return {a: {b: counts[(a, b)] for b in sorted({b for x, b in counts if x == a}, key=order)} for a in outer}


def _closes(openings: Sequence[SubjectOpening]) -> tuple[list[SubjectOpening], list[SubjectClose]]:
    """The endings population (imitated, a known end) and the closes read from it."""
    ended: list[SubjectOpening] = [o for o in openings if o.selection == HEAD_IMITATED and o.ending is not None]
    return ended, [o.close for o in ended if o.close is not None]


def close_census(openings: Sequence[SubjectOpening]) -> dict[str, object]:
    """Every close's approach (steps, semitones) and (lead, final) value classes, counted; the lead-less skipped."""
    ended, closes = _closes(openings)
    assert all(o.close is None or o.close.final == o.ending for o in ended), "a close must end on the subject's end"
    approach = Counter((c.final.pos - c.lead.pos, c.final.midi - c.lead.midi) for c in closes)
    values = Counter((snap_duration(c.lead_value), snap_duration(c.final_value)) for c in closes)
    unled: int = len(ended) - len(closes)
    return {"subjects": len(closes), "skipped": {_SKIP_NO_LEAD: unled} if unled else {},
            "approach": _nested(approach, int), "values": _nested(values, _value_order)}


def emit_close(census: dict[str, object]) -> list[str]:
    """The census as the YAML `close` section, its comment header first."""
    return [*CLOSE_HEADER, "close:", f"  subjects: {census['subjects']}", f"  skipped: {_flow(census['skipped'])}",
            "  approach:", *(f"    {steps}: {_flow(row)}" for steps, row in census["approach"].items()),
            "  values:", *(f"    {_quoted(lead)}: {_flow(row)}" for lead, row in census["values"].items())]


def close_population_line() -> str:
    """The spin table's meta line naming this section's population."""
    return f"  close_population: {_quoted(CLOSE_POPULATION)}"


def close_kind(opening: SubjectOpening, close: SubjectClose) -> str:
    """How *close* reaches its final: by step, by a skip between two tonic-triad tones, another leap, a repeat."""
    steps: int = close.final.pos - close.lead.pos
    degrees = {_degree(close.lead.pos, opening.mode), _degree(close.final.pos, opening.mode)}
    return ("repeat" if steps == 0 else "step" if abs(steps) == 1
            else "tonic_triad_skip" if degrees <= TONIC_TRIAD else "other_leap")


def close_report(out: Path, openings: Sequence[SubjectOpening]) -> list[str]:
    """The close section read back through the library's loader, and how Bach reaches his last note."""
    table = read_close(out)
    ended, _ = _closes(openings)
    kinds = Counter(close_kind(o, o.close) for o in ended if o.close is not None)
    total: int = sum(kinds.values())
    steps = Counter({s: sum(row.values()) for s, row in table.approach.items()})
    pairs = sorted(((lead, final, n) for lead, row in table.values.items() for final, n in row.items()),
                   key=lambda p: (-p[2], _value_order(p[0]), _value_order(p[1])))
    return [f"  close: {total} subjects; reached by {', '.join(f'{k} {kinds[k] / total:.{_DIGITS}f}' for k in _KINDS)}",
            f"    approach steps {dict(sorted(steps.items()))}; the unison by semitones {table.approach.get(0, {})}",
            f"    approach (steps, semitones) offered {table.approaches()}",
            f"    (lead, final) values, top {_PAIRS_SHOWN} of {len(pairs)}: "
            f"{', '.join(f'{lead}>{final} {n}' for lead, final, n in pairs[:_PAIRS_SHOWN])}"]
