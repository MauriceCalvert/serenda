"""The woven plan's FIELD WHITELIST (docs/Tier3_Design/fortspinnung/plan_fidelity_spec.md S7, check R4 woven_plan_field_whitelist).

A woven piece is planned by the same planner as a block-rendered one, but the weave reads only some of what it plans.
A plan field the woven path never reads is a planned fact that cannot sound. So every field of every FormalPlan,
DramaturgicArc, EntrySpec, EpisodeSpec, CadenceSpec and ResolvedBrief on a woven plan is, in this order:

  (a) listed in ``WOVEN_READERS`` with the module that reads it on the woven path -- the weave, ``driver_weave``, the
      driver's woven branch, the cadence renderer the woven path calls (``driver_pipeline.cadence_notes``), the mix,
      the annotation; for a BRIEF field also the planner, the pair draw and the model, which plan the woven piece from
      it (``tests/woven_plan_contract_test.py`` confirms each module really reads ``.<field>``);
  (b) equal to its empty value: its declared default, or, for a field with none, its falsy value (None, False, 0,
      "", an empty container) -- or, for the two brief fields whose resolver default differs from the dataclass's,
      that resolver default (``RESOLVER_DEFAULTS``, ``brief.brief_resolver``);
  (c) named in ``PENDING_FIELDS`` with the ruling it awaits (spec S7's list; "S7" / "S12" where the spec names no R
      number) and the deviation member that names it, None where the vocabulary has none.

Fields are enumerated with ``dataclasses.fields`` (``planner.woven_plan_contract``), so a NEW field is in none of the
three until it is listed here, and is reported UNRECORDED.
"""
from dataclasses import dataclass

from common.domain_deviation import Deviation


@dataclass(frozen=True)
class PendingField:
    """A populated field the woven path does not read, owed a ruling: ``ruling`` ("R5", or the spec section that
    names it where the spec gives no R number), ``member`` (the deviation that names it, None if the vocabulary has
    none) and ``why``."""
    ruling: str
    member: Deviation | None
    why: str


_DEAD: str = "a dead plan field: deleted from the woven plan or given a reader (spec S12)"
_BLOCK: str = "a block-path EpisodeSpec field the weave never reads (spec S7)"

