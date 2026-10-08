# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""The LINE family of the plan-fidelity checks (docs/Tier3_Design/fortspinnung/plan_fidelity_spec.md S6, check E16): under every
planned entry each companion part sounds the countersubject its record names, from the PLAYED pair, read from PITCH.

- A companion (CS1, CS2) sounds whole on its onset grid from the entry's onset plus its recorded displacement, at the
  entry's level (one level per block: the row's, which E4 verifies against the lead's notes). Its recorded breath
  (h, t) rests h head and t tail notes (ENTRY_BREATH, lawful); a displaced line also drops the tail the dovetail rule
  owes (``_dovetail_tail``, DISPLACEMENT, lawful). A note missing or shorter only where an edit names it, the edit's
  own member (SILENCE_CUT/SILENCE_DROP/CLIP/BREATH_SHORT lawful; FRAGEN_CUT pending R20; BREATH_DELETE unlawful since R9).
- A PACED companion is re-rhythmed by design (PACE, lawful): only its sounding pitches are read, a subsequence of the
  line's positions at one reference.
- A part the body owns as an entry's FREE part has that entry's FREE row.
- The exposition follows the recipe: at step k the part that led entry k - i carries line i (CS1, CS2 for i = 1, 2).
"""
from collections.abc import Sequence
from fractions import Fraction
from itertools import accumulate

from checker.subject_statement_scan import diatonic_position
from checker.woven_fidelity_types import FidelityBreach, FidelityInput, classify
from checker.woven_line_read import LineRead, breathed_tail, fold, read_line
from common.domain_deviation import Deviation
from common.domain_realisation import FreeOwner
from common.domain_realisation_entry import EntryRealisation, LineRealisation

_RECIPE: tuple[str, ...] = ("S", "CS1", "CS2")
_FREE: str = "FREE"
Source = tuple[Sequence[Fraction], Sequence[int], int]


def _breach(bar: int, part: int | None, detail: str, member: Deviation | None = None) -> list[FidelityBreach]:
    found: FidelityBreach | None = classify(fact="E16", bar=bar, part=part, detail=detail, member=member)
    return [] if found is None else [found]


def _source(inp: FidelityInput, line: str) -> Source | None:
    pair = inp.pair
    if line == "CS1":
        return pair.cs1_durations, pair.cs1_pitch_levels, pair.cs1_degrees[0]
    return None if pair.cs2_degrees is None else (pair.cs2_durations, pair.cs2_pitch_levels, pair.cs2_degrees[0])


def _varied(inp: FidelityInput, line: str, row: EntryRealisation) -> Sequence[int] | None:
    """The levels *line* sounds in the variant *row* records (``EntrySpec.varied``, ``EntryRealisation.variant``:
    toccata_implement.md S4a V, S4c item 0), None where the row sounded the plain complex."""
    entry = next((e for e in inp.plan.entries if e.bar == row.bar), None)
    index: int = _RECIPE.index(line)
    return None if entry is None or not entry.varied or row.variant is None or index >= len(
        entry.varied[row.variant]) else entry.varied[row.variant][index]


def _verdict(read: LineRead, i: int, rested: bool) -> tuple[Deviation | None, str]:
    """What line note *i* does against its record: ("" = as recorded)."""
    st = read.statement
    if rested:
        return None, "sounds where the record rests it" if i in read.refs and i not in read.bent else ""
    if i in read.bent:
        return None, "off the contour"
    if i in read.edits:
        return Deviation(read.edits[i].kind.value), read.edits[i].kind.value
    faults = {"missing": st.missing, "late": st.late, "short or long": st.short, "off its label": st.off}
    return None, next((k for k, v in faults.items() if i in v), "")


def _subsequence(steps: Sequence[int], levels: Sequence[int]) -> bool:
    """*steps* occur in *levels* in order (each later one after the earlier)."""
    remaining = iter(levels)
    return all(step in remaining for step in steps)


def _paced(inp: FidelityInput, row: EntryRealisation, ln: LineRealisation, src: Source, onset: Fraction,
           span: range) -> list[FidelityBreach]:
    """A PACED line: its sounding pitches inside its kept span, a subsequence of the line's positions at one
    reference, at the entry's level."""
    durations, levels, first = src
    starts: list[Fraction] = [onset + s for s in accumulate(durations, initial=Fraction(0))]
    heard = [n for n in inp.voice_notes(ln.part) if starts[span.start] <= n.onset < starts[span.stop]]
    pos = [diatonic_position(n, inp.reading) for n in heard]
    if not heard or None in pos:
        return _breach(row.bar, ln.part, f"paced {ln.line}: {len(heard)} notes sound, labels {pos}")
    reference: int = pos[0] - levels[span.start]   # the pace keeps the span's first note (weave_pace.paced_notes)
    kept: bool = _subsequence([p - reference for p in pos], levels[span.start:span.stop])
    level: int | None = fold(reference - (first - 1)) if kept else None
    return [] if level == row.level else _breach(
        row.bar, ln.part, f"paced {ln.line}: pitches {pos} at level {level}, not the line's at {row.level:+d}")


