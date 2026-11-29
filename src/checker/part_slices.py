"""The parts census's TIME BASE in src: each voice read by its TOP, and one slice table under every voice.

The two part kinds (`part_fusion`, `part_collision`; docs/Tier3_Design/nvoice_parts.md S5.3-S5.4) use the census's
definitions, so they read the census's clock (docs/Tier4_Specs/nvoice_parts_census.md S2), mirrored here because src
never imports tools (`tools/research/nvoice_parts_piece.build_piece`, `tools/research/nvoice_voice_bar.sounding`):

- A voice's notes are grouped by onset, chords intact; each note sounds from its onset to min(onset + its length,
  the voice's next attack). The length is the note's duration here; the corpus calibration hands in the census
  `Stream`'s own end (a chord's longest gate, floored), so the two ends agree.
- The attacks of EVERY voice, plus the bar lines, cut the piece into SLICES; a slice never crosses a bar line.
- In each slice a voice sounds the highest still-sounding note of its latest attack at the slice start, or is
  silent. Coverage, both-sounding time and a held unison's length are sums of slice weights.

This is NOT the simultaneous-pair walk of the other pair kinds (`piece_checker_applicator.for_simultaneous_pairs`),
which cuts at one pair's own attacks and measures exact onset + duration: a third voice's attack cuts a slice here,
as it does in the census, and a pair's verdict can depend on it.
"""
from bisect import bisect_right
from dataclasses import dataclass
from fractions import Fraction

from common.domain import Note


@dataclass(frozen=True)
class TopLine:
    """One voice as the census reads it: its attacks in time order, the highest and the lowest pitch struck at each,
    and every note struck there as (pitch, sounding end)."""
    onsets: tuple[Fraction, ...]
    tops: tuple[int, ...]
    lows: tuple[int, ...]
    struck: tuple[tuple[tuple[int, Fraction], ...], ...]

    def at(self, t: Fraction) -> int:
        """The index of the attack at exactly *t* (-1: the voice does not attack at *t*)."""
        i = bisect_right(self.onsets, t) - 1
        return i if i >= 0 and self.onsets[i] == t else -1

    def sounding(self, t: Fraction) -> tuple[int, ...]:
        """The pitches of the latest attack at or before *t* that still sound at *t* (none: the voice is silent)."""
        i = bisect_right(self.onsets, t) - 1
        return () if i < 0 else tuple(p for p, end in self.struck[i] if end > t)


@dataclass(frozen=True)
class SliceTable:
    """Every voice's top line and the slices under them; `pitch[k]` is aligned with `voices`."""
    bar_lines: tuple[Fraction, ...]
    voices: tuple[int, ...]
    lines: tuple[TopLine, ...]
    starts: tuple[Fraction, ...]
    weights: tuple[Fraction, ...]
    bars: tuple[int, ...]
    pitch: tuple[tuple[int | None, ...], ...]

    def line(self, voice: int) -> TopLine:
        """The top line of *voice*."""
        assert voice in self.voices, f"the slice table holds voices {self.voices}, not {voice}"
        return self.lines[self.voices.index(voice)]

    def top(self, k: int, voice: int) -> int | None:
        """What *voice* sounds in slice *k*, or None."""
        return self.pitch[k][self.voices.index(voice)]


def _top_line(notes: list[Note]) -> TopLine:
    """One voice's notes as its TOP line. The census reads a part by the HIGHEST pitch it sounds (NPC S2), so a
    chord's upper members are the line here; `theory.voice_line.voice_lines` keeps a chord's LOWEST member, the
    head the vertical checks read, and the two readings differ on every double-stop (the duetto's Device D)."""
    groups: dict[Fraction, list[Note]] = {}
    for n in notes:
        groups.setdefault(n.onset, []).append(n)
    onsets = tuple(sorted(groups))
    nexts = onsets[1:] + (None,)
    struck = tuple(tuple(sorted((n.pitch, n.onset + n.duration if nxt is None else min(n.onset + n.duration, nxt))
                                for n in groups[t])) for t, nxt in zip(onsets, nexts))
    return TopLine(onsets=onsets, tops=tuple(max(p for p, _ in s) for s in struck),
                   lows=tuple(min(p for p, _ in s) for s in struck), struck=struck)


def slice_table(*, notes: list[Note], bar_lines: tuple[Fraction, ...]) -> SliceTable:
    """The slice table of *notes* (every voice, chords intact) on *bar_lines* (each bar's start, then the end)."""
    assert len(bar_lines) >= 2 and all(a < b for a, b in zip(bar_lines, bar_lines[1:])), (
        f"slice_table: bar lines must be at least one bar, strictly ascending; got {bar_lines[:4]}...")
    assert notes and all(bar_lines[0] <= n.onset < bar_lines[-1] for n in notes), (
        f"slice_table: every onset must lie in [{bar_lines[0]}, {bar_lines[-1]}); extend the bar lines to the bar "
        f"holding the last onset")
    by_voice: dict[int, list[Note]] = {}
    for n in notes:
        by_voice.setdefault(n.voice, []).append(n)
    voices = tuple(sorted(by_voice))
    lines = tuple(_top_line(by_voice[v]) for v in voices)
    starts = tuple(sorted({t for line in lines for t in line.onsets} | set(bar_lines[:-1])))
    weights = tuple(b - a for a, b in zip(starts, starts[1:] + (bar_lines[-1],)))
    pitch = tuple(tuple(max(line.sounding(t), default=None) for line in lines) for t in starts)
    return SliceTable(bar_lines=bar_lines, voices=voices, lines=lines, starts=starts, weights=weights,
                      bars=tuple(bisect_right(bar_lines, t) - 1 for t in starts), pitch=pitch)
