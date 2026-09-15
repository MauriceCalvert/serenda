"""The composition_model registry — falsifiable tests (CLAUDE.md).

The registry is the A001-clean replacement for the `if composition_model
== ...` branches that used to run through resolver / planner / driver
(law A001; src/composition_model/_readme.md). These tests pin the dispatch contract: the
registry rejects an unknown model, every entry's key matches its strategy
`name`, and every registered model implements the full CompositionModel
interface (so a half-built strategy cannot be silently registered).
"""

import inspect

import pytest

from composition_model import (
    MODELS,
    VALID_COMPOSITION_MODELS,
    CompositionModel,
    get_model,
)


def check_get_model_returns_the_named_strategy() -> None:
    assert get_model("imitative").name == "imitative"
    assert get_model("prelude_arch").name == "prelude_arch"


def check_get_model_unknown_rejected() -> None:
    """A typo must be a hard error naming the known set, never a silent
    fall-through to the imitative path."""
    with pytest.raises(ValueError, match="unknown composition_model"):
        get_model("sonata_allegro")


def check_registry_keys_match_strategy_names() -> None:
    for key, model in MODELS.items():
        assert key == model.name, f"registry key {key!r} != strategy name {model.name!r}"
    assert VALID_COMPOSITION_MODELS == frozenset(MODELS)


def check_every_model_implements_the_full_interface() -> None:
    """No abstract method left unimplemented — a half-built strategy must
    not register. Falsifiable: dropping a method on a concrete model makes
    it abstract and this fails."""
    abstract: set[str] = {
        n for n, m in inspect.getmembers(CompositionModel, inspect.isfunction)
        if getattr(m, "__isabstractmethod__", False)
    }
    assert abstract, "CompositionModel declares no abstract methods — vacuous test"
    for model in MODELS.values():
        assert not getattr(type(model), "__abstractmethods__", frozenset()), (
            f"{type(model).__name__} is abstract: "
            f"{set(type(model).__abstractmethods__)}"
        )
        for name in abstract:
            assert callable(getattr(model, name)), (
                f"{type(model).__name__} does not implement {name}"
            )
