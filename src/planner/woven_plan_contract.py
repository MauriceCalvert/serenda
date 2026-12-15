"""The woven plan's PLAN-TIME CONTRACT (docs/Tier3_Design/fortspinnung/plan_fidelity_spec.md S7 "Plan time"): what a woven plan
must hold before the weave lays a note, read off the plan and the brief alone, in REPORT mode (nothing asserts).

  R4  every field is read on the woven path, empty, or pending its ruling (``planner.woven_plan_fields``);
  H6  each episode half bar's grid root is its ``harmonic_progression`` degree (in the slot's key), unless the slot is a
      dominant prep, seam-graded, or the bar is a cadence's;
  H7  an episode keeps one key: ``from_key == to_key``, and every slot of its window is in it;
  Q1  ``bar_length`` is the brief's metre (``theory.metre.bar_length``);
  Q2  two adjacent drawn sequence steps repeat only when ``draw_episode_steps``' lawful set held nothing else
      (dominant_prep and an undrawn step 0 excepted; a genre with no ``episode_sequences`` is skipped);
  Q3  ``answer_interval`` 8 with an exposition answering out of the home key -- a breach since the octave answer
      was bound (operator 2026-12-15; ``counterpoint.answer_interval``): the octave answer sounds in the home key;
  Q4  under a rotation lead law every planned stretto is led by the formation's foundation;
  E13 a woven plan claims no exchange (``deploy_exchange``, ``EpisodeSpec.exchange_interval``);
  E15 the planner's own ``_dedup_entries`` drops nothing from the plan's entries.

A plan- or brief-level breach is reported at bar 0. PRIVATE CROSS-MODULE READS, named: ``entry_planner_sequence.
_dedup_entries`` (E15), ``progression_planner._unit`` and ``episode_sequence_draw.lawful_episode_steps`` (Q2,
the draw's own lawful set, public).
"""
from dataclasses import MISSING, Field, fields
from fractions import Fraction
from common.ticks import Ticks

from checker.woven_fidelity_types import BreachStatus, FidelityBreach, classify, report
from common.constants import ANSWER_INTERVAL_OCTAVE, ROTATION_LEAD_STRATEGIES
from common.domain import EpisodeSpec, FormalPlan, ResolvedBrief, Scoring
from common.domain_development import ENTRY_CAUSES, PREP_DEVICE
from planner.entry_planner_sequence import _dedup_entries
from planner.episode_sequence_draw import lawful_episode_steps, load_episode_steps
from planner.progression_planner import _unit
from planner.sequence_progression import units_of
from planner.woven_plan_fields import PENDING_FIELDS, RESOLVER_DEFAULTS, WOVEN_READERS
from theory.grid_harmony import natural_scale_pcs, slot_at
from theory.metre import bar_length

_EXPOSITION: str = "exposition"
assert _EXPOSITION in ENTRY_CAUSES


def woven_plan_breaches(plan: FormalPlan, brief: ResolvedBrief, *, scoring: Scoring) -> list[FidelityBreach]:
    """Every plan-time breach of a woven *plan* (module docstring); *scoring* names the foundation Q4 reads."""
    found: list[FidelityBreach | None] = [
        *field_breaches(plan, brief), *_h6_h7(plan), *_q2(plan, brief), *_q4(plan, brief, scoring), *_e13(plan, brief),
        *(classify(fact="E15", bar=e.bar, part=e.lead_voice, detail=f"_dedup_entries drops the {e.treatment} at bar "
                   f"{e.bar}: it overlaps the entry before it", member=None) for e in dedup_dropped(plan)),
        None if plan.bar_length == bar_length(metre=brief.metre) else classify(
            fact="Q1", bar=0, part=None, detail=f"bar_length {plan.bar_length} under metre {brief.metre}", member=None),
        None if not _answers_away(plan, brief) else classify(
            fact="Q3", bar=0, part=None, member=None,
            detail="answer_interval 8 with an exposition answer out of the home key: the octave answer is bound"),
    ]
    return [b for b in found if b is not None]


def field_breaches(plan: FormalPlan, brief: ResolvedBrief) -> list[FidelityBreach]:
    """R4: every field of the plan, its arc, entries, episodes and cadences, and the brief, against the whitelist --
    ONE line per offending field, naming the bars of every spec that populates it."""
    owners: list[tuple[int, object]] = [(0, plan), (0, plan.arc), (0, brief), *((e.bar, e) for e in plan.entries),
                                        *((e.start_bar, e) for e in plan.episodes), *((c.bar, c) for c in plan.cadences)]
    bars: dict[str, list[int]] = {}
    for bar, owner in owners:
        for f in fields(owner):
            key: str = f"{type(owner).__name__}.{f.name}"
            if not _admitted(key, f, getattr(owner, f.name)):
                bars.setdefault(key, []).append(bar)
    return [_field_breach(key, at) for key, at in bars.items()]


def _admitted(key: str, field: Field, value: object) -> bool:
    """The field is read on the woven path, empty, at its resolver default, or the prep episode's own device."""
    return (key in WOVEN_READERS or _empty(field, value) or RESOLVER_DEFAULTS.get(key, MISSING) == value
            or (key == "EpisodeSpec.device" and value == PREP_DEVICE))


def _field_breach(key: str, bars: list[int]) -> FidelityBreach:
    """The one line for a populated, unread *key* (bars 0 = the plan or brief itself): UNRECORDED when no list names
    it, its member's status when the vocabulary names it, a REPORT when it is a listed pending field with no member."""
    pending = PENDING_FIELDS.get(key)
    where: str = f"bars {bars}" if any(bars) else "the plan"
    if pending is None:
        return FidelityBreach("R4", bars[0], None, f"{key} populated at {where}: no woven reader, not empty, not "
                              "pending", None, BreachStatus.UNRECORDED)
    detail: str = f"{key} populated at {where}: pending {pending.ruling} ({pending.why})"
    if pending.member is None:
        return report(fact="R4", bar=bars[0], part=None, detail=detail)
    breach: FidelityBreach | None = classify(fact="R4", bar=bars[0], part=None, member=pending.member, detail=detail)
    assert breach is not None, f"{key}: a pending field's member is pending or unlawful, never lawful"
    return breach


