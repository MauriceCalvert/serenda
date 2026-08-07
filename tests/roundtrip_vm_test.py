"""Fixtures for the forked LAYER-1 ledger (T5a stage 1, S10.3).

**Every fork ships a surface the OLD predicate fails and the NEW one passes.** That is what
makes the fork a correction rather than a loosening: each fixture below is a CORRECT VM
surface that `roundtrip.py` would have called broken.

Plus the A009 boundary fixture, which is the cheapest thing keeping the analysis harness
independent of the engine.
"""
from __future__ import annotations

import pathlib
import re

import pytest

from analysis.proof import roundtrip as stock
from analysis.proof import roundtrip_vm as vm

_HEADER = "offset,midi,duration,track,bar,beat,pitch\n"
_SOPRANO, _BASS = 0, 1
# The COMPOSING engine: the packages that turn a plan into notes. This list is what
# `check_analysis_imports_no_engine_module` forbids `src/analysis/` to import.
#
# `checker` is DELIBERATELY ABSENT -- a RULED EXEMPTION, not an oversight, and it will look
# like one to anyone who has not read `analysis/proof/corpus_check.py`. Two independent
# grounds, both checked rather than assumed:
#
#   1. The checker is that module's SUBJECT, not a dependency of convenience. Its docstring:
#      "Run the engine's own hard-fault checker over a REAL corpus movement... before asking
#      why the engine does not decide as Bach did, establish that its constraint set PERMITS
#      what Bach did." You cannot measure the engine's constraint set without importing it;
#      removing the import would delete the measurement.
#   2. `src/checker/` is a LEAF -- it imports none of the packages below -- so the import
#      drags in no engine, and the coupling A009 exists to prevent (the harness breaking when
#      the engine moves) is bounded to the one thing under study.
#
# Note this fixture is STRICTER than A009's own text, which groups "renderers, checker" as
# the executor. The exemption is what keeps that strictness honest rather than absolute. No
# checker can decide whether a module is shared judgement or downstream engine, so this is a
# named review gate in the M009/M010 style: adding a package here is a ruling, not an edit.
_ENGINE_PACKAGES = (
    "realizer", "composition_model", "planner", "figuration", "driver",
    "brief", "register", "emission", "device_schedule",
)


def _note_file(tmp_path, bars: dict[int, dict[int, list[int]]]) -> str:
    """Write a raw `.note` from `{bar: {track: [midi, ...]}}`, 16 slots to the bar."""
    lines = [_HEADER]
    for bar in sorted(bars):
        for track, midis in sorted(bars[bar].items()):
            for i, midi in enumerate(midis):
                offset = (bar - 1) + i / 16
                lines.append(f"{offset},{midi},0.0625,{track},{bar},1.0,X\n")
    path = tmp_path / "probe.note"
    path.write_text("".join(lines), encoding="utf-8")
    return str(path)


