"""The register plan's trace table -- planned and realized (register_authority_specs.md S4.6).

Two flat sections the driver emits through the tracer. The PLANNED table (per bar per voice
`planned(target, lo, hi) | TACET`, the events, the regime tag) is read from the script via its
`window` accessor (so `RegisterScript.window` has a production caller, S4.8). The REALIZED
columns (median sounding MIDI per bar per voice + delta from the planned target) are stamped
after the driver's `all_notes.sort` -- diagnostics only, never a seat input (design S12 risk 1),
the drift-within-window observable the axes-tension curve never had. `trace_realized_register` is
called by `driver_pipeline._gate_and_score` on the final stream (wired 2026-09-15, S13.5); a plan
carrying no register script (no artefact for the genre, or the canon path) traces nothing. Line
builders return lists
(testable, tracer-free); the `trace_*` wrappers push them through `tracer.trace_register` (the
persistent buffer that survives tree mode, S4.6) -- and so do the ladder's own R4 rung lines.
"""
from fractions import Fraction
from statistics import median

from common.domain_register import RegisterFrame, RegisterScript, event_bar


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


def realized_register_lines(*, script: RegisterScript, notes, bar_length: Fraction) -> list[str]:
    by_cell: dict[tuple[int, int], list[int]] = {}
    for note in notes:
        by_cell.setdefault((event_bar(onset=note.onset, bar_length=bar_length), note.voice),
                           []).append(note.pitch)
    lines: list[str] = []
    for (bar, voice), pitches in sorted(by_cell.items()):
        windows = script.bars.get(voice, ())
        planned = windows[bar - 1].target if 1 <= bar <= len(windows) and windows[bar - 1] else None
        sounded = round(median(pitches))
        delta = "" if planned is None else f" delta {sounded - planned:+d}"
        lines.append(f"R3 Realized bar {bar} v{voice}: median {sounded}{delta}")
    return lines


def trace_register_plan(*, script: RegisterScript, frame: RegisterFrame, bar_length: Fraction,
                        violations: tuple[str, ...], regime: str, tracer,
                        floor_exception: str | None = None) -> None:
    tracer.trace_register(register_plan_lines(
        script=script, frame=frame, bar_length=bar_length, violations=violations, regime=regime,
        floor_exception=floor_exception))


def trace_realized_register(*, script: RegisterScript | None, notes, bar_length: Fraction,
                            tracer) -> None:
    """Stamp the R3 realized rows for a plan's register script; a plan without one traces nothing."""
    if script is None:
        return
    tracer.trace_register(realized_register_lines(
        script=script, notes=notes, bar_length=bar_length))
