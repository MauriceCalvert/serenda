# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""Bach's SPIN CENSUS: what his subjects do after their heads, as the distributions the library composer
draws its operation chain from (subject_quality_first.md P4; operator ruling R4, 2026-09-29). The parse is
`spin_parse`; the per-operation tables `spin_census_params`; the loader counterpoint.spin_table.

POPULATION: the voice-faithful mine's IMITATED openings (extract_subject_openings), each subject part's
single line from its first attack to the answer's first onset (16 notes at most), its values speed-normalised
like the heads. One census per head length h = 3..6; a subject enters h's tables only with at least h + 3
notes, and nothing is pooled across h, so nothing is counted twice.

The chain-level tables, per h:
- roles[operation] {only, first, mid, last}: the operation's position in each subject's chain;
- k[band]: DISTINCT operations per subject, by the band the continuation's duration falls in
  (counterpoint.spin_table.band_of: time against time, never a note count);
- rhythm_kept[restatement operation] {kept, fresh}: whether every restated block keeps its source's values;
- hold[band] {held, total}: subjects with a HELD note after the head -- a note, not the last, at least
  twice the subject's median value; hold_role {start, inside, end}: where in its operation each held note falls
  (a held OTHER note is left out); hold_operation {first, later}: whether that operation is the chain's first.
"""
from collections import Counter
from collections.abc import Sequence

from analysis.device.extract_countersubject_io import _flow, _quoted
from analysis.device.extract_countersubject_streams import _LETTER_OF_PC
from analysis.device.extract_subject_openings import SubjectOpening
from analysis.device.spin_census_params import Parsed, SpinSubject, entries, parameters, operation_segments
from analysis.device.spin_parse import Segment, chain_positions, merged, parse
from common.constants import HEAD_IMITATED, SPIN_RESTATEMENT_OPERATIONS, SPIN_OPERATIONS
from corpus.tools.subject_extract import TARGET_PC
from counterpoint.spin_table import SPIN_BANDS, band_of

_TAIL_MIN: int = 3      # notes after the head a subject needs to enter h's tables
_HELD: int = 2          # a held note is at least this many times the subject's median value
_ROLES: tuple[str, ...] = ("only", "first", "mid", "last")

SPIN_HEADER: tuple[str, ...] = (
    "# J.S. Bach's SPIN CENSUS: what his subjects do after their heads, read by the spin parser",
    "# (analysis.device.spin_parse) over the voice-faithful mine's IMITATED openings, each subject part's line",
    "# to the answer's first onset (subject_quality_first.md P4). spin[h] is one census per head length h;",
    "# every leaf is a count. No interval, level or operation list and no transition is stored: the library",
    "# composer draws an operation chain by position role and each operation's parameters from these marginals.",
    "# Every key is defined in data/mined/_corpus/_readme.md.",
    "# Regenerable: .venv\\Scripts\\python.exe tools\\research\\mine_subject_openings.py --db <main>\\corpus\\canonical.db")
SPIN_POPULATION: str = (
    "the imitated openings of subject_heads.yaml (selection imitated): the subject part's single line from its "
    "first attack to answer_onset, 16 notes at most, values speed-normalised like the heads; a subject enters "
    "h's census only with at least h + 3 notes")
SPIN_PARSER: str = (
    "minimum-cost segmentation of the notes after an h-note head into spin operations (analysis.device.spin_parse), "
    "a note no operation holds left unclassified (other); bands cut the continuation's duration at 1/2, 1 and 3/2 "
    "whole notes; a held note is at least twice the subject's median value, not the last")


def parsed_for(subjects: Sequence[SpinSubject], h: int) -> list[Parsed]:
    """Every subject long enough for an *h*-note head, with its parse."""
    return [(s, parse(s.levels, h)) for s in subjects if len(s.levels) >= h + _TAIL_MIN]


def spin_subjects(openings: Sequence[SubjectOpening]) -> list[SpinSubject]:
    """The census population: every imitated opening's subject line, to its answer."""
    lines = [(o, [n for n in o.notes if n.onset < o.answer_onset])
             for o in openings if o.selection == HEAD_IMITATED]
    return [SpinSubject(levels=tuple(n.pos for n in notes), values=o.values[:len(notes)],
                        tonic=_LETTER_OF_PC[TARGET_PC[o.mode]]) for o, notes in lines]


