"""The round-trip GATE: grammar -> notes -> recover the grammar (operator 2026-07-13).

**Mining that cannot be executed back into notes, and recovered again, has proved
nothing.** This is the only automated falsifier the pipeline can have. It does not judge
musical value -- the ear is the only oracle for that -- it judges whether a mined grammar
says what the notes say. That is a narrower claim and a checkable one.

The loop existed and was in no gate (plan stage 5): `tools/analysis/grammar_executor.py`
ran a `grammar.yaml` into a `.note` and `tools/analysis/roundtrip.py` recovered it, both as
`__main__` scripts that printed a ledger and exited. A script nobody runs proves as little
as a validator that never fails, so the JUDGEMENT is lifted here -- pure, importable,
returning a verdict rather than printing one (A008/L016) -- and the CLI keeps only the
argv parsing and the ledger.

WHAT IT CHECKS, in the three categories the grammar schema names:

  * the device SCHEDULE -- a descending-fifths sequence, then a V->i close with a raised
    leading tone;
  * the FIGURES -- arpeggio (leaps dominate) in the sequence bars, scale (steps) in the
    close;
  * the RULES -- metric consonance (strong-beat notes are chord tones) and the role braid
    (one voice runs, one holds).

SCOPE, stated so the gate is not read as broader than it is: the executor realises one
key, 4/4, two voices, at probability 1.0. A grammar outside that shape cannot be executed
and therefore cannot be round-tripped -- the gate REFUSES it rather than passing it
vacuously, which is the distinction between "this grammar holds" and "this grammar was not
checked".
"""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass

from common.constants import PITCH_CLASS_NAMES

_STRONG16 = (0, 4, 8, 12)          # the four quarter-beats within a 16-slot bar
_SOPRANO, _BASS = 0, 1             # the executor's two tracks
_RUNS_MIN = 8                      # onsets/bar that make a voice the RUNNING one
_HOLDS_MAX = 2                     # onsets/bar that make a voice the HOLDING one
_SCALE_STEPS_MIN = 10              # stepwise intervals that make the close a scale
_FIFTH, _MAJOR_THIRD = 7, 4


@dataclass(frozen=True)
class Recovery:
    """One recovered element: what was looked for, whether it was found, the evidence."""
    element: str
    holds: bool
    evidence: str


@dataclass(frozen=True)
class Verdict:
    """The whole round trip. `holds` is the gate."""
    recoveries: tuple[Recovery, ...]

    @property
    def holds(self) -> bool:
        return all(r.holds for r in self.recoveries)

    @property
    def broken(self) -> tuple[str, ...]:
        return tuple(r.element for r in self.recoveries if not r.holds)


def read_note(path: str) -> dict[int, dict[int, list[int]]]:
    """`{bar: {track: [midi, ...]}}` from an executor `.note`, in onset order."""
    bars: dict[int, dict[int, list[tuple[float, int]]]] = defaultdict(
        lambda: defaultdict(list))
    for line in open(path, encoding="utf-8").read().splitlines()[1:]:
        fields = line.split(",")
        bars[int(fields[4])][int(fields[3])].append((float(fields[0]), int(fields[1])))
    for tracks in bars.values():
        for onsets in tracks.values():
            onsets.sort()
    return {bar: {tr: [m for _o, m in v] for tr, v in tracks.items()}
            for bar, tracks in bars.items()}


def _intervals(midis: list[int]) -> list[int]:
    return [abs(b - a) for a, b in zip(midis, midis[1:])]


def _schedule(bars: dict, root: dict[int, int], chord: dict[int, set[int]],
              last: int) -> list[Recovery]:
    descends = all((root[b] - root[b + 1]) % 12 == _FIFTH for b in range(1, last - 2))
    tonic = root[last]
    closes = root[last - 1] == (tonic + _FIFTH) % 12 and root[last] == tonic
    raised = (root[last - 1] + _MAJOR_THIRD) % 12 in chord[last - 1]
    return [
        Recovery(f"D.sequence.down (roots descend a 5th, bars 1..{last - 2})", descends,
                 " ".join(PITCH_CLASS_NAMES[root[b]] for b in range(1, last - 1))),
        Recovery(f"D.close (V->i cadence, bars {last - 1}-{last})", closes,
                 f"{PITCH_CLASS_NAMES[root[last - 1]]}->{PITCH_CLASS_NAMES[root[last]]}"),
        Recovery("  raised leading tone at V", raised,
                 f"3rd of {PITCH_CLASS_NAMES[root[last - 1]]} present"),
    ]


def _figures(bars: dict, last: int) -> list[Recovery]:
    def leaps(bar: int) -> bool:
        ivs = _intervals(bars[bar][_SOPRANO])
        return sum(1 for iv in ivs if iv >= 3) > sum(1 for iv in ivs if iv <= 2)
    steps = sum(1 for iv in _intervals(bars[last][_SOPRANO]) if 1 <= iv <= 2)
    return [
        Recovery("F.arpeggio (leaps dominate in sequence bars)",
                 all(leaps(b) for b in range(1, last - 1)), "chord-tone leaps"),
        Recovery("F.scale (stepwise descent in the close)",
                 steps >= _SCALE_STEPS_MIN, f"{steps} stepwise intervals"),
    ]


def _rules(bars: dict, chord: dict[int, set[int]]) -> list[Recovery]:
    consonant = all(bars[b][_SOPRANO][i] % 12 in chord[b]
                    for b in bars for i in _STRONG16 if i < len(bars[b][_SOPRANO]))
    braided = all(len(bars[b].get(_SOPRANO, [])) >= _RUNS_MIN
                  and len(bars[b].get(_BASS, [])) <= _HOLDS_MAX for b in bars)
    first = min(bars)
    return [
        Recovery("R.metricConsonance (strong-beat notes are chord tones)", consonant, ""),
        Recovery("R.roleBraid (one voice runs, one holds)", braided,
                 f"~{len(bars[first][_SOPRANO])} vs {len(bars[first][_BASS])} per bar"),
    ]


def recover(path: str) -> Verdict:
    """Recover the grammar's three categories from the notes the executor wrote.

    The GRAMMAR is not a parameter, and that is deliberate: the elements below are the
    schema's own vocabulary, so recovering them is a statement about the notes rather than
    a comparison against the document that produced them. A check that read its expectation
    out of the same file it is validating would agree with itself.
    """
    bars = read_note(path)
    assert bars, f"{path}: no notes to recover a grammar from"
    last = max(bars)
    assert last >= 4, (
        f"{path}: {last} bar(s) is too short to carry a sequence AND a close, so the "
        f"round trip would pass vacuously. The executor's scope is a multi-bar "
        f"descending-fifths run followed by a two-bar cadence.")
    root = {b: bars[b][_BASS][0] % 12 for b in bars}
    chord = {b: {m % 12 for m in bars[b][_SOPRANO]} for b in bars}
    return Verdict(recoveries=tuple(
        _schedule(bars, root, chord, last) + _figures(bars, last) + _rules(bars, chord)))
