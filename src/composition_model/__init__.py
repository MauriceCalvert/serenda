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
from composition_model.imitative import ImitativeModel
from composition_model.periodic import PeriodicModel
from composition_model.prelude_arch import PreludeArchModel
from composition_model.rondo_perpetuo_model import RondoPerpetuoModel
from grammar.figures.ritornello.ritornello_model import RitornelloModel

# The closed Form set (genre_taxonomy.md S5.1). Keys MUST match each strategy's `name`
# and the `form:` values a genre YAML may declare. Seven genre-less Form families were
# deleted under vm_implementation.md D3 -- prelude_arch, prelude_derivation, sectional,
# variation, fortspinnung, line_engine (T1) and figuration (T10, once the prelude and the
# invention were on the VM). vm_migration.md S5.6 records the genre line that restores each.
MODELS: dict[str, CompositionModel] = {
    m.name: m for m in (
        ImitativeModel(), PeriodicModel(),
        RitornelloModel(), DeviceScheduleModel(),
        # The canon Form (finding #0136): the ONE model whose second voice is not
        # composed but DERIVED from the first by a fixed distance and interval.
        CanonModel(),
        # The WTC 846 phase bank (vm_migration.md S5.6): HEAD -> SPIN (carrier-swapped,
        # descending fifths, tonic withheld) -> GATHER (dominant pedal) -> PEDAL (tonic
        # pedal) -> terminal cadence. Renders through the VM; draws an arpeggio-contour cell.
        PreludeArchModel(),
        # The solo-violin rondo perpetuo (s/violin-capriccio): a DCP subject stated + transformed
        # whole, then developed as one continuous violin line over a register/rhythm/harmonic ARC.
        # Subclasses PreludeArchModel for the VM render path; overrides length, journey and the plan.
        RondoPerpetuoModel(),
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
