"""How each hand CHORDS inside a phrase (scarlatti_phrase_design.md S2.3, P3): read per expert phrase and staff.

A phrase is the experts' (`analysis.phrase_returns.phrases_of`); a staff's onset is a CHORD when it strikes two or more
pitches (`analysis.pattern.pattern_points.Onset.chord`). Per phrase and staff:

- `chorded`: the staff strikes a chord somewhere in the phrase;
- `start`: where its FIRST chord falls -- `opening` (the phrase's first bar, or its second when the first is an upbeat
  bar of one onset), `approach` (the phrase's last two bars, the cadence's), else `middle`;
- `persist`: of the bars from that first chord's bar to the phrase's last bar, the share whose staff strikes a chord;
- `material`: the phrase NEW or a RETURN (`analysis.phrase_returns`, at `MATERIAL_THRESHOLD`), and for a return
  whether its source's staff chorded.
"""
from __future__ import annotations

from analysis.pattern.pattern_points import Onset
from analysis.phrase_returns import MATERIAL_THRESHOLD, Phrase, Restatement

STARTS: tuple[str, ...] = ("opening", "middle", "approach")
_APPROACH_BARS: int = 2


def _staff(*, phrase: Phrase, found: tuple[Onset, ...], staff: int) -> list[Onset]:
    return [o for o in found if o.staff == staff and phrase.start <= o.tick <= phrase.end]


def _start(*, phrase: Phrase, first_bar: int, onsets: list[Onset]) -> str:
    upbeat: bool = sum(1 for o in onsets if o.bar == phrase.bar0) <= 1
    if first_bar == phrase.bar0 or (upbeat and first_bar == phrase.bar0 + 1):
        return "opening"
    return "approach" if first_bar > phrase.bar1 - _APPROACH_BARS else "middle"


def texture_rows(*, phrases: list[Phrase], sources: list[Restatement | None], found: tuple[Onset, ...],
                 staff: int) -> list[dict]:
    """One row per phrase for *staff* (module docstring)."""
    chorded_at: list[bool] = [any(o.chord for o in _staff(phrase=p, found=found, staff=staff)) for p in phrases]
    rows: list[dict] = []
    for i, (p, src) in enumerate(zip(phrases, sources)):
        onsets = _staff(phrase=p, found=found, staff=staff)
        returns: bool = src is not None and src.similarity >= MATERIAL_THRESHOLD
        row: dict = {"chorded": chorded_at[i], "returns": returns,
                     "source_chorded": chorded_at[src.source] if returns else None}
        if chorded_at[i]:
            first_bar: int = min(o.bar for o in onsets if o.chord)
            span = range(first_bar, p.bar1 + 1)
            chord_bars = {o.bar for o in onsets if o.chord}
            row.update(start=_start(phrase=p, first_bar=first_bar, onsets=onsets),
                       persist=sum(b in chord_bars for b in span) / len(span))
        rows.append(row)
    return rows


def texture_table(*, upper: list[dict], lower: list[dict]) -> dict[str, object]:
    """The phrase plan's texture table (`planner.binary_phrases_load`), from each hand's rows: over the NEW phrases (a
    return restates its source's chording), how many chord, where their first chord falls, and the persistence sample
    (ascending, three decimals)."""
    out: dict[str, object] = {}
    for name, rows in (("upper", upper), ("lower", lower)):
        new = [r for r in rows if not r["returns"]]
        chorded = [r for r in new if r["chorded"]]
        out[name] = {"phrases": len(new), "chorded": len(chorded),
                     "start": {s: sum(1 for r in chorded if r["start"] == s) for s in STARTS},
                     "persist": sorted(round(r["persist"], 3) for r in chorded)}
    return {"texture": out}

