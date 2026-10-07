"""The line-plan kernel's contract and G (docs/Tier3_Design/figure_memory.md S4.1, S4.2, S4.5), on SYNTHETIC
adapters -- no spun family, which is the point: the kernel is part-agnostic.

- G is the first candidate in the family's order that the family's veto passes, under G's own state, the
  state resetting at the span's first window and threading window to window; no clean candidate refuses,
  naming `second_voice v{p} bar {b} onset {t}`.
- The kernel imports no `realizer.spun_*`, no `composition_model`, no FigurationSpec (S4.5), statically and
  transitively; the checker refuses fixtures that do. (FigurationSpec's MODULE does load transitively,
  through the checker's own `common.domain` facade, so the FigurationSpec ban is on the kernel's source.)

`Synth` is the synthetic adapter: positions ARE MIDI pitches, a window lists each onset's candidates in the family's
order, the state is the previous pick.
"""
import ast
import importlib.util
import os
import subprocess
import sys
from collections.abc import Hashable
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

import pytest

from planner.line_kernel import Layer, greedy_line
from planner.line_kernel_types import Place

Q: Fraction = Fraction(1, 4)


@dataclass(frozen=True)
class SynthWindow:
    """One synthetic chord window: its bar and index, its part, its onsets, its end, and per onset the candidates in
    the family's order."""
    bar: int
    w: int
    part: int
    times: tuple[Fraction, ...]
    end: Fraction
    cands: tuple[tuple[int, ...], ...]



@dataclass(frozen=True)
class SynthOnset:
    window: SynthWindow
    j: int



class Synth:
    """A synthetic line family. `vetoes` holds (bar, j, pos) that G's veto refuses, `faults` those that write a
    warning kind (ranked last, never refused); `starts` records every `start` call's state."""

    def __init__(self, *, vetoes: frozenset[tuple[int, int, int]] = frozenset(),
                 faults: frozenset[tuple[int, int, int]] = frozenset()) -> None:
        self.vetoes = vetoes
        self.faults = faults
        self.starts: list[Hashable | None] = []

    def onsets(self, *, window: SynthWindow) -> tuple[Fraction, ...]:
        return window.times

    def onset(self, *, window: SynthWindow, j: int, onsets: tuple[Fraction, ...]) -> SynthOnset:
        assert onsets == window.times
        return SynthOnset(window=window, j=j)

    def place(self, *, onset: SynthOnset) -> Place:
        win = onset.window
        end = win.times[onset.j + 1] if onset.j + 1 < len(win.times) else win.end
        return Place(part=win.part, bar=win.bar, onset=win.times[onset.j], end=end, window=(win.bar, win.w))

    def candidates(self, *, onset: SynthOnset) -> tuple[int, ...]:
        return onset.window.cands[onset.j]

    def midi(self, *, onset: SynthOnset, pos: int) -> int:
        return pos

    def ordered(self, *, onset: SynthOnset, state: Hashable) -> tuple[int, ...]:
        return onset.window.cands[onset.j]

    def start(self, *, window: SynthWindow, state: Hashable | None) -> Hashable:
        self.starts.append(state)
        return ("prev", None if state is None else state[1])

    def advance(self, *, state: Hashable, onset: SynthOnset, pos: int) -> Hashable:
        return ("prev", pos)

    def vetoed(self, *, onset: SynthOnset, picks: tuple[tuple[SynthOnset, int], ...], pos: int) -> bool:
        return (onset.window.bar, onset.j, pos) in self.vetoes

    def faulted(self, *, onset: SynthOnset, picks: tuple[tuple[SynthOnset, int], ...], pos: int) -> bool:
        return (onset.window.bar, onset.j, pos) in self.faults


def window(*, bar: int, part: int, start: Fraction, cands: tuple[tuple[int, ...], ...], w: int = 0,
           step: Fraction = Q) -> SynthWindow:
    """A window of len(cands) onsets *step* apart from *start*."""
    times = tuple(start + i * step for i in range(len(cands)))
    return SynthWindow(bar=bar, w=w, part=part, times=times, end=start + len(cands) * step, cands=cands)


# ---- G ------------------------------------------------------------------------------------------------

def check_g_takes_the_first_unvetoed_candidate_in_the_family_order() -> None:
    synth = Synth(vetoes=frozenset({(1, 0, 60), (1, 1, 64), (1, 1, 62)}))
    layers = greedy_line(adapter=synth, windows=[window(bar=1, part=1, start=Fraction(0),
                                                       cands=((60, 62, 64), (64, 62, 65, 60)))])
    assert [layer.pick for layer in layers] == [62, 65]
    assert [layer.midi for layer in layers] == [62, 65]


def check_g_unvetoed_takes_the_family_first_choice() -> None:
    layers = greedy_line(adapter=Synth(), windows=[window(bar=1, part=1, start=Fraction(0),
                                                          cands=((60, 62), (64, 62)))])
    assert [layer.pick for layer in layers] == [60, 64]


