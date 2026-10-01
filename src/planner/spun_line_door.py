"""The LINE-PLAN DOOR's stamp and completeness (docs/Tier3_Design/figure_memory.md S3.5), stated once for both fills:
fill 1 (the runner, `planner.spun_runner_plan`) and fill 2 (the principal, `planner.spun_lines`).

`stamp_door` puts the one read-only door on every span's carrier, `GaitVariant.line_plan` -- pedal spans included,
because the carrier is piece-wide; no pedal span reads it (the `lanes` precedent, `planner.register_lanes`).
`spun_windows` is a class's completeness domain: every sounding seat of that class (a T seat has no window) of every
spun span, at every (bar, w) of `bar_windows` on the final grid, with the class and role its `SeatRole` gives.
`assert_filled` refuses (L030) a door whose windows of that class are not exactly that domain -- a missing or extra
window, a class or role off the seat, bounds off the grid -- or that gives one part two shifts in one bar.
"""
from dataclasses import replace
from fractions import Fraction
from types import MappingProxyType

from common.constants_figuration import SPUN_FIGURE_FAMILIES
from common.constants_texture import SEAT_ROLE_TACET
from common.domain import FigurationSpec, HarmonicGrid
from common.domain_line_plan import LinePlanDoor
from register.chord_window import bar_windows
from register.span_frame import texture_of

# One window of the domain: (class, role, win_start, win_end).
Slot = tuple[str, str, Fraction, Fraction]


def stamp_door(*, figurations: list[FigurationSpec], door: LinePlanDoor) -> list[FigurationSpec]:
    """*figurations* with *door*, read-only, on every span's carrier."""
    assert all(fg.gait_variant is not None for fg in figurations), (
        "a span reached the line plan with no gait_variant: stamp_figure_register runs first in build_spans")
    frozen = MappingProxyType({part: MappingProxyType(dict(windows)) for part, windows in door.items()})
    return [replace(fg, gait_variant=replace(fg.gait_variant, line_plan=frozen)) for fg in figurations]


def spun_windows(*, figurations: list[FigurationSpec], klass: str, harmonic_grid: HarmonicGrid,
                 bar_length: Fraction) -> dict[int, dict[tuple[int, int], Slot]]:
    """part -> (bar, w) -> the window *klass* must fill there."""
    out: dict[int, dict[tuple[int, int], Slot]] = {}
    for fg in (fg for fg in figurations if fg.figure_family in SPUN_FIGURE_FAMILIES):
        for seat in (s for s in texture_of(spec=fg).seats if s.klass == klass and s.role != SEAT_ROLE_TACET):
            out.setdefault(seat.part, {}).update(
                ((bar, w), (seat.klass, seat.role, win.win_start, win.win_end))
                for bar in range(fg.start_bar, fg.start_bar + fg.bars)
                for w, win in enumerate(bar_windows(bar=bar, bar_length=bar_length, grid=harmonic_grid)))
    return out


def assert_filled(*, door: LinePlanDoor, figurations: list[FigurationSpec], klass: str, harmonic_grid: HarmonicGrid,
                  bar_length: Fraction) -> None:
    """Refuse *door* unless its *klass* windows are exactly `spun_windows` and every (part, bar) holds one shift."""
    want = spun_windows(figurations=figurations, klass=klass, harmonic_grid=harmonic_grid, bar_length=bar_length)
    have: dict[int, dict[tuple[int, int], Slot]] = {part: {
        key: (w.klass, w.role, w.win_start, w.win_end) for key, w in windows.items() if w.klass == klass}
        for part, windows in door.items()}
    for part in sorted(set(want) | set(have)):
        wanted, held = want.get(part, {}), have.get(part, {})
        assert set(wanted) == set(held), (
            f"line plan v{part}: {klass} windows missing {sorted(set(wanted) - set(held))}, extra "
            f"{sorted(set(held) - set(wanted))} (the spans' seats of that class and the final grid's windows)")
        off = {key: (held[key], wanted[key]) for key in sorted(wanted) if held[key] != wanted[key]}
        assert not off, f"line plan v{part}: {klass} windows (held, the seat and grid's) disagree: {off}"
    shifts: dict[tuple[int, int], set[int]] = {}
    for part, windows in door.items():
        for (bar, _w), window in windows.items():
            shifts.setdefault((part, bar), set()).update([window.runner.shift] if window.runner else [])
    split = {key: sorted(found) for key, found in shifts.items() if len(found) > 1}
    assert not split, f"line plan: a bar's runner windows hold one octave shift, (part, bar) -> shifts {split}"
