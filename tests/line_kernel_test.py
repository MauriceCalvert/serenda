"""The line-plan kernel's contract, G and the per-layer ordinal (docs/Tier3_Design/figure_memory.md S4.1,
S4.2, S4.3, S4.5), on SYNTHETIC adapters -- no spun family, which is the point: the kernel is part-agnostic.

- G is the first candidate in the family's order that the family's veto passes, under G's own state, the
  state resetting at the span's first window and threading window to window; no clean candidate refuses,
  naming `second_voice v{p} bar {b} onset {t}`.
- The ordinal is lexicographic in time; a duplicate (parent, rank) is refused.
- Protection keys compare key by key, never lexicographically, and a key outside the closed set is refused.
- The kernel imports no `realizer.spun_*`, no `composition_model`, no FigurationSpec (S4.5), statically and
  transitively; the checker refuses fixtures that do. (FigurationSpec's MODULE does load transitively,
  through the checker's own `common.domain` facade, so the FigurationSpec ban is on the kernel's source.)

`Synth` is the shared synthetic adapter (tests/line_kernel_solve_test.py reuses it): positions ARE MIDI
pitches, a window lists each onset's candidates in the family's order, the state is the previous pick.
`heard` hands L the layers as the fixtures' surface sounds them (A.0 R33).
"""
import ast
import importlib.util
import os
import subprocess
import sys
from collections.abc import Callable, Hashable, Sequence
from dataclasses import dataclass, replace
from fractions import Fraction
from pathlib import Path

import pytest

from planner.line_kernel import Layer, greedy_line, ordinals
from planner.line_kernel_types import Mark, Place, Spelling, no_worse, spelling_neutral

Q: Fraction = Fraction(1, 4)


@dataclass(frozen=True)
class SynthWindow:
    """One synthetic chord window: its bar and index, its part, its onsets, its end, per onset the
    candidates in the family's order, and the pitch classes the fixture's speller raises in it -- X(s), none
    unless given (`heard` hands it to every layer as its `Spelling`)."""
    bar: int
    w: int
    part: int
    times: tuple[Fraction, ...]
    end: Fraction
    cands: tuple[tuple[int, ...], ...]
    quality: frozenset[int] = frozenset()
    seventh: int | None = None
    raised: frozenset[int] = frozenset()


def heard(layers: Sequence[Layer]) -> tuple[Layer, ...]:
    """The layers as the fixtures' surface SOUNDS them (A.0 R33): a layer whose fixture set no `sounds` sounds its
    natural pitch, as a note the slot does not raise (or whose raise another voice suppresses) does; and one whose
    fixture set no `spelling` reads its window's X(s), with no neighbour the speller could move (A.0 R33b)."""
    return tuple(replace(
        lay, sounds=lay.midi if lay.sounds is None else lay.sounds,
        spelling=lay.spelling if lay.spelling is not None else Spelling(
            raised=lay.window.raised if isinstance(lay.window, SynthWindow) else frozenset(),
            follows_raisable=False, raised_next=None)) for lay in layers)


@dataclass(frozen=True)
class SynthOnset:
    window: SynthWindow
    j: int


def _no_free(onset: SynthOnset, pos: int) -> tuple[Mark, ...]:
    return ()


def _no_edge(onset: SynthOnset, state: Hashable, pos: int) -> tuple[Mark, ...]:
    return ()


class Synth:
    """A synthetic line family. `vetoes` holds (bar, j, pos) that G's veto refuses; `free` and `edge`
    state the protection keys (none unless given); `starts` records every `start` call's state."""

    def __init__(self, *, vetoes: frozenset[tuple[int, int, int]] = frozenset(),
                 free: Callable[[SynthOnset, int], tuple[Mark, ...]] = _no_free,
                 edge: Callable[[SynthOnset, Hashable, int], tuple[Mark, ...]] = _no_edge) -> None:
        self.vetoes = vetoes
        self.free = free
        self.edge = edge
        self.starts: list[Hashable | None] = []

    def onsets(self, *, window: SynthWindow) -> tuple[Fraction, ...]:
        return window.times

    def onset(self, *, window: SynthWindow, j: int, onsets: tuple[Fraction, ...]) -> SynthOnset:
        assert onsets == window.times
        return SynthOnset(window=window, j=j)

    def place(self, *, onset: SynthOnset) -> Place:
        win = onset.window
        end = win.times[onset.j + 1] if onset.j + 1 < len(win.times) else win.end
        return Place(part=win.part, bar=win.bar, onset=win.times[onset.j], end=end, window=(win.bar, win.w),
                     quality=win.quality, seventh=win.seventh)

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

    def free_marks(self, *, onset: SynthOnset, pos: int) -> tuple[Mark, ...]:
        return self.free(onset, pos)

    def edge_marks(self, *, onset: SynthOnset, state: Hashable, pos: int) -> tuple[Mark, ...]:
        return self.edge(onset, state, pos)

    def vetoed(self, *, onset: SynthOnset, picks: tuple[tuple[SynthOnset, int], ...], pos: int) -> bool:
        return (onset.window.bar, onset.j, pos) in self.vetoes


