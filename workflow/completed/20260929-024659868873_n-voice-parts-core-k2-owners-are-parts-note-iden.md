## 2026-09-29 (02:46) — N-voice parts core K2: owners are parts (note-identical) + the every-part report

Stage K2 of the parts-based N-voice core (docs/Tier3_Design/nvoice_parts.md S4.1-S4.3, S10.2; nvoice_parts_build.md), built under the operator's /goal delegation of 2026-09-28. Owners are parts. No note moves.

Built:
- S2.4 splits (M008): OwnerTurn / OwnerSchedule / of_bars moved to common/domain_owner_schedule.py; PeriodClock / two_voice_clock moved to planner/owner_clock.py; 18 importers re-pointed, no re-export.
- OwnerTurn.owner is a PART index (formation part order). New fields co_owner (none before A3b) and mark (the hand-off marks, planned from T1), plus OwnerSchedule.lead_by_bar() and its refusals.
- Owner SELECTORS in the three texture presets: owners.rotation [first_in_order, foundation], plus pedal / develop / spin / migration. Formation.first_in_order() and select(); planner.owner_clock.owner_parts resolves the selectors on the piece's formation. period_pair and even_split run over the rotation; the device, solo (solo_lead_part), arch HEAD / GATHER / PEDAL owners go by selector.
- Scoring.formation carries the formation (set by scoring_from_formation), the first reader of design S10.6 item 18.
- FigurationSpec.lead_role stays the role string until K3. domain_owner_schedule.lead_role_of is the one bridge (first part -> soprano, foundation -> bass, any other part refused). texture_plan asserts that the owner part IS the runner voice.
- The ISA's develop assert was removed (the preset decides). The pedal guard was kept and reworded; the pedal spec emits the owner it is handed.
- S95: the gather's genre list _GATHER_SLICES became the preset key pre_cadence_gather (M010).
- The kept census tools map parts back to their role labels; plan_census_arch and the S1.1a reporter pass the owner parts.
- New Q1 set SD: prelude, toccata and arch on duo_2 consorts (the spun Forms off the keyboard). Its baseline was composed on master before any K2 edit.
- The K2 deliverable, tools/nvoice_parts_ours.py (with test): the census ruler on OUR plans. The plan mirror's owner turns are proved equal to the composed .trace's; marks are measured at the PLANNED hand-offs with the census's handoff_marks (promoted from _marks).
- Docs: grammar (OwnerTurn, texture_preset owners and gather), definitions (tenure laws over the rotation, Owner Selectors, Pre-Cadence Gather, owner causes), vocabulary (owner = part, hand-off, marks, co-owner, rotation), the src/common and src/planner readmes, design S10.6 items 28-33, and the build plan (K2 as built; S58/A35 moved to K3).
- Tests: an agent swept 30+ test files (owners as parts, selectors, preset fixtures and must-rejects).

THE REPORT over N2 (tools/nvoice_parts_ours.py; to Chaz and the operator, never Bob; `report` at the pre-core genres, never required): 17 pieces, 16 with an owner schedule (the invention plans none until K10).
- Every part holds a tenure run (2 bars or more): 11 of 16.
- Every part holds a tenure run ENTERED by a marked hand-off: 4 of 16.
- Planned hand-offs: 90, of which 36 unmarked. Marks, multi-label: echo 50, yield 7, entry 0, cross 0.
- By genre:
  - arches 4/4 on both counts;
  - preludes: the lower part holds a tenure run in 6/8 but a marked-entry one in 0/8;
  - toccatas: 3 of 4 have ONE run, the upper part leading throughout (the fixed leaping bass, design S4.2's reason the toccata stays `report`).

Gate: 1790 targeted tests (the K2 set, the census and kept tools, the 5 periodic machinery tests, lawcheck) pass; lawcheck clean (the new tool nvoice_plan_blocks trimmed back to 80 statements); validate OK. Q1: every set, performed pass, plus the new SD set, against the K1 baseline (SD's own on master): 1464 files identical, refusals identical by message (58 compose logs differed only by the copied baseline folder's path, checked line by line). The prediction (identical) held.