def _role(k: int, chain: list[str]) -> str:
    """The position role of the chain's *k*-th operation."""
    last: int = len(chain) - 1
    return "only" if last == 0 else "first" if k == 0 else "last" if k == last else "mid"


def _band(subject: SpinSubject, h: int) -> str:
    return band_of(sum(subject.values[h:]))


def _held(subject: SpinSubject, h: int) -> list[int]:
    """The held notes after the head: not the last, at least _HELD times the subject's median value."""
    median = sorted(subject.values)[len(subject.values) // 2]
    return [x for x in range(h, len(subject.values) - 1) if subject.values[x] >= _HELD * median]


def _hold(parsed: Sequence[Parsed], h: int) -> dict[str, dict]:
    """hold, hold_role and hold_operation."""
    hold = {band: {"held": 0, "total": 0} for band in SPIN_BANDS}
    role, operation = dict.fromkeys(("start", "inside", "end"), 0), dict.fromkeys(("first", "later"), 0)
    for subject, segments in parsed:
        held: list[int] = _held(subject, h)
        hold[_band(subject, h)]["total"] += 1
        hold[_band(subject, h)]["held"] += 1 if held else 0
        owners = [(x, s, at) for x in held for s, at in zip(segments, chain_positions(segments))
                  if at is not None and s.first <= x <= s.last]
        for x, s, at in owners:
            role["start" if x == s.first else "end" if x == s.last else "inside"] += 1
            operation["first" if at == 0 else "later"] += 1
    return {"hold": hold, "hold_role": role, "hold_operation": operation}


def _kept(subject: SpinSubject, s: Segment, h: int) -> bool:
    """Whether every block the restatement states keeps its source's values: the head's, or for a
    fragment the sub-cell's notes in the head."""
    width, at = (int(s.params["length"]) + 1, int(s.params["at"])) if s.kind == "frag" else (h, 0)
    source = subject.values[at:at + width]
    return all(subject.values[b:b + width] == source for b in range(s.first, s.last + 1, width))


def census_of(subjects: Sequence[SpinSubject], h: int) -> dict[str, object]:
    """The census of every subject long enough for an *h*-note head."""
    parsed: list[Parsed] = parsed_for(subjects, h)
    chains: list[list[str]] = [merged(segments) for _, segments in parsed]
    roles = {operation: dict.fromkeys(_ROLES, 0) for operation in SPIN_OPERATIONS}
    for chain in chains:
        for k, operation in enumerate(chain):
            roles[operation][_role(k, chain)] += 1
    k_by_band = {band: Counter() for band in SPIN_BANDS}
    for (subject, _), chain in zip(parsed, chains):
        k_by_band[_band(subject, h)][len(set(chain))] += 1
    kept = {operation: {"kept": 0, "fresh": 0} for operation in SPIN_RESTATEMENT_OPERATIONS}
    for subject, s in (pair for pair in operation_segments(parsed) if pair[1].kind in kept):
        kept[s.kind]["kept" if _kept(subject, s, h) else "fresh"] += 1
    return {"subjects": len(parsed), "no_operation": sum(1 for chain in chains if not chain), "roles": roles,
            "k": {band: dict(sorted(counts.items())) for band, counts in k_by_band.items()},
            "entry": entries(parsed), **parameters(parsed), "rhythm_kept": kept, **_hold(parsed, h)}


def _lines(node: dict, indent: int) -> list[str]:
    """A census mapping as YAML: a mapping of counts on one flow line, anything deeper as a block; string
    keys quoted, integer keys bare (as `_flow` writes them)."""
    pad: str = "  " * indent
    keyed = [(f"{pad}{_quoted(key) if isinstance(key, str) else key}:", value) for key, value in node.items()]
    return [line for key, value in keyed for line in (
        [f"{key} {value if isinstance(value, int) else _flow(value)}"]
        if isinstance(value, int) or all(isinstance(v, int) for v in value.values())
        else [key, *_lines(value, indent + 1)])]


def emit_spin(*, census: dict[int, dict], header: Sequence[str], meta: Sequence[str]) -> str:
    """The committed YAML: the header comments, the meta lines, then one census per head length."""
    return "\n".join([*header, "meta:", *meta, "spin:", *_lines(census, 1)]) + "\n"
