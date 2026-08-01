"""The composition_model registry -- declarative strategy selection.

genre_pluralism.md S11: selecting a Form-axis grammar is *registry
dispatch* on the `composition_model` name, never an `if composition_model
== ...` chain. The brief_resolver, formal_planner and driver each call
`get_model(name).<seam-method>(...)`; adding a model is a new entry here,
not an edit to any orchestrator.
"""

from composition_model.base import CompositionModel, ModelKnobs, PlanSpans
from composition_model.canon_model import CanonModel
from composition_model.device_schedule_model import DeviceScheduleModel
from composition_model.dialogue_model import LineEngineModel
from composition_model.figuration import FigurationModel
from composition_model.fortspinnung import FortspinnungModel
from composition_model.imitative import ImitativeModel
from composition_model.periodic import PeriodicModel
from composition_model.prelude_arch import PreludeArchModel
from composition_model.prelude_derivation import PreludeDerivationModel
from grammar.figures.ritornello.ritornello_model import RitornelloModel
from composition_model.sectional import SectionalModel
from composition_model.variation import VariationModel

# The closed Form set (genre_taxonomy.md S5.1). Keys MUST match each strategy's `name`
# and the `form:` values a genre YAML may declare. `fortspinnung` is now its OWN Form
# again -- a circle-of-fifths spun-cell Form, sibling of prelude_arch
# (fortspinnung_circle_of_fifths.md, design v2, reversing the Phase-1 "fortspinnung is
# an idiom" ruling). During migration the retired self-sizing TOWER still runs as the
# `idiom: fortspinnung` surface on the figuration Form (FigurationModel delegates to it);
# the two names sit on different axes (Form vs Idiom) and do not collide. The tower is
# deleted once the new Form is ear-approved.
MODELS: dict[str, CompositionModel] = {
    m.name: m for m in (
        ImitativeModel(), FigurationModel(), FortspinnungModel(), PeriodicModel(),
        VariationModel(), SectionalModel(), RitornelloModel(), PreludeArchModel(),
        PreludeDerivationModel(), DeviceScheduleModel(), LineEngineModel(),
        # The canon Form (finding #0136): the ONE model whose second voice is not
        # composed but DERIVED from the first by a fixed distance and interval.
        CanonModel(),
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
    "PlanSpans",
    "MODELS",
    "VALID_COMPOSITION_MODELS",
    "get_model",
]
