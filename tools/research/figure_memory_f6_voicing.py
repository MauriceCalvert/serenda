"""figure_memory_f6_voicing -- F6, the pattern voicing (docs/Tier3_Design/figure_memory.md sec 2.1 F6): CONTEXT for
S3.3's chorale rules, read on Bach alone, with no decision rule (A.0 R29). Bach has no home statement and no cell,
so nothing is set against one; the rates are reported beside S3.3's rules and revise nothing.

POPULATION: F1's pattern carry regime over CARRY -- each movement of the registered population classed by F1's own
rule (`figure_memory_f1_carry.movement_regime` under `registered_rule`, the f1_carry block: F6's block does not
restate it). The design says CARRY's pattern regime includes at least BWV 846, 847 and 999; a report-only check
names any of the three it does not hold.

UNITS are F1's (`figure_memory_f1_units`): the bar where ONE tHarmony window covers it whole, and every sounding
window; the running actuator is F1's, pinned. Over a unit, S_u its distinct struck pitches (all actuators merged),
and its chord:
  complete                  every triad member's pitch class is struck;
  doubled leading tone      over units whose chord holds the local key's leading tone (a semitone under the tonic
                            of tHarmony.local_key, both modes), that pitch class struck at two or more MIDI pitches;
  doubled diminished fifth  over units whose triad's fifth is diminished, that fifth struck at two or more pitches;
  runner span               the running actuator's highest minus lowest struck pitch, where it sounds;
  strand gaps               the struck pitches whose class is a chord member (sevenths included) are the strands,
                            ascending; each adjacent gap counts the chord-tone pitches above the lower strand up to
                            and including the upper (a close triad's third is 1);
  gap change                over adjacent units with equal strand counts, each rank's |gap change| in chord-tone
                            steps; a pair whose strand count changes is counted apart.
Pure over the units, the windows and the leading tones, so the M1.1 reporter reads ours through the same code.
"""
from __future__ import annotations

import sqlite3
from collections import Counter
from statistics import median
from typing import Mapping, Sequence

import figure_memory_f1_carry as f1
from corpus.tools.canonical.decorate_music import name_to_pc
from figure_memory_corpus import FmMovement
from figure_memory_f1_units import Tally, Units, bar_units, merged, pitches, runner_of, window_units
from figure_memory_item import Corpus, ItemCheck, ItemResult
from nvoice_chord_window import ChordWindow, chord_member_pcs
from nvoice_settings import PITCH_CLASSES

ITEM = "f6_voicing"
_DESIGN = "docs/Tier3_Design/figure_memory.md"
DEFINITIONS: dict[str, str] = {
    "population: F1's pattern carry regime over CARRY": f"{_DESIGN}:256; tools/research/figure_memory_f1_carry.py",
    "units and runner: F1's (a bar only where one window covers it whole)": "tools/research/figure_memory_f1_units.py",
    "every triad member of the tHarmony chord struck": f"{_DESIGN}:259",
    "doubled leading tone (local key's, a chord member)": f"{_DESIGN}:260; {_DESIGN}:634-635 (S3.3 doubling)",
    "doubled diminished fifth": f"{_DESIGN}:261",
    "running actuator's struck span": f"{_DESIGN}:262",
    "adjacent strand gaps in chord tones, and their change from the previous unit":
        f"{_DESIGN}:263; {_DESIGN}:636-637 (S3.3 spacing)",
}
DESIGN_PATTERN = ("846", "847", "999")    # "which includes at least BWV 846, 847 and 999 (ordinal 1)", design :256
_LEADING_TONE_BELOW = 1    # semitones under the tonic, in either mode
_DIMINISHED_FIFTH = 6      # semitones above the root
_DOUBLED = 2               # a member doubled is struck at two or more MIDI pitches
_MODES = ("major", "minor")
_KEY_SQL = "SELECT onset, local_key FROM tHarmony WHERE movement = ? ORDER BY onset"


def leading_tones(conn: sqlite3.Connection, m: FmMovement, windows: Sequence[ChordWindow]) -> tuple[int, ...]:
    """Per window, the leading tone's pitch class of the window's tHarmony.local_key."""
    rows = conn.execute(_KEY_SQL, (m.movement_id,)).fetchall()
    assert [float(o) for o, _k in rows] == [w.onset for w in windows], (
        f"{m.key.label}: tHarmony's local keys do not align with its windows; the layer changed under the read, "
        f"so re-run")
    return tuple(leading_tone(str(k), m.key.label) for _o, k in rows)


def leading_tone(local_key: str, label: str) -> int:
    tonic, _, mode = local_key.rpartition(" ")
    assert tonic and mode in _MODES, (f"{label}: tHarmony.local_key {local_key!r} is not '<tonic> major|minor'; "
                                      f"rebuild the interpret layer (tools\\corpus\\build_canonical.cmd)")
    return (name_to_pc(tonic) - _LEADING_TONE_BELOW) % PITCH_CLASSES


def strand_gaps(struck: Sequence[int], members: frozenset[int]) -> list[int]:
    strands = [p for p in struck if p % PITCH_CLASSES in members]
    return [sum(1 for q in range(lo + 1, hi + 1) if q % PITCH_CLASSES in members)
            for lo, hi in zip(strands, strands[1:])]


