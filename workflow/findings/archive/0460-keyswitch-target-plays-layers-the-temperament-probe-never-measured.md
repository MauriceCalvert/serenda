---
id: 460
slug: keyswitch-target-plays-layers-the-temperament-probe-never-measured
severity: medium
disposition: superseded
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

## Resolution

`superseded` by #0469. Measured 2026-09-21 on branch `s/f0460-park`; no code changed, because the
measurement leaves nothing for any of (a), (b) or (c) to buy.

**The three options, each answered.**

- **(a) probe every layer** -- buys nothing the construction does not already give. `sfz_temper.temper_patch`
  splits EVERY `<region>` of the patch, whatever `sw_last` its group declares, into one region per key with
  `tune=` = that region's own correction plus the key's tempered offset; `temperament.assert_tuned_patch`
  refuses unless the loaded copy holds exactly that text, byte for byte. Counted on the committed tuned copy
  `bassoon-SOLO-PERF-KS-C6 (werck3 on C).sfz`: 145 library regions -> **213 tuned regions, 213 `tune=` lines
  (every region, no exception)**, 5 `<group>` headers and all 20 `sw_default` / `sw_lokey` / `sw_hikey` /
  `sw_last` opcodes carried through, so switching still works and the staccato (`sw_last=e6`) layer carries
  the same fractional-cent Werckmeister values as the default (`-13.045`, `25.865`, ...). A probe of a
  switched layer would re-measure one sampler opcode that #0469 already measured to slope 0.998-1.001 on the
  default layer.
- **(b) refuse a keyswitch target at the gate** -- no ground left to stand on, per (a).
- **(c) record the measured layers and refuse a switch off them** -- with today's probe (no switch keys, so
  only `sw_default` is ever measured) this is **identical in effect to (b)**: it would refuse every `vpo_ks`
  render. It is not the free structural check the finding took it for, so it was not built.

**The residue the Update named is empty.** `pitch_random=12` does sit on the switched layers and not on the
bassoon's and oboe's default layers (confirmed: `bassoon-SOLO-PERF-KS-C6.sfz` lines 860 and 1161,
`oboe-SOLO-PERF-KS-C2.sfz` line 398, exactly as filed). But it is not a temperament fault -- it is the very
noise the probe was **sized against**: it already rides the CERTIFIED default layer of the flute, violin,
viola, cello and bass. `temperament_probe`'s sizing paragraph gives a randomising patch's band slope as good
to +/-0.037-0.042, and the certificate rule is "within 0.25 of 1 by three standard errors" = 3 x 0.042 =
0.126 < 0.25. So a layer that randomises clears the rule with margin on arithmetic already committed. A
staccato layer is no worse evidence than a certified sustain layer of the same patch.

**Inventory (the finding's own ask).** Three targets are `artic_mode: keyswitch`: `vpo_ks`,
`berlin_free_orchestra` (map 1/2/3) and `sine_baroque` (24/26/28). The last two name no patch any fx_source
loads and no consort binds them, and in a consort render the map used is the voice's own
(`exordium_buildmid`: the target's map is the no-mix single-instrument path only), so all three arm the same
per-instrument `data/humanisation/mix/<stem>.yaml` `keyswitch:` notes. Every one of those notes was checked
against its patch's real `sw_lokey`-`sw_hikey` range and every layer's struck key range:

| patch (as `reaper.yaml` loads it) | switch keys | layers (`sw_last`) | each layer's struck keys | mix arms |
|---|---|---|---|---|
| `1st-violin-SOLO-PERF-KS-C2` | 36-41 | c2, c#2, e2, f2 | 55-105, all four identical | violin 36/40 |
| `viola-SOLO-PERF-KS-C2` | 36-41 | c2, e2, f2 | 48-93, identical | viola, viol_treble 36/40 |
| `cello-SOLO-PERF-KS-C6` | 84-89 | c6, e6, f6 | 36-81, identical | cello, viol_tenor, viol_bass 84/88 |
| `bass-SOLO-PERF-KS-C5` | 72-77 | c5, e5, f5 | 24-67, identical | violone 72/76 |
| `flute-SOLO-PERF-KS-C2` | 36-40 | c2, e2 | 60-98, identical | flute_concert 36/40 |
| `oboe-SOLO-PERF-KS-C2` | 36-40 | c2, e2 | 58-93, identical | oboe 36/40 |
| `bassoon-SOLO-PERF-KS-C6` | 84-88 | c6, e6 | 34-75, identical | bassoon 84/88 |
| `trumpet-SOLO-PERF-KS-C2` | 36-40 | c2, e2 | 54-84, identical | trumpet_natural 36/40 |
| `french-horn-SOLO-PERF-KS-C6` | 84-88 | c6, e6 | 35-77, identical | horn_natural 84/88 |

Two facts fall out, and they close the last two ways a switch could escape the certificate:

- **No switched layer maps a narrower key range than its default**, in any loaded patch, with no holes. So a
  switch can never land a note on a key the certified `sounding_compass` says sounds -- the union
  `publisher.sfz_keys.sounding_keys` returns is, for every one of these patches, also each layer's own range.
  (No speculative per-layer checker was added for a case no committed patch exhibits.)
- **Every armed switch note lands inside its own patch's switch range and outside its struck range**, so it
  selects and never sounds.

The literal sentence in the title stays true -- the probe still plays no switch key -- but the defect it
names, a `vpo_ks` render passing on a certificate that says nothing about its switched notes, does not
exist: the certificate hashes the tuned text of every layer, and every layer is tuned.
