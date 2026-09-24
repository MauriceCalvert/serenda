"""The register plan's trace table -- planned and realized (register_authority_specs.md S4.6).

Two flat sections the driver emits through the tracer. The PLANNED table (per bar per voice
`planned(target, lo, hi) | TACET`, the events, the regime tag) is read from the script via its
`window` accessor (so `RegisterScript.window` has a production caller, S4.8). The REALIZED
columns (median sounding MIDI per bar per voice -- per chord window on a split bar the plan scripts
later windows for, S1.0 C24 -- + delta from the planned target) are stamped
after the driver's `all_notes.sort` -- diagnostics only, never a seat input (design S12 risk 1),
the drift-within-window observable the axes-tension curve never had. `trace_realized_register` is
called by `driver_pipeline._gate_and_score` on the final stream (wired 2026-09-15, S13.5); a plan
carrying no register script (no artefact for the genre, or the canon path) traces nothing. Line
builders return lists
(testable, tracer-free); the `trace_*` wrappers push them through `tracer.trace_register` (the
persistent buffer that survives tree mode, S4.6) -- and so do the ladder's own R4 rung lines.
"""
from collections.abc import Sequence
from fractions import Fraction
from statistics import median

from common.domain import HarmonicGrid, Note
from common.domain_register import BarWindow, RegisterFrame, RegisterScript, event_bar
from register.chord_window import bar_windows


def register_plan_lines(*, script: RegisterScript, frame: RegisterFrame, bar_length: Fraction,
                        violations: tuple[str, ...], regime: str,
                        floor_exception: str | None = None) -> list[str]:
    homes = " ".join(f"v{v}={frame.home[v].centre:.1f}+/-{frame.home[v].half_width}"
                     for v in sorted(frame.home))
    apex = " ".join(f"v{v}={frame.apex.midi_by_voice[v]}" for v in sorted(frame.apex.midi_by_voice))
    # S9.1: a floor-exempted hull (an under-HULL_MIN_POPULATION slice drawn under an operator
    # ruling, e.g. the 15 two-part inventions) STAMPS the ruling into the trace, so a review can
    # see the exemption was in play. Appended only when present -- a full-population draw's line is
    # byte-unchanged.
    exemption = f" | floor_exception {floor_exception}" if floor_exception is not None else ""
    lines = [f"R1 Register frame [{regime}]: home {homes} | apex {apex} @bars "
             f"{frame.apex.bar_lo}-{frame.apex.bar_hi} | shape {dict(frame.shape)} | "
             f"gather {dict(frame.gather.target_by_voice)} | events {len(script.events)} | "
             f"final refusals {len(violations)}{exemption}"]
    bars = max((len(w) for w in script.bars.values()), default=0)
    for bar in range(1, bars + 1):
        cells = []
        for voice in sorted(script.bars):
            window = script.window(voice=voice, bar=bar, bar_length=bar_length,
                                    onset=(bar - 1) * bar_length)
            cells.append(f"v{voice}=" + (f"({window.target},{window.lo},{window.hi})"
                                         if window is not None else "TACET"))
        lines.append(f"R2 Register bar {bar}: " + " ".join(cells))
    return lines


def realized_register_lines(*, script: RegisterScript, notes: Sequence[Note], bar_length: Fraction,
                            grid: HarmonicGrid) -> list[str]:
    """R3: each bar's median sounding MIDI per voice and its delta from the planned target. A bar the plan
    scripts LATER windows for (a split bar's principal, S1.0 C12) is read per chord window against each
    window's own target -- `bar B wW` -- since its pooled median against the first window's target reports
    drift that is only the second chord's seat (S1.0 C24)."""
    by_cell: dict[tuple[int, int], list[Note]] = {}
    for note in notes:
        by_cell.setdefault((event_bar(onset=note.onset, bar_length=bar_length), note.voice), []).append(note)
    lines: list[str] = []
    for (bar, voice), cell in sorted(by_cell.items()):
        if (voice, bar, 1) in script.later:
            lines.extend(_window_lines(script=script, cell=cell, bar=bar, voice=voice, bar_length=bar_length,
                                       grid=grid))
            continue
        windows = script.bars.get(voice, ())
        planned = windows[bar - 1].target if 1 <= bar <= len(windows) and windows[bar - 1] else None
        lines.append(_r3(label=f"bar {bar}", voice=voice, pitches=[n.pitch for n in cell], planned=planned))
    return lines


def _window_lines(*, script: RegisterScript, cell: list[Note], bar: int, voice: int, bar_length: Fraction,
                  grid: HarmonicGrid) -> list[str]:
    """A split bar's R3 lines, one per chord window that sounds, each against its own planned window."""
    windows = bar_windows(bar=bar, bar_length=bar_length, grid=grid)
    scripted: list[int] = sorted(w for v, b, w in script.later if (v, b) == (voice, bar))
    assert scripted == list(range(1, len(windows))), (
        f"bar {bar} has {len(windows)} chord windows but voice {voice}'s plan scripts later windows {scripted}: "
        f"the script's windows are the grid's (register_later_windows)")
    assert all(any(win.win_start <= n.onset < win.win_end for win in windows) for n in cell), (
        f"bar {bar}: voice {voice} sounds outside every chord window of the grid -- the grid covers every bar "
        f"contiguously, so a note in a gap is a grid fault")
    out: list[str] = []
    for w, win in enumerate(windows):
        pitches: list[int] = [n.pitch for n in cell if win.win_start <= n.onset < win.win_end]
        # w=0 of a scripted split bar is never TACET (RegisterScript refuses a later window on one), and
        # window() refuses an unscripted w >= 1, so every window here carries a target
        planned: BarWindow | None = script.window(voice=voice, bar=bar, bar_length=bar_length,
                                                  onset=win.win_start, w=w)
        assert planned is not None, f"bar {bar} window {w} of voice {voice} is TACET under a scripted split"
        if pitches:
            out.append(_r3(label=f"bar {bar} w{w}", voice=voice, pitches=pitches, planned=planned.target))
    return out


def _r3(*, label: str, voice: int, pitches: list[int], planned: int | None) -> str:
    sounded: int = round(median(pitches))
    delta: str = "" if planned is None else f" delta {sounded - planned:+d}"
    return f"R3 Realized {label} v{voice}: median {sounded}{delta}"


def trace_register_plan(*, script: RegisterScript, frame: RegisterFrame, bar_length: Fraction,
                        violations: tuple[str, ...], regime: str, tracer,
                        floor_exception: str | None = None) -> None:
    tracer.trace_register(register_plan_lines(
        script=script, frame=frame, bar_length=bar_length, violations=violations, regime=regime,
        floor_exception=floor_exception))


def trace_realized_register(*, script: RegisterScript | None, notes, bar_length: Fraction,
                            grid: HarmonicGrid, tracer) -> None:
    """Stamp the R3 realized rows for a plan's register script; a plan without one traces nothing."""
    if script is None:
        return
    tracer.trace_register(realized_register_lines(
        script=script, notes=notes, bar_length=bar_length, grid=grid))
