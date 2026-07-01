"""Test fakes for the shell/service ports (Phase 2).

The injectable-Protocol impls the isolation tests pass in place of the real
process-edge effects: `ScriptedRng` (an `RngSource` returning a fixed draw
sequence). More fakes (`BufferNoteWriter`, `BufferMidiWriter`,
`IdentityHumaniser`) join this module as their ports land. `common` is
infrastructure (A009-exempt), so a fake may reach into a higher layer for the
value types it constructs, exactly as `common.testing.service_builders` does.
"""
import typing
from fractions import Fraction
from pathlib import Path

import mido

from episode.figure_select import Figure
from exordium.exordium_writer import _build_mid
from humanisation.target import RenderTarget, VoiceCurves
from mix.resolve import MixPlan
from subject_generator.gestures import GestureSeed
from subject_generator.subject_writer import _bar_length, _Event, _midi_name

_T = typing.TypeVar("_T")


class ScriptedRng:
    """A deterministic `RngSource` fake: each method pops the next value from a
    scripted queue, so a planner stage is testable without seed arithmetic.
    `random.Random` and this fake are interchangeable at any `RngSource`
    parameter. Over-drawing a queue asserts -- a test that draws more than it
    scripted is a bug, not a silent default (L021: no degrading fallback)."""

    def __init__(
        self,
        *,
        ints: typing.Sequence[int] = (),
        ranges: typing.Sequence[int] = (),
        choices: typing.Sequence[int] = (),
    ) -> None:
        # `choices` holds the INDEX to return from the passed sequence.
        self._ints: list[int] = list(ints)
        self._ranges: list[int] = list(ranges)
        self._choice_idx: list[int] = list(choices)
        self.shuffles: int = 0

    def randint(self, a: int, b: int) -> int:
        assert self._ints, "ScriptedRng.randint over-drawn -- script more ints"
        v: int = self._ints.pop(0)
        assert a <= v <= b, f"scripted randint {v} outside [{a}, {b}]"
        return v

    def randrange(self, stop: int) -> int:
        assert self._ranges, "ScriptedRng.randrange over-drawn -- script more ranges"
        v: int = self._ranges.pop(0)
        assert 0 <= v < stop, f"scripted randrange {v} outside [0, {stop})"
        return v

    def choice(self, seq: typing.Sequence[_T]) -> _T:
        assert self._choice_idx, "ScriptedRng.choice over-drawn -- script more choices"
        i: int = self._choice_idx.pop(0)
        assert 0 <= i < len(seq), f"scripted choice index {i} outside seq len {len(seq)}"
        return seq[i]

    def shuffle(self, x: list[_T]) -> None:
        # A deterministic, observable no-op: reverse in place, and count the
        # call so a test can assert the shuffle happened.
        self.shuffles += 1
        x.reverse()


class BufferNoteWriter:
    """An in-memory `NoteWriter` fake: captures the serialised `.note` text
    instead of writing to disk, so a pipeline test can run
    `compose(..., note_writer=buf)` with no disk I/O and assert on the captured
    text. `written` records each call as (path, text); `last_text` is the
    single-write convenience.

    The serialisation is reimplemented here ON PURPOSE, so the fake is an
    INDEPENDENT oracle: a contract test asserts the real `_write_note` output
    equals this capture, which would be tautological if the fake delegated to
    it. If a future edit drifts `_write_note`'s format, real != buffer and the
    contract test fails loudly."""

    def __init__(self) -> None:
        self.written: list[tuple[Path, str]] = []

    def write_note(
        self, events: list[_Event], metre: tuple[int, int], path: Path,
    ) -> None:
        bar: Fraction = _bar_length(metre=metre)
        beat_dur: Fraction = Fraction(1, metre[1])
        rows: list[_Event] = sorted(events, key=lambda e: (e.onset, -e.pitch))
        lines: list[str] = ["offset,midi,duration,track,bar,beat,pitch"]
        for ev in rows:
            bar_num: int = int(ev.onset / bar) + 1
            beat_in_bar: float = float((ev.onset % bar) / beat_dur) + 1.0
            lines.append(
                f"{float(ev.onset):.4f},{ev.pitch},{float(ev.duration):.4f},"
                f"{ev.channel},{bar_num},{beat_in_bar:.2f},{_midi_name(midi=ev.pitch)}"
            )
        self.written.append((path, "\n".join(lines)))

    @property
    def last_text(self) -> str:
        assert self.written, "BufferNoteWriter.write_note was never called"
        return self.written[-1][1]


