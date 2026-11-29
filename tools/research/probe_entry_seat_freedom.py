"""How much octave freedom does the entry grid ACTUALLY have? (#0466)

    PYTHONPATH=. .venv/Scripts/python.exe tools/research/probe_entry_seat_freedom.py

`entry_planner_build._search_anchor_grid` walks 4 lead-drops x 9 CS-anchors = 36 candidates and
picks the one that RENDERS with the fewest faults. This measures how many of those 36 are
actually different: it re-walks the same grid through `_fit_and_assign` and counts the DISTINCT
realised (lead octave, partner octave) pairs.

Mechanical only -- it reports what the search can reach, never whether a seat sounds good. It
exists because #0466's fix must not be designed against an assumption about the search's freedom.
A measured fact, so it ships as a tool rather than a claim in a document.
"""  # lawcheck: M008 a measurement script -- one function per statistic
import sys
from collections import Counter

from planner.entry_planner_build import CS_ANCHOR_CANDIDATES
from planner.entry_planner_lines import _fit_and_assign
from planner.entry_planner import _registers_for_entry
from planner import arc_planner
from tests.formal_planner_fixtures import make_pair, make_scoring

TOTAL = 37


def freedom(*, bar: int, key: str, lead: int) -> None:
    scoring = make_scoring()
    arc = arc_planner.plan_arc(total_bars=TOTAL, curve_name="arch", scoring=scoring)
    cs = 1 - lead
    base = _registers_for_entry(
        voices=sorted([lead, cs]), bar=bar, arc=arc, scoring=scoring, total_bars=TOTAL)
    seats: Counter = Counter()
    for drop in (0, 12, 5, 17):
        for delta in CS_ANCHOR_CANDIDATES:
            _reg, octs = _fit_and_assign(
                treatment="statement", pair=make_pair(), key=key, register=dict(base),
                lead_voice=lead, cs_voice=cs, scoring=scoring, bar=bar,
                cs_anchor=delta, lead_drop=drop)
            seats[(octs[lead][0], octs[cs][0])] += 1
    print(f"  bar {bar:>2} key {key:<3} lead v{lead}  band v{lead}={base[lead]} v{cs}={base[cs]}")
    print(f"     {len(seats)} distinct seats from {sum(seats.values())} candidates: "
          f"{sorted(seats.items())}")


for bar, key, lead in ((5, "C", 0), (9, "C", 1), (28, "C", 1), (32, "C", 0), (21, "Dm", 0)):
    freedom(bar=bar, key=key, lead=lead)
