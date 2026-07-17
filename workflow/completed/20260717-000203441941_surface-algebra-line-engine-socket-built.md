## 2026-07-17 (00:02) — Surface algebra + line-engine socket built

Implemented the two Tier3 designs on branch s/surface-socket (external worktree).

SURFACE ALGEBRA (surface_algebra.md) -- src/surface/:
- Five frozen family interfaces + tables: register_layout (keyboard_4voice),
  RHYTHM (cantabile wrapping arioso_rhythm + the ONE new primitive dotted_compound),
  DEPLOY (voice_led_cantabile wrapping arioso_fill), ACCOMPANY (pulsing_triad wrapping
  pulse_accompaniment), VOICER (voice_led_veto = candidate_voicings).
- render_surface: ONE recipe-driven dispatch replacing the per-genre render_body ladder.
- Construction contracts (S6): assert_lead_in_band, assert_accompaniment_chord_tones,
  introduced_parallels -- falsifiable, each with a reject fixture.
- SurfaceRecipe hoisted to DOMAIN (common/domain_surface.py) so the brief/spec carry it
  A009-clean; surface_recipe_from_block loads it defensively from a genre YAML block.

"MINUTES" PROOF (S8) -- the siciliano:
- data/genres/siciliano.yaml: a surface: DECLARATION reusing four arioso primitives
  verbatim + one new rhythm (dotted_compound). Shape agreed with Bob (long-short-long
  6/8 lilt, two dotted-crotchet strikes/bar, LILT/RUN/REPOSE/CADENTIAL, Larghetto minor).
- Migration hook (S7.3): periodic.render_body routes to render_surface when brief.surface
  is set (guard-clause opt-in, byte-identical default). draw_arioso_sections gains
  uniform_melisma so a non-cantabile surface rhythm gets an all-melisma pitch plan.
- Isolation acceptance (render_surface, hand-built grid/spec/scoring) renders 4 clean
  voices, byte-reproducible, 2 strikes/bar, dotted lilt present -- all pass.

LINE-ENGINE SOCKET (line_engine_socket.md) -- src/realizer/:
- CompanionCtx + companion_of dispatch {drone|follower|walk|tacet}; LineRoles;
  frozen CarrierToken (swap()/boundary() differential reset, always-on seam fields, #0122).
- echo_follower: the carrier-swap follower. The 100*[parallel] ranking term DELETED and
  lifted into clean_own_side (find_pair_parallels as the single hard filter, widen-or-throw,
  throws ParallelUnavoidable never a silent parallel); echo(3)+smooth(1) ranks only clean
  candidates. Companion-EXEMPT from assert_run_realizes.
- realize_window (sub-bar chord windows, length-1 = today's degenerate); run_dialogue driver
  (per-window role flip + token threading).
- Tests promote the spike's 5 checks to fixtures (determinism, hard veto across the swap,
  hold-exemption, reset, no-fallback-throw) + an own-side E004 positive. The design spike
  (d:/downloads/spike) re-run: all 5 pass.

VERIFICATION (run once at the end):
- 23 new tests pass (12 surface, 11 socket); 74 regression tests pass (arioso full-pipeline
  byte-identical, periodic, brief, compose); lawcheck clean on all new/touched .py.

EAR-GATED REMAINDER (honest): the full-pipeline siciliano compose is blocked by an ORTHOGONAL
subject-generator gap -- no curated kopfmotiv rhythm template fits the 6/8 budget
(km_dur_cap=5/8, km_notes=[3,5]) for the suspensive/dotted archetypes. The subject's rhythm is
discarded (only its intervals feed the line), so this is a subject-generator template-coverage
concern, not a surface/socket defect. The doc's S8 acceptance is the isolation render (passes);
the audio audition + old-path deletion are the incremental ear-gated steps deferred to the operator.

BOB/CHAZ (isolation render): lilt unmistakable, cradle-rock 2/bar, arch + repose/cadential
shaping, clean register separation; melody samey bar-to-bar (a fixture-grid artifact of the
trivial i/iv harmony + the deterministic melisma-arch, not an algebra defect -- a richer
deployment is a future one-primitive extension).
