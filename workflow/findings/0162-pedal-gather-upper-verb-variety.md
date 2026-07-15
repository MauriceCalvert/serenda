---
id: 0162
slug: pedal-gather-upper-verb-variety
severity: low
disposition: open
scope: src/figuration/figuration_pedal.py, data/grammars/device_schedule/base_recipes.yaml
rules: [A003, D003]
blocked_by: []
---

# The pedal gather realises arpeggio only; the mined upper-verb distribution (arpeggio + scale) is not honoured

The device-schedule VM (device_schedule_executor.md S4/S10) has the `pedal` device DRAW its
upper verb from `expands` per bar, and the mined distribution is roughly
`{V.arpeggio ~60, V.scale ~40}`. But the shipped pedal renderer (`figuration_pedal._render_pedal_span`)
realises the **arpeggio family only** — it builds a continuous arpeggio figure over the drone/walk
bass and has no per-bar scale variant. So drawing `V.scale` and labelling a gather bar with it
would be a D003 lie (the trace would claim a verb the renderer never realised).

To stay honest this pass, `D.pedal.expands` ships as `{V.arpeggio: 100}` (S13), so the draw always
yields the realisable verb and the trace tells the truth. The consequence: every pedal gather is an
arpeggio figure; the mined scale-flavoured gathers do not occur, so the gather has less surface
variety than the corpus shows.

## Repro

Compose any fortspinnung whose walk contains `D.pedal` (e.g. seed 1000, C): every `b17-19` gather
bar realises `V.arpeggio -> pedal` in the `.trace`; no `V.scale` gather is ever produced, though
the mined pedal upper-verb distribution is ~40% scale.

## Fix (deferred)

Wire a per-bar upper figure-family switch into `figuration_pedal`: when the drawn upper verb is
`V.scale`, realise a stepwise run (the `scalar` family's figure) over the pedal instead of the
arpeggio, keeping the parallel-clean drone/walk bass. Then restore `D.pedal.expands` to the mined
`{V.arpeggio: ~60, V.scale: ~40}` and the `verb_schedule.bar_verbs` pedal branch to a real per-bar
draw (`draw_verb`). The draw mechanism already exists and is tested; only the renderer branch is
missing.
