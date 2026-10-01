"""figure_memory_report_vertical -- the dark reporter's VERTICAL columns (docs/Tier3_Design/figure_memory.md S7.4
items 1 and 7, S8.3, S4.4; A.0 R28), counted with the checker's own functions on the composed `.note` (L017: one
authority, never a scratch copy) and cross-checked against the `.trace`'s fault lines:

  d013      every `parallel_perfect` (`find_pair_parallels`) whose FIRST vertical -- the common offset before the one
            it is reported at, the checker's own walk (`verticals_for_pair`) -- lies in a spun span: within a span, at
            a spun seam, and into the close (spun->close) or a pedal, each by its arrival's family. Its total must
            equal the trace's `parallel_perfect` lines (the checker's own report of the same surface).
  metric    the WHOLE metric class (`find_pair_metric_parallels`: the members D013 and W4 report included), per piece
            and at each named site of S8.3, beside the trace's own `metric_parallels` count (the class minus the
            members a sibling kind reports) and the trace's D013, W4 and class lines at the named bars (a site S8.3
            names by W4's `beat_octaves`, C_1004 b30, is no class member).
  pedal     each pedal-entered seam (a pedal span's first bar) with its class (`plan_census_candidates.seam_class`,
            the S1.5b census's), and the D013 and class members arriving in that bar: counted, never cured (S4.4).
"""
from __future__ import annotations

from collections import Counter
from fractions import Fraction

from checker.piece_checker_applicator import verticals_for_pair
from checker.piece_checker_beat_octaves import KIND as BEAT_OCTAVES_KIND
from checker.piece_checker_beat_octaves import METRIC_KIND, find_pair_metric_parallels
from checker.piece_checker_faults import PieceFault
from checker.piece_checker_parallels import find_pair_parallels
from checker.piece_checker_render import at
from common.constants_figuration import FIGURE_FAMILY_PEDAL, SPUN_FIGURE_FAMILIES
from figure_memory_report_plan import PlanContext
from figure_memory_report_read import Composed
from plan_census_candidates import PEDAL_PEDAL, PEDAL_SPUN, SPUN_PEDAL, SPUN_SPUN, seam_class

D013_KIND = "parallel_perfect"   # the checker's D013 fault kind (checker.piece_checker_parallels)
# Where a spun-begun D013 member arrives: its own span, the next spun span, the close, or a pedal span.
D013_WHERE: tuple[str, ...] = ("within", "spun_seam", "to_close", "to_pedal")
SEAM_CLASSES: tuple[str, ...] = (SPUN_SPUN, SPUN_PEDAL, PEDAL_PEDAL, PEDAL_SPUN)
# The trace's kinds a named site is read for beside the class: D013, W4's beat octaves and the metric class.
SITE_KINDS: frozenset[str] = frozenset({D013_KIND, BEAT_OCTAVES_KIND, METRIC_KIND})
# S8.3's named sites, re-anchored on the BEFORE (item 183), by piece stem: (bar, group). `listener` = listener-named
# and present; `beside` = reported beside them; `pedal` = the pedal members and the close, predicted unmoved.
NAMED_SITES: dict[str, tuple[tuple[int, str], ...]] = {
    "prelude_Bb_3": ((2, "listener"),),
    "prelude_Eb_23": ((8, "listener"), (6, "beside")),
    "prelude_F_2": ((9, "beside"), (10, "beside")),
    "prelude_arch_C_1004": ((8, "listener"), (21, "listener"), (30, "pedal")),
    "prelude_arch_F_1007": ((8, "listener"), (21, "listener"), (32, "pedal")),
    "prelude_arch_Bb_1021": tuple((b, "listener") for b in (8, 9, 10, 15, 16, 19, 22, 26)),
    "prelude_arch_C_1000": ((34, "pedal"), (36, "pedal"))}


def _bar(c: Composed, onset: Fraction) -> int:
    """The 1-based bar holding *onset* (whole notes from bar 1's downbeat)."""
    return int(onset // c.bar_len) + 1


def d013(c: Composed, ctx: PlanContext) -> dict[str, object]:
    """D013 members by where they begin and arrive (module docstring), the total asserted equal to the trace's."""
    a, b = c.voices[0], c.voices[1]
    found: list[PieceFault] = find_pair_parallels(a, b, va=0, vb=1)
    traced = sum(1 for f in c.faults if f.kind == D013_KIND)
    assert len(found) == traced, (
        f"{c.folder}: the checker's D013 walk finds {len(found)} parallel perfects on the .note, its trace reports "
        f"{traced} -- the .note is not the surface the trace checked")
    onsets = [v.t for v in verticals_for_pair(va=0, vb=1, a_notes=a, b_notes=b)]
    spun, where = [], Counter[str]()
    for f in found:
        first = onsets[onsets.index(f.onset) - 1]
        begin, arrive = ctx.family[_bar(c, first)], ctx.family[_bar(c, f.onset)]
        if begin not in SPUN_FIGURE_FAMILIES:
            continue
        same = ctx.span_at(_bar(c, first)) is ctx.span_at(_bar(c, f.onset))
        where["within" if same else "spun_seam" if arrive in SPUN_FIGURE_FAMILIES else f"to_{arrive}"] += 1
        spun.append(f"{at(onset=f.onset, metre=c.metre)}: {f.detail} ({begin} -> {arrive})")
    assert set(where) <= set(D013_WHERE), f"{c.folder}: a D013 member arrives in {sorted(where)}, beyond {D013_WHERE}"
    return {"all": len(found), "spun": len(spun), **{k: where[k] for k in D013_WHERE}, "members": spun}


def metric(c: Composed) -> dict[str, object]:
    """The whole metric class per piece and at its named sites, beside the trace's own reported kind."""
    members = find_pair_metric_parallels(c.voices[0], c.voices[1], metre=c.metre, va=0, vb=1)
    bars = Counter(_bar(c, f.onset) for f in members)
    sites = dict(NAMED_SITES.get(c.stem, ()))
    return {"class": len(members), "reported": sum(1 for f in c.faults if f.kind == METRIC_KIND),
            "named": {f"bar {b} {group}": bars[b] for b, group in sorted(sites.items())},
            "named_members": [f"{at(onset=f.onset, metre=c.metre)}: {f.detail}" for f in members
                              if _bar(c, f.onset) in sites],
            "named_reported": [f"{f.at}: {f.kind}" for f in c.faults if f.bar in sites and f.kind in SITE_KINDS]}


def pedal_seams(c: Composed, ctx: PlanContext) -> dict[str, object]:
    """Every seam between consecutive spans by class, and the members arriving in each pedal span's first bar."""
    classes = Counter(seam_class(prev=p, spec=s) for p, s in zip(ctx.spans, ctx.spans[1:]))
    entered = {s.start_bar for s in ctx.spans[1:] if s.figure_family == FIGURE_FAMILY_PEDAL}
    found = find_pair_parallels(c.voices[0], c.voices[1], va=0, vb=1) + find_pair_metric_parallels(
        c.voices[0], c.voices[1], metre=c.metre, va=0, vb=1)
    members = sorted({(f.onset, f.kind, f.detail) for f in found if _bar(c, f.onset) in entered})
    return {**{k: classes[k] for k in SEAM_CLASSES},
            "members": [f"{at(onset=o, metre=c.metre)}: {k} {d}" for o, k, d in members]}
