## 2026-09-15 (22:01) — #346 exact --bars built; A/B stopped on a pre-existing Picardy close defect

Branch s/f0346-exact-bars (uncommitted). Built route (b) per the operator's 2026-09-15 ruling:
the FINAL cadence draws its variant off its own stream (SEED_CADENCE_FINAL_SALT=431) from the
model's one statement of its inputs (CompositionModel.final_cadence_request; policy hook
final_running_subdivision overridden by device_schedule/periodic; canon returns None).
New planner/cadence_final_draw.py: draw_final_cadence (the one draw), final_span_bars,
appended_close_bars, assert_final_span_agrees (plan-time gate in formal_planner.plan).
driver narrows --bars and genre_length narrows a mined total by the final's own span;
ClosePlan no longer drawn at plan time. device_schedule plan_spine journey moved verbatim to
device_schedule_spine.schedule_key_journey (M008 room). Docs: runbook, compose --bars help,
planner_authority_specs AS BUILT notes, unified_close, cadence_planner spec, cadence_redesign,
compose_pipeline, register_authority_specs, bwv1054_genre, planner _readme.

Confirmed (every prediction held, 0 checker errors both sides): prelude C/1000 byte-identical;
--bars 32/31 -> 32/31 bars (master 29/28); prelude C/1001 and invention C/1000 differ only in the
last 2 bars; duetto C/1003 in the last 4; bourree/minuet 19 -> 18 with bars 1-16 identical;
sarabande Am/1000 (mined) 29 -> 32 bars, whole piece moves. Targeted tests 184 passed.

HARD STOP before delivery: Bob hears the branch sarabande close as broken (ends hanging on D5
over A2). Chaz: pre-existing double Picardy raise -- the grid's picardy_third slot already spells
C#5 and cadence_voice_geometry._apply_picardy adds another semitone. Same ~10% exposure on master
and branch (98 vs 99 of 1000 minor template-final seeds). A/B not delivered; operator to choose:
fix the Picardy defect first, or deliver on a seed that avoids it. Finding #0346 stays open.
