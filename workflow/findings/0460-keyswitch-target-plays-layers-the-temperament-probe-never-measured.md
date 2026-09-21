---
id: 460
slug: keyswitch-target-plays-layers-the-temperament-probe-never-measured
severity: medium
disposition: open
scope: publisher.temperament_probe, publisher.certificate_key, tools.reaper_render, data/humanisation/targets
rules: [L021]
blocked_by: []
---

# A keyswitch render target plays sample layers the temperament probe never measured, and the gate still passes it

## Problem

Since #0412 a render proceeds only on its consort's temperament certificate. The certificate is measured
on a probe of plain note-ons: velocity 80, no controllers and no switch keys
(`publisher.temperament_probe`). So on a VPO `-SOLO-PERF-KS` patch it measures only the layer the patch
selects by default (`sw_default`).

The `vpo_ks` render target (`data/humanisation/targets/vpo_ks.yaml`) emits a switch key before each
articulation, which moves notes onto other layers. Staccato goes to e2 = 40 on the flute, violin and viola,
and to e6 = 88 on the bassoon (`data/humanisation/mix/<stem>.yaml` `keyswitch:`). Those layers carry tuning
of their own that no probe has read:
- the bassoon patch removes `pitch_random` from its default layer, but its E6 staccato layer still sets it
  (lines 860 and 1161 of `bassoon-SOLO-PERF-KS-C6.sfz`, #0412's Resolution);
- the oboe's E2 layer does the same (line 398).

The certificate key does not include the render target:
- per voice it holds the index, mix, fx_source hash, `.sfz` hashes and sounding compass;
- per consort it holds the scale, tonic, reference, bend span and wheel values.

So a `--target vpo_ks` render passes the gate on a certificate that says nothing about its switched notes.
That is the "certificate that does not certify" #0409 and #0412 set out to end, for one render path.

## Evidence

- 2026-09-16, weaver anchor FLACs (`b71f1326`): the renders were deliberately made with `--target vpo`,
  which sends no switch key, so that every note stays on the certified layer.
- Nothing in `tools/reaper_render.py` or the certificate reads which target produced the `.human.mid`.
- The probe design is described in `publisher.temperament_probe` and runbook §3.

## Repro

```
.venv\Scripts\python.exe tools\compose.py --genre sinfonia --home-key C --seed 1000 --subject prize_C_1010_13 --target vpo_ks --out <dir>
.venv\Scripts\python.exe tools\reaper_render.py --mid <dir>\sinfonia_C_1000.human.mid --consort sinfonia_trio --out <dir>\ks.flac
```

The render reports "temperament certified" although the bassoon's staccato notes sound on a layer no
probe played. (Not run here: this is read from the probe, the key and the patch text.)

## Why its own session

The fix is a design choice. Each option changes what renders:
- (a) Probe every articulation layer a target can select, and key the certificate by target. More probe
  audio; the only route that certifies `vpo_ks` renders.
- (b) Refuse a keyswitch-mode target at the render gate until (a) exists. `vpo_ks` renders stop.
- (c) Record in the certificate which layers it measured, and refuse a render whose `.human.mid` switches
  onto any other layer. This is a structural check beside the tuned-patch check (`publisher.temperament.assert_tuned_patch`; it was `publisher.bend_delivery` until #0469).

It also needs an inventory of which targets and patches switch layers: `vpo_ks` on every VPO `-KS` patch,
and whether `sine_baroque` or `berlin_free_orchestra` do the same.

## Update (2026-09-17, #0469): the temperament now reaches every layer; only the layers' own detune is unmeasured

Since #0469 the temperament is tuned into each voice's patch, not sent as pitch bends: every `<region>` of
the loaded patch, switched layers included, is split per key with `tune=` = its own correction plus the
key's tempered offset (`publisher.sfz_temper`). So a `vpo_ks` switch lands on a layer that carries the
temperament by construction, and the certificate key hashes that tuned text (the bend span and wheel values
it held are gone; it holds the 12 offsets). What this finding still names is narrower: the probe plays only
the default layer, so a switched layer's OWN tuning -- the bassoon's and oboe's staccato `pitch_random`
above -- is still unmeasured. Options (a)-(c) stand for that residue.


## Bob delegation, 2026-09-21 -- and why this one still reaches the operator

Operator ruling: *"for everything that needs my ear, i delegate to bob"*. Bob is now the gate; a
clean Bob read releases a change and nothing waits on the operator.

**This finding is one of the four exceptions, and the reason is capability, not authority.** Bob
reads the `.note` -- the NOTES. He is blind to what a rendered patch actually sounds, which is the whole subject here, which is where this finding's question lives, so
delegating it to him would not be a shorter route to an answer, it would be no answer at all.

So it proceeds WITHOUT blocking: build to the measurement, render, and DELIVER to
`d:\downloads\serenda\` with a one-line note of what changed and what to listen for. Do not wait
for a verdict and do not park the finding on him. He vetoes asynchronously if he disagrees, and the
finding closes on delivery.
