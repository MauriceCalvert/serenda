"""Write a multi-movement WORK's joined files (docs/Tier3_Design/toccata.md S6o.1): the capriccio, then its fugue, one
work played straight through, from the movements as each composed (`assembly.suite_composer`), joined in order by
`assembly.section_join`. Split out of `tools/capriccio_fugue.py` at the M008 gate.

- the `.note` and the `.mid`: the sections on one grid, the `.mid` with each section's tempo;
- the `.human.mid`: ONE tempo, each later section's ticks rescaled to its own speed (REAPER reads one tempo, S6o.1's
  F1), the one that is rendered;
- the `.formation`: the work's FORMATION line; the `.trace`: the movements' traces in order.
"""
from fractions import Fraction
from pathlib import Path

import mido

from annotation.formation_line import PREFIX
from assembly.section_join import join_midi, join_notes, join_performances
from driver import ComposeResult

_BAR: Fraction = Fraction(1)               # a 4/4 bar in whole notes (every capriccio movement composes in 4/4)
_BEATS: int = 4                            # quarter notes a 4/4 bar


def _bars(note_text: str) -> int:
    return max(int(row.split(",")[4]) for row in note_text.splitlines()[1:])


def _formation(results: list[ComposeResult], *, starts: list[int], last_bar: int) -> str:
    """The work's FORMATION line (Bob's score information, `tools/bob_sheet.py`): the movements' one line where they
    share it, else each movement's own line with its bars -- a woven fugue's four players are not the capriccio's one
    player, and a read told one player for every bar grades the fugue's crossings and stretches as one hand's."""
    lines: list[str] = []
    for r in results:
        sidecar: list[str] = r.note_path.with_suffix(".formation").read_text(encoding="utf-8").splitlines()
        assert len(sidecar) == 1 and sidecar[0].startswith(PREFIX), (
            f"{r.note_path.with_suffix('.formation')}: not a FORMATION sidecar (one line starting {PREFIX!r}), got "
            f"{sidecar!r}; the driver writes it beside every composed .note")
        lines.append(sidecar[0])
    if len(set(lines)) == 1:
        return lines[0]
    ends: list[int] = [s - 1 for s in starts[1:]] + [last_bar]
    return PREFIX + "; ".join(f"bars {s}-{e}: {line[len(PREFIX):]}" for s, e, line in zip(starts, ends, lines))


def _padded(mid: mido.MidiFile, *, tracks: int) -> mido.MidiFile:
    """*mid* with empty tracks appended up to *tracks*: a three-part fugue (`capriccio_work`, toccata.md S6aa)
    joins a four-part capriccio on its own first tracks, the fourth silent through it."""
    assert len(mid.tracks) <= tracks, f"a later movement has {len(mid.tracks)} tracks, more than the work's {tracks}"
    for _ in range(tracks - len(mid.tracks)):
        mid.tracks.append(mido.MidiTrack())
    return mid


def join_work(results: list[ComposeResult], *, work: Path, gap_seconds: float | None = None) -> list[int]:
    """Write the joined work's files as ``<work>.*`` (module docstring), the movements in order; each movement's
    first bar. A later movement of the ONE-tempo `.human.mid` enters after the joined movements' last event (a slower
    or faster movement before it was rescaled, so the grid's bar count no longer measures its ticks)."""
    for r in results:
        assert r.note_path and r.mid_path and r.human_mid_path and r.trace_path, "a movement wrote no files"
    note: str = results[0].note_path.read_text(encoding="ascii")
    grid, human = mido.MidiFile(results[0].mid_path), mido.MidiFile(results[0].human_mid_path)
    trace: str = results[0].trace_path.read_text(encoding="utf-8")
    starts: list[int] = [1]
    length = Fraction(0)
    performances = [human]
    for k, r in enumerate(results[1:], start=1):
        previous = results[k - 1]
        length += previous.plan.total_bars * Fraction(*previous.brief.metre)
        bars: int = _bars(note)
        starts.append(bars + 1)
        note = join_notes(note, r.note_path.read_text(encoding="ascii"), bars=bars, bar_length=_BAR, offset=length)
        ticks = round(length * _BEATS * grid.ticks_per_beat)
        grid = join_midi(grid, _padded(mido.MidiFile(r.mid_path), tracks=len(grid.tracks)), ticks=ticks, one_tempo=False)
        performances.append(_padded(mido.MidiFile(r.human_mid_path), tracks=len(human.tracks)))
        if gap_seconds is None:
            human = join_midi(human, performances[-1], one_tempo=True, ticks=ticks if k == 1 else 0)
        trace += (f"\n\n==== movement {k + 1}, from bar {bars + 1} ({r.trace_path.stem}; its bars count from 1) ===="
                  f"\n\n" + r.trace_path.read_text(encoding="utf-8"))
    work.with_suffix(".note").write_text(note, encoding="ascii")
    grid.save(f"{work}.mid")
    if gap_seconds is not None:
        human = join_performances(performances, gap_seconds=gap_seconds)
    human.save(f"{work}.human.mid")
    work.with_suffix(".formation").write_text(_formation(results, starts=starts, last_bar=_bars(note)) + "\n",
                                               encoding="utf-8")
    work.with_suffix(".trace").write_text(trace, encoding="utf-8")
    return starts
