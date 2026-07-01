"""Test fakes for the service ports (Phase 3, interfaces-doc Kind 3).

The injectable-Protocol impls the isolation tests pass in place of the real
behavioural service boundaries: `FakeFigureSource` (a `FigureSource`),
`FakeGestureVocab` (a `GestureVocab`), and `FakeSubjectSource` /
`RaisingSubjectSource` (a `SubjectSource` and its rejecting counterpart). The
process-edge / shell-adapter fakes (Kind 4: `ScriptedRng`, `BufferNoteWriter`,
`BufferMidiWriter`) live next door in `fakes.py`; the split keeps each module
within the M008 statement cap and mirrors the Kind 3 / Kind 4 boundary.

`common` is infrastructure (A009-exempt), so a fake may reach into a higher layer
for the value types it constructs, exactly as `common.testing.dto_builders` does.
"""
import typing

from common.domain import GeneratedSubjectPair, ResolvedBrief
from common.testing.dto_builders import a_pair
from episode.figure_select import Figure
from subject_generator.gestures import GestureSeed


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


class FakeSubjectSource:
    """A deterministic `SubjectSource` fake: `.generate()` returns a fixed,
    caller-supplied `GeneratedSubjectPair` (defaulting to `a_pair()`) and records
    every call, so a test can prove the model used THIS engine rather than the
    real CP-SAT one -- and inspect the `brief` / `max_attempts` it was driven
    with. `subject_generator.generate.generate` and this fake are interchangeable
    at any `SubjectSource` parameter."""

    def __init__(self, *, pair: GeneratedSubjectPair | None = None) -> None:
        self._pair: GeneratedSubjectPair = pair if pair is not None else a_pair()
        self.calls: list[tuple[ResolvedBrief, int | None]] = []

    def generate(
        self, *, brief: ResolvedBrief, max_attempts: int | None = None,
    ) -> GeneratedSubjectPair:
        self.calls.append((brief, max_attempts))
        return self._pair


class RaisingSubjectSource:
    """A `SubjectSource` fake whose `.generate()` always asserts -- the rejecting
    fixture. A test injects it to prove the model REALLY delegates to the injected
    source (if the model still reached the real engine, this assert would never
    fire). E007: a port whose fake is never exercised proves nothing."""

    def generate(
        self, *, brief: ResolvedBrief, max_attempts: int | None = None,
    ) -> GeneratedSubjectPair:
        assert False, (
            "RaisingSubjectSource.generate must not be called by a test that "
            "injected a passing FakeSubjectSource -- the model reached the "
            "wrong source"
        )
