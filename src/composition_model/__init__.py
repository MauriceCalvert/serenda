"""The composition_model registry -- declarative strategy selection.

genre_pluralism.md S11: selecting a Form-axis grammar is *registry
dispatch* on the `composition_model` name, never an `if composition_model
== ...` chain. The brief_resolver, formal_planner and driver each call
`get_model(name).<seam-method>(...)`; adding a model is a new entry here,
not an edit to any orchestrator.
"""

from composition_model.base import CompositionModel, ModelKnobs, PlanSections
from composition_model.figuration import FigurationModel
from composition_model.fortspinnung_model import FortspinnungModel
from composition_model.imitative import ImitativeModel
from composition_model.periodic import PeriodicModel
from composition_model.variation import VariationModel

# The closed model set. Keys MUST match each strategy's `name` and the
# `composition_model` values a genre YAML may declare.
MODELS: dict[str, CompositionModel] = {
    m.name: m for m in (
        ImitativeModel(), FigurationModel(), PeriodicModel(), VariationModel(),
        FortspinnungModel(),
    )
}

VALID_COMPOSITION_MODELS: frozenset[str] = frozenset(MODELS)


def get_model(name: str) -> CompositionModel:
    """Look up the strategy for a composition_model name. Raises with the
    known set so a typo's fix is obvious (the resolver validates first, but
    this stays defensive for any other call site)."""
    model: CompositionModel | None = MODELS.get(name)
    if model is None:
        raise ValueError(
            f"unknown composition_model {name!r}; known: {sorted(MODELS)}"
        )
    return model


__all__ = [
    "CompositionModel",
    "ModelKnobs",
    "PlanSections",
    "MODELS",
    "VALID_COMPOSITION_MODELS",
    "get_model",
]
