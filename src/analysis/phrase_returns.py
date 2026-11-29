"""Which phrases RETURN an earlier phrase's material (scarlatti_phrase_design.md S2.2, P2; S5 risk 4's committed tool).

A PHRASE is the experts' (`tScoreMark` kind `phrase`: `{` opens, `}` closes, `}{` both): from an opening mark to the
next closing mark. Its material is its POINTS (`analysis.pattern.pattern_points`: one `(tick, staff, level)` per staff
onset, the level the line pitch's scale step in the local key in force), so a restatement in another key is a whole
translation of levels. Phrase P RESTATES an earlier phrase Q with similarity s when, aligned at their starts (or at
their first bars, so an upbeat does not misalign them), a single level shift maps s of P's points onto Q's -- the share
of P that is Q's material, every onset matched exactly in time and level; the fuzziness is which points are present.
P's SOURCE is the earlier phrase it restates most (the latest on a tie); with s at or above a threshold P is a RETURN
-- of the PREVIOUS phrase or of an EARLIER one -- else NEW.
"""
from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass

from analysis.pattern.pattern_points import Onset


@dataclass(frozen=True)
class Phrase:
    """One expert phrase: its first and last tick (inclusive) and its first and last bar."""
    start: int
    end: int
    bar0: int
    bar1: int


@dataclass(frozen=True)
class Restatement:
    """Phrase P's best earlier source: its index, the share of P matched (`similarity`), the share of the source's
    points that match (`kept`), and the level shift (scale steps, local key)."""
    source: int
    similarity: float
    kept: float
    shift: int


def phrases_of(*, marks: list[tuple[int, str]], found: tuple[Onset, ...]) -> list[Phrase]:
    """The movement's phrases from its phrase marks `(tick, value)`, each from an opening to the next closing mark;
    one holding fewer than four onsets is not a phrase of material and is dropped."""
    opens = [t for t, v in marks if "{" in v]
    closes = [t for t, v in marks if "}" in v]
    out: list[Phrase] = []
    for start in opens:
        end = next((c for c in closes if c > start), None)
        inside = [o for o in found if end is not None and start <= o.tick <= end]
        if len(inside) >= 4:
            out.append(Phrase(start=start, end=end, bar0=min(o.bar for o in inside), bar1=max(o.bar for o in inside)))
    return out


def _points(*, phrase: Phrase, found: tuple[Onset, ...]) -> list[tuple[int, int, int]]:
    return [(o.tick, o.staff, o.level) for o in found if phrase.start <= o.tick <= phrase.end]


def _first_bar_tick(*, phrase: Phrase, found: tuple[Onset, ...]) -> int:
    return min(o.tick for o in found if phrase.start <= o.tick <= phrase.end and o.bar == phrase.bar0 + 1) \
        if any(o.bar == phrase.bar0 + 1 for o in found if phrase.start <= o.tick <= phrase.end) else phrase.start


def restatement(*, p: list[tuple[int, int, int]], q: list[tuple[int, int, int]], shifts: tuple[int, ...]
                ) -> tuple[int, int]:
    """(points of *p* matched, the level shift) at the best single level shift, over each candidate time shift."""
    by_slot: dict[tuple[int, int], list[int]] = defaultdict(list)
    for t, s, lv in q:
        by_slot[(t, s)].append(lv)
    best = (0, 0)
    for dt in shifts:
        votes: Counter[int] = Counter(lv - lq for t, s, lv in p for lq in by_slot.get((t - dt, s), ()))
        if votes:
            shift, n = max(votes.items(), key=lambda kv: (kv[1], -abs(kv[0])))
            best = max(best, (n, shift), key=lambda b: (b[0], -abs(b[1])))
    return best


def sources(*, phrases: list[Phrase], found: tuple[Onset, ...]) -> list[Restatement | None]:
    """Each phrase's best earlier source (None for the first)."""
    pts = [_points(phrase=ph, found=found) for ph in phrases]
    firsts = [_first_bar_tick(phrase=ph, found=found) for ph in phrases]
    out: list[Restatement | None] = [None]
    for i in range(1, len(phrases)):
        best: Restatement | None = None
        for j in range(i):
            n, shift = restatement(p=pts[i], q=pts[j], shifts=tuple({phrases[i].start - phrases[j].start,
                                                                     firsts[i] - firsts[j]}))
            cand = Restatement(source=j, similarity=n / len(pts[i]), kept=n / len(pts[j]), shift=shift)
            if best is None or cand.similarity >= best.similarity:
                best = cand
        out.append(best)
    return out


# The similarity at or above which a phrase RETURNS its source (scarlatti_phrase_design.md S2.2): the shuffled-levels
# control finds 0-1% returns here (`tools/research/scarlatti_phrase_returns.py --control`).
MATERIAL_THRESHOLD: float = 0.4
MATERIAL_KINDS: tuple[str, ...] = ("new", "previous", "earlier")
_THIRDS: tuple[str, ...] = ("first", "middle", "last")


def material_kind(row: dict) -> str:
    """A phrase row's material: NEW, a return of the PREVIOUS phrase, or of an EARLIER one."""
    if row["sim"] < MATERIAL_THRESHOLD:
        return "new"
    return "previous" if row["distance"] == 1 else "earlier"


def material_table(rows: list[dict]) -> dict[str, object]:
    """The phrase plan's material table (`planner.binary_phrases_load`): per third of the piece the phrases NEW /
    returning the PREVIOUS / an EARLIER one, and the RHYME -- of the phrases in the second half's last third, how many
    return a phrase of the first half's last third."""
    counts = {t: {k: sum(1 for r in rows if r["third"] == x and material_kind(r) == k) for k in MATERIAL_KINDS}
              for x, t in enumerate(_THIRDS)}
    b_last = [r for r in rows if r["half"] == 1 and r["half_third"] == 2]
    rhyme = sum(1 for r in b_last if material_kind(r) != "new" and r["src_half"] == 0 and r["src_half_third"] == 2)
    return {"material": counts, "rhyme": {"n": len(b_last), "returns": rhyme}}

