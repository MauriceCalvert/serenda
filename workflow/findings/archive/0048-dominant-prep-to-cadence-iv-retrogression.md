---
id: 48
slug: dominant-prep-to-cadence-iv-retrogression
severity: medium
scope: planner/harmonic-grid
rules: [D004]
blocked_by: []
disposition: wontfix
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

## Resolution (wontfix, operator ruling 2026-06-18)

The Direction above mis-located the fix. The cadence's sounding pitches
come from a fixed TEMPLATE (`data/cadences/templates.yaml`,
`cadenza_composta`), not from the harmonic grid; the grid drives only
spelling (`cadence_renderer.render_cadence` -> `spell_lines`). The
`cadenza_composta` 4/4 approach bar GENUINELY PLAYS a subdominant
(soprano deg 4 beats 1-2, bass deg 4->2 beats 1-2, reaching deg 5 only
on beats 3-4), so the `V -> IV -> V -> I` motion is real in the notes,
not a grid mislabel. `_apply_dominant_prep` / `_cadence_bar_protos`
report the truth.

Dropping the grid's approach-IV label (the Direction's Option 1) would
therefore be cosmetic: the grid would claim V while the template still
plays IV, making the trace lie about what sounds. Removing the audible
retrogression requires the approach bar to PLAY a dominant -- a
template change, not a grid change. Because preps can precede
`cadenza_composta`, `cadenza_doppia`, and `cadenza_trillata`, a complete
fix (D014: no partial deferral) needs a continuous-dominant approach for
every prepped full cadence -- prepared template variants plus a planner
re-stamp of the affected `CadenceSpec`s after the grid is built (the
template is chosen in `cadence_planner` before episode ownership
exists, so prep-awareness is not available at selection time). That
touches the tuned cadence-octave code (#0038/#0022/#0045) with real
regression risk.

Operator ruling: the post-prep `IV -> V -> I` is musically acceptable --
a dominant pedal releasing into a cadential pre-dominant is idiomatic,
and Bob/Chaz flagged the deflation without hearing it. The cost and
regression risk of the template work are not justified for a medium
finding. Only the coupled enrichment #0049 (the V/V) is implemented; its
V/V resolves into the cadence's own pre-dominant (`V/V -> [IV] V -> I`),
which the operator accepted. This finding is closed wontfix on its own
terms (the symptom is accepted; its proposed template surgery is not
taken).

**Update 2026-06-18:** a cheaper, low-risk structural fix was found and
filed as **#0053** -- do not stamp a dominant prep in front of a cadence
whose template already opens on its own pre-dominant (composta, doppia),
so the retrogression never forms, with no template change. #0053
(blocked_by [48, 49]) supersedes the "template work too costly" reasoning
above and removes the defect this finding only tolerated.
