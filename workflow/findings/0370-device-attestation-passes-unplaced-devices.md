---
id: 370
slug: device-attestation-passes-unplaced-devices
severity: medium
disposition: implemented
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

## Analysis 2026-09-15

**Verdict.** Holes 1 and 2 are fixed in the gate, and the owed voice-exchange refuse/hold pair has
shipped. Hole 3 needs an operator ruling. The tightened gate refuses 0 of 8 composing duetto seeds for
holes 1–2. It refuses 2 of 8 for a different recovery defect that was already there before this
change. Uncommitted in worktree `s/f0370-device-attest`.

### Measurement

Each seed was composed the way `publish_piece` composes it (notation off, `total_bars` None) under
`output\attest_0370\`: duetto in C and G, seeds 1000–1004. C and G draw the same subject at each seed,
so this is 4 composing subjects in 2 keys. Every composing seed is E010-clean: its trace reads
"0 error(s)", warnings only.

| Seed (C and G) | Subject | Bars | Certified / placed exchanges | `stretto` / `mirror_stretto` entries | Gate |
|---|---|---|---|---|---|
| 1000 | prize_C_67_16 | 48 | 8, 10, 12 / 8, 10, 12 | 1 (bar 44) / 3 | holds |
| 1001 | prize_C_16_17 | 51 | 8, 10, 12 / 8, 10, 12 | 1 (bar 47) / 4 | refuses: the 4 mirror entries |
| 1002 | — | — | — | — | not reached: episode bar 7 rep 0 infeasible (#0377 class) |
| 1003 | prize_C_23_20 | 48 | 8, 10, 12 / 8, 10, 12 | 1 (bar 44) / 3 | holds |
| 1004 | prize_C_53_21 | 52 | 8, 10, 12 / 8, 10, 12 | 1 (bar 48) / 3 | holds |

- **Hole 1, a certified interval with no episode: trips 0 of 8.** A 1-bar-subject duetto of 48–52 bars
  has one 2-bar episode gap per development entry (a 3-bar period), so the even-index exchange gaps
  reach the 12th long before they run out. The hole stays live for a piece with fewer than five gaps.
- **Hole 2, no self-stretto: trips 0 of 8.** A duetto's development peak never yields `stretto`: it takes
  `mirror_stretto`, or `inversion` on a structural arrival. The peroration is therefore the only
  source. It lands on the recap bar, which on these seeds is not a key-area start because the aligned
  tonic return comes earlier (C/1000: journey C@1 G@18 Dm@27 C@39, recap bar 44). A seed whose tonic
  return aligns onto the recap bar plans `statement` there, and the tightened gate now refuses it.
- **Hole 3** has nothing to measure: the gate has no verdict for either knob.
- **The gate refuses C/1001 and G/1001** on all four mirror-stretto entries: "a voice has no melodic move
  to test the inversion against". Root: `recover_delayed_imitation` tests the inversion on the FIRST
  melodic move (`_first_step`). `prize_C_16_17` opens on a repeated note (pitch levels 0, 0, 2, …), so
  both lines' first move is 0. This is a false refusal in the recovery, independent of the three holes,
  and it refuses with or without this change. Not fixed here; suggested as its own finding.

### Done (commit pending operator approval)

- `checker.device_attest.attest_devices` takes the played `pair` and owes the schedule ∩ the
  certification:
  - an interval in `deploy_exchange ∩ pair.invertible_at` with no episode refuses;
  - the self-stretto is owed when `brief.stretto` is `expected` or `required` and the pair certifies
    `stretto_offsets`;
  - the mirror stretto is owed when `deploy_mirror_stretto` and the pair certifies
    `inversion_stretto_offsets`.

  Every placed stretto or mirror-stretto entry is still recovered.
- `driver.ComposeResult.pair` carries the pair that played; `publisher/publish.py` passes it.
- `tests/duetto_devices_test.py` adds refuse/hold pairs for the voice exchange (Device B, the owed
  pair), hole 1, hole 2, the unplaced mirror stretto, and the `optional` stretto level. The two mirror
  fixtures now pass a certified pair. 27 of 27 green.
- Confirmation: the tightened gate re-run on the 8 saved surfaces, with no recompose, gave the
  predicted verdicts exactly: 6 hold, and C/1001 and G/1001 refuse on the mirror stretto only.
- Docs: bicinium_genre.md §4.2 gains an as-built table and §8 a note; duetto.yaml comments updated.

### Left for the operator

1. **Hole 3.** Neither bicinium_genre.md nor duetto.yaml gives `pseudo_third_voice` or
   `implied_polyphony` a falsifiable surface criterion. Device D recedes to two lines by design when a
   double cannot stay clean (§9.2), so "no double sounded" is sanctioned, not a failure. Device E's
   only numbers are a confirming measurement (~14–18% wide-leap density) and a corpus range (15–25%),
   not a gate. No criterion was invented. Rule one of:
   - (a) attest both against a criterion you name. For Device D this would turn the graceful recede
     into a refusal.
   - (b) drop `pseudo_third_voice` from the publish trigger and keep both documented as unattested,
     which is what the docs now say.
2. **Stretto level.** Is "exhibits stretto" read right: `expected`/`required` owe one self-stretto,
   `optional` does not? And is one entry enough, when §2.2 says the exhibition shows each certified
   offset?

Disposition stays open pending the hole-3 ruling.

## Resolution

**Operator rulings 2026-09-15.**
- **Hole 3: (b).** `pseudo_third_voice` and `implied_polyphony` stay unattested, and `pseudo_third_voice` is
  dropped from the publish trigger. `publish.py` now attests a duetto when it schedules an exchange or the
  mirror stretto. `device_attest.py`, `duetto.yaml` and bicinium_genre.md §4.2 say so.
- **Stretto level:** taken as analysed. `expected` and `required` owe one sounding self-stretto; `optional`
  owes none. Whether the exhibition should owe one self-stretto per certified offset (§2.2) is not built.

Holes 1 and 2 are closed as described under *Done*: the gate owes the schedule intersected with the played
subject's certification, and an owed device that was never placed refuses. The voice-exchange refuse/hold
pair shipped. `tests/duetto_devices_test.py` 27 passed. Commit pending operator approval.

**Filed separately: #0388.** The mirror-stretto recovery tests only the first melodic move, so it falsely
refuses subjects whose head repeats a note. It refuses C/1001 and G/1001 at publish, with or without this
change.
