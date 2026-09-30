# Degree convention: 1-based (tonic=1, leading tone=7)

"""THE LIBRARY COMPOSER'S CENSUS REPORT, part 1: what the composer composed and refused, its broken chords and
its metre (subject_quality_first.md P6 verification item 2 and addendum A11), over one frame length's records
(analysis.device.library_census). Part 2 -- the operations, the SEQ steps, the holds, the shape and the close
against Bach -- is analysis.device.library_census_lines.

Every STOP RULE is printed with its verdict (STOP or pass) beside its number; a STOP is a surprise that returns
the change to design, never a knob. The numbers are reported, never tuned toward (D018).
"""
from collections import Counter, defaultdict
from collections.abc import Sequence

from analysis.device.library_census_lines import BACH, line_report, pct, verdict
from counterpoint.subject_heads_library import library_schedule
from counterpoint.subject_library_compose import DRAFT_FAULTS
from counterpoint.subject_library_draft import DRAFT_REFUSALS
from subject_generator.subject_dcp_complex import COMPLEX_SUBJECTS_PER_UNIT
from subject_generator.subject_faults import FAULT_LEDGER
from theory.melodic_leap import FOURTH, SIXTH

Record = dict[str, object]
_NO_SUBJECT_MAX, _CLASS_NO_SUBJECT_MAX, _SEQUENCED_MAX = 0.03, 0.08, 0.02    # the design's stop rules (P6)
_DISTINCT_HEADS_MIN: dict[int, int] = {1: 450, 2: 400}                     # the design's stop rules (P3/P6)
_ARP_SHARES: tuple[float, ...] = (0.5, 0.7)      # the broken-chord shares the addendum measured Bach at


def _yield(records: Sequence[Record], archetype: str) -> list[str]:
    """No-subject rate overall and by class, the class order, and every refusal cause."""
    lost = [r for r in records if not r["admitted"]]
    by_class: dict[str, list[Record]] = defaultdict(list)
    for r in records:
        by_class[str(r["cls"])].append(r)
    units: dict[tuple, list[str]] = defaultdict(list)
    for r in records:
        units[(r["key"], r["opening"], r["seed"])].append(str(r["cls"]))
    in_order: bool = all(v == library_schedule(COMPLEX_SUBJECTS_PER_UNIT, archetype) for v in units.values())
    worst: float = max(sum(not r["admitted"] for r in rs) / len(rs) for rs in by_class.values())
    lines: list[str] = [
        f"  calls {len(records)} in {len(units)} units; no-subject {pct(len(lost), len(records))} "
        f"[{verdict(len(lost) > _NO_SUBJECT_MAX * len(records))} at 3%]; worst class {100 * worst:.1f}% "
        f"[{verdict(worst > _CLASS_NO_SUBJECT_MAX)} at 8%]; class order == library_schedule: {in_order} "
        f"[{verdict(not in_order)}]"]
    lines += [f"    {cls:14s} calls {len(rs):4d}  no-subject {pct(sum(not r['admitted'] for r in rs), len(rs))}"
              for cls, rs in sorted(by_class.items())]
    return lines


def _refusals(records: Sequence[Record]) -> list[str]:
    """Every attempt's refusal cause, over all calls and over the calls that composed nothing."""
    causes: Counter = Counter(c for r in records for c in r["causes"])
    lost: Counter = Counter(c for r in records if not r["admitted"] for c in r["causes"])
    drafts: int = sum(int(r["drafts"]) for r in records)
    attempts: int = drafts + sum(causes[c] for c in DRAFT_REFUSALS)
    sequenced: int = causes["sequenced_thrice"]
    lines: list[str] = [
        f"  attempts {attempts}, drafts {drafts}; R1 (restruck) refusals {causes['restruck']} "
        f"[{verdict(causes['restruck'] > 0)} at any]; sequenced_thrice {pct(sequenced, drafts)} of drafts "
        f"[{verdict(sequenced > _SEQUENCED_MAX * drafts)} at 2%]"]
    lines.append("    draft refusals: " + ", ".join(f"{c} {causes[c]}" for c in DRAFT_REFUSALS))
    lines.append("    A7 and whole-line refusals (per draft; one draft may earn several): "
                 + ", ".join(f"{c} {causes[c]}" for c in DRAFT_FAULTS))
    lines.append("    the legality refusals' checks: "
                 + ", ".join(f"{c} {n}" for c, n in Counter(f for r in records for f in r["legality"]).most_common()))
    lines.append("    causes in the calls that composed nothing: "
                 + ", ".join(f"{c} {n}" for c, n in lost.most_common()))
    return lines


def _faults(subjects: Sequence[Record]) -> list[str]:
    """Re-strikes and their sites, and the listener-fault ledger's F1-F4 over the composed subjects."""
    counts: Counter = Counter(len(s["restrike_sites"]) for s in subjects)
    sites: Counter = Counter(site for s in subjects for site in s["restrike_sites"])
    over: int = sum(n for k, n in counts.items() if k > 1)
    ledger: Counter = Counter(f for s in subjects for f in s["faults"])
    return [f"  re-strikes per subject {dict(sorted(counts.items()))}; over the cap {over} "
            f"[{verdict(over > 0)} at any]; sites {dict(sites)}",
            "  ledger: " + ", ".join(f"{fault.id} {pct(ledger[fault.id], len(subjects))}" for fault in FAULT_LEDGER)]