def _doubling(t: Tally, name: str, pc: int | None, chord: frozenset[int], struck: Sequence[int]) -> None:
    if pc is None or pc not in chord:
        return
    t.counts[f"{name}:n"] += 1
    t.counts[f"{name}:doubled"] += sum(1 for p in struck if p % PITCH_CLASSES == pc) >= _DOUBLED


def _diminished_fifth(w: ChordWindow) -> int | None:
    fifth = chord_member_pcs(w.root_pc, w.quality)["fifth"]
    return fifth if (fifth - w.root_pc) % PITCH_CLASSES == _DIMINISHED_FIFTH else None


def _gap_change(t: Tally, before: list[int], after: list[int] | None) -> None:
    if after is None:
        return
    t.counts["gap_pairs"] += 1
    t.counts["count_changed"] += len(before) != len(after)
    t.counts.update(f"change:{abs(b - a)}" for a, b in zip(before, after) if len(before) == len(after))


def voicing_tally(u: Units, windows: Sequence[ChordWindow], leading: Sequence[int]) -> Tally:
    """F6's statistics over every unit with a chord (module docstring)."""
    t, s, gaps = Tally(), pitches(u), {}
    for i, chord in sorted(u.chords.items()):
        w, struck = windows[chord], s[i]
        t.counts.update({"units": 1, "complete": w.triad <= {p % PITCH_CLASSES for p in struck}})
        _doubling(t, "leading_tone", leading[chord], w.members, struck)
        _doubling(t, "diminished_fifth", _diminished_fifth(w), w.triad, struck)
        run = [midi for a, midi, _k in u.members[i] if a == u.runner]
        t.lists["runner_span"].extend([max(run) - min(run)] if run else [])
        gaps[i] = strand_gaps(struck, w.members)
        t.counts.update(f"gap:{g}" for g in gaps[i])
    for i in sorted(gaps):
        _gap_change(t, gaps[i], gaps.get(i + 1))
    return t


def _share(hit: int, n: int) -> dict[str, object]:
    return {"hit": hit, "n": n, "share": round(hit / n, 3) if n else None}


def _histogram(c: Counter[str], name: str) -> dict[int, int]:
    return dict(sorted((int(k.partition(":")[2]), v) for k, v in c.items() if k.startswith(f"{name}:") and v))


def voicing_table(t: Tally) -> dict[str, object]:
    c, spans = t.counts, t.lists["runner_span"]
    return {"units": c["units"], "complete": _share(c["complete"], c["units"]),
            "doubled_leading_tone": _share(c["leading_tone:doubled"], c["leading_tone:n"]),
            "doubled_diminished_fifth": _share(c["diminished_fifth:doubled"], c["diminished_fifth:n"]),
            "runner_span": {"n": len(spans), "median": median(spans) if spans else None,
                            "max": max(spans, default=None),
                            "counts": dict(sorted(Counter(spans).items()))},
            "strand_gaps": {"n": sum(_histogram(c, "gap").values()), "counts": _histogram(c, "gap")},
            "gap_change": {"pairs": c["gap_pairs"], "count_changed": c["count_changed"],
                           "counts": _histogram(c, "change")}}


def _units(corpus: Corpus, m: FmMovement) -> list[tuple[Units, Tally]]:
    windows, runner = corpus.harmony(m), runner_of(m)
    leading = leading_tones(corpus.conn, m, windows)
    units = (bar_units(m, windows, runner), window_units(m, windows, runner))
    return [(u, voicing_tally(u, windows, leading)) for u in units]


def measure(*, corpus: Corpus, registration: Mapping[str, object]) -> ItemResult:
    name, rule = str(registration["populations"]["read"]), f1.registered_rule()
    pop = corpus.population(name)
    classed = {m.key: f1.movement_regime(m, rule) for m in pop.movements}
    read = [(m, _units(corpus, m)) for m in pop.movements if classed[m.key] == f1.PATTERN]
    rows = [{"movement": m.key.as_triple(), "unit": u.unit, "sounding": len(u.members), **voicing_table(t)}
            for m, pairs in read for u, t in pairs]
    pooled = {unit: voicing_table(merged(t for _m, pairs in read for u, t in pairs if u.unit == unit))
              for unit in f1.UNITS}
    held = sorted(m.key.number for m, _p in read if m.key.number in DESIGN_PATTERN)
    summary = {"population": name, **pop.counts(), "regime_rule": "f1_carry's, read by figure_memory_f1_carry",
               "regimes": {g: [k.as_triple() for k, r in classed.items() if r == g] for g in f1.REGIMES},
               "pooled_pattern": pooled}
    check = ItemCheck(f"F6's pattern regime over {name} holds BWV {', '.join(DESIGN_PATTERN)} (design sec 2.1 F6)",
                      held == list(DESIGN_PATTERN), f"holds {held}; the rest are refused, absent or not pattern "
                      f"(summary: refused, regimes)", False)
    return ItemResult(ITEM, {"summary": summary, "rows": rows}, (check,))
