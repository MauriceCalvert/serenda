"""Does the woven inner voice behave like Bach's? Rate, tenure, rests and who supports (#0411).

    PYTHONPATH=. .venv/Scripts/python.exe tools/research/probe_weave_support.py <output-dir> [<output-dir> ...]

Reads each directory's `.note` (the mechanical score) and its `.trace` (for the body/close split,
`L1 Plan: N bars (M body + K close)`) and reports, over the BODY bars only, the three numbers
`data/mined/sinfonias/weave_grammar.yaml` already holds and against which #0411's binding fault was
stated:

- `support_role_identity` -- of the quarter-beats where exactly TWO voices attack, which voice is
  the non-attacking support. Bach, 15 Sinfonias: treble 30.1 / inner 47.5 / bass 22.4.
- `rotation.onsets_per_bar_median` -- Bach: treble 7.5 / inner 6.2 / bass 6.8.
- `rest_grammar.length_beats_by_role` -- Bach's inner voice rests n=154 over 15 pieces, median 0.5
  beat. (`weave_rest_pass` already grades the woven voices toward the mined cell lengths, so this
  one reads as a check that it did, not as a gap.)
- `support_tenure_beats` -- consecutive beats a voice does not attack. Bach inner: median 1.0,
  p75 2.0, p90 4.0.
- `weave.voices_sounding_at_attack` -- at every onset instant, how many voices are SOUNDING.
  Bach: 1 -> 2.8, 2 -> 25.7, 3 -> 71.5. This is the turn-taking number: a quarter of his attacks
  land while one voice is silent, which is the gap an answer answers into.

Also prints the finding's own `hold_share` statistic (of the beats where all three sound, whose
note is the longest) so the before/after is comparable with what #0411 recorded (inner 84.4%).

The measures are the MINER's, transcribed from `tools/research/mine_sinfonia_weave.py` so the two sides
answer the same question: a beat-grid attack test, a voice's onsets per bar, and the gaps inside a
voice. Mechanical only -- it says what the texture does, never whether it is good.
"""
# lawcheck: M008 a measurement script -- one function per statistic, so a statement cap only
# scatters the measures away from the report they build (the law's own opt-out, laws.md M008).
import csv
import pathlib
import re
import statistics
import sys

_BEAT: float = 0.25          # a quarter-note in whole-note units (the population is 4/4)
_BEATS_PER_BAR: int = 4
_EPS: float = 1e-6
_PLAN = re.compile(r"L1 Plan: \d+ bars \((\d+) body \+ (\d+) close\)")
_ROLES: tuple[str, ...] = ("treble", "inner", "bass")
_BACH_SUPPORT: dict[str, float] = {"treble": 30.1, "inner": 47.5, "bass": 22.4}
_BACH_ONSETS: dict[str, float] = {"treble": 7.5, "inner": 6.2, "bass": 6.8}


def body_bars(folder: pathlib.Path) -> int:
    """The piece's BODY bar count from its trace -- the close is a separate engine's."""
    traces = list(folder.glob("*.trace"))
    assert traces, f"{folder}: no .trace, so the body/close split is unknown"
    found = _PLAN.search(traces[0].read_text(encoding="utf-8", errors="replace"))
    assert found is not None, f"{traces[0]}: no 'L1 Plan: N bars (M body + K close)' line"
    return int(found.group(1))


