## 2026-09-29 (06:33) — N-voice parts core K5: pair policy by class; SpanRoles retired

Stage K5 of the parts-based N-voice core (docs/Tier3_Design/nvoice_parts.md S4.5, S5.1-S5.2, S9.1 S03/S13-S18/S28-S37/S76/A14, S10.6 items 52-60; nvoice_parts_build.md K5), built under the operator's /goal delegation of 2026-09-28. Pair policy by class; SpanRoles retired. No note moves.

Built:
- Formation.partner_side(runner, partner) -> above / below: within a body, the body's order; across bodies, the part order, the interim until K7's home windows (item 53). `free` waits for T1.
- The planner stamps the side on the texture (SpanTexture.runner_above, item 54); so do the chromatic probe's authored plan and the test builder. seat_target's lift reads it (above_runner).
- SpanRoles, span_roles and texture_roles are RETIRED (S03, item 57):
  - the render and every planner step after the texture read span_frame.texture_of(spec) (runner, principal, runner_above);
  - the steps before it (the hand-over bars, now carrier_changes over lead parts; the figure trajectory; the cell seats) read lead_part;
  - the owner-less mix carrier timeline and the chromatic probe take the top seat and the formation's principal.
  - About 20 readers were converted; roles parameters that went unread were dropped (the clearance hook, the support seat, the later windows).
- SecondVoiceRequest.fig_is_upper stays the families' one bool, set from the stamped side (item 55). A bool cannot say `free`, so its replacement lands with `free` at T1.
- figure_is_bass is SPLIT (S13/S18, item 56): the opening reads runner_is_foundation (a FUNCTION test), the weave envelope reads figure_below (a SIDE).
- Order rows come from Formation.order_pairs() (S36, item 58). The principal_runner rows and the A1 clearance hook stay on the runner/principal pair of EVERY pair class, oriented by the stamped side.
- S35's shared-only gate is DEFERRED to K7 (item 52). The design's premise for it ("every spun genre is one body") went stale when K2 added the SD set, and the gate would move SD before any geometry exists. The design's S5.1 sentence is corrected.
- Carried:
  - K7: the S35 gate, and whether #0264's clearance binds between distinct players;
  - K7: domain_formation.py at 78/80, whose split is owed before the window test;
  - K7/T1: the S2.4 split of register_script_costs (79/80);
  - KB3: the tacet-middle order row;
  - K9: the checker's crossing order (item 60).
- Docs: design items 52-60 and the S5.1/S5.2 notes; an agent's sweep of the normative docs, specs, readmes and guide.
- Tests and tools: an agent swept them (the retiring type's laws restated over partner_side / runner_above / texture_of; new partner_side, runner_above, pair-row and opening checks). The tools keep every output word.
- Source conversion: done by an agent to my API, and reviewed by me. The test sweep found one gap: carrier_timeline no longer refused a lead part outside the layout (the retired rank read had refused it). It is now refused, with a must-reject. It is an assert on invalid input, reached by no composed piece.

Witness (build plan S1.3, transient, removed before this commit):
- Each new read ran beside the old one: the side stamp, the chromatic probe's authored texture, carrier_changes, the order rows from order_pairs() against the old all-pairs scan, S76's pedal-holder side, and the S13 split.
- Coverage: the plan mirror's 82 plans (identical on master's checkout and this tree), a two-set smoke (SD_prelude's refusal message, which names the A1 row, included), the full Q1 compose and the chromatic probe.
- The witness fired 0 times.

Gate: 1134 targeted tests pass (every changed test and tool test file, the new partner_side, runner_side, texture_of and lead-part reader tests, the spun families' side tests, the five periodic machinery tests, the chromatic tests); lawcheck clean on every edited file (pyflakes clean on the edited modules, bar the pre-existing string annotations); M008 within the caps (register_script_costs 79, domain_formation 78, spun_cell 78, spun_weave 77); validate OK. Q1: every set plus SD, performed pass, against q1/k4_after (compose tree = master 904f59b2b): 1464 files identical, exit codes and file counts identical, no file only on one side. Chromatic probe: 32 of 32 identical. The prediction (identical) held.
