"""figure_memory_f8_rub -- F8, RUB (figure_memory.md sec 2.1 F8; stages rub.yaml). Context for a follow-on, no cost
in M1 (A.0 R13), no registration beyond the population; the M1.1 reporter reads ours with the same functions.

Over `populations.read` (prel2fig, two actuators), each note of the RUNNER (`figure_memory_f2_root.runner`, pinned per
movement; every note it strikes, a double stop's included) that lies on the BEAT grid (`theory.metre.beat_length`, a
dotted unit in a compound metre) and, separately, on the SUBDIVISION grid (the beat's next level: a third of a
compound beat, a half of a simple one; the beats are on it too), is classed against the tHarmony window holding it:
  no_window        no window covers the note;
  withheld         M3 withholds the window's non-circular root (`figure_memory_f2_root.upper_roots`);
  chord_tone       a member of the called root under tHarmony's quality, the seventh included -- excluded;
  rub              a semitone class from the root (`PIECE_RUB_SEMITONE_CLASSES`, {1, 11}) WHILE the other actuator
                   sounds the root's pitch class at the note's onset (sounding = the reader's IOI, never notation);
  rub_unsupported  the same interval with the root not sounding in the other actuator;
  other            any other note.
The rate is rub per 100 grid notes, every grid note in the denominator; the rate over the classed notes (no_window
and withheld removed) stands beside it. A SENSITIVITY reads the same classes against tHarmony's own root and
members, which the bass helped fix (circular, so never the reading).
"""
from __future__ import annotations

from collections import Counter
from typing import Mapping, Sequence

from common.constants import PIECE_RUB_SEMITONE_CLASSES
from corpus.tools.canonical.interpret_chords import chord_pcs
from theory.metre import beat_length, is_compound_metre

from figure_memory_corpus import FmMovement, FmNote
from figure_memory_f2_root import bass, locator, runner, upper_roots
from figure_memory_item import Corpus, ItemResult
from nvoice_chord_window import ChordWindow
from nvoice_settings import COMPOUND_BEAT_UNITS, EPS, PITCH_CLASSES

NAME = "f8_rub"
DEFINITIONS: dict[str, str] = {
    "runner": "output/nvoice_parts/m1/understand/corpus_carry_probe.py:89",
    "non-circular root": "tools/research/mine_register_m3.py:47-59 (docs/Tier3_Design/planner_authority_measurements.md:1286-1305)",
    "RUB": "docs/Tier3_Design/figure_memory.md sec 2.1 F8; src/common/constants_piece.py:42",
    "beat grid": "src/theory/metre.py:40-44 (beat_length)",
    "subdivision grid": "src/theory/metre.py:75-84 (is_compound_metre); tools/research/nvoice_settings.py:65",
}
GRIDS = ("beat", "subdivision")
ROOTS = ("non_circular", "tharmony")      # the reading, and the circular sensitivity
CLASSES = ("no_window", "withheld", "chord_tone", "rub", "rub_unsupported", "other")
SIMPLE_BEAT_PARTS = 2                     # a simple beat subdivides in two (a compound one in COMPOUND_BEAT_UNITS)
PER = 100                                 # the registered rate: per 100 grid notes


def grid_units(metre: tuple[int, int]) -> dict[str, float]:
    beat = beat_length(metre)
    return {"beat": float(beat),
            "subdivision": float(beat / (COMPOUND_BEAT_UNITS if is_compound_metre(metre) else SIMPLE_BEAT_PARTS))}


def on_grid(n: FmNote, unit: float) -> bool:
    return abs(n.in_bar - round(n.in_bar / unit) * unit) < EPS


def sounds(others: Sequence[FmNote], t: float, pc: int) -> bool:
    return any(o.offset <= t + EPS and t < o.offset + o.duration - EPS and o.midi % PITCH_CLASSES == pc for o in others)


def rub_class(n: FmNote, root: int | None, chord: frozenset[int], others: Sequence[FmNote]) -> str:
    """One runner note's class against a window's root and chord (module docstring)."""
    if root is None:
        return "withheld"
    pc = n.midi % PITCH_CLASSES
    if pc in chord:
        return "chord_tone"
    if (pc - root) % PITCH_CLASSES not in PIECE_RUB_SEMITONE_CLASSES:
        return "other"
    return "rub" if sounds(others, n.offset, root) else "rub_unsupported"


def _chord(source: str, w: ChordWindow, called: int | None) -> tuple[int | None, frozenset[int]]:
    if source == "tharmony":
        return w.root_pc, w.members
    return called, frozenset() if called is None else chord_pcs(called, w.quality)


def rub_counts(m: FmMovement, windows: Sequence[ChordWindow]) -> dict[str, dict[str, Counter[str]]]:
    """{root source: {grid: class counts}} for one movement's runner."""
    assert len(m.actuators) == 2, (
        f"{m.key.label}: F8 reads 'the other actuator', so a movement sounds exactly two; this one sounds "
        f"{len(m.actuators)}. Read a two-actuator population (prel2fig) or restate the definition in the design")
    run, at, called, units = runner(m), locator(windows), upper_roots(m, windows), grid_units(m.metre)
    others = [n for n in m.notes if n.actuator != run.ordinal]
    out = {source: {g: Counter() for g in GRIDS} for source in ROOTS}
    for n in run.notes:
        i = at(n.offset)
        for source, g in ((s, g) for s in ROOTS for g in GRIDS if on_grid(n, units[g])):
            out[source][g]["no_window" if i is None else rub_class(n, *_chord(source, windows[i], called[i]), others)] += 1
    return out


def table(c: Counter[str]) -> dict[str, object]:
    grid, classed = sum(c[k] for k in CLASSES), sum(c[k] for k in CLASSES[2:])
    return {"counts": {k: c[k] for k in CLASSES}, "grid_notes": grid, "classed": classed,
            "per_100_grid_notes": PER * c["rub"] / grid if grid else None,
            "per_100_classed": PER * c["rub"] / classed if classed else None}


def measure(*, corpus: Corpus, registration: Mapping[str, object]) -> ItemResult:
    pop = corpus.population(registration["populations"]["read"])
    rows, pooled = [], {role: {s: {g: Counter() for g in GRIDS} for s in ROOTS} for role in ("all", "upper", "bass")}
    for m in pop.movements:
        counts, role = rub_counts(m, corpus.harmony(m)), "bass" if runner(m).ordinal == bass(m).ordinal else "upper"
        for s, g in ((s, g) for s in ROOTS for g in GRIDS):
            pooled["all"][s][g].update(counts[s][g])
            pooled[role][s][g].update(counts[s][g])
        rows.append({"movement": m.key.as_triple(), "metre": list(m.metre), "bars": m.n_bars,
                     "runner": runner(m).ordinal, "runner_role": role, "grid_units": grid_units(m.metre),
                     "rub": {s: {g: table(counts[s][g]) for g in GRIDS} for s in ROOTS}})
    summary = {"population": pop.name, "refusals": pop.counts(),
               "by_runner_role": {r: {s: {g: table(v[s][g]) for g in GRIDS} for s in ROOTS} for r, v in pooled.items()}}
    return ItemResult(name=NAME, artefact={"summary": summary, "rows": rows}, checks=())
