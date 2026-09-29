## 2026-09-29 (07:02) — N-voice parts core K6: foundation and closes by part

Stage K6 of the parts-based N-voice core (docs/Tier3_Design/nvoice_parts.md S9.1 S02/A37, S38, S39, S48, S50, S51, S53; S10.6 items 61-67; nvoice_parts_build.md K6), built under the operator's /goal delegation of 2026-09-28. Foundation and closes by part. No note moves.

Built:
- common/close_order.py, the ONE close order (item 61): each body's order, the bodies by their first part (the interim across bodies until W), the foundation last.
  - The retrieved final's draw (FinalCadenceRequest.compasses = close_compasses) and its render (line k -> close_parts[k], its seat window and floors) both read it. Before, these were two statements of the pairing (L017).
  - voice_layout.body_compasses is deleted.
  - S48's "planned gather seats" rule cannot apply before W: only artefact_row homes carry a gather, and SD, CS, X and CN already put distinct bodies through the close.
- The formation loader refuses a foundation that is not the formation's LAST part, or not the last of its body's order (item 62). Every shipped formation lists it last, so each remaining "last part" read (S50's final floor, S51's renderer keys; item 63) is a foundation read by construction.
- The root pins (spun spans and imitative episodes, S38), the close floor (S39) and the template close (S51/S53: soprano on the formation's first part, bass on its foundation; item 64) now read the FOUNDATION and the first part, not the register-low and register-top voices.
- plan_root_pins (the every-slot root planner) is deleted: it never had a production caller (item 65). The RootPin type stays.
- Docs: design rows and items 61-67, the build plan; an agent's sweep of the docs, readmes and stale src comments.
- Tests and tools: an agent swept them.
  - The formation-less test scorings that reach the K6 readers got their real formation (item 66).
  - Must-rejects for the new loader rule.
  - Reader tests on formations built past the loader, proving each reads the foundation rather than a rank (item 67).
- The test sweep found that the new loader rule read a body's order before `_body` had validated it (an empty order would have raised an IndexError, not a named refusal). It now runs after the body checks.
- The doc sweep flagged seven more stale src comments ("register bass", "top to bottom"). They were fixed, comments and assert text only.
- One re-point came after the confirming compose: cadence_gesture_render's seat-window compasses now read close_compasses (the render's own witness in the same function had proved close order == the old order). A three-set smoke on the final tree confirmed identity.

Witness (build plan S1.3, transient, removed before this commit):
- Each foundation / first-part read ran beside the rank read, and the close order beside the old present order: the root pin, the episode root pin, the close floor, the retrieved render and the template close.
- Coverage: the plan mirror's 82 plans (identical on master's checkout and this tree), a smoke over N2, SD and CS (every consort family: duo, trio, obbligato, the placeholder), the full Q1 compose and the chromatic probe.
- The witness fired 0 times.

Gate: 509 targeted tests pass (every changed test and tool test file, the new close_order test, the loader, root-pin, close-floor, final-seat, template-close and draw tests, the five periodic machinery tests, the chromatic tests); lawcheck clean on every edited file; pyflakes clean on the edited modules; M008 within the caps; validate OK. Q1: every set plus SD, performed pass, against q1/k5_after (compose tree = master 7021513ec): 1464 files identical, exit codes and file counts identical, no file only on one side. Chromatic probe: 32 of 32 identical. The prediction (identical) held.