def voices(folder: pathlib.Path, bars: int) -> dict[int, list[tuple[float, float, int]]]:
    """Per track, the body's (offset, duration, midi) in onset order."""
    notes = list(folder.glob("*.note"))
    assert notes, f"{folder}: no .note"
    out: dict[int, list[tuple[float, float, int]]] = {}
    with notes[0].open(encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            if int(row["bar"]) > bars:
                continue
            out.setdefault(int(row["track"]), []).append(
                (float(row["offset"]), float(row["duration"]), int(row["midi"])))
    for rows in out.values():
        rows.sort()
    return out


def role_of(parts: dict[int, list[tuple[float, float, int]]]) -> dict[str, int]:
    """Track index per tessitura role, by mean MIDI -- the miner's own role assignment."""
    by_mean = sorted(parts, key=lambda t: statistics.mean(m for _o, _d, m in parts[t]))
    assert len(by_mean) == 3, f"expected 3 tracks, got {len(by_mean)}"
    return {"bass": by_mean[0], "inner": by_mean[1], "treble": by_mean[2]}


def attacks_in(rows: list[tuple[float, float, int]], t0: float, t1: float) -> bool:
    return any(t0 - _EPS <= o < t1 - _EPS for o, _d, _m in rows)


def sounding_at(rows: list[tuple[float, float, int]], t: float) -> float | None:
    """The duration of the note sounding at instant ``t``, or None when the voice is silent."""
    held = [d for o, d, _m in rows if o - _EPS <= t < o + d - _EPS]
    return held[-1] if held else None


def support_identity(parts: dict[str, list[tuple[float, float, int]]], bars: int) -> dict[str, int]:
    """Of the beats where exactly two voices attack, which role is the silent support."""
    out: dict[str, int] = dict.fromkeys(_ROLES, 0)
    for i in range(bars * _BEATS_PER_BAR):
        t: float = i * _BEAT
        active = [r for r in _ROLES if attacks_in(parts[r], t, t + _BEAT)]
        if len(active) == 2:
            (silent,) = [r for r in _ROLES if r not in active]
            out[silent] += 1
    return out


def hold_share(parts: dict[str, list[tuple[float, float, int]]], bars: int) -> dict[str, int]:
    """Of the beats where all three sound, which role holds the longest note (#0411's number)."""
    out: dict[str, int] = dict.fromkeys(_ROLES, 0)
    for i in range(bars * _BEATS_PER_BAR):
        t: float = i * _BEAT
        held = {r: sounding_at(parts[r], t) for r in _ROLES}
        if any(d is None for d in held.values()):
            continue
        out[max(_ROLES, key=lambda r: held[r])] += 1
    return out


def sounding_at_attacks(parts: dict[str, list[tuple[float, float, int]]]) -> dict[int, int]:
    """At every onset instant, how many of the three voices are sounding (Bach 1/2/3: 2.8/25.7/71.5)."""
    onsets = sorted({round(o, 6) for r in _ROLES for o, _d, _m in parts[r]})
    out: dict[int, int] = {1: 0, 2: 0, 3: 0}
    for t in onsets:
        out[sum(1 for r in _ROLES if sounding_at(parts[r], t) is not None)] += 1
    return out


def tenure(rows: list[tuple[float, float, int]], bars: int) -> list[int]:
    """Run-lengths, in beats, of consecutive beats the voice does NOT attack."""
    out: list[int] = []
    run: int = 0
    for i in range(bars * _BEATS_PER_BAR):
        t: float = i * _BEAT
        if attacks_in(rows, t, t + _BEAT):
            if run:
                out.append(run)
            run = 0
        else:
            run += 1
    if run:
        out.append(run)
    return out


def rests(rows: list[tuple[float, float, int]]) -> list[float]:
    """Interior rest lengths in beats: a rest follows note i iff it does not fill to note i+1."""
    return [round(((b_o - a_o) - a_d) / _BEAT, 3)
            for (a_o, a_d, _am), (b_o, _bd, _bm) in zip(rows, rows[1:])
            if (b_o - a_o) - a_d > _EPS]


def _pct(counts: dict[str, int]) -> dict[str, float]:
    total: int = sum(counts.values()) or 1
    return {r: round(100 * counts[r] / total, 1) for r in _ROLES}


def report(folder: pathlib.Path) -> None:
    bars: int = body_bars(folder)
    parts_by_track = voices(folder, bars)
    tracks = role_of(parts_by_track)
    parts = {r: parts_by_track[t] for r, t in tracks.items()}
    print(f"\n{folder.name}  body bars 1-{bars}")
    print(f"  support identity %  {_pct(support_identity(parts, bars))}"
          f"   Bach {_BACH_SUPPORT}")
    print(f"  hold-share %        {_pct(hold_share(parts, bars))}"
          f"   (#0411 recorded inner 84.4)")
    snd = sounding_at_attacks(parts)
    total: int = sum(snd.values()) or 1
    print(f"  voices sounding at an attack %  "
          f"{ {k: round(100 * v / total, 1) for k, v in snd.items()} }"
          f"   Bach {{1: 2.8, 2: 25.7, 3: 71.5}}")
    for role in _ROLES:
        rows = parts[role]
        runs = tenure(rows, bars)
        gaps = rests(rows)
        med = statistics.median(runs) if runs else float("nan")
        print(f"  {role:6} onsets/bar {len(rows) / bars:5.2f} (Bach {_BACH_ONSETS[role]})"
              f"  rests {len(gaps):3d}"
              f" median {statistics.median(gaps) if gaps else float('nan'):.2f} beat"
              f"  tenure n={len(runs)} median {med:.1f} max {max(runs) if runs else 0}")


def main(argv: list[str]) -> int:
    assert argv, __doc__
    for arg in argv:
        report(pathlib.Path(arg))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
