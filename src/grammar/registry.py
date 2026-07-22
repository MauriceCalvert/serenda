"""The engine-owned figure registry (analysis_harness.md move E, S7.2).

The shared grammar engine dispatches a bar-program step by figure name over this
registry (A001: a dict lookup, no if-chain). A genre figure package REGISTERS its
figures here at import (the entry-point pattern, like `composition_model.MODELS`) --
the direction is inverted from the old hard-wired table: the engine owns the
registry, the genre fills it, and shared code never imports a genre.

The two generic wrapper factories live here (a plain one-bar figure, and the
variant-parameterised one); a genre's own special adapters (e.g. a multi-bar
cascade) stay in the genre package.
"""

from typing import Callable

from common.domain import Note
from grammar.emit import Frame

Figure = Callable[..., int]

_REGISTRY: dict[str, Figure] = {}


def register(*, name: str, figure: Figure) -> None:
    """Bind a figure name in the engine registry. A duplicate name is a wiring
    bug (two figures claiming one script token), not data, so it throws."""
    assert name not in _REGISTRY, (
        f"figure {name!r} already registered; each grammar figure name must be "
        f"unique across the engine registry"
    )
    _REGISTRY[name] = figure


def figure_for(name: str) -> Figure:
    """The registered figure for a name; throws naming the registered set."""
    figure: Figure | None = _REGISTRY.get(name)
    assert figure is not None, (
        f"unknown figure {name!r}; registered: {sorted(_REGISTRY)}"
    )
    return figure


def known_figures() -> frozenset[str]:
    """The registered figure names (the bar-program validator's legal set)."""
    return frozenset(_REGISTRY)


def bar_figure(fn: Callable[..., None]) -> Figure:
    """A plain one-bar figure: script args pass through as keywords."""
    def run(notes: list[Note], *, frame: Frame, cursor: int, args: dict) -> int:
        fn(notes, frame=frame, bar_index=cursor, **args)
        return 1
    return run


def variant_figure(fn: Callable[..., None]) -> Figure:
    """A one-bar figure whose `variant` = drawn cell_variant + variant_offset."""
    def run(notes: list[Note], *, frame: Frame, cursor: int, args: dict) -> int:
        rest: dict = {k: v for k, v in args.items() if k != "variant_offset"}
        fn(notes, frame=frame, bar_index=cursor,
           variant=frame.seg.params.cell_variant + args.get("variant_offset", 0),
           **rest)
        return 1
    return run