def _empty(field: Field, value: object) -> bool:
    """Whether *value* is *field*'s empty value: its declared default, else (a required field) None, False, "" or an
    empty container -- never a number, since a required 0 (part 0, a 0 interval) is a planned value."""
    if field.default is not MISSING:
        return value == field.default
    if field.default_factory is not MISSING:
        return value == field.default_factory()
    return value is None or value is False or (not isinstance(value, (int, Fraction, Ticks)) and not value)


def _h6_h7(plan: FormalPlan) -> list[FidelityBreach]:
    bl: Fraction = plan.bar_length
    cadence_bars: set[int] = {b for c in plan.cadences for b in range(c.bar - c.bars + 1, c.bar + 1)}
    out: list[FidelityBreach | None] = []
    for ep in plan.episodes:
        start, end = (ep.start_bar - 1) * bl, (ep.start_bar - 1 + ep.bars) * bl
        keys: set[str] = {s.local_key for s in plan.harmonic_grid.slots if start <= s.start < end} - {ep.from_key}
        out.append(None if ep.from_key == ep.to_key and not keys else classify(
            fact="H7", bar=ep.start_bar, part=None, member=None,
            detail=f"episode {ep.from_key} -> {ep.to_key}, its window's slots also in {sorted(keys)}"))
        for i, degree in enumerate(ep.harmonic_progression):
            slot = slot_at(plan.harmonic_grid, start + i * bl / 2)
            if ep.start_bar + i // 2 in cadence_bars or slot.is_dominant_prep or slot.seam_grade:
                continue
            out.append(None if slot.root_pc == natural_scale_pcs(slot.local_key)[degree - 1] else classify(
                fact="H6", bar=ep.start_bar + i // 2, part=None, member=None,
                detail=f"half bar {i} of the episode: grid root pc {slot.root_pc} ({slot.numeral}), progression degree "
                       f"{degree} in {slot.local_key}, no dominant prep or seam grade marked"))
    return [b for b in out if b is not None]


def _q2(plan: FormalPlan, brief: ResolvedBrief) -> list[FidelityBreach]:
    if not brief.episode_sequences:
        return []
    table: tuple[tuple[int, int], ...] = load_episode_steps(slice_name=brief.episode_sequences)
    out: list[FidelityBreach | None] = []
    for before, ep in zip(plan.episodes, plan.episodes[1:]):
        repeat: bool = ep.sequence_step != 0 and ep.sequence_step == before.sequence_step
        lawful: set[int] = _lawful(ep, table, brief)
        if not repeat or PREP_DEVICE in (ep.device, before.device) or lawful == {ep.sequence_step}:
            continue
        out.append(classify(fact="Q2", bar=ep.start_bar, part=None, member=None,
                            detail=f"the episode repeats step {ep.sequence_step:+d} of the one before while "
                                   f"draw_episode_steps' lawful set held {sorted(lawful)}"))
    return [b for b in out if b is not None]


def _lawful(ep: EpisodeSpec, table: tuple[tuple[int, int], ...], brief: ResolvedBrief) -> set[int]:
    """`draw_episode_steps`' lawful set for *ep*: its device's direction, and a step only inside the drift cap."""
    return {s for s, _c in lawful_episode_steps(table, units_of(bars=ep.bars, unit=_unit(ep, brief.metre)), ep.device)}


def _q4(plan: FormalPlan, brief: ResolvedBrief, scoring: Scoring) -> list[FidelityBreach]:
    if brief.lead_strategy not in ROTATION_LEAD_STRATEGIES:
        return []
    assert scoring.formation is not None, "a rotation lead law reads the formation's foundation; score from it"
    foundation: int = scoring.formation.foundation()
    return [b for e in plan.entries if e.treatment == "stretto" and e.lead_voice != foundation
            for b in [classify(fact="Q4", bar=e.bar, part=e.lead_voice, member=None,
                               detail=f"stretto led by part {e.lead_voice}, the foundation is part {foundation}")]
            if b is not None]


def _e13(plan: FormalPlan, brief: ResolvedBrief) -> list[FidelityBreach]:
    """A woven plan claims no exchange: the weave lays none (E13's plan half)."""
    claims: list[tuple[int, str]] = [(0, f"brief deploy_exchange {brief.deploy_exchange}")] * bool(
        brief.deploy_exchange) + [(e.start_bar, f"episode exchange_interval {e.exchange_interval}")
                                  for e in plan.episodes if e.exchange_interval is not None]
    found = (classify(fact="E13", bar=bar, part=None, detail=f"a woven plan claims an exchange: {what}", member=None)
             for bar, what in claims)
    return [b for b in found if b is not None]


def dedup_dropped(plan: FormalPlan) -> list:
    """E15's plan half: the entries the planner's own `_dedup_entries` would drop from the plan's entries."""
    kept: list = _dedup_entries(entries=list(plan.entries))
    return [e for e in plan.entries if not any(e is k for k in kept)]


def _answers_away(plan: FormalPlan, brief: ResolvedBrief) -> bool:
    """Q3: answer_interval 8 (the octave) and yet an exposition entry answering out of the home key."""
    return brief.answer_interval == ANSWER_INTERVAL_OCTAVE and any(
        e.cause == _EXPOSITION and (e.local_key != brief.home_key or e.key_windows) for e in plan.entries)
