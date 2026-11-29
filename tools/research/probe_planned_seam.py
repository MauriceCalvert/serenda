"""Can the PLAN state every episode's seam register, and does it agree with the notes? (#0518)

    PYTHONPATH=. .venv/Scripts/python.exe tools/research/probe_planned_seam.py <genre> <key>:<seed> ...

#0518's Fact 1 measured the ENTRY half exact (184/184 closing, 112/112 opening) and its Fact 3
left the CADENCE half unstated, which is what blind Bob then caught. This measures both halves
at once, per episode seam:

  * WHICH span borders the episode on each side -- entry, cadence, figuration, another episode,
    or nothing. An episode-bordered seam has no planned pitch on that side at all, so its
    incidence is the cost of sourcing the seam from the plan.
  * The ENTRY pitch as the plan states it: `entry_line` under the entry's treatment, seated by
    `EntrySpec.octaves`, resolved through `_degree_octave_midi` in the entry's own `local_key`.
  * The CADENCE pitch as the plan states it: the stamp `render_cadence` makes of the spec. That
    is a pure function of (spec, metre, grid, scoring) -- no RNG (A005), no read of anything
    sounded -- so it is the PLAN's statement of the close's register, not a read-back.

Each is compared with what the piece actually sounded at that seam. Mechanical only: it reports
where the pitches are, never whether they belong there.
"""
# lawcheck: M008 a measurement script -- one function per statistic, one per column of the census
import sys
from pathlib import Path
from collections import Counter
from fractions import Fraction

# Share the operational helper from the tools directory.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from blas_caps import cap_blas_threads

cap_blas_threads()   # before the engine (numpy/OpenBLAS) loads

from cadence.cadence_renderer import render_cadence
from common.constants import CADENCE_TEMPLATES_PATH
from common.domain import CadenceSpec, EntrySpec, EpisodeSpec, Note
from driver import ComposeResult, compose
from entry.entry_renderer import entry_raw
from planner.entry_material_line import entry_line
from planner.entry_planner_octaves import _degree_octave_midi


def _span_bars(result: ComposeResult) -> list[tuple[int, int, str, object]]:
    """(first_bar, last_bar_exclusive, kind, spec) for every planned span, in bar order."""
    plan = result.plan
    out: list[tuple[int, int, str, object]] = []
    out += [(e.bar, e.bar + e.entry_bars, "entry", e) for e in plan.entries]
    out += [(ep.start_bar, ep.start_bar + ep.bars, "episode", ep) for ep in plan.episodes]
    out += [(c.bar - c.bars + 1, c.bar + 1, "cadence", c) for c in plan.cadences]
    out += [(f.start_bar, f.start_bar + f.bars, "figuration", f) for f in plan.figurations]
    return sorted(out, key=lambda row: row[0])


def _entry_pitches(*, entry: EntrySpec, result: ComposeResult) -> dict[int, tuple[int, int]]:
    """voice -> (first, last) planned pitch of the entry's own line."""
    out: dict[int, tuple[int, int]] = {}
    for voice, octaves in entry.octaves.items():
        degrees, _levels = entry_line(
            pair=result.pair, treatment=entry.treatment, voice_is_lead=voice == entry.lead_voice)
        first: int = _degree_octave_midi(
            degree=degrees[0], octave=octaves[0], key=entry.local_key)
        last: int = _degree_octave_midi(
            degree=degrees[-1], octave=octaves[-1], key=entry.local_key)
        out[voice] = (first, last)
    return out


def _cadence_pitches(*, spec: CadenceSpec, result: ComposeResult) -> dict[int, tuple[int, int]]:
    """voice -> (first, last) planned pitch of the cadence stamp, rendered from the spec."""
    notes: list[Note] = render_cadence(
        spec=spec, metre=result.brief.metre, templates_path=CADENCE_TEMPLATES_PATH,
        harmonic_grid=result.plan.harmonic_grid, scoring=result.scoring)
    out: dict[int, tuple[int, int]] = {}
    for voice in sorted({n.voice for n in notes}):
        line = sorted((n for n in notes if n.voice == voice), key=lambda n: n.onset)
        out[voice] = (line[0].pitch, line[-1].pitch)
    return out


def _raw_pitches(*, entry: EntrySpec, result: ComposeResult) -> dict[int, tuple[int, int]]:
    """voice -> (first, last) pitch of the entry's own R016-truncated raw line (`entry_raw`)."""
    raw = entry_raw(spec=entry, pair=result.pair, bar_length=result.plan.bar_length,
                    scoring=result.scoring)
    return {voice: (line[0][3], line[-1][3]) for voice, line in raw.items() if line}


def _planned(*, kind: str, spec: object, result: ComposeResult,
             how: str) -> dict[int, tuple[int, int]]:
    """The (first, last) pitch the PLAN states for a bordering span, per voice; {} when none."""
    if kind == "entry":
        return (_raw_pitches(entry=spec, result=result) if how == "raw"
                else _entry_pitches(entry=spec, result=result))
    if kind == "cadence":
        return _cadence_pitches(spec=spec, result=result)
    return {}