def window(*, bar: int, part: int, start: Fraction, cands: tuple[tuple[int, ...], ...], w: int = 0,
           step: Fraction = Q, quality: frozenset[int] = frozenset(), seventh: int | None = None,
           raised: frozenset[int] = frozenset()) -> SynthWindow:
    """A window of len(cands) onsets *step* apart from *start*."""
    times = tuple(start + i * step for i in range(len(cands)))
    return SynthWindow(bar=bar, w=w, part=part, times=times, end=start + len(cands) * step, cands=cands,
                       quality=quality, seventh=seventh, raised=raised)


# ---- G ------------------------------------------------------------------------------------------------

def check_g_takes_the_first_unvetoed_candidate_in_the_family_order() -> None:
    synth = Synth(vetoes=frozenset({(1, 0, 60), (1, 1, 64), (1, 1, 62)}))
    layers = greedy_line(adapter=synth, windows=[window(bar=1, part=1, start=Fraction(0),
                                                       cands=((60, 62, 64), (64, 62, 65, 60)))])
    assert [(layer.pick, layer.rank) for layer in layers] == [(62, 1), (65, 2)]
    assert [layer.midi for layer in layers] == [62, 65]


def check_g_unvetoed_takes_the_family_first_choice() -> None:
    layers = greedy_line(adapter=Synth(), windows=[window(bar=1, part=1, start=Fraction(0),
                                                          cands=((60, 62), (64, 62)))])
    assert [(layer.pick, layer.rank) for layer in layers] == [(60, 0), (64, 0)]


def check_g_resets_at_the_span_start_and_threads_window_to_window() -> None:
    synth = Synth()
    layers = greedy_line(adapter=synth, windows=[
        window(bar=1, part=1, start=Fraction(0), cands=((60,), (62,))),
        window(bar=2, part=1, start=Fraction(1), cands=((64,),))])
    assert synth.starts == [None, ("prev", 62)]
    assert [layer.resets for layer in layers] == [True, False, False]
    assert layers[2].state == ("prev", 62)


def check_g_refuses_where_every_candidate_is_vetoed_naming_the_onset() -> None:
    synth = Synth(vetoes=frozenset({(3, 1, 60), (3, 1, 62)}))
    with pytest.raises(AssertionError, match=r"second_voice v1 bar 3 onset 9/4"):
        greedy_line(adapter=synth, windows=[window(bar=3, part=1, start=Fraction(2), cands=((60,), (60, 62)))])


def check_g_refuses_a_window_with_no_onset() -> None:
    empty = SynthWindow(bar=1, w=0, part=1, times=(), end=Fraction(1), cands=())
    with pytest.raises(AssertionError, match="no onset"):
        greedy_line(adapter=Synth(), windows=[empty])


# ---- the ordinal and the keys -----------------------------------------------------------------------------

def check_ordinals_are_lexicographic_in_parent_then_rank() -> None:
    assert ordinals([(1, 0), (0, 3), (0, 1), (2, 0)]) == (2, 1, 0, 3)


def check_ordinals_refuse_two_nodes_with_one_parent_and_rank() -> None:
    with pytest.raises(AssertionError, match="one node"):
        ordinals([(0, 1), (0, 1)])


def check_keys_compare_key_by_key_never_lexicographically() -> None:
    ref = (Mark(name="prefix", level=1, form=0), Mark(name="prefix", level=1, form=0))
    better_then_worse = (Mark(name="prefix", level=0, form=0), Mark(name="prefix", level=2, form=0))
    assert not no_worse(mine=better_then_worse, ref=ref)
    assert no_worse(mine=(Mark(name="prefix", level=0, form=0), Mark(name="prefix", level=1, form=0)), ref=ref)


