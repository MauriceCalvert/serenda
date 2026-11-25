# Degree convention: 1-based (tonic=1, leading tone=7)
# Duration convention: whole-note units (Fraction(1,4) = crotchet)
# Key string convention: uppercase root = major, lowercase root + "m" = minor

"""The top-level FormalPlan aggregate (see common.domain facade)."""

from dataclasses import dataclass, field
from fractions import Fraction
from common.domain_part_homes import NO_HOMES, PartHomes
from common.domain_break_plan import BreakPlan
from common.domain_breath_plan import BreathPlan
from common.domain_line_note import LineNote
from common.domain_cadence import CadenceSpec, DramaturgicArc
from common.domain_episode_line import EpisodeLine
from common.domain_ground import PlannedGround
from common.domain_harmony import HarmonicGrid
from common.domain_register import RegisterFrame
from common.domain_owner_schedule import OwnerSchedule
from common.domain_metric_grouping import MetricGrouping
from common.domain_presence import PresenceRest
from common.domain_plan import (
    EntrySpec,
    EpisodeSpec,
    FigurationSpec,
)

@dataclass(frozen=True)
class FormalPlan:
    genre:              str
    voice_count:        int
    # `total_bars` is the BODY's length at plan time and the PIECE's after the close engine
    # has appended (S4.3 step 5, S5.10 step 4). `body_bars` is what the model DECLARED and
    # is never extended, which is what keeps the two comparable afterwards: without it, the
    # body's length at the post-close gate would be derived as `total_bars - len(close_bars)`
    # and `assert_declared_total_matches_spans` would read `total_bars == total_bars`, a
    # check that passes on every input including a wrong one. REQUIRED: a plan with no
    # declared body length is not a plan under R1.
    total_bars:         int
    body_bars:          int
    bar_length:         Fraction
    entries:            list[EntrySpec]
    episodes:           list[EpisodeSpec]
    cadences:           list[CadenceSpec]
    arc:                DramaturgicArc
    harmonic_grid:      HarmonicGrid
    coverage_validated: bool  # True iff _validate_coverage has been run and passed
    # Figuration spans. Empty for the imitative model; the models that plan a
    # span-tiled body (periodic, device_schedule, prelude_arch, and the canon Forms'
    # ground cycles) carry it here and leave entries/episodes empty -- first
    # specified for the excised figuration Form (docs/Tier3_Design/prelude_probe.md
    # S4, design doc retired at 6d27e2b8). Kept as a distinct
    # typed span list rather than overloading `episodes` because a
    # figuration span has no skeleton/transposition machinery -- the
    # branch-in-place precursor to the genre_pluralism R1 (retired at 6d27e2b8) typed-spans
    # generalisation.
    figurations:        list[FigurationSpec] = field(default_factory=list)
    # The realised per-bar key journey [(start_bar, key), ...] the piece travels.
    # A model that plans no entries or episodes (the figuration-span and canon Forms)
    # names its journey nowhere but the grid, so formal_planner records it here for the
    # annotation's Tonal channel to report -- without it the key-area timeline sees only
    # the home key (the journey is real in the grid but unnamed). Empty for genres whose
    # spans already carry their keys.
    key_areas:          tuple[tuple[int, str], ...] = ()
    # The drawn S5.3 close budget (`close.close_length.ClosePlan`). No plan-time consumer
    # draws it any more (#0346): its two -- `--bars` and the mined length route -- now narrow
    # a piece length by the FINAL's own span (`planner.cadence_final_draw`), which is the
    # close the engine actually appends. It stays None until its consumer, the unbuilt
    # S5.4-S5.9 lead-in engine, exists. Typed loosely to keep `common.domain` free of a
    # dependency on `close/`, which sits above it (A009).
    close_plan:         object | None = None
    # The SOLVED canon carried from `PlanSpans.canon` (canon_engine.md spec section 17): the
    # generator lines, the per-voice seat octaves and every placed image note. The canon engine
    # solves once at plan time -- its harmonic grid is INFERRED from these notes, so the solve has
    # to precede the grid -- and the render mints from this rather than re-solving. Typed loosely to
    # keep `common.domain` free of a dependency on `canon/`, which sits above it (A009); None for
    # every non-canon plan.
    canon:              object | None = None
    # The voice pairs whose crossing is PLANNED, carried from `PlanSpans.crossing_exempt_pairs`
    # (#0356). `driver_spans.plan_spans` stamps them on the BODY spans -- the appended close is
    # composed, not derived, so a crossing there is unplanned and stays a fault -- and the checker
    # exempts exactly those pairs there (L004's "intentional and marked" clause). Empty for every
    # genre but a `crossing_exempt` canon.
    crossing_exempt_pairs: tuple[tuple[int, int], ...] = ()
    # The solved register script (register_authority_specs.md S13.5), keyed (voice, bar, window)
    # since prelude_voices.md S1.0 C12 -- each bar's first window plus a split bar's later ones --
    # carried by `attach_register_plan` so the post-render realized-register trace can compare each
    # bar's planned target with what sounded. Diagnostics only, never a seat input (design S12 risk 1).
    # Typed loosely, like `close_plan` and `canon`; None where no register artefact covers the
    # genre and on the canon path (its by-construction frame, S4.7).
    register_script:    object | None = None
    # The piece's REGISTER FRAME (register_authority_specs.md S4.1): drawn in `formal_planner.plan` BEFORE
    # the spans are built (S1.0 C8). Its readers at S1.0 are the register plan (`register_driver_step`, which
    # drew it after the plan until C8) and the engraver's planned homes (S2's phi retired at the parts core's K8;
    # KB3's companion arcs seat against each part's own home). None where the genre
    # declares no `register_slice:` and on the canon path, whose by-construction band is its own (S4.7).
    register_frame:     RegisterFrame | None = None
    # The planned LINE, note by note (cello_prelude.md S8.14), carried from `PlanSpans.line`: the Form
    # planned it with the grid so the grid can carry what it sounds, and the render only emits it. Empty
    # for every Form whose render lays its own surface.
    line:               tuple[LineNote, ...] = ()
    # The planned line's GRIP tones, carried from `PlanSpans.line_grips`: each struck with the line note at its onset
    # and duration (`emission.grip_emit`). Empty for every line that stops no string.
    line_grips:         tuple[LineNote, ...] = ()
    # WHO carries the running figure in every body bar, and why (prelude_voices.md S4.4), carried
    # from `PlanSpans.owner_schedule`: the spun-path Forms plan it before any span exists, and every
    # span's `lead_part` is its owner. None for every Form that plans none (RQ4).
    owner_schedule:     OwnerSchedule | None = None
    # The PRESENCE RESTS (nvoice_parts.md S4.7; T1d.2e: the trio's drawn `entry` marks), carried from
    # `PlanSpans.presence_rests` and left silent by the weave (`weave.weave_presence`). Empty for every other plan.
    presence_rests:     tuple[PresenceRest, ...] = ()
    metric_groupings: tuple[MetricGrouping, ...] = ()
    # The owner of every body bar, (bar, part), on a ROTATION-law plan only (T1d.2f), carried from
    # `PlanSpans.rotation_owners`: the weave's march gives the owner the running cell and never the hold. Empty on
    # every plan of another lead law (the sinfonias), so their weave is unchanged.
    rotation_owners:    tuple[tuple[int, int], ...] = ()
    ground:             PlannedGround | None = None
    # Whether the weave's episode marches FOLLOW the planned episode roots (`PlanSpans.march_follows_plan`: a woven
    # genre naming `episode_sequences`, 2026-10-03; `weave.weave_march_plan`). False: the parity march, as before.
    march_follows_plan: bool = False
    # The Bach population whose episode idiom the FRAGEN episodes follow (`PlanSpans.episode_idiom`; a block of
    # data/mined/nvoice/episode_idiom/episode_idiom.yaml, design_fortspinnung.md S8.5.2). Named: every planned episode
    # WALKS (`weave.weave_walk_fill`, design S8.13) -- runs over a walking bass in place of the march. "": the march.
    episode_idiom: str = ""
    # The PHRASE BREATHS (stage BR), carried from `PlanSpans.breath_plan`: the spun-path Forms plan them before
    # fill 1, and the device schedule's trace tree, re-derived from this frozen plan, prints them. None for every
    # Form that plans none.
    breath_plan:        BreathPlan | None = None
    # The BREAK PLAN (A3b), carried from `PlanSpans.break_plan`: the device schedule's trace tree reads it -- the
    # swell's co-run outcome included -- rather than re-drawing it. None for every Form that draws none.
    break_plan:         BreakPlan | None = None
    # The EPISODES realised at plan time (M3a, output/nvoice_parts/m3/design.md S3.5), one door per episode in time
    # order, written by `planner.episode_lines` on the imitative block path and emitted by the compose's renderer.
    # Empty for every plan with no episode and for a woven plan, whose weave lays its episodes itself.
    episode_lines:      tuple[EpisodeLine, ...] = ()
    # The piece's DRAWN part homes (planner.part_home_draw, keyed on the brief's seed), drawn once where the plan is
    # finalised and read off the plan by every stage (his R16, 2026-10-05: STORED ON THE PLAN; plan_fidelity_spec.md
    # S27). Empty on a scoring with no formation and on every formation whose parts draw no home.
    part_homes:         PartHomes = NO_HOMES
