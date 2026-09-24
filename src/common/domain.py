# Degree convention: 1-based (tonic=1, leading tone=7)
# Duration convention: whole-note units (Fraction(1,4) = crotchet)
# Key string convention: uppercase root = major, lowercase root + "m" = minor

# Facade (M008 split): the domain dataclasses live in cohesive sibling modules
# (domain_note / domain_subject / domain_instrument / domain_scoring /
# domain_harmony / domain_exordium / domain_brief / domain_plan /
# domain_cadence / domain_form) and are re-exported here so
# `from common.domain import <name>` resolves unchanged for every caller.

from common.domain_note import (
    IntervalPoint,
    Note,
    ParallelFault,
    VoiceEvent,
)
from common.domain_subject import (
    ContinuationCandidate,
    GeneratedSubjectPair,
    GestureCell,
    Subject,
    SubjectScore,
    SubjectZones,
)
from common.domain_instrument import (
    Instrument,
    VoiceCapability,
)
from common.domain_scoring import Scoring
from common.domain_harmony import HarmonicGrid, HarmonicSlot, RootPin, RootPinRule
from common.domain_exordium import (
    ExordiumEvent,
    ExordiumEventSpec,
    ExordiumRecipe,
)
from common.domain_brief import ResolvedBrief
from common.domain_arioso import AriosoPlan
from common.domain_canon import (
    CanonLock,
    CanonSpec,
    GeneratorSpec,
    SolverWeights,
    TimeStructure,
    TransportMap,
    VoiceSpec,
)
from common.domain_surface import SurfaceRecipe
from common.domain_development import (
    CLOSE_DEVICE,
    ENTRY_CAUSES,
    EXCHANGE_DEVICES,
    GROUND_DEVICE,
    GROUND_DEVICES,
    LINK_DEVICE,
    PANEL_DEVICES,
    PREP_DEVICE,
    DevelopmentBlock,
    DevelopmentPlan,
    EntryCause,
)
from common.domain_exhibition import (
    COMBINATION_KINDS,
    STATIONS,
    Combination,
    ExhibitionLedger,
)
from common.domain_plan import (
    DeviceSchedule,
    EntrySpec,
    EpisodeSpec,
    FigurationSpec,
    GaitVariant,
    GRAIL_DEVICE_TREATMENTS,
    LeadSchedule,
    PairedSkeleton,
    TREATMENT_VOCABULARY,
)
from common.domain_cadence import CadenceSpec, DramaturgicArc, RetrievedFinal
from common.domain_model_parts import (
    PlanApex,
    PlanBars,
    PlanClose,
    PlanDevice,
    PlanPedal,
    PlanPhase,
    PlanRegion,
)
from common.domain_model_plan import ModelPlan
from common.domain_walk_plan import WalkPlan
from common.domain_frame import FrameDraw, FramePlan, FrameWalkView, Passage
from common.domain_frame_rules import FramePedal, FrameRules, FrameSection, PassageRules
from common.domain_passage_rules import SurfaceRules
from common.domain_archetype import Archetype, ArchetypeLayout, ArchetypePhase
from common.domain_form_rules import FormMode, FormRules
from common.domain_synth import SynthForm, SynthPedal, SynthPlan
from common.domain_synth_spans import SynthBlock, SynthRegion, SynthSpan, SynthSpans
from common.domain_bass import BassAnchor, PlanBass
from common.domain_clock import PlanClock
from common.domain_top import PlanTop, TopAnchor
from common.domain_weave import PlanWeave, WeaveSlot
from common.domain_figure import LineNote, PlanFigure, PlanTemplate
from common.domain_form import FormalPlan
