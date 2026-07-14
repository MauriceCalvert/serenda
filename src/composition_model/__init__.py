"""The composition_model registry -- declarative strategy selection.

genre_pluralism.md S11: selecting a Form-axis grammar is *registry
dispatch* on the `composition_model` name, never an `if composition_model
== ...` chain. The brief_resolver, formal_planner and driver each call
`get_model(name).<seam-method>(...)`; adding a model is a new entry here,
not an edit to any orchestrator.
"""

from composition_model.base import CompositionModel, ModelKnobs, PlanSections
from composition_model.baroque_grammar_model import BaroqueGrammarModel
from composition_model.device_schedule_model import DeviceScheduleModel
from composition_model.figuration import FigurationModel
from composition_model.imitative import ImitativeModel
from composition_model.periodic import PeriodicModel
from composition_model.prelude_arch import PreludeArchModel
from grammar.verbs.ritornello.model import RitornelloModel
from composition_model.sectional import SectionalModel
from composition_model.variation import VariationModel

# The closed Form set (genre_taxonomy.md S5.1: the 5 spine-grammars). Keys MUST
# match each strategy's `name` and the `form:` values a genre YAML may declare.
# `fortspinnung` is NOT a Form: it was retired into an IDIOM on the figuration Form
# (genre_taxonomy.md Phase 1, honouring genre_pluralism.md S6). FigurationModel
# delegates to the tower when idiom == fortspinnung; the tower object is not
# registered here, so `form: fortspinnung` is now an error naming the migration.
MODELS: dict[str, CompositionModel] = {
    m.name: m for m in (
        ImitativeModel(), FigurationModel(), PeriodicModel(), VariationModel(),
        SectionalModel(), RitornelloModel(), PreludeArchModel(),
        BaroqueGrammarModel(), DeviceScheduleModel(),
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
