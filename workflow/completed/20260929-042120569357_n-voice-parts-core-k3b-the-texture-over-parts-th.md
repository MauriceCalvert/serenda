## 2026-09-29 (04:21) — N-voice parts core K3b: the texture over parts; the render and register plan read it

Stage K3b of the parts-based N-voice core (docs/Tier3_Design/nvoice_parts.md S9.1 S03/S26/S27/S78/S79/A9, S10.6 items 41-44; nvoice_parts_build.md K3), built under the operator's /goal delegation of 2026-09-28. The texture is planned over the formation's parts, and the render and the register plan read it. No note moves. K3 is complete; partner_side (S13-S18, S76) waits for K5/K7 (item 34).

Built:
- Formation.principal_of(runner) (S4.5, before the home windows, item 41):
  - the foundation, if it is not the runner;
  - else the other end of the runner's body order;
  - else the first other part in part order.
  - Every other part is a candidate until K7 resolves the windows. A foundation running from the middle of its body order is refused.
- texture_plan seats the owner part as runner and the formation's principal beside it. It no longer reads the rank roles; its runner-voice assert (unreachable since K3a) went with them.
- SpanTexture keyed by part (S27, item 43): SeatRole.part, tacet_parts, seated_texture(runner=, principal=).
  - New sounding_secondaries. The render refuses a span that seats one (the harvested S2.14 guard: secondaries are planned from T1 and rendered from S3a).
  - The spun render keys its lines by every seated part (A9).
- span_frame.texture_roles (item 42): the SpanRoles binding read off the planned texture.
  - It is read by the register events, lanes, later windows, seam ledger and script costs, the companion seed, and the pedal, spun and dialogue renders.
  - Two tautological asserts (companion_state, register_script_costs) went.
  - The four readers that run before the texture is planned keep span_roles on lead_part.
- M008 (item 44): PartBinding / FormationBinding moved to common/domain_formation_binding.py (no re-export; 11 importers re-pointed), so the pair queries stay on Formation as S4.5 places them.
- Docs: the design's S26/S27/A9 rows and items 41-44; the common and register readmes; the three docs naming the binding's module.
- Tests and tools: an agent swept them. Two must-rejects that guarded the deleted tautological asserts are restated as the positive law (the seed threads, and the script scripts, the texture's principal, shown on a texture whose principal differs from the rank walk). It added:
  - the S2.14 fixture: a texture whose runner differs from what span_roles derives renders on the texture's runner;
  - the principal_of table and its refusals;
  - the render-guard must-reject.

Witness (build plan S1.3, transient, removed before this commit):
- The part reads ran beside the rank reads on every call: principal_of against span_roles' walk in texture_plan, and texture_roles against span_roles in every reader.
- Coverage: the plan mirror's 82 plans (78 built and 4 refused, identical on master's checkout and this tree), the full Q1 compose, and the chromatic probe.
- The witness fired 0 times.

Gate: 783 targeted tests pass (every changed test file, the new formation_principal and texture_roles tests, the post-texture readers' tests, the five periodic machinery tests, the chromatic tests); lawcheck clean on every edited file; M008 measured directly on every edited module; validate OK. Q1: every set plus SD, performed pass, against q1/k3a_after (compose tree = master a230511ce): 1464 files identical, exit codes and file counts identical, no file only on one side (the first K3b compose refused every spun piece on a seat read left unrenamed in companion_state; fixed, recomposed). Chromatic probe: 32 of 32 files identical to K3a's. The prediction (identical) held.
