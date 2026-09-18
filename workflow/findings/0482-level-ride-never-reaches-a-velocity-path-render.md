---
id: 482
slug: level-ride-never-reaches-a-velocity-path-render
severity: high
disposition: implemented
scope: mix.resolve (the ride), exordium.exordium_buildmid (the CC7 gate), tools.reaper_render (the VOLENV)
rules: [E010]
blocked_by: []
---

# The mix-level ride (the duck) never reaches a harpsichord, organ, clavichord or piano render

## Problem

`render_mix.md` section 5.2 specifies the ride unconditionally for the REAPER host:

> **REAPER host**: the section 4.3 dB ride is written as a track **`<VOLENV>`** envelope in the
> generated `.rpp`.

The implementation does not do that. It routes the ride through MIDI CC7 and reconstructs the
envelope from it at the render edge:

- `exordium/exordium_buildmid.py:117` emits the CC7 stream only `if target is not None`;
- `tools/reaper_render.py:248` builds `level_points` -- and from them the `<VOLENV>` -- by
  STRIPPING CC7 out of the `.human.mid` it is given.

`--target` defaults to `None` (`tools/compose_render_args.py:33`), and the velocity-path
instruments never take one: a harpsichord render is `--allow-flat-dynamics`, precisely because it
has no CC dynamic stream. So for every plain compose the chain is: no target -> no CC7 -> no
`level_points` -> **no `<VOLENV>`**, and the structural duck is silently absent from the render.

The loudness balance a plain harpsichord render actually carries is therefore only the STATIC
seat (the `VOLPAN` volume of section 5.3) plus whatever the duck's played-length and velocity
overrides do -- and on a velocity-deaf patch the velocity trim does nothing, so what is left is
the fill difference (the harpsichord's own `default_fill: 0.92` when leading against the duck's
`1.0`) and the left hand's `-3.0 dB` seat.

This is the silent-drop pattern the laws exist to prevent: a whole feature disabled by a flag
that means something else, with no assert and no log line saying the ride was discarded.

## Repro

```
python tools/compose.py --genre toccata_prelude --home-key G --seed 4 --out output/probe
python tools/reaper_render.py --mid output/probe/toccata_prelude_G_4.human.mid \
    --consort harpsichord --allow-flat-dynamics --out output/probe/toccata_prelude_G_4.flac
grep -c VOLENV output/probe/toccata_prelude_G_4.rpp        # 0
```

The `.human.mid` carries no control change of any kind (checked with `mido`: the CC counter is
empty), and the `.rpp` has the two `VOLPAN` seats (`1.0000 0.3500` / `0.7079 -0.3500`) and no
envelope. The same is true of the delivered baseline renders in
`d:\downloads\serenda\baseline_2026-09-17\toccata`, so this has been the case for every
velocity-path audition, not a regression of the 2026-09-18 duck-depth work.

## Suspected root

The ride was implemented for the CC-dynamics targets first (section 5.2's "non-REAPER MIDI
target" half) and the REAPER half was built on top of that stream rather than from the `MixPlan`
the renderer could read directly. `reaper_render` renders a `.human.mid` it is handed and has no
`MixPlan`, so CC7 was the only channel available to it -- which makes the gate on `target`, meant
for the DYNAMIC CC1 curve, silently govern the LEVEL ride too.

## What it touches

- Every harpsichord / organ / clavichord / piano audition ever delivered.
- The 2026-09-18 duck-depth ruling (`data/humanisation/balance.yaml`): its effect is real in the
  resolver and in the spec, and inaudible in exactly the renders whose complaint prompted it.
- **Fixing it ADDS ducking where a listener currently hears none**, so it is ear-gated: it must
  not be merged on the strength of the spec alone.

## Resolution

`exordium/exordium_ccrender._append_ride` (extracted from `exordium_buildmid._build_channel_track`,
which was already one statement over the M008 function cap) emits the CC7 ride whenever the
resolver built one, whatever the target. A target-less render takes
`DEFAULT_CC_RESOLUTION_PER_WHOLE`, hoisted from `humanisation/target_loader` to
`common/constants_piece` now that two modules read it -- the same grid a target defaults to.

Confirmed on `toccata_prelude G/4`: the generated `.rpp` carries two `<VOLENV2>` blocks where it
carried none, their crossings at 29.63 s and 41.48 s, which are bars 11 and 15 at tempo 81.

Fixing this exposed #0484 underneath it -- the envelope it now writes was riding REAPER's pre-FX
lane and its plateaus slid -- so the duck was audible for the first time only once BOTH were
fixed. Verified by rendering one hand at a time and measuring the per-bar levels.
