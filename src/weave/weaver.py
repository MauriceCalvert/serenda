# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""The plan-driven imitative weave engine (design docs/Tier4_Specs/weaver_implementation_plan).

``weave`` reads the FORM from the ``FormalPlan`` and the MATERIAL from the complex's own certified
tables, generalising the ear-approved Example-A itinerary to any seed by certification transport
(weave_solution_from_fable.md sec 2). The plan gives the entry schedule (bar, key, lead voice,
treatment) and the body length; episodes are the GAPS between consecutive entries; the material --
seats, dwells, cells, stretto delays, dovetail displacements -- comes from the complex's
Step-1 tables (weaver_tables / weave_displace / weave_entry / weave_stretto / weaver_episode), never
from the plan's inert episode skeletons (nvoice_weave_grammar.md sec 3.3).

The itinerary is the acyclic station sequence -- the staggered fugal EXPOSITION, the DEVELOPMENT
ENTRIES at their key-journey levels, and the voice-exchanged cell EPISODES that fill the gaps between
them CONTINUOUSLY (chained marches, end-anchored so no bar falls silent) -- with NO final cadence
(a separate close engine adds the PAC, design point 6). It is realised by Step 3's GLOBAL gate-repair,
``weaver_search.weave_itinerary``: a backtracking first-fit over certified candidates, no privileged
fallback and no coordinate repeated (the novelty rule), that refuses honestly when no clean assembly
exists. ``weave`` adapts a ``FormalPlan`` onto it and corrects the muddy bass after the search.
Deterministic (L025).
"""
import logging
from dataclasses import replace
from fractions import Fraction

from common.constants import MUDDY_FLOOR_MIDI
from common.domain import FormalPlan
from common.domain_realisation import STAMP_ROLE, EditKind, is_full_subject
from weave.weave_record import stage_edits
from weave.weave_complex import WeaveComplex
from weave.weave_episode_check import check_for
from weave.weave_home_steer import steer_for
from weave.weave_deployed import WovenBody
from weave.weave_gate import fault_keys, standing_faults
from weave.weave_march_plan import march_windows
from weave.weave_note import Placed, surface_sorted, to_notes
from weave.weave_register import planned_apex
from weave.weave_stamp import WovenStamp, stamp_spans
from weave.weave_veto import veto_faults
from weave.weaver_search import weave_itinerary

_logger: logging.Logger = logging.getLogger(__name__)


def _demud(surface: list[Placed], cx: WeaveComplex) -> list[Placed]:
    """Raise any note below the muddy floor one octave, keeping only lifts that stay within the
    compass AND leave the surface gate-clean AND veto-clean (``weave_veto``, the rest pass's own rule: a lift that
    leaves a vetoed pair fused, colliding, struck or in moving octaves is refused, as the search refuses such a block;
    organ_trio C seed 2 bar 36, 2026-10-06: a held D2 lifted to D3 made the third of three accented octaves with the
    treble, and the final veto in ``weave_realise`` raised) -- the deployment correction for a composed low-leap note
    that lands in the sub-bass (operator ruling 2026-08-31: B1 -> B2). Only the bass voice's compass
    reaches the floor, so nothing else is touched. PER-NOTE and POST-assembly: it never perturbs the
    backtracking search, so the surface is byte-identical except the lifted notes (no cadence-search
    ripple, no regression -- the honest local fix a whole-line reseat cannot be). A note of a full SUBJECT
    statement or of an interior cadence's stamp is never lifted: it sounds as written (his R8, 2026-10-05,
    docs/Tier3_Design/fortspinnung/plan_fidelity_spec.md S11)."""
    out: list[Placed] = list(surface)
    standing: frozenset[tuple] | None = None   # the faults a lift may leave standing; read at the first floor note
    for i, note in enumerate(out):
        if (note.pitch >= MUDDY_FLOOR_MIDI or note.pitch + 12 > cx.compass[note.voice][1]
                or is_full_subject(note.role) or note.role == STAMP_ROLE):
            continue
        if standing is None:
            standing = standing_faults(notes=to_notes(surface_sorted(out), cx.key),
                                       metre=cx.metre, compass=cx.compass)
        trial: list[Placed] = out[:i] + [replace(note, pitch=note.pitch + 12)] + out[i + 1:]
        notes = to_notes(surface_sorted(trial), cx.key)
        faults = fault_keys(notes=notes, metre=cx.metre, compass=cx.compass)
        if not faults - standing and not veto_faults(notes=notes, metre=cx.metre, veto=cx.veto):   # adds no fault
            out, standing = trial, faults
    return out


def register_planned(cx: WeaveComplex, plan: FormalPlan) -> WeaveComplex:
    """``cx`` carrying the plan's REGISTER PLAN -- each voice's dramaturgic APEX (``arc.register_apex``,
    the top note the arc reaches there), clamped to the compass. Entries and the exposition then seat
    to the apex (``weave_place.seat_to_apex``): a skewed line seats WITHIN the planned register instead
    of at the compass ceiling. The compass/bands are untouched, so episodes keep their consort seating
    and the final gate still runs the real ranges (apex <= compass keeps the surface range-clean)."""
    return replace(cx, apex=planned_apex(cx=cx, register_apex=plan.arc.register_apex), rests=plan.presence_rests,
                   owners=dict(plan.rotation_owners),
                   march_spans=march_windows(episodes=plan.episodes, bar=Fraction(cx.metre[0], cx.metre[1]))
                   if plan.march_follows_plan else ())


def weave(*, cx: WeaveComplex, plan: FormalPlan, stamps: tuple[WovenStamp, ...] = ()) -> WovenBody | None:
    """The woven body for ``plan`` against ``cx``: the staggered exposition, the development
    entries at their key-journey STATIONS, the gaps woven by alternating voice-exchanged episodes, no
    final cadence, seated to the plan's register (arc apex). Deterministic; the caller breathes its
    surface (``grammar_rest_pass``) and gates it at the real compass. The body also carries every
    planned stretto the search DEPLOYED (``weave_deployed``; the demud moves pitches only, never a
    part's role) and the record of every accepted block (``weave_record``), the demud's lifts added as LIFT edits.
    Returns ``None`` on the honest refuse (no gate-clean assembly in budget -- the
    complex does not admit this itinerary), which the driver answers by substituting the next pool
    subject.

    The plan's HARMONIC GRID goes with the itinerary: it carries the key journey, and each block is
    realised in the key the grid sounds at its onset -- a real transposition to the station, so the
    journey the plan states is heard (#0411, ``weave_station_key``)."""
    assert plan.voice_count == len(cx.parts.order), (
        f"plan voice_count {plan.voice_count} != the complex's {len(cx.parts.order)} parts")
    body: WovenBody | None = weave_itinerary(
        cx=register_planned(cx, plan), entries=plan.entries, body_bars=plan.body_bars,
        grid=plan.harmonic_grid, stamps=stamps, home=steer_for(
            plan=plan, bar=Fraction(cx.metre[0], cx.metre[1]),
            walk=check_for(plan=plan, home=register_planned(cx, plan), spans=stamp_spans(stamps))))
    if body is None:
        return None
    if plan.march_follows_plan:
        _logger.info("weave: %d of %d march chunks took the plan's copy levels (the rest the parity backstop)",
                     sum(body.marches), len(body.marches))
    lifted: list[Placed] = _demud(body.surface, cx)
    return replace(body, surface=lifted, edits=body.edits + stage_edits(body.surface, lifted, EditKind.LIFT))