# "Class.field" -> the module (dotted, under src/) that reads the field on the woven path.
WOVEN_READERS: dict[str, str] = {
    "FormalPlan.genre": "annotation.build_header", "FormalPlan.voice_count": "checker.woven_line_fidelity",
    "FormalPlan.total_bars": "driver", "FormalPlan.body_bars": "weave.weaver",
    "FormalPlan.bar_length": "driver_woven_input", "FormalPlan.entries": "weave.weaver",
    "FormalPlan.episodes": "weave.weaver", "FormalPlan.cadences": "driver_weave_attempt", "FormalPlan.arc": "weave.weaver",
    "FormalPlan.harmonic_grid": "weave.weaver", "FormalPlan.owner_schedule": "driver_outputs",
    "FormalPlan.presence_rests": "weave.weaver", "FormalPlan.march_follows_plan": "weave.weave_complex",
    "FormalPlan.episode_idiom": "weave.weave_realise",
    "FormalPlan.part_homes": "driver_weave",
    "DramaturgicArc.tension_curve": "driver_pipeline", "DramaturgicArc.register_apex": "weave.weaver",
    "EntrySpec.bar": "weave.weaver_search_steps", "EntrySpec.local_key": "weave.weaver_station",
    "EntrySpec.lead_voice": "weave.weaver_station", "EntrySpec.treatment": "weave.weaver_station",
    "EntrySpec.delay": "weave.weaver_station_stretto", "EntrySpec.entry_bars": "common.entry_window",
    "EntrySpec.stretto_options": "weave.weaver_station_stretto",
    "EntrySpec.octaves": "common.imitative_parts", "EntrySpec.key_windows": "weave.weave_record_entry",
    "EntrySpec.cause": "mix.duo_trades_plan", "EntrySpec.combination": "checker.woven_device_fidelity",
    "EntrySpec.sounding_parts": "mix.mix_resolve_timeline", "EntrySpec.varied": "weave.weaver_station",
    "EpisodeSpec.start_bar": "weave.weave_march_plan", "EpisodeSpec.bars": "weave.weave_march_plan",
    "EpisodeSpec.from_key": "weave.weave_record_body", "EpisodeSpec.to_key": "planner.woven_plan_contract",
    "EpisodeSpec.start_offset": "weave.weave_march_plan", "EpisodeSpec.sequence_step": "weave.weave_march_plan",
    "EpisodeSpec.harmonic_progression": "planner.harmonic_planner_lines",
    "EpisodeSpec.material": "weave.weave_walk_frame_build", "EpisodeSpec.laps": "weave.weave_ep_authored",
    "EpisodeSpec.returns": "weave.weave_ep_authored",
    "CadenceSpec.bar": "cadence.cadence_render_pipeline", "CadenceSpec.cadence_type": "cadence.cadence_template",
    "CadenceSpec.local_key": "cadence.cadence_render_pipeline", "CadenceSpec.suspension": "cadence.cadence_voice_geometry",
    "CadenceSpec.bars": "cadence.cadence_render_pipeline", "CadenceSpec.octaves": "cadence.cadence_renderer",
    "CadenceSpec.template": "cadence.cadence_template", "CadenceSpec.tells": "cadence.cadence_render_pipeline",
    "CadenceSpec.weight": "cadence.cadence_select", "CadenceSpec.voicing": "cadence.cadence_voice_geometry",
    "CadenceSpec.third_quality": "cadence.cadence_voice_geometry", "CadenceSpec.retrieved": "cadence.cadence_gesture_render",
    "CadenceSpec.gather_target": "cadence.cadence_gesture_render", "CadenceSpec.body_floor": "cadence.cadence_gesture_render",
    "ResolvedBrief.genre": "driver_pipeline", "ResolvedBrief.affect": "driver_pipeline",
    "ResolvedBrief.mode": "subject_source_dcp_select", "ResolvedBrief.home_key": "weave.weave_complex",
    "ResolvedBrief.subject_key_path": "composition_model.imitative", "ResolvedBrief.archetype": "subject_source_dcp",
    "ResolvedBrief.metre": "weave.weaver", "ResolvedBrief.voice_count": "planner.formal_planner",
    "ResolvedBrief.thematic_voices": "driver_weave_attempt", "ResolvedBrief.subject_length_bars": "composition_model.imitative",
    "ResolvedBrief.inversion_distances": "planner.formal_planner", "ResolvedBrief.stretto": "planner.exhibition_ledger",
    "ResolvedBrief.opening_degree": "subject_source_dcp", "ResolvedBrief.harmonic_rhythm": "subject_source_dcp",
    "ResolvedBrief.scope": "composition_model.imitative", "ResolvedBrief.exordium": "composition_model.imitative",
    "ResolvedBrief.seed": "driver_weave", "ResolvedBrief.rhythmic_archetype": "composition_model.base",
    "ResolvedBrief.humanisation_intensity": "driver_outputs", "ResolvedBrief.tempo_bpm": "driver",
    "ResolvedBrief.tempo_term": "output.score_source", "ResolvedBrief.occasion": "annotation.build_header",
    "ResolvedBrief.idiom": "annotation.build_header", "ResolvedBrief.consort": "driver_resolve",
    "ResolvedBrief.consort_layout": "driver_resolve",   # 220d8dae1: the layout the driver binds the scoring with
    "ResolvedBrief.subject_prizes_only": "driver",   # c8761d3ee: driver._planned walks the committed prize frames
    "ResolvedBrief.title": "output.score_source", "ResolvedBrief.lead_strategy": "composition_model.imitative",
    "ResolvedBrief.continuous_flow": "cadence.cadence_interior_span",
    "ResolvedBrief.confirm_key_seams": "composition_model.imitative",
    "ResolvedBrief.carry_interior_cadence": "cadence.cadence_interior_span",
    "ResolvedBrief.episode_sequences": "composition_model.imitative", "ResolvedBrief.woven_idioms": "composition_model.imitative",
    "ResolvedBrief.device_grammar": "planner.exhibition_ledger",
    "ResolvedBrief.body_bars_range": "planner.formal_planner",
    # his R12 (2026-10-05): the four fugal woven genres name no answer_interval (the default 5); the invention names
    # 8, bound 2026-12-15 (the subject source answers at it, `subject_source_answer`). The planner reads the genre's
    # own key for the exposition labels, and the brief's echo is read by the contract's Q3.
    "ResolvedBrief.answer_interval": "planner.woven_plan_contract",
    "ResolvedBrief.cadence_vocabulary": "composition_model.imitative", "ResolvedBrief.intricacy": "subject_source_dcp",
    "ResolvedBrief.deploy_mirror_stretto": "common.domain_plan", "ResolvedBrief.draw_offset": "driver_pipeline",
    "ResolvedBrief.invertible": "subject_source_dcp", "ResolvedBrief.subject_stem": "subject_source_dcp",
    "ResolvedBrief.subject_library": "subject_source_dcp", "ResolvedBrief.subject_rhythm_source": "subject_source_dcp",
}