def _arpeggio(root: int, n: int = 16) -> list[int]:
    """A leaping chord-tone run on `root` -- root, 3rd, 5th, octave, repeating."""
    # Every term is SEMITONES above the root: the triad offsets, and an octave per lap.
    return [
        root + (0, 4, 7, 12)[i % 4]     # lawcheck: L028 one unit throughout -- semitones
        + 12 * (i // 8)
        for i in range(n)
    ]


def _diatonic_fifths_piece() -> dict[int, dict[int, list[int]]]:
    """A DIATONIC descending-fifths cycle, containing the one diminished fifth it must.

    C F B E A D G C. Every step is a fifth DOWN by scale degree, but F -> B is the tritone --
    6 semitones, not 7 -- because the diatonic scale has exactly one diminished fifth. That is
    why the stock `== 7` predicate rejects a correct cycle, and it is the whole of fork 1.
    """
    # C F B E A D G C. F -> B is the TRITONE: (5 - 11) % 12 == 6, the one diminished fifth
    # every diatonic cycle in C major must contain, and the one the stock `== 7` rejects.
    roots = [48, 53, 59, 52, 57, 50, 55, 48]
    bars: dict[int, dict[int, list[int]]] = {}
    for i, r in enumerate(roots, start=1):
        bars[i] = {_SOPRANO: _arpeggio(r + 12), _BASS: [r, r]}
    # the close: V (G) -> i (C), with the raised leading tone B present over the V
    bars[len(roots) - 1] = {_SOPRANO: _arpeggio(55 + 12) + [59], _BASS: [55, 55]}
    bars[len(roots)] = {_SOPRANO: _arpeggio(48 + 12), _BASS: [48, 48]}
    return bars


class CheckFork1RootMotion:
    def check_a_diatonic_cycle_fails_the_stock_strict_fifth(self, tmp_path) -> None:
        """The OLD predicate: `== 7` rejects the diminished fifth every diatonic cycle has."""
        path = _note_file(tmp_path, _diatonic_fifths_piece())
        assert "D.sequence.down" in " ".join(stock.recover(path).broken), (
            "if the stock ledger already passed this, the fork would be unmotivated")

    def check_the_fork_accepts_it(self, tmp_path) -> None:
        """The NEW predicate: {6, 7}."""
        path = _note_file(tmp_path, _diatonic_fifths_piece())
        got = vm.recover(path, scale_bars=None)
        assert not any("D.sequence.down" in e for e in got.broken), got.broken


class CheckFork2ScaleLocation:
    def check_no_scale_span_named_REFUSES_rather_than_testing_the_close(self, tmp_path) -> None:
        """THE S3.1 fixture. The v1 close is a template stamp and emits no stepwise run, so
        the stock check fails a correct surface. The fork must report UNCHECKED -- not pass,
        and not fail."""
        path = _note_file(tmp_path, _diatonic_fifths_piece())
        got = vm.recover(path, scale_bars=None)
        assert any("F.scale" in e for e in got.unchecked), got
        assert not any("F.scale" in e for e in got.broken), (
            "an unchecked element must not also be reported broken")
        assert not got.holds, "a verdict with an unchecked element must never read as green"

    def check_the_stock_ledger_FAILS_the_same_surface(self, tmp_path) -> None:
        path = _note_file(tmp_path, _diatonic_fifths_piece())
        assert any("F.scale" in e for e in stock.recover(path).broken)

    def check_a_named_scale_span_is_scored(self, tmp_path) -> None:
        """Given the bars the realizer actually scaled, the element is CHECKED and holds."""
        bars = _diatonic_fifths_piece()
        bars[2] = {_SOPRANO: [60 + i for i in range(16)], _BASS: [40, 40]}
        path = _note_file(tmp_path, bars)
        got = vm.recover(path, scale_bars=(2,))
        assert not got.unchecked, got.unchecked
        assert not any("F.scale" in e for e in got.broken), got.broken


class CheckFork3VoiceSelection:
    def check_a_carrier_swap_bar_reads_its_root_off_the_LOW_voice(self, tmp_path) -> None:
        """The runner is in track 1 and the holder in track 0 -- inverted from the stock
        assumption. The bass must still be identified by REGISTER."""
        bars = {1: {_SOPRANO: [72, 72], _BASS: _arpeggio(48)}}
        assert vm.bass_track(bars[1]) == _BASS, (
            "track 1 is lower here, so it is the bass however many notes it runs")
        swapped = {0: _arpeggio(48), 1: [72, 72]}
        assert vm.bass_track(swapped) == 0, (
            "after a carrier swap the LOW voice is track 0; a fixed index would read the "
            "root off the running figure")


class CheckFork4MetricConsonance:
    def check_the_stock_predicate_is_near_tautological(self, tmp_path) -> None:
        """The OLD predicate tests the soprano's strong beats against the pcs the SOPRANO
        sounds, so a bar is consonant with itself. This surface is blatantly dissonant
        against its bass and the stock check still passes it."""
        bars = _diatonic_fifths_piece()
        # a soprano whose every note is a tritone above the bass root, self-consistent
        for bar in list(bars)[:2]:
            root = bars[bar][_BASS][0]
            bars[bar][_SOPRANO] = [root + 18] * 16
        path = _note_file(tmp_path, bars)
        assert "R.metricConsonance (strong-beat notes are chord tones)" not in \
            stock.recover(path).broken, (
                "the stock check agrees with itself -- that is the defect being forked")

    def check_the_fork_catches_it_against_the_bass_rooted_chord(self, tmp_path) -> None:
        bars = _diatonic_fifths_piece()
        for bar in list(bars)[:2]:
            root = bars[bar][_BASS][0]
            bars[bar][_SOPRANO] = [root + 18] * 16
        path = _note_file(tmp_path, bars)
        got = vm.recover(path, scale_bars=None)
        assert any("metricConsonance" in e for e in got.broken), got.broken


class CheckRefusalDiscipline:
    def check_a_too_short_piece_REFUSES_rather_than_passing_vacuously(self, tmp_path) -> None:
        path = _note_file(tmp_path, {1: {_SOPRANO: _arpeggio(60), _BASS: [48, 48]}})
        with pytest.raises(AssertionError, match="REFUSING rather than passing"):
            vm.recover(path)

    def check_holds_requires_every_element_CHECKED(self) -> None:
        """S3.1 in one assertion: an unchecked element can never read as green."""
        unchecked = vm.Verdict(recoveries=(
            vm.Recovery("a", True, ""), vm.Recovery("b", True, "", checked=False)))
        assert not unchecked.holds and unchecked.unchecked == ("b",)


class CheckA009Boundary:
    def check_analysis_imports_no_engine_module(self) -> None:
        """The cheapest thing keeping the harness independent of the engine, and the reason
        `prescribe.py` cannot hold `ResolvedPlan`: A009 is enforced by import DIRECTION.

        `note_reader.py` states the rule in its own words -- importing an engine parser
        "would make the UPSTREAM harness depend on downstream engine code, which A009 exists
        to prevent". This fixture is what stops that eroding one convenient import at a time.
        """
        pattern = re.compile(
            rf"^\s*(?:from|import)\s+({'|'.join(_ENGINE_PACKAGES)})\b", re.M)
        offenders: list[str] = []
        for path in pathlib.Path("src/analysis").rglob("*.py"):
            for match in pattern.finditer(path.read_text(encoding="utf-8", errors="ignore")):
                offenders.append(f"{path.as_posix()}: imports {match.group(1)}")
        assert not offenders, (
            "src/analysis/ must import no engine package (A009). Offenders:\n  "
            + "\n  ".join(offenders)
            + "\nIf a plan or a role must reach the harness, it crosses as DATA -- a "
              "serialised sidecar -- exactly as #0292's provenance stamp does.")