def _border_note(border: tuple[int, int, str, object]) -> str:
    """What a disagreeing border span is, in the terms that explain a truncated line."""
    lo, hi, kind, spec = border
    if kind != "entry":
        return f"{kind} bars {lo}-{hi - 1}"
    return (f"entry bars {lo}-{hi - 1} {spec.treatment} lead={spec.lead_voice} "
            f"delay={spec.delay} bars={spec.entry_bars} notes={len(spec.octaves[0])}")


def _sounded_last_before(*, notes: list[Note], boundary: Fraction) -> dict[int, int]:
    """Each voice's own last sounded pitch before *boundary* -- `_voice_pitches_before`."""
    out: dict[int, int] = {}
    for voice in sorted({n.voice for n in notes}):
        before = sorted((n for n in notes if n.voice == voice and n.onset < boundary),
                        key=lambda n: n.onset)
        if before:
            out[voice] = before[-1].pitch
    return out


def _sounded_first_within(*, notes: list[Note], start: Fraction, end: Fraction) -> dict[int, int]:
    """Each voice's own first sounded pitch inside [start, end) -- `_voice_pitches_within`."""
    out: dict[int, int] = {}
    for voice in sorted({n.voice for n in notes}):
        inside = sorted((n for n in notes if n.voice == voice and start <= n.onset < end),
                        key=lambda n: n.onset)
        if inside:
            out[voice] = inside[0].pitch
    return out


def _rows(*, genre: str, key: str, seed: int) -> tuple[Counter, list[str]]:
    """The adjacency census and every disagreeing seam for one composed piece."""
    result: ComposeResult = compose({"genre": genre, "home_key": key, "seed": seed},
                                    output_dir=None, trace=False, humanise_profile=None)
    bl: Fraction = result.plan.bar_length
    spans = _span_bars(result)
    exposition = sorted(result.plan.entries, key=lambda e: e.bar)[:result.plan.voice_count]
    tally: Counter = Counter()
    bad: list[str] = []
    for lo, hi, kind, spec in spans:
        if kind == "entry":
            first = _sounded_first_within(notes=result.notes, start=(lo - 1) * bl,
                                          end=(hi - 1) * bl)
            last = _sounded_last_before(notes=result.notes, boundary=(hi - 1) * bl)
            where = "exposition" if spec in exposition else "development"
            for voice, pitches in sorted(_raw_pitches(entry=spec, result=result).items()):
                same = first.get(voice) == pitches[0] and last.get(voice) == pitches[1]
                tally[f"every-entry:{where}:{'agree' if same else 'differ'}"] += 1
                if not same:
                    bad.append(f"  {genre} {key}/{seed} {where} entry bars {lo}-{hi - 1} "
                               f"v{voice}: raw {pitches} sounded "
                               f"({first.get(voice)}, {last.get(voice)})")
        if kind != "episode":
            continue
        for side, bar, want in (("closing", lo, "last"), ("opening", hi, "first")):
            border = [(a, b, k, s) for a, b, k, s in spans
                      if (b == bar if side == "closing" else a == bar) and k != "episode"]
            tally[f"{side}:{border[0][2] if border else 'none'}"] += 1
            if not border:
                continue
            if border[0][2] == "entry" and border[0][3] in exposition:
                tally[f"{side}:exposition-entry"] += 1
            sounded = (_sounded_last_before(notes=result.notes, boundary=(bar - 1) * bl)
                       if side == "closing" else
                       _sounded_first_within(notes=result.notes, start=(border[0][0] - 1) * bl,
                                             end=(border[0][1] - 1) * bl))
            for how in ("line", "raw"):
                planned = _planned(kind=border[0][2], spec=border[0][3], result=result, how=how)
                for voice, pitches in sorted(planned.items()):
                    got: int | None = sounded.get(voice)
                    pitch: int = pitches[1] if want == "last" else pitches[0]
                    ok: str = "agree" if got == pitch else "differ"
                    tally[f"{side}:{border[0][2]}:{how}:{ok}"] += 1
                    if got != pitch:
                        bad.append(f"  {genre} {key}/{seed} ep bars {lo}-{hi - 1} {side} "
                                   f"{border[0][2]}@{bar} v{voice} via {how}: planned {pitch} "
                                   f"sounded {got} [{_border_note(border[0])}]")
    return tally, bad


def main(argv: list[str]) -> int:
    """probe_planned_seam.py <genre> <key>:<seed> [<key>:<seed> ...]"""
    assert len(argv) >= 3, "usage: probe_planned_seam.py <genre> <key>:<seed> [<key>:<seed> ...]"
    genre: str = argv[1]
    total: Counter = Counter()
    for piece in argv[2:]:
        key, _, seed = piece.partition(":")
        assert seed, f"{piece!r} is not <key>:<seed>"
        tally, bad = _rows(genre=genre, key=key, seed=int(seed))
        total.update(tally)
        for line in bad:
            print(line)
    for name, count in sorted(total.items()):
        print(f"{name:40} {count}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
