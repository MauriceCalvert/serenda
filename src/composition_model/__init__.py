"""The composition_model registry -- declarative strategy selection.

Law A001 + composition_model/_readme.md (genre_pluralism.md S11, retired at
6d27e2b8): selecting a Form-axis grammar is *registry
dispatch* on the `composition_model` name, never an `if composition_model
== ...` chain. The brief_resolver, formal_planner and driver each call
`get_model(name).<seam-method>(...)`; adding a model is a new entry here,
not an edit to any orchestrator.
"""

from composition_model.base import CompositionModel, ModelKnobs, PlanSpans
from composition_model.canon_model import CanonModel
from composition_model.cantus_variation import CantusVariationModel
from composition_model.canon_engine_model import CanonEngineModel
from composition_model.device_schedule_model import DeviceScheduleModel
from composition_model.ground_variation import GroundVariationModel
from composition_model.imitative import ImitativeModel
from composition_model.manual_pedal import ManualPedalModel
from composition_model.periodic import PeriodicModel
from composition_model.phrase_exchange import PhraseExchangeModel
from composition_model.prelude_arch import PreludeArchModel
from composition_model.sectional import SectionalModel
from composition_model.sectional_itinerary import SectionalItineraryModel
from composition_model.solo_line import SoloLineModel
from composition_model.thematic_itinerary import ThematicItineraryModel

# The closed Form set (genre_taxonomy.md S5.1). Keys MUST match each strategy's `name`
# and the `form:` values a genre YAML may declare. Genre-less Form families were deleted
# under vm_implementation.md D3 -- prelude_arch, prelude_derivation, sectional, variation,
# fortspinnung, line_engine (T1) and figuration (T10, once the prelude and the invention
# were on the VM) -- and the ritornello Form was cut entire (rename_hygiene.md Phase 3,
# 2026-09-02: no genre ever selected it and its grammar engine had no other consumer).
# vm_migration.md S5.6 records the genre line that restores each.
MODELS: dict[str, CompositionModel] = {
    m.name: m for m in (
        ImitativeModel(), PeriodicModel(),
        DeviceScheduleModel(),
        # The canon Form (finding #0136): the ONE model whose second voice is not
        # composed but DERIVED from the first by a fixed distance and interval.
        CanonModel(),
        # The cantus variation Form (docs/Tier3_Design/partite_genre.md): a GIVEN tune stated whole once per
        # variation in one key, the setting -- side, line, harmonisation, ornament -- changed each time.
        CantusVariationModel(),
        # The general canon ENGINE (canon_engine.md, Stage 2): a SIBLING of `canon`
        # through the migration -- composes one generator by a cell search and mints its
        # images. Auditioned against `canon` by ear; the old treatment retires only when
        # the engine wins (design section 11, R-1).
        CanonEngineModel(),
        # The WTC 846 phase bank (vm_migration.md S5.6): HEAD -> SPIN (carrier-swapped,
        # descending fifths, tonic withheld) -> GATHER (dominant pedal) -> PEDAL (tonic
        # pedal) -> terminal cadence. Renders through the VM; draws an arpeggio-contour cell.
        PreludeArchModel(),
        # The solo line (cello_prelude.md S8): ONE voice carrying its own harmony -- a chord per
        # bar over a planned bass, the figure re-heard as the harmony turns underneath it. The one
        # Form whose piece has no second voice at all.
        SoloLineModel(),
        # The sectional Form (docs/Tier3_Design/toccata.md S5 B, S6d): one plan owning a chain of contrasting
        # sections, each rendered by its own span realizer -- at T1 the capriccio's free opening (a sweep landing
        # by a semitone into a running line over a struck support) and the engine's close.
        SectionalModel(), ManualPedalModel(), GroundVariationModel(), SectionalItineraryModel(),
        # The phrase exchange (docs/Tier3_Design/intrada/_readme.md): strains of a call answered and short figures
        # traded between four parts, each strain closed by a held cadence, planned from the genre's slice.
        PhraseExchangeModel(), ThematicItineraryModel(),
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
