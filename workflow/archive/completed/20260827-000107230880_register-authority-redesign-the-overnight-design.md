## 2026-08-27 (00:01) — Register Authority redesign -- the overnight design doc

Overnight design session (operator directive: "the design is fundamentally flawed. redesign
the engine... write a document... do not make changes, just design").

DELIVERED: d:\downloads\register_authority.md -- the redesign of register / seam / obligation
architecture. Intended home docs/Tier3_Design/register_authority.md once approved. No code
changed; no worktree; design only.

METHOD: read the 3-day log + episode_register_seam_analysis.md; three very-thorough tree
audits (register decision surface; obligation/patch machinery; pipeline seams) -- every claim
in the doc carries file:line; a Bob design consult (musical opinion, operator-sanctioned;
verbatim verdicts in the doc's Appendix A); corpus numbers from planner_authority_measurements.

DIAGNOSIS: the engine has no register authority. Six independent local deciders (two
divergent register-target models under one name; episode register = ONE band sampled at
gap_start; entry planner's _search_anchor_grid literally grid-renders candidates and ranks by
check_piece fault count), patched by a ~28-mechanism post-hoc repair layer incl. three
near-identical whole-octave shift routines. Two seam-state contracts (SpunCarry vs
ctx.prev_seam -- NO episode seat reads prev_seam); five compass layers with a 24-st
seat-vs-checker disagreement. Verified dead code: plan_root_pins (root_pin Stage 1) has zero
production callers; the planner_authority S5 close engine (close_context,
assert_body_lands_on_tonic) is designed+tested+never called; GaitVariant.bass_targets never
produced. Episode solver has NO harmonic obligation term (flat non_chord_tone_cost only).
Deepest root: the corpus's 2.46 st/bar smoothness is REVOICING (the anchor/bass-function),
not octave choice -- the trajectory module's own measurement; our anchor is hardwired to the
root everywhere.

DESIGN: RegisterFrame (drawn per piece: per-voice homes, one apex via climax_placement + the
arc's existing register_apex fields, gather) + a closed register-EVENT vocabulary
(continuation/entry/sequence-walk/exchange/gather, per Bob) + a per-bar per-voice
RegisterScript solved globally (DP over span placements; subsumes the four
figure_register_trajectory special cases) + a SeamLedger proving every boundary (reach/order/
compass) at plan time, with a co-selection feasibility ladder (plan changes, never repairs).
Render contract: seats read the script; one seam-state object; one compass authority
(VoiceCapability); postconditions throw. Close: wire the existing unwired close-engine
handover; retrieved-final chosen by seam admission. Harmony: per-slot bass-function line
(root at arrivals, root/third inside patterns -- Bob's functional rule), arrival pins wired,
solver obligation term, advisory nets deleted, D013 dialect unified. Deletion schedule for
the whole repair layer, staged S0-S8, each gated on its fault class being provably
impossible. Perfection-ceiling ruling untouched.

NEXT: operator reads the doc; if approved, S0 is a mining run (5 named instruments M1-M5),
S1 builds frame+script+ledger dark (trace-only). Each stage is its own session per
way_of_working.
