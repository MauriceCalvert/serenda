"""The register plan's PRESENCE rule (prelude_voices.md S4.5 "Script and presence"; S10 S1.4): the planned
texture's seats are the authority for R/C/H/T, and the script agrees with them bar by bar -- the runner is never
scripted (its figure keeps its own trajectory), and a non-runner is None in the script exactly where its seat is T.

Read per figuration span, over the texture `planner.texture_plan` stamps on it (L021), at each bar's FIRST window
(`RegisterScript.bars`, w=0). The first window decides the later ones: a later window on a TACET bar cannot exist
(`RegisterScript` refuses one, common/domain_register.py), so a voice silent at w=0 is silent through the bar. The
role is read as `role == SEAT_ROLE_TACET`, never off the material, so the T seat's material is no concern here.

A fault is a `PresenceFault` -- the seat (voice, bar) it names and why -- so a reader takes the seat off the fault,
never out of its text.

Stated once for `register_driver_step.run_register_plan`, which asserts it right after the solve since S1.4 B3 (where
a T seat's walk stopped being scripted: `register_script_costs_spans.figuration_bars` builds it as voiceless tacet nodes),
and for the S1.4 dark reporter (`tools/nvoice_s1_4_plan.py`), which read HEAD's faults -- one per T walk bar, the
walk S1.4 voids -- before any src did, and refuses to run now that B3 has landed.
"""
from collections.abc import Sequence
from dataclasses import dataclass

from common.constants_texture import SEAT_CLASS_RUNNER, SEAT_ROLE_TACET
from common.domain import FigurationSpec
from common.domain_register import RegisterScript
from common.domain_span_texture import SpanTexture


@dataclass(frozen=True)
class PresenceFault:
    """One seat the script contradicts: its voice, its bar, and why."""
    voice: int
    bar: int
    why: str

    def text(self) -> str:
        """The fault as the assert names it, e.g. `v1 bar 3: seat T is scripted -- ...`."""
        return f"v{self.voice} bar {self.bar}: {self.why}"


def presence_faults(*, script: RegisterScript, figurations: Sequence[FigurationSpec]) -> tuple[PresenceFault, ...]:
    """Every seat the script contradicts, over every bar of every figuration span (span, bar, then seat order);
    () when the script keeps the texture's presence."""
    faults: list[PresenceFault] = []
    for fg in figurations:
        assert fg.texture is not None, (
            f"register plan presence: the span at bar {fg.start_bar} carries no planned texture -- planner.texture_plan "
            f"stamps every span of a spun-path Form before the register plan (L021)")
        seated = [seat.part for seat in fg.texture.seats]
        for bar in range(fg.start_bar, fg.start_bar + fg.bars):
            assert all(voice in script.bars and 1 <= bar <= len(script.bars[voice]) for voice in seated), (
                f"register plan presence: the span at bar {fg.start_bar} seats voices {seated} at bar {bar}, outside "
                f"the script ({dict((voice, len(windows)) for voice, windows in script.bars.items())} bars per "
                f"voice) -- the script covers every seated voice over the whole piece")
            faults += _bar_faults(script=script, texture=fg.texture, bar=bar)
    return tuple(faults)


def _bar_faults(*, script: RegisterScript, texture: SpanTexture, bar: int) -> list[PresenceFault]:
    """One bar: the runner scripted; a non-runner scripted on a T seat, or None (read as T) on a sounding one."""
    runner = ([PresenceFault(voice=texture.runner, bar=bar,
                             why="the runner is scripted -- its figure keeps its own trajectory")]
              if script.bars[texture.runner][bar - 1] is not None else [])
    return runner + [
        PresenceFault(voice=seat.part, bar=bar,
                      why=(f"seat {seat.role} is scripted -- a tacet seat is None in the script" if scripted
                           else f"seat {seat.role} sounds but is None in the script (= T)"))
        for seat in texture.seats if seat.klass != SEAT_CLASS_RUNNER
        for scripted in (script.bars[seat.part][bar - 1] is not None,)
        if scripted == (seat.role == SEAT_ROLE_TACET)]


def assert_presence(*, script: RegisterScript, figurations: Sequence[FigurationSpec]) -> None:
    """The presence rule as a hard assert (L021): the solved script keeps every seat the texture plans."""
    faults = presence_faults(script=script, figurations=figurations)
    assert not faults, (
        f"register plan presence (prelude_voices.md S4.5 'Script and presence', S1.4): "
        f"{[fault.text() for fault in faults]} -- the texture seats are the authority for R/C/H/T; fix the span "
        f"builders (the walk's planner.register_script_costs_spans, a secondary's planner.register_secondary_nodes), "
        f"never the script")