class BufferMidiWriter:
    """An in-memory `MidiWriter` fake: builds the SAME `mido.MidiFile` the real
    writer would emit (via `_build_mid`, the byte-neutral builder) and captures
    it, so a pipeline test can run `compose(..., mid_writer=buf)` with no disk
    I/O and assert on the MIDI STRUCTURE (tracks, program_change, note_on/off,
    CC). The `.note` engraving is a separate `NoteWriter` sink, untouched."""

    def __init__(self) -> None:
        self.files: list[mido.MidiFile] = []
        self.written_paths: list[Path] = []

    def write_mid(
        self,
        events: list[_Event],
        metre: tuple[int, int],
        home_key: str,
        path: Path,
        tempo_bpm: int,
        programs: dict[int, int] | None = None,
        target: RenderTarget | None = None,
        curves: dict[int, VoiceCurves] | None = None,
        mix: MixPlan | None = None,
    ) -> None:
        self.files.append(_build_mid(
            events=events, metre=metre, home_key=home_key, tempo_bpm=tempo_bpm,
            programs=programs, target=target, curves=curves, mix=mix,
        ))
        self.written_paths.append(path)

    @property
    def last(self) -> mido.MidiFile:
        assert self.files, "BufferMidiWriter.write_mid was never called"
        return self.files[-1]


class FakeFigureSource:
    """An in-memory `FigureSource` fake: returns hand-built melodic/bass figure
    tables instead of reading `data/figuration/*.yaml`, so a selection test can
    run `figure_targets_for_voice(..., figures=FakeFigureSource(melodic={...}))`
    on a small KNOWN figure set and assert the code drew from IT (not the real
    on-disk vocabulary). Tables are keyed by figure span (`Figure.delta`), like
    the real `load_*` returns. A missing table defaults to empty -- an empty
    table simply yields no figures for that voice, which the reject test relies
    on to prove the injected source (not the module cache) is the table source.
    `melodic_calls`/`bass_calls` record consultations so a test can assert the
    port was reached."""

    def __init__(
        self,
        *,
        melodic: dict[int, tuple[Figure, ...]] | None = None,
        bass: dict[int, tuple[Figure, ...]] | None = None,
    ) -> None:
        self._melodic: dict[int, tuple[Figure, ...]] = (
            dict(melodic) if melodic is not None else {}
        )
        self._bass: dict[int, tuple[Figure, ...]] = (
            dict(bass) if bass is not None else {}
        )
        self.melodic_calls: int = 0
        self.bass_calls: int = 0

    def melodic_figures(self) -> dict[int, tuple[Figure, ...]]:
        self.melodic_calls += 1
        return self._melodic

    def bass_figures(self) -> dict[int, tuple[Figure, ...]]:
        self.bass_calls += 1
        return self._bass


class FakeGestureVocab:
    """An in-memory `GestureVocab` fake: returns a hand-built seed pool instead
    of reading the mined `gestures/vocab/*.yaml` and populating the module-global
    `_pool_cache`, so a `choose_head` test runs with a known small table and no
    disk I/O. `head_seeds` ignores *composers* (the fake is the whole vocabulary)
    and records each requested key in `requested` so a test can assert the port
    was actually consulted. An empty pool is a test bug, not a silent default:
    constructing with no seeds asserts (L021 -- the real `choose_head` asserts on
    an empty pool, and the fake must not mask it)."""

    def __init__(self, *, seeds: typing.Sequence[GestureSeed]) -> None:
        assert seeds, (
            "FakeGestureVocab needs a non-empty seed pool -- an empty pool is a "
            "bug, not a fallback (L021)"
        )
        self._seeds: list[GestureSeed] = list(seeds)
        self.requested: list[tuple[str, ...]] = []

    def head_seeds(self, composers: tuple[str, ...]) -> list[GestureSeed]:
        self.requested.append(composers)
        return list(self._seeds)
