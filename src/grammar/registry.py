"""The engine-owned verb registry (analysis_harness.md move E, S7.2).

The shared grammar engine dispatches a bar-program step by verb name over this
registry (A001: a dict lookup, no if-chain). A genre verb package REGISTERS its
verbs here at import (the entry-point pattern, like `composition_model.MODELS`) --
the direction is inverted from the old hard-wired table: the engine owns the
registry, the genre fills it, and shared code never imports a genre.

The two generic wrapper factories live here (a plain one-bar verb, and the
variant-parameterised one); a genre's own special adapters (e.g. a multi-bar
cascade) stay in the genre package.
"""

from typing import Callable

from common.domain import Note
from grammar.emit import Frame

Verb = Callable[..., int]

_REGISTRY: dict[str, Verb] = {}


def register(*, name: str, verb: Verb) -> None:
    """Bind a verb name in the engine registry. A duplicate name is a wiring
    bug (two verbs claiming one script token), not data, so it throws."""
    assert name not in _REGISTRY, (
        f"verb {name!r} already registered; each grammar verb name must be "
        f"unique across the engine registry"
    )
    _REGISTRY[name] = verb


def verb_for(name: str) -> Verb:
    """The registered verb for a name; throws naming the registered set."""
    verb: Verb | None = _REGISTRY.get(name)
    assert verb is not None, (
        f"unknown verb {name!r}; registered: {sorted(_REGISTRY)}"
    )
    return verb


def known_verbs() -> frozenset[str]:
    """The registered verb names (the bar-program validator's legal set)."""
    return frozenset(_REGISTRY)


def bar_verb(fn: Callable[..., None]) -> Verb:
    """A plain one-bar verb: script args pass through as keywords."""
    def run(notes: list[Note], *, frame: Frame, cursor: int, args: dict) -> int:
        fn(notes, frame=frame, bar_index=cursor, **args)
        return 1
    return run


def variant_verb(fn: Callable[..., None]) -> Verb:
    """A one-bar verb whose `variant` = drawn cell_variant + variant_offset."""
    def run(notes: list[Note], *, frame: Frame, cursor: int, args: dict) -> int:
        rest: dict = {k: v for k, v in args.items() if k != "variant_offset"}
        fn(notes, frame=frame, bar_index=cursor,
           variant=frame.seg.params.cell_variant + args.get("variant_offset", 0),
           **rest)
        return 1
    return run
