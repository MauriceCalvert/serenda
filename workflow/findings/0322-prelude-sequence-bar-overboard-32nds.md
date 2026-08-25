---
id: 0322
slug: prelude-sequence-bar-overboard-32nds
severity: low
disposition: wontfix
scope: src/realizer, src/composition_model/device_schedule_seat, data/grammars/device_schedule
rules: []
blocked_by: []
---

# A device_schedule prelude spins the odd bar at 32nd currency -- "overboard, surprising"

## Repro

```bash
python tools/compose.py --genre prelude --home-key Am --seed 1000 --mechanical --no-pdf --out out
```

Bar 16 of `prelude_Am_1000` (a `D.sequence.up` / `spun_parallel` bar) is realised at **32nd**
currency: 16 upper-voice notes in a 2/4 bar (durations `0.03125`), against the ~8 notes (16ths) of
its neighbours -- e.g. bar 17, the SAME device block, has 8. The trace's `realise` leaves show it:
`spun_parallel /b16-16  16 v0` vs `spun_parallel /b17-17  8 v0`.

Operator ear on the audition (2026-08-23): **"the 1/32 in bar 16 are a bit overboard ... not
formally wrong, just surprising."** It is a taste/perception defect, not a checker fault -- the bar
validates clean.

## Not the climax diminution, and not the #0207 gather

Established while building the #0207 pedal gather (which is at bars 18-20, a different region):

* Bar 16 is **byte-identical to the pre-gather baseline** -- the gather did not cause or change it.
* It is **not** the climax `diminish_cell` wave: for this piece no block qualifies as the climax
  (`climax_block` declines -- the far-point sequence block ends past the 0.75 latest-end bound), so
  nothing calls `diminish_cell`. The 32nds come from the ordinary spun-figure realisation, not the
  climax transform.

So the density is the figure's own per-bar currency: `realize_resolve.resolve_currency` /
`resolve_run_len` over the drawn cell's mined rhythm decides how many notes fill each bar, and this
bar lands on 32nds while its neighbours sit at 16ths. The corpus preference is the standing "32nds
sparingly" complaint (already cited in `device_schedule_climax.py`): the occasional 32nd is fine,
but a whole bar of them where the surrounding texture is 16ths reads as a jolt.

## What a fix session should establish (root, not symptom)

Why does THIS bar resolve to 32nds while its block-neighbour does not -- is it the drawn cell's
coupled rhythm, the currency-conditioning (`condition_currency`), the develop mode, or the
notes-per-run draw? Then decide the canonical lever: cap the spun figure's per-bar currency at the
genre grain (`base_subdivision`=16) unless the corpus warrants a wave, or bias the cell/rhythm draw
away from the isolated 32nd bar. Ear-gated (E003): the target is the operator not hearing an
isolated "overboard" bar, measured on renders, not a note count.

## Acceptance

A prelude sweep where no bar spins at 32nd currency in isolation (a 32nd bar only where the
surrounding texture supports it), gated by the operator's ear. A reject fixture: a piece with a lone
32nd bar amid 16ths must be flagged/avoided by whatever lever the fix adds.

## Resolution

Triaged **wontfix** on 2026-08-25 in the findings-drain pass: deferred ear/design work the operator chose not to pursue now.
