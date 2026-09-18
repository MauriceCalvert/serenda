---
id: 483
slug: mix-resolver-blind-to-the-carrier-swap
severity: high
disposition: implemented
scope: mix.resolve (the lead timeline), composition_model.device_schedule (the figuration specs it publishes)
rules: [E010]
blocked_by: []
---

# The mix resolver is blind to the carrier swap, so a device-schedule piece leads with voice 0 for its whole length

## Problem

`resolve_mix_plan` builds every voice's LEAD spans from `FormalPlan.entries` alone
(`mix/mix_resolve_timeline.lead_timeline`, render_mix.md section 4.1): the most recent subject
ENTRY projected through the phrase grid, and "a genre with no entries leads with voice 0
throughout".

A device-schedule genre publishes **no entries at all**:
`composition_model/device_schedule_model.py:310` and `:382` both construct their spans with
`entries=[]`. The prelude and the toccata-prelude are device-schedule genres.

But those genres are precisely the ones whose whole subject is **which hand carries the figure**.
The carrier swap is the genre's own device: `device_schedule/device_schedule_device_isa.py`
`_swap_roles` computes a per-bar `'soprano'` / `'bass'` schedule, which `_trade_specs` coalesces
onto each `FigurationSpec` as `lead_role`. The trace prints it per bar. So the plan KNOWS who
leads, bar by bar -- it simply records it on the figurations, which the mix resolver never reads.
Worse, `FigurationSpec.lead_voice` is hard-coded `0` on every device-schedule span
(`device_schedule_device_isa.py:340`, `:363`), so even a reader that consulted the obvious field
would be told the soprano leads a bass-led bar.

Consequence: the balance never hands over. The left hand stays at its accompanying level through
the bars where it takes the figure, which is what the operator heard (2026-09-18: *"when the lh
takes the lead mid-piece it stays ducked"*).

## Repro

```
python tools/compose.py --genre toccata_prelude --home-key G --seed 4 --out output/probe
grep -c "bass-led" output/probe/toccata_prelude_G_4.trace     # 4  (bars 11-14)
```

The trace's `b11`-`b14` leaves read `F.subject~inv  bass-led` and `F.subject  bass-led`, inside
`D.trade  carrier-swap: the figure hands between the voices`. The resolver's timeline for the same
piece is a single span, voice 0, bars 1-21, because `plan.entries` is empty.

## Suspected root

The lead timeline was specified and built for the IMITATIVE model, where "who leads" is "who last
stated the subject" and entries are the only record of it. The figuration models were given a
parallel span list (`PlanSpans.figurations`, whose docstring says the imitative model fills
entries and the figuration models "do the reverse") and nothing taught the resolver to read the
second list. `lead_voice: int` on `FigurationSpec` reads like the missing hook but means something
else -- its docstring is "the figuring (upper) voice" -- and is pinned to 0.

## What it touches

- Every device-schedule audition: the prelude line and the toccata-prelude line.
- The fix is only audible once #0482 is fixed (the ride reaches no velocity-path render at all),
  which is why this is `blocked_by: [482]`.
- It reopens the keyboard left-hand seat. The `-3.0 dB` seat (render_mix.md section 5.3, rule K)
  and the `3.0 dB` house duck depth were both ear-tuned on renders where the left hand follows
  for the whole piece -- so they were measuring the SAME 3 dB, and the operator has now approved
  `-3.0` twice, once as each. If the duck follows the carrier, the seat double-counts it on every
  soprano-led bar and pins the left hand down on every bass-led one.

## Resolution

`mix/mix_resolve_carrier.carrier_timeline` (new) turns the figuration spans into the same
`(lo, hi, leader)` timeline the entry reader produces. `soprano` and `bass` resolve through
`common.voice_layout` to the layout's top seat and its REGISTER bass, never a hard-coded index;
a bar no span covers (the appended close, an anacrusis) holds the carrier beside it, so the
timeline is total and gapless. `resolve_mix_plan` takes `figurations` and reads them only when
`entries` is empty -- entries win wherever a model publishes both. `driver_outputs` passes
`plan.figurations`. `tests/mix_carrier_timeline_test.py` covers the handoff, the register-bass
mapping, totality, and two must-rejects.

Confirmed on `toccata_prelude G/4`, whose trace has bars 11-14 bass-led: the ride now steps at
exactly bars 11 and 15, and each hand measures as the other's complement across the swap.

**It also reopened the left-hand seat, as the finding predicted.** With the duck following the
carrier, the `-3.0 dB` seat double-counted the 3 dB duck depth on every soprano-led bar and
pinned the left hand down on every bass-led one. Operator's ear, 2026-09-18: *"bars 1-10 should
be rh 0db, lh -3db because rh is leading. bars 11-14 should be rh -3db lh 0db because lh is
leading. if that means raising the seat, fine"* -- so `keyboard_bass_seat_db` is now `0.0` and
the duck alone carries a keyboard's hand balance.