def check_an_equal_level_must_keep_the_form() -> None:
    g = (Mark(name="attack", level=1, form=1),)          # G's minor second
    assert not no_worse(mine=(Mark(name="attack", level=1, form=11),), ref=g)    # a major seventh: refused
    assert no_worse(mine=(Mark(name="attack", level=1, form=1),), ref=g)
    assert no_worse(mine=(Mark(name="attack", level=0, form=0),), ref=g)         # consonant: cleaner


def check_keys_of_another_row_are_refused() -> None:
    with pytest.raises(AssertionError, match="not one row"):
        no_worse(mine=(Mark(name="lane", level=0, form=0),), ref=(Mark(name="attack", level=0, form=0),))


def check_a_key_outside_the_closed_set_is_refused() -> None:
    with pytest.raises(AssertionError, match="not one of the kernel's protections"):
        Mark(name="tier", level=0, form=0)


def check_a_place_must_be_an_onset_with_pitch_classes() -> None:
    with pytest.raises(AssertionError, match="is no onset"):
        Place(part=1, bar=1, onset=Q, end=Q, window=(1, 0), quality=frozenset(), seventh=None)
    with pytest.raises(AssertionError, match="not pitch classes"):
        Place(part=1, bar=1, onset=Fraction(0), end=Q, window=(1, 0), quality=frozenset({12}), seventh=None)
    with pytest.raises(AssertionError, match="not pitch classes"):
        Place(part=1, bar=1, onset=Fraction(0), end=Q, window=(1, 0), quality=frozenset(), seventh=-1)
    with pytest.raises(AssertionError, match="not pitch classes"):
        Spelling(raised=frozenset({-1}), follows_raisable=False, raised_next=None)


# Nothing the speller can move: A.0 R33b's four clauses, each refused alone below.
_FREE: Spelling = Spelling(raised=frozenset(), follows_raisable=False, raised_next=None)


def check_spelling_neutral_admits_a_departure_the_speller_cannot_move() -> None:
    assert spelling_neutral(spelling=_FREE, g=60, midi=62)
    # A semitone or a third below a raised next note is no augmented second: admitted.
    assert spelling_neutral(spelling=replace(_FREE, raised_next=55), g=54, midi=52)


def check_spelling_neutral_refuses_a_candidate_on_a_pitch_class_x_holds() -> None:
    """Must-reject, clause 1: A (pc 9) in any octave, where X(s) holds A."""
    x = replace(_FREE, raised=frozenset({9}))
    assert [spelling_neutral(spelling=x, g=60, midi=m) for m in (57, 69, 71)] == [False, False, True]


def check_spelling_neutral_refuses_leaving_g_s_note_on_a_pitch_class_x_holds() -> None:
    """Must-reject, clause 2: G's A (pc 9) where X(s) holds A, whatever the candidate."""
    assert not spelling_neutral(spelling=replace(_FREE, raised=frozenset({9})), g=57, midi=60)


def check_spelling_neutral_refuses_a_departure_after_a_raisable_note() -> None:
    """Must-reject, clause 3: the previous note in the span lies on a pitch class its slot raises."""
    assert not spelling_neutral(spelling=replace(_FREE, follows_raisable=True), g=60, midi=62)


def check_spelling_neutral_refuses_a_whole_tone_below_a_raised_next_note() -> None:
    """Must-reject, clause 4: the next note sounds raised (G3 -> G#3), and the candidate F3, or G's own F3, sits a
    whole tone below it -- the augmented second pass 2 and the reverts read."""
    after = replace(_FREE, raised_next=55)
    assert not spelling_neutral(spelling=after, g=52, midi=53)
    assert not spelling_neutral(spelling=after, g=53, midi=52)


def check_a_layer_holds_g_and_its_state_unspelled() -> None:
    layers = greedy_line(adapter=Synth(), windows=[window(bar=1, part=1, start=Fraction(0), cands=((60,),))])
    assert isinstance(layers[0], Layer) and layers[0].state == ("prev", None) and not layers[0].held
    assert layers[0].sounds is None and heard(layers)[0].sounds == 60
    assert layers[0].spelling is None and heard(layers)[0].spelling == _FREE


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
    assert len(paths) >= 2, f"the kernel modules are missing: {paths}"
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
