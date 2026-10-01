"""F2, the opening member conditioned (figure_memory.md sec 2.1 F2), and the reading it shares with F8
(`figure_memory_f2_root`): each statistic shown on a hand-built movement whose answer is known, and each shown
REFUSING what it must refuse (E007) -- a root the bass helped name, a guessed root, a note outside every window,
contrary motion read as parallel, a prior off its population.

No corpus: movements are built from `FmNote`s, windows from `nvoice_chord_window.chord_window`, and `measure` reads a
stub holding exactly the two calls an item makes (`population`, `harmony`).
"""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import figure_memory_f2_bars as fb                    # noqa: E402
import figure_memory_f2_opening as fo                 # noqa: E402
import figure_memory_f2_root as fr                    # noqa: E402
from figure_memory_corpus import FmActuator, FmMovement, FmNote, PopulationRead   # noqa: E402
from nvoice_chord_window import ChordWindow, chord_window                         # noqa: E402
from nvoice_movement_key import MovementKey           # noqa: E402

_KEY = MovementKey("BWV", "999", 1)
_TICKS = 1920                                          # ticks per whole note in these fixtures
_C, _G = 0, 7


def note(actuator: int, offset: float, midi: int, duration: float = 0.125, bar_len: float = 1.0) -> FmNote:
    bar = int(offset // bar_len) + 1
    return FmNote(actuator=actuator, onset_tick=round(offset * _TICKS), offset=offset, bar=bar,
                  in_bar=offset - (bar - 1) * bar_len, midi=midi, duration=duration, duration_doubt=False, gate=duration)


def movement(*actuators: list[FmNote], metre: tuple[int, int] = (4, 4)) -> FmMovement:
    acts = tuple(FmActuator(ordinal=i, notes=tuple(sorted(ns, key=lambda n: (n.onset_tick, n.midi))),
                            double_stops=0, widest=1) for i, ns in enumerate(actuators, start=1))
    return FmMovement(key=_KEY, movement_id=1, metre=metre, bar_len=metre[0] / metre[1],
                      n_bars=max(n.bar for ns in actuators for n in ns), actuators=acts)


def runner_bar(bar: int, pitches: list[int]) -> list[FmNote]:
    """Actuator 1's eighths in `bar` (1-based)."""
    return [note(1, bar - 1 + i / 8, p) for i, p in enumerate(pitches)]


def bass_bar(bar: int, midi: int, at: float = 0.0) -> list[FmNote]:
    return [note(2, bar - 1 + at, midi, duration=1.0 - at)]


def bars(windows: list[tuple[int, str]]) -> tuple[ChordWindow, ...]:
    return tuple(chord_window(float(i), 1.0, root, quality) for i, (root, quality) in enumerate(windows))


_C_BAR = [72, 76, 79, 84, 79, 76, 72, 76]


# ---- the reading F2 and F8 share -----------------------------------------------------------------------------------

def check_the_bass_never_testifies_for_the_root() -> None:
    """The upper voice alone names C; tHarmony says A minor and the bass sounds A. With the bass's A in the profile
    the call would be A (minor7 explains every note), so the bass would name its own root -- the circularity M3
    removed (must-reject)."""
    m = movement(runner_bar(1, _C_BAR), bass_bar(1, 57))
    assert fr.upper_roots(m, bars([(9, "minor")])) == (_C,)
    assert fr.called({0: 3.0, 4: 3.0, 7: 2.0, 9: 1.0}) == 9


def check_a_thin_or_tied_profile_is_withheld_never_guessed() -> None:
    assert fr.called({0: 8.0}) is None                              # reject: one pitch class names no chord
    assert fr.called({0: 1.0, 4: 1.0}) is None                      # reject: C/E ties C major and A minor
    assert fr.called({0: 1.0, 7: 1.0}) == _C
    m = movement(runner_bar(1, [72] * 8), bass_bar(1, 48))
    assert fb.openings(m, bars([(_C, "major")]))[1].member == "withheld"


def check_the_runner_counts_onsets_not_notes_and_its_line_is_the_top() -> None:
    """Actuator 1 strikes 8 notes at 4 onsets, actuator 2 six single notes: the runner is actuator 2 (counting
    notes would pick actuator 1). Its line keeps the highest note per onset."""
    chords = [note(1, i / 4, p) for i in range(4) for p in (48, 55)]
    line = [note(2, i / 6, 72 + i) for i in range(6)] + [note(2, 0.0, 60)]
    m = movement(chords, line)
    assert fr.runner(m).ordinal == 2
    assert [n.midi for n in fr.bar_lines(fr.runner(m))[1]] == [72, 73, 74, 75, 76, 77]
    tie = movement([note(1, 0.25, 60), note(1, 0.5, 62)], [note(2, 0.0, 48), note(2, 0.5, 50)])
    assert fr.runner(tie).ordinal == 2                              # a tie goes to the one sounding first


def check_a_note_no_window_covers_is_counted_never_classed() -> None:
    m = movement(runner_bar(1, _C_BAR) + runner_bar(2, _C_BAR), bass_bar(1, 48) + bass_bar(2, 48))
    ops = fb.openings(m, bars([(_C, "major")]))                     # the window covers bar 1 only
    assert (ops[1].member, ops[2].member, ops[2].chord) == ("root", "no_window", frozenset())


# ---- the opening member, conditioned ----------------------------------------------------------------------------

def check_the_opening_is_read_against_the_member_nearest_the_previous_close() -> None:
    """Bar 1 (C major) closes on E (76); bar 2 is G major. Of G, B and D the member nearest E is D (two semitones;
    G is three, B five), so a D opening hits and a G opening misses (must-reject)."""
    assert fb.nearest(frozenset({7, 11, 2}), note(1, 0.0, 76)) == frozenset({2})
    windows = bars([(_C, "major"), (_G, "major")])
    hit = movement(runner_bar(1, _C_BAR) + runner_bar(2, [74, 79, 83, 86, 83, 79, 74, 79]),
                   bass_bar(1, 48) + bass_bar(2, 43))
    got = fb.bar_counts(hit, windows)
    assert (got["member_root"], got["member_fifth"], got["fifth_perfect"]) == (1, 1, 1)
    assert (got["near_last_n"], got["near_last_hit"], got["after:root:fifth"]) == (1, 1, 1)
    miss = movement(runner_bar(1, _C_BAR) + runner_bar(2, [79, 74, 71, 74, 79, 83, 79, 74]),
                    bass_bar(1, 48) + bass_bar(2, 43))
    lost = fb.bar_counts(miss, windows)
    assert (lost["member_root"], lost["near_last_n"], lost["near_last_hit"], lost["after:root:root"]) == (2, 1, 0, 1)


def check_perfect_to_perfect_counts_only_similar_motion() -> None:
    """Fifth over the bass, then a fifth again: rising together is counted; the same pair in contrary motion is a
    perfect after a perfect but NOT the similar-motion fault (must-reject)."""
    up = movement(runner_bar(1, [67] * 8) + runner_bar(2, [69] * 8), bass_bar(1, 48) + bass_bar(2, 50))
    contrary = movement(runner_bar(1, [67] * 8) + runner_bar(2, [65] * 8), bass_bar(1, 48) + bass_bar(2, 58))
    no_windows: tuple[ChordWindow, ...] = ()
    got, other = fb.bar_counts(up, no_windows), fb.bar_counts(contrary, no_windows)
    assert (got["perfect_prev"], got["perfect_prev_perfect"], got["perfect_prev_perfect_similar"]) == (1, 1, 1)
    assert (other["perfect_prev"], other["perfect_prev_perfect"], other["perfect_prev_perfect_similar"]) == (1, 1, 0)
    assert (got["bass_fifth_or_octave"], got["member_no_window"]) == (2, 2)


def check_a_downbeat_no_other_actuator_strikes_is_skipped_never_classed() -> None:
    m = movement(runner_bar(1, _C_BAR), bass_bar(1, 48, at=0.5))
    got = fb.bar_counts(m, bars([(_C, "major")]))
    assert (got["bass_skipped"], sum(got[f"bass_{k}"] for k in fo.BASS_CLASSES)) == (1, 0)


# ---- the item -----------------------------------------------------------------------------------------------------

class _Stub:
    """Exactly what an item reads off the corpus handle."""

    def __init__(self, m: FmMovement, windows: tuple[ChordWindow, ...]) -> None:
        self.m, self.windows = m, windows

    def population(self, name: str) -> PopulationRead:
        return PopulationRead(name=name, refusing=(), movements=(self.m,), refused=())

    def harmony(self, m: FmMovement) -> tuple[ChordWindow, ...]:
        return self.windows


def _registration(**prior: object) -> dict:
    block = {"source": "fixture", "population": "m1_pilot", "band": None, "as_written": "fixture",
             "opening_over_bass": {"third": 0.29, "sixth": 0.18, "fifth_or_octave": 0.24}}
    return {"populations": {"read": "m1_carry", "prior": "m1_pilot"}, "prior": {**block, **prior}}


def check_a_prior_off_its_population_is_refused() -> None:
    with pytest.raises(AssertionError, match="prior.population"):
        fo.measure(corpus=None, registration=_registration(population="prel2fig"))
    same = _registration()
    same["populations"]["read"] = "m1_pilot"
    with pytest.raises(AssertionError, match="differ from the reading"):
        fo.measure(corpus=None, registration=same)


def check_a_mix_off_the_prior_is_reported_and_never_stops() -> None:
    m = movement(runner_bar(1, [67] * 8) + runner_bar(2, [69] * 8), bass_bar(1, 48) + bass_bar(2, 50))
    result = fo.measure(corpus=_Stub(m, ()), registration=_registration())
    (check,) = result.checks
    assert not check.ok and not check.stop and "fifth_or_octave': 1.0" in check.detail
    pooled = result.artefact["summary"]["m1_carry"]["pooled"]
    assert pooled["opening_over_bass"]["counts"]["fifth_or_octave"] == 2 and len(result.artefact["rows"]) == 2