# "Class.field" -> the value `brief.brief_resolver` writes when the genre file names nothing (it is not the dataclass
# default, so (b)'s declared-default test would miss it).
RESOLVER_DEFAULTS: dict[str, object] = {"ResolvedBrief.cell_source": "mined", "ResolvedBrief.cell_kind": "figure"}

# "Class.field" -> the ruling a populated value awaits (spec S7's pending list, plus the dead fields S12 names).
PENDING_FIELDS: dict[str, PendingField] = {
    "FormalPlan.coverage_validated": PendingField("S12", None, _DEAD),
    "FormalPlan.rotation_owners": PendingField("R10", None, "a hard per-turn owner (R10/R18)"),
    "DramaturgicArc.climax_bar": PendingField("R11", None, "arc.climax_bar has no consumer"),
    "EntrySpec.register": PendingField("S7", None, "the weave seats by part homes, never the entry's register"),
    # EntrySpec.overhang / start_offset / carry left this list with his R5 (2026-10-05, spec S26): DELETED for woven
    # plans, the planner grants a woven entry no overhang, so they are empty (case (b)).
    "EpisodeSpec.lead_voice": PendingField("R18", Deviation.UNREAD_EPISODE_PAIR, "FRAGEN draws its own roles"),
    "EpisodeSpec.follower_voice": PendingField("R18", Deviation.UNREAD_EPISODE_PAIR, "FRAGEN draws its own roles"),
    **{f"EpisodeSpec.{name}": PendingField("S7", None, _BLOCK) for name in (
        "skeleton", "transposition_interval", "repetition_count", "fragmentation_schedule", "transform_schedule",
        "follower_transform_schedule", "register", "opening_octave", "pl_offset", "exchange_at",
        "pseudo_third_voice", "implied_polyphony", "target_pitch_level")},
    "EpisodeSpec.device": PendingField("S7", None, "no woven module reads it (D.modulate contradicts H7)"),
    "EpisodeSpec.root_pin": PendingField("R14", Deviation.ROOT_PIN_SUPERSEDED, "root_pin against W1's third seat"),
    "CadenceSpec.slot": PendingField("S12", None, _DEAD + "; read only by the plan invariants and the trace"),
    "CadenceSpec.strength": PendingField("S12", None, _DEAD + "; legacy, superseded by weight, read by the trace"),
    "ResolvedBrief.opening_octave": PendingField("S7", None, "the block exposition's octave; the weave seats homes"),
    "ResolvedBrief.subject_modulates": PendingField("S7", None, "no woven reader"),
}
assert not set(WOVEN_READERS) & set(PENDING_FIELDS), (
    f"a field is both read and pending: {sorted(set(WOVEN_READERS) & set(PENDING_FIELDS))}; it is one or the other")
