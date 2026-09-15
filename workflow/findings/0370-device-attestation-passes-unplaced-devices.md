---
id: 370
slug: device-attestation-passes-unplaced-devices
severity: medium
disposition: open
scope: checker
rules: [E007]
blocked_by: []
---

## Problem

The duetto device attestation (`src/checker/device_attest.py`, bicinium_genre.md S4.2) is the
publish gate meant to prove that every scheduled grail device actually sounds. It checks what
the PLAN holds, not what the SCHEDULE promised. A device the planner never placed is therefore
skipped, and the verdict passes. Three holes:

1. **A certified exchange interval with no episode is skipped.** For each interval in
   `brief.deploy_exchange`, `attest_devices` collects the episodes carrying it and
   `continue`s when there are none (`device_attest.py:78-79`). The comment says this is for "an
   interval the pair does not certify (never planned)". The code cannot tell that case from an
   interval the pair DOES certify but the episode planner ran out of episodes for. The planner
   cycles the certified intervals over the exchange episodes, and with `implied_polyphony: true`
   (the duetto's setting) only even-index gaps exchange
   (`episode_planner_build._exchange_and_compound`, lines 149-155). A piece with fewer than five
   episode gaps therefore never reaches the 12th, and the gate stays green.
2. **The self-stretto is not required.** The loop attests every `stretto` entry that exists
   (`device_attest.py:64-65`) and raises nothing when there are none. `treatment_for`
   (`entry_planner_lines.py:96-118`) gives the development peak `mirror_stretto` whenever
   the duetto schedules it. The peroration gets `stretto` only when the entry is not on a
   structural arrival. So a duetto can plan zero self-strettos and pass, although `duetto.yaml`
   says "self-stretto needs no knob: the imitative treatment scheduler already deploys it".
3. **Two scheduled devices are never attested.** `publish.py:163` runs the attestation when
   `pseudo_third_voice` is set, but `attest_devices` has no verdict for `pseudo_third_voice` or
   `implied_polyphony`. Neither can fail the gate.

Context, not a defect: the gate runs only under `--publish` (operator ruling 2026-08-23, a
standalone publish gate). A plain compose is never attested.

## Repro

Found by reading the code, not yet reproduced by a compose. To reproduce:

```
.\compose.cmd --genre duetto --home-key G --seed <N> --out output\attest_0370
```

Then, from `<stem>.trace`:
- hole 2: count the `L2d Entry ... treatment=stretto` lines. A seed with none while the
  subject certifies `stretto_offsets` is the repro.
- hole 1: the trace prints no per-episode `exchange_interval` (a grep of `src/` finds no trace
  line carrying one). Read `result.plan.episodes[*].exchange_interval` against
  `pair.invertible_at ∩ brief.deploy_exchange` to find a certified interval with no episode.

## Coverage

`tests/duetto_devices_test.py` exercises `attest_devices`. Whether it includes a
certified-but-unplaced interval, a stretto-free plan, or a pseudo-third-voice-only schedule
was not checked when this was filed.

Checked 2026-09-15: it attests the mirror stretto only — one refuse and one hold fixture
(`check_attestation_refuses_a_mirror_stretto_that_did_not_sound`,
`check_attestation_holds_on_a_real_mirror_stretto`). The voice EXCHANGE (Device B), which `duetto.yaml`
schedules on every compose, has no attestation fixture at all; the exchange checks in that file pin
the plan invariants (`ExchangeIffShift`, the certified shift profile), not the notes. This session
owes a refuse/hold pair for the exchange beside the two holes above.

## Impact

"The duetto publish gate passed" is read as "every capability of the grail was exhibited". It
guarantees less: only that the devices the planner happened to place sound. The operator asked
(2026-09-15) how to be sure a prize subject's inversions and strettos are all used. The honest
answer is that no gate guarantees it.

## Fix sketch

Attest against the schedule intersected with the subject's certification, not against the plan:

- for each interval in `deploy_exchange ∩ pair.invertible_at`, require at least one episode
  carrying it (`attest_devices` needs the pair, or the plan must carry the certified set);
- require at least one `stretto` entry when the pair certifies `stretto_offsets` and the brief
  exhibits stretto;
- either attest `pseudo_third_voice` / `implied_polyphony`, or drop them from the publish
  trigger and state in bicinium_genre.md S4.2 that they are unattested.

A failing gate then exposes the real root: the planner's placement (too few exchange episodes,
a peroration landing on an arrival). That is the planning fix. The attestation only makes it
visible. Measure first how often a duetto seed trips each hole.