def check_g_resets_at_the_span_start_and_threads_window_to_window() -> None:
    synth = Synth()
    layers = greedy_line(adapter=synth, windows=[
        window(bar=1, part=1, start=Fraction(0), cands=((60,), (62,))),
        window(bar=2, part=1, start=Fraction(1), cands=((64,),))])
    assert synth.starts == [None, ("prev", 62)]
    assert layers[2].state == ("prev", 62)


def check_g_ranks_a_fault_last_and_never_refuses_on_it() -> None:
    """Out of the rut (2026-10-07): a warning kind is a cost. Must reject a fault refused (every candidate faulted
    takes the first unvetoed), and a fault taken ahead of a clean candidate."""
    synth = Synth(faults=frozenset({(1, 0, 60), (1, 1, 64), (1, 1, 62), (1, 1, 65)}), vetoes=frozenset({(1, 1, 60)}))
    layers = greedy_line(adapter=synth, windows=[window(bar=1, part=1, start=Fraction(0),
                                                       cands=((60, 62), (60, 64, 62, 65)))])
    assert [layer.pick for layer in layers] == [62, 64]


def check_g_refuses_where_every_candidate_is_vetoed_naming_the_onset() -> None:
    synth = Synth(vetoes=frozenset({(3, 1, 60), (3, 1, 62)}))
    with pytest.raises(AssertionError, match=r"second_voice v1 bar 3 onset 9/4"):
        greedy_line(adapter=synth, windows=[window(bar=3, part=1, start=Fraction(2), cands=((60,), (60, 62)))])


def check_g_refuses_a_window_with_no_onset() -> None:
    empty = SynthWindow(bar=1, w=0, part=1, times=(), end=Fraction(1), cands=())
    with pytest.raises(AssertionError, match="no onset"):
        greedy_line(adapter=Synth(), windows=[empty])


# ---- the place and the layer ------------------------------------------------------------------------------

def check_a_place_must_be_an_onset() -> None:
    with pytest.raises(AssertionError, match="is no onset"):
        Place(part=1, bar=1, onset=Q, end=Q, window=(1, 0))


def check_a_layer_holds_g_and_its_state() -> None:
    layers = greedy_line(adapter=Synth(), windows=[window(bar=1, part=1, start=Fraction(0), cands=((60,),))])
    assert isinstance(layers[0], Layer) and layers[0].state == ("prev", None) and layers[0].midi == 60


# ---- the import ban (FM S4.5) ------------------------------------------------------------------------------

def _banned(source: str) -> list[str]:
    """What a kernel source must not import: a `realizer.spun_*` module, a `composition_model` module, or
    the FigurationSpec name (imported or referenced)."""
    tree = ast.parse(source)
    modules: list[str] = []
    names: list[str] = [node.id for node in ast.walk(tree) if isinstance(node, ast.Name)]
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            modules.extend(alias.name for alias in node.names)
        if isinstance(node, ast.ImportFrom):
            modules.extend([node.module or ""] + [f"{node.module}.{alias.name}" for alias in node.names])
            names.extend(alias.name for alias in node.names)
    return ([m for m in modules if m.startswith("realizer.spun") or m.split(".")[0] == "composition_model"]
            + [n for n in names if n == "FigurationSpec"])


def _kernel_sources() -> list[Path]:
    spec = importlib.util.find_spec("planner")
    assert spec is not None and spec.submodule_search_locations
    paths = sorted(Path(next(iter(spec.submodule_search_locations))).glob("line_kernel*.py"))
    assert len(paths) == 2, f"the kernel is line_kernel.py and line_kernel_types.py: {paths}"
    return paths


@pytest.mark.parametrize("source", [
    "from realizer.spun_peer import _ranked_peer_positions",
    "import realizer.spun_vertical as sv",
    "from realizer import spun_support",
    "import composition_model.device_schedule_model",
    "from composition_model.prelude_arch import build_spans",
    "from common.domain import FigurationSpec",
    "def plan(spec: 'X') -> None:\n    return FigurationSpec(spec)",
])
def check_the_import_ban_rejects(source: str) -> None:
    assert _banned(source), f"the ban let through: {source!r}"


@pytest.mark.parametrize("source", [
    "from checker.piece_checker_parallels import is_parallel_perfect_pair",
    "from realizer.seam_carry import SeamCarry",
    '"""It takes no FigurationSpec."""',
])
def check_the_import_ban_admits(source: str) -> None:
    assert not _banned(source)


def check_the_kernel_imports_no_spun_module() -> None:
    for path in _kernel_sources():
        assert not _banned(path.read_text(encoding="utf-8")), f"{path.name} imports {_banned(path.read_text())}"


def check_the_kernel_loads_no_spun_module_transitively(tmp_path: Path) -> None:
    modules = ", ".join(f"planner.{path.stem}" for path in _kernel_sources())
    probe = (f"import sys; import {modules}; print(sorted(m for m in sys.modules "
             f"if m.startswith('realizer.spun') or m.split('.')[0] == 'composition_model'))")
    env = {key: value for key, value in os.environ.items() if key != "PYTHONPATH"}
    done = subprocess.run([sys.executable, "-c", probe], cwd=str(tmp_path), env=env, capture_output=True,
                          text=True)
    assert done.returncode == 0, done.stderr
    assert done.stdout.strip() == "[]", f"the kernel loads {done.stdout.strip()}"