def _companion(inp: FidelityInput, row: EntryRealisation, ln: LineRealisation) -> list[FidelityBreach]:
    src: Source | None = _source(inp, ln.line)
    if src is None:
        return _breach(row.bar, ln.part, f"{ln.line} recorded, the played pair has none")
    durations, levels, first = src
    head, tail = ln.breath
    tail = max(tail, breathed_tail(durations, ln.displacement)) if ln.displacement else tail
    onset: Fraction = (row.bar - 1) * inp.bar + ln.displacement
    if ln.paced:
        return _paced(inp, row, ln, src, onset, range(head, len(durations) - tail))
    # A varied entry sounds its varied line, or the plain one where the weave seated the plain complex: the shape the
    # notes bend from least is the one stated.
    shapes = [s for s in (_varied(inp, ln.line, row), levels) if s is not None]
    read: LineRead = min((read_line(inp, part=ln.part, onset=onset, durations=durations, levels=s, inverted=False)
                          for s in shapes), key=lambda r: len(r.bent))
    groups: dict[Deviation | None, list[str]] = {}
    for i in range(len(durations)):
        member, what = _verdict(read, i, not head <= i < len(durations) - tail)
        groups.setdefault(member, []).extend([f"note {i} {what}"] if what else [])
    level: int | None = None if read.reference is None else fold(read.reference - (first - 1))
    groups.setdefault(None, []).extend([] if level in (None, row.level) else [f"level {level}, the entry's {row.level:+d}"])
    return [b for member, items in groups.items() if items for b in _breach(
        row.bar, ln.part, f"{ln.line} breath {ln.breath} displaced {ln.displacement}: {', '.join(items)}", member)]


def _free(inp: FidelityInput, row: EntryRealisation) -> list[FidelityBreach]:
    """A part the body owns as this entry's FREE part has its FREE row."""
    owned: set[int] = {b.voice for b in inp.record.body if b.owner == FreeOwner(bar=row.bar)}
    rowed: set[int] = {ln.part for ln in row.lines if ln.line == _FREE}
    return [b for p in sorted(owned - rowed) for b in _breach(row.bar, p, "a FREE part sounds with no FREE row")]


def _recipe(inp: FidelityInput) -> list[FidelityBreach]:
    """The exposition's companions per the recipe: at step k the part that led entry k - i carries line i."""
    expo = inp.plan.entries[:inp.plan.voice_count]
    by_bar: dict[int, EntryRealisation] = {r.bar: r for r in inp.record.entries}
    out: list[FidelityBreach] = []
    for k, entry in enumerate(expo):
        if entry.bar not in by_bar:
            continue   # E1 reports the missing row
        lines: dict[int, str] = {ln.part: ln.line for ln in by_bar[entry.bar].lines}
        for i in range(1, min(k, len(_RECIPE) - 1) + 1):
            part: int = expo[k - i].lead_voice
            out += [] if lines.get(part) == _RECIPE[i] else _breach(
                entry.bar, part, f"exposition step {k + 1}: the recipe puts {_RECIPE[i]} in part {part} (the bar-"
                f"{expo[k - i].bar} lead), the record has {lines.get(part)}")
    return out


def line_breaches(inp: FidelityInput) -> list[FidelityBreach]:
    """Every E16 breach of *inp* (module docstring)."""
    out: list[FidelityBreach] = _recipe(inp)
    for row in inp.record.entries:
        out += _free(inp, row)
        out += [b for ln in row.lines if ln.line in _RECIPE[1:]
                for b in _companion(inp, row, ln)]
    return out
