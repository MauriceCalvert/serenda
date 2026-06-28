---
id: 113
slug: development-noodles-needs-direction-and-conversation
severity: medium
scope: src/episode (figuration direction), src/planner (arc/function), src/mix (lead)
rules: [D005, D009, A003]
blocked_by: []
disposition: superseded
---

# The sinfonia development noodles — it needs DIRECTION + CONVERSATION, not less density

## Thesis (operator, road 2/3; supersedes the density framing of #0107)

The joint-3 development (sinfonia, the Am span bars 14-18) reads as three
simultaneous noodlers: dense, mushy, aimless 16th-fill. **Noodling is a
DIRECTION problem, not a note-count one** — #0107 proved thinning gives "sparser
noodling," not music (gate-figuration-by-function was BUILT and ear-REJECTED:
"almost worse, still far too dense, mushy, noodling"; the mush is the two
THEMATIC voices both figuring at once, which thinning the foundation does not
touch). The cure is direction and conversation:

1. **Phrase goals** — figuration climbs/falls toward a target (a registral apex,
   a cadential arrival), so a line GOES somewhere instead of milling.
2. **Motivic shape** — figures relate to the subject head / a developing motif,
   not generic 16th-fill (the distinctive-head-inaudible problem, cf. #0070).
3. **Lead handed between voices BY PHRASE** — one voice carries a clear gesture
   while the others genuinely recede (real figure/ground), at most one figuring
   voice at a time (maybe two in explicit dialogue). Couples with #0108 (the mix
   lead must then track the active voice, render-only).

## Audit of existing machinery (chaz's rule — much of "direction" is latent)

- **Tension curve / arc** (`planner/arc_planner`): `DramaturgicArc.tension_curve`
  is consumed only by `episode_planner._compute_register` (register width) and
  the function-preference DP; `register_apex_upper/lower` + `climax_bar` are
  COMPUTED BUT UNWIRED into the episode line. The natural direction source.
- **Contour targets** (`solver_types._compute_contour_targets`): WIRED into the
  pair/path solve, but `PairVoiceInput.contour_apex`/`contour_apex_pos` are
  HARDCODED defaults (4, 0.65) — never derived from the arc, the phrase, or a
  cadence. The readiest hook: feed per-rep apex height/position from the arc so
  each phrase's line arches toward a goal aligned with the drama.
- **Function schedule** (`planner/function_preferences`, `function_schedule`):
  the lead/follower/walking/filler row is drawn per phrase and read per rep
  (`render_repetition.func_row`); `derive_tessitura_targets` exists but is F5
  (not consumed). The handoff structure is present.
- **Figure selection** (`figure_select.figure_targets_for_voice`,
  `render_knots._figure_targets`): chosen by interval/span + density only,
  INDEPENDENT of the subject head — no kopfmotiv coupling (#0070).
- **Density** (`render_repetition` transform schedule -> `DENSITY_BY_TRANSFORM_TYPE`):
  WIRED and live, but NOT tension-derived.
- **LeadSchedule** (`entry_planner`): entry-grid lead rotation; the phrase-grid
  lead lives in `FunctionSchedule`.

## Direction (not yet built)

Build at source (D009, phrase_index-keyed; D005, computed from budget): the
clearest first lever is **arc-driven contour direction** — derive
`contour_apex`/`contour_apex_pos` per rep from the arc's tension at that bar so
the development's lines climb toward registral goals (a soft cost; cannot cause
infeasibility). Then **motivic figures** (relate the gap figure to the subject
head) and **phrase-level lead handoff** (one figuring voice at a time). Revive
#0108 once a clear active voice exists.

## Acceptance

The Am development (bars 14-18) reads as conversation with direction — not three
noodlers. Bob's written assessment, then the operator's audition. Ear-gated; do
not regenerate the sinfonia goldens until approved.

## Relation

Supersedes the density framing of [[0107-joint3-development-over-dense]]
(wontfix). Couples [[0108-render-mix-lead-not-tracking-active-voice]] (open).
Builds on the clean register layer [[0111-instrument-capability-must-be-upstream-input]]
(Stage 0/1 landed) intends to provide.

## Superseded

The road2 contrapuntal-function direction (give development "direction and
conversation" via the function/role schedule) was ear-rejected by the operator
and excised on 2026-06-28 (branch `s/excise-3voice`): three-voice texture is a
failure, the composer is 2-voice again. The function model is gone, so this
finding's approach no longer has a home. Its render-mix lead concern is resolved
separately by [[0108-render-mix-lead-not-tracking-active-voice]] (implemented).
