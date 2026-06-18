---
id: 48
slug: dominant-prep-to-cadence-iv-retrogression
severity: medium
scope: planner/harmonic-grid
rules: [D004]
blocked_by: []
disposition: open
---

# Every full cadence reads V -> IV -> V -> I: the dominant prep deflates into the cadence's pre-dominant

## Repro

```
python tools/compose_cli.py briefs/v1_freude_c.yaml --seed 42 --out output/x
```

Read the grid trace `output/x/invention_C_42.trace` (`L2h Harmony`):

```
bar 18 Am V D prep   ->  bar 19 Am iv PD   (-> 19.5 V D -> 20 V D -> 20.5 VI T)
bar 24 Dm V D prep   ->  bar 25 Dm iv PD   (-> 25.5 V D -> 26 V D -> 26.5 VI T)
bar 30 C  V D prep   ->  bar 31 C  IV PD   (-> 31.5 V D -> 32 V D -> 32.5 I  T)
```

At all three full cadences the harmony reaches the dominant (the prep
bar), then slips BACK to the subdominant (the cadence approach bar's
first half), then climbs to the dominant again to close. `V -> IV` is a
functional retrogression; it undoes the prolongation the prep was meant
to build, so the approach loses momentum instead of gathering it.

## Root cause

Two independently-correct mechanisms collide:

- `_apply_dominant_prep` (`harmonic_planner.py:516`) overrides the
  episode bar immediately before a full cadence with a whole bar of `V`
  (`is_dominant_prep`), to "stand on the dominant" before the close.
- `_cadence_bar_protos` (`harmonic_planner.py:340`) builds the full
  cadence's APPROACH bar as `PD | D` = half-bar `IV` then half-bar `V`.

Stack them and the prep `V` feeds directly into the approach bar's `IV`:
`V -> IV -> V -> I`. Neither function knows about the other's output;
the prep was designed assuming the bar after it goes to the cadence's
dominant, but the cadence template opens on its pre-dominant.

## Direction

The prep and the cadence approach should form one rising arc, not a
dominant that deflates and re-climbs. Options (decide by ear, ruling 7):

1. When a `V` prep immediately precedes a full-cadence approach bar,
   drop the approach bar's `IV` half so the dominant is continuous
   (prep `V` -> approach `V` -> resolution): the prolonged dominant
   stands unbroken. Predominant duty already happened in the prep zone's
   lead-in.
2. Make the prep bar a PRE-dominant (the prep "leads to" the dominant):
   prep `IV`/`ii` -> approach `IV | V`. But that double-counts the
   pre-dominant.
3. Use the prep bar for the secondary dominant (`V/V`) even when only
   one bar is available (see #0049), so the motion is `V/V -> IV -> V`
   = a tonicised approach rather than a flat retrogression.

Option 1 is the cleanest: a dominant prolongation should not be
interrupted by its own pre-dominant. D004 (separate melodic approach
from harmonic formula): the harmonic formula here contradicts itself.
