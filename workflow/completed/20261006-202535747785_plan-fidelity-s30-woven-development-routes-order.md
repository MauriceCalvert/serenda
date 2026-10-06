## 2026-10-06 (20:25) — Plan fidelity S30: woven development routes ordered by Bach's key-area transitions (the bars 19-20 jolt)

Step 6 of plan fidelity (the form faults Bob hears in every woven piece), each read against Bach first:
- Clipped ending: Bach's own (the woven final is a retrieved Bach final; 51 of his 166 4/4 finals arrive on beat 3). Discounted.
- Last third replaying the opening: 6.5% of part-bars vs Bach's 4.5%. Discounted by that count, but Bob hears whole shifted three-bar loops; re-measure as a whole-texture loop before any design.
- Pedal never leading after bar 8: 2.9% vs Bach 4.5%. Not a defect.
- Key jolt bars 19-20 (E minor -> G minor, no pivot): NOT Bach (iii -> v 0 and V -> IV 0 in 1,138 transitions). BUILT.

The cure: tools/mine_journey_transitions.py mines Bach's key-area transitions over the woven kin (54 movements) into data/mined/woven/journey_transitions.yaml; for a three-line frame, imitative_journey.draw_route orders each drawn development set by those transitions (imitative_journey_order.attested_order), and a set with no attested order is no route. Two-line genres pass no table: byte-identical.

Census vs nodes_s28: invention C 1 identical; 34 woven identical, 20 moved; 0 errors; no unattested step.
Bob (TO old / TN new trio_sonata C 2, ON new organ_trio C 2): all NOT FIT, but the named jolt is gone; every other fault is of a class TO also names (collisions, replayed last third, circling episodes, return without a dominant, clipped ending). Released on the cure.

Also fixed the pre-existing solo_line_engines_test failure: build_spans gained register_frame (KB3.6a), which the solo Form takes and does not forward.

Next plan-fidelity work waits on his countersubject re-sweep promotion (the gate in _prompts/continue_plan_fidelity.md). Record: plan_fidelity_spec.md S30.
