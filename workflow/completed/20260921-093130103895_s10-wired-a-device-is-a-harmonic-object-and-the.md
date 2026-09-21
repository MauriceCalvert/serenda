## 2026-09-21 (09:31) — S10 wired: a device is a HARMONIC object, and the phrase-aligned guess was 1 in 19

S10's device reduction had one hole its own text named: **where a run SITS was not measured**, and
S10.4 wrote down the guess it would otherwise be built on -- *any interior phase may carry one*.
Measured now against both tilings, over all six preludes and 19 runs:

| against the prelude's own phases | | against its key regions | |
|---|---|---|---|
| fills a phase exactly | **1 / 19** | lies inside ONE region | **14 / 19** |
| stays inside one phase | 7 / 19 | crosses a key boundary | 5 / 19 |
| starts where a phase starts | 4 / 19 | starts where a region starts | 3 / 19 |

**The guess was wrong, and wrong sharply. A device is a HARMONIC object, not a phrase object.** It
lives inside one key and lines up with the phrase tiling at neither end -- a run's first bar falls in
an excursion 10 times, a home stretch 5, an opening 3 and a pedal block once, across seven different
phase names. A generator built to the flagged assumption would have aligned a run to a phase, which
the family does 1 time in 19. The five that cross all start in the last third of their own region and
land in the next key; two of them could not have fitted at all.

BUILT ON THAT. `solo_line_devices.draw_devices` seats whole shapes inside key regions;
`common.domain_devices` holds the shape record. A shape is its two classes, its length in bars and
the bar OFFSETS of its chords, drawn as ONE record -- the mine held each run at its own bar numbers,
which is why nothing could use them, and drawing a length from a band plus a pair from a histogram
would compose a device nobody wrote (the `bars_per_phase` fault one layer down). Only a run whose
chords fall one to a bar can be laid, `PlanDevice` holding one chord per bar: **`sequential` 9 of 9,
`spun` 4 of 10**, the rest waiting on S3c's beat-3 clock. Promoted under R7 with the placement
numbers beside them.

THE PARKED BUILDERS NOW RUN, AND RUNNING THEM FOUND TWO FAULTS NOTHING ELSE WOULD HAVE.
`solo_line_rules_{parts,plan}.py` were untracked and incomplete (they imported a `draw_devices` that
did not exist). They now assemble a whole `ModelPlan` from the rules -- form from the archetype, key
regions from the promoted arc, devices from the device grammar, surface still borrowed from a model
file. The faults:
  * the key-region tiling DROPPED ITS FINAL RETURN EDGE, so `zip(..., strict=True)` refused every
    call it was ever given; nothing had called it.
  * it read `away_length_fraction` (per region) and ignored `home_share` (the whole), so a 46-bar
    `spun` piece put two two-bar regions away and came home for **0.90** of its own bars against the
    family's 0.667-0.810. A per-part band does not bound a total. Both bands now hold over 200 seeds
    per archetype: `sequential` 0.669-0.800, `spun` 0.677-0.810.

WHAT IT PRODUCES. `sequential` draws 80-98 bars, 9 phases, 3-6 devices; `spun` 46-48 bars, 8-9
phases, 1-3 devices. Those lengths are the family's own: 1009 and 1010 are 88 and 91 bars, 1007 and
1008 are 42 and 63.

NOT ON THE COMPOSE PATH, deliberately. `_plan` in `solo_line.py` still calls `model_plan`, because
S6.4's *"wiring is one atomic step, after S4 and S5"* still holds and S5 is not built. What landed is
the missing piece plus a gate around it.

Gates: `tests/solo_line_devices_test.py` 29 checks (10 refusals), `tests/solo_line_rules_plan_test.py`
14 checks (2 refusals); the R7 promotion test and the piece-free valve green; lawcheck clean, every
new module well under M008 (25 / 50 / 55 / 28 statements against the cap of 80).