def _twins(subjects: Sequence[Record]) -> list[str]:
    """Rows sharing an exact contour and rhythm with another row, across (key, opening) cells and within one."""
    groups: dict[tuple, set[tuple]] = defaultdict(set)
    sizes: Counter = Counter()
    for s in subjects:
        shape = (tuple(b - a for a, b in zip(s["levels"], s["levels"][1:])), tuple(s["cells"]))
        groups[shape].add((s["key"], s["opening"]))
        sizes[shape] += 1
    across: int = sum(sizes[g] for g, cells in groups.items() if len(cells) > 1)
    within: int = sum(sizes[g] for g, cells in groups.items() if len(cells) == 1 and sizes[g] > 1)
    return [f"  twins: rows in an exact twin group across (key, opening) cells {pct(across, len(subjects))}, "
            f"within one cell only {pct(within, len(subjects))} [{verdict(across > within)} if across > within]"]


def _heads(subjects: Sequence[Record], bars: int) -> list[str]:
    """Distinct heads (shapes; shapes with their rhythm) and rows sharing a head shape with another row."""
    shapes: Counter = Counter(tuple(s["levels"][:s["h"]]) for s in subjects)
    heads: set[tuple] = {(tuple(s["levels"][:s["h"]]), tuple(s["cells"][:s["h"]])) for s in subjects}
    shared: int = sum(n for n in shapes.values() if n > 1)
    leaps: int = sum(any(abs(b - a) >= FOURTH for a, b in zip(h, h[1:])) * n for h, n in shapes.items())
    return [f"  distinct heads: shapes {len(shapes)}, shape+rhythm {len(heads)} "
            f"[{verdict(len(heads) < _DISTINCT_HEADS_MIN[bars])} below {_DISTINCT_HEADS_MIN[bars]}]; rows sharing "
            f"a head shape with another row {pct(shared, len(subjects))}",
            f"  heads by notes {dict(sorted(Counter(len(h) for h in shapes.elements()).items()))}; heads with a "
            f"fourth or wider {pct(leaps, len(subjects))} (P3 predicted 6-note about 19% of 1-bar, a 4th+ .45-.55)"]


def _figures(subjects: Sequence[Record]) -> list[str]:
    """Broken chords with and without the close, and the seams: unison entries, restart sixths."""
    n: int = len(subjects)
    arp = [f"{int(100 * t)}%+ with the close {pct(sum(s['arp'][0] >= t for s in subjects), n)}, without "
           f"{pct(sum(s['arp'][1] >= t for s in subjects), n)}" for t in _ARP_SHARES]
    unison: int = sum(1 for s in subjects for x in s["seams"] if x == 0)
    restarts = [x for s in subjects for x in s["restarts"]]
    return [f"  broken-chord share (Bach's parser): {'; '.join(arp)} (Bach {BACH['arp']})",
            f"  unison seams {unison} [{verdict(unison > 0)} at any]; restart sixths "
            f"{pct(sum(abs(x) == SIXTH for x in restarts), len(restarts))} of restart seams "
            f"(Bach {BACH['restart_sixth']})"]


def _metre(subjects: Sequence[Record], bars: int) -> list[str]:
    """8th-or-longer notes off the 8th grid (head / after the head), and the bar-2 downbeat."""
    notes = [(head, off) for s in subjects for head, off in s["long_notes"]]
    after = [off for head, off in notes if not head]
    lines: list[str] = [
        f"  8th+ notes off the 8th grid: all {pct(sum(off for _, off in notes), len(notes))}, head "
        f"{pct(sum(off for head, off in notes if head), sum(head for head, _ in notes))}, after the head "
        f"{pct(sum(after), len(after))}; subjects with one after the head "
        f"{pct(sum(any(off for head, off in s['long_notes'] if not head) for s in subjects), len(subjects))} "
        f"(Bach {BACH['long8']})"]
    if bars > 1:
        lines.append(f"  bar-2 downbeat unstruck {pct(sum(not s['bar2_struck'] for s in subjects), len(subjects))} "
                     f"(Bach {BACH['bar2']})")
    return lines


def report(records: Sequence[Record], *, bars: int, archetype: str) -> list[str]:
    """The census of one frame length's records, as printed lines."""
    subjects: list[Record] = [r for r in records if r["admitted"]]
    assert subjects, f"no {bars}-bar call composed a subject: nothing to report"
    return [f"== {bars}-bar frame ==", *_yield(records, archetype), *_refusals(records), *_faults(subjects),
            *_twins(subjects), *_heads(subjects, bars), *line_report(subjects), *_figures(subjects),
            *_metre(subjects, bars)]
