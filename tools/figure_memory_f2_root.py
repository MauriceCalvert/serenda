"""figure_memory_f2_root -- the runner, its bar lines, and the NON-CIRCULAR root of a chord window (F2, F8).

Figure memory M1.0 (figure_memory.md sec 2.1) reads two things per movement that F2 and F8 share, so they live
once here (A007) and F8 imports them:

  * the RUNNER, `corpus_carry_probe.py:89`: the actuator with the most DISTINCT onsets in the movement, pinned for
    the whole movement; a tie goes to the actuator sounding first (the probe's dict order). Its bar LINE is its
    highest note per distinct onset, in onset order (the probe's L_b, `:92-98`). Onsets are grouped at
    ONSET_DECIMALS of a whole note, the S0 probes' grouping;
  * the root of a tHarmony window called WITHOUT the bass (M3, `planner_authority_measurements.md:1286-1305`,
    `mine_register_m3._upper_root`): a count-weighted pitch-class profile of every note struck inside the window by
    every actuator but the bass, handed to `interpret_chords.call_root`, and WITHHELD when that profile holds fewer
    than two pitch classes or the best root does not beat its rival by M3's margin. "The bass never testifies for
    itself": tHarmony's own root is derived from all notes, the bass included. The bass is the actuator with the
    lowest MEDIAN pitch (M3's role rule, `mine_register_common.two_voice`), extended to N actuators; `tActuator.ordinal`
    is MIDI order, never register. A member is M3's own classifier (`mine_register_harmony.chord_member`): the called
    root with the window's tHarmony quality, exactly as M3 reads it.

Every function is pure over an `FmMovement` and its windows, so the M1.1 reporter calls the same code on ours.
"""
from __future__ import annotations

import bisect
from collections import defaultdict
from statistics import median
from typing import Callable, Mapping, Sequence

from corpus.tools.canonical.interpret_chords import call_root

from figure_memory_corpus import FmActuator, FmMovement, FmNote
from figure_memory_f1_units import runner_of
from mine_register_m3 import _ROOT_MARGIN as ROOT_MARGIN   # M3's frozen confidence margin: one home
from nvoice_chord_window import ChordWindow
from nvoice_settings import EPS, ONSET_DECIMALS, PITCH_CLASSES

MIN_PROFILE_PCS = 2    # M3 withholds a window whose upper profile names fewer pitch classes (mine_register_m3.py:54)


def onset_key(note: FmNote) -> float:
    return round(note.offset, ONSET_DECIMALS)


def runner(m: FmMovement) -> FmActuator:
    """The running actuator (module docstring): F1's `runner_of`, the one home of the rule (L017)."""
    ordinal = runner_of(m)
    return next(a for a in m.actuators if a.ordinal == ordinal)


def bass(m: FmMovement) -> FmActuator:
    """The actuator with the lowest median pitch; a tie goes to the lower MIDI ordinal (stated, never register)."""
    return min(m.actuators, key=lambda a: (median(n.midi for n in a.notes), a.ordinal))


def bar_lines(actuator: FmActuator) -> dict[int, tuple[FmNote, ...]]:
    """Per bar, the actuator's line: its highest note per distinct onset, in onset order (the probe's L_b)."""
    tops: dict[int, dict[float, FmNote]] = defaultdict(dict)
    for n in actuator.notes:
        held = tops[n.bar].get(onset_key(n))
        tops[n.bar][onset_key(n)] = n if held is None or n.midi > held.midi else held
    return {bar: tuple(per[k] for k in sorted(per)) for bar, per in sorted(tops.items())}


def locator(windows: Sequence[ChordWindow]) -> Callable[[float], int | None]:
    """offset -> the index of the tHarmony window holding it, or None where no window covers it."""
    starts = [w.onset for w in windows]
    assert starts == sorted(starts), "tHarmony windows must come in onset order (nvoice_chord_window reads them so)"

    def at(offset: float) -> int | None:
        i = bisect.bisect_right(starts, offset + EPS) - 1
        return i if i >= 0 and offset < windows[i].end - EPS else None
    return at


def called(profile: Mapping[int, float]) -> int | None:
    """M3's confident root for one profile, or None (withheld)."""
    if len(profile) < MIN_PROFILE_PCS:
        return None
    call = call_root(profile)
    confident = call is not None and call.score > 0.0 and call.score - call.rival > ROOT_MARGIN
    return call.root_pc if confident else None


def upper_roots(m: FmMovement, windows: Sequence[ChordWindow]) -> tuple[int | None, ...]:
    """Every window's root called from every actuator but the bass (module docstring); None where withheld."""
    low, at = bass(m).ordinal, locator(windows)
    profiles: list[dict[int, float]] = [defaultdict(float) for _ in windows]
    for n in m.notes:
        i = at(n.offset) if n.actuator != low else None
        if i is not None:
            profiles[i][n.midi % PITCH_CLASSES] += 1.0
    return tuple(called(p) for p in profiles)
