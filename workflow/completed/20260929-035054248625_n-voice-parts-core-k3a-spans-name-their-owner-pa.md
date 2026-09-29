## 2026-09-29 (03:50) — N-voice parts core K3a: spans name their owner part; the mix reads the owner schedule; dead code gone

Stage K3a of the parts-based N-voice core (docs/Tier3_Design/nvoice_parts.md S9.1, S10.6 items 34-40; nvoice_parts_build.md K3), built under the operator's /goal delegation of 2026-09-28. A span names its owner PART; the mix reads the owner schedule; dead code gone. No note moves.

K3 is cut in two halves, one Q1 read each (design item 34). K3a is below. K3b (SpanTexture over parts; the render, events and lanes reading it) follows. partner_side (S13-S18, S76) moved to K5/K7: no distinct-body side geometry exists before K7's homes.

Built:
- C1 dead code, by an agent:
  - A32: SpinFrame / spin_frame deleted.
  - A33: the derivation prelude's test-only chain (derivation_pool, material_ledger, derivation_scheduler, derivation_regions, prelude_derivation_test) and ornament_cell deleted.
  - S77: realize_dialogue and socket_fixtures deleted, with the socket checks that only exercised them.
  - A15: the carrier token's swap / boundary / advance_carrier and its never-read lead_seat deleted.
  - RealizeRoles keeps pos_midi and inst_high; LineRoles loses tradeable and yields_on_parallel.
  - The composition guide was rebuilt.
- C2 (A24): TWO_VOICE_CONTRACTS(_BUILT) renamed CONTRACTS(_BUILT). A contract binds the runner and its principal at any part count.
- C3 (S58): FigurationSpec.lead_role (the role word) is replaced by lead_part, the owner part index (item 35).
  - lead_part is None on the Forms with no owner schedule; their figure rides the top seat as before.
  - Deleted: lead_role_of (the K2 bridge), FIGURATION_LEAD_{SOPRANO,BASS,RANK,ROLES}, and FigurationSpec.anchor_bar (A33's only writer, item 40).
  - span_roles ranks the part by the seat it occupies; an inner part is refused (item 36).
  - The device ISA spends owner parts. Its pedal guard is now "one owner, never the foundation": realise_device takes the foundation (item 38).
  - prelude_arch stamps the parts. texture_plan's bridge is now lead_part == owner.
- The trace prints the formation's label: (Formation.label_of), and the label's initial on the op line (item 37).
  - TreeInputs, emit_plan_tree, block_node and op_line carry the formation.
  - The L2s line reads Scoring.formation.
- C4 (S80, A26): resolve_mix_plan takes the plan's owner schedule. The lead sources (item 39):
  - the spun Forms read mix_resolve_carrier.owner_timeline;
  - the imitative Forms read entries;
  - the owner-less figuration Forms keep the spans' carriers.
  - A plan with both entries and owners is refused.
  - lead_timeline with no entries is refused; its voice-0 default was A26's.
- Docs:
  - the design's S58/A35/A26 rows and items 34-40;
  - prelude_voices.md's supersession row;
  - an agent's sweep of the live docs, specs, readmes and guide.
- Tests and tools: an agent swept them. It also fixed a builder-sweep test that was already failing (it counted 27 builders but exercised 26, missing a_textured). texture_plan's runner-voice assert is now unreachable (span_roles seats the figure on the owner part or refuses); it goes with K3b's rewrite of span_texture. The tools keep their words and keys (the lead_role column is printed from the formation's labels).

Gate: 1021 targeted tests pass (every changed test file, the edited tools' tests, the five periodic machinery tests, the chromatic tests, the spun and pedal render tests); lawcheck clean on every edited file; M008 measured directly on every edited module (device_schedule_plan_tree.py 79 -> 80, at the cap); validate OK. Q1: every set plus SD, performed pass, against q1/k2_after (compose tree = master 2fe38d4ad): 1464 files identical, exit codes and file counts identical, no file only on one side. The chromatic probe (not a Q1 set; it enters realize_span through realize_authored) was run on master's main checkout and on this tree: 32 of 32 files identical. The prediction (identical) held.
