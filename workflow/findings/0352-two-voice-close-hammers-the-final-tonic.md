---
id: 352
slug: two-voice-close-hammers-the-final-tonic
severity: medium
disposition: open
scope: cadence.close_append
rules: [D012]
blocked_by: []
---

## Problem

The appended close of a **2-voice** canon hammers the final tonic as a stream of **32nd notes** for
three beats before the final long note. In `canon_third C/1000` the dux plays **28 attacks of C3**
across bars 17-18 — a machine-gun repeated pitch, not a cadence:

```
bar 17 beat 1.00  C3  1/8
bar 17 beat 1.50  C3  1/16
bar 17 beat 1.75  C3  1/16
bar 17 beat 2.00  C3  1/32     <- and 24 more 32nds, every one C3
   ...
bar 17 beat 4.88  C3  1/32
bar 18 beat 1.00  C3  whole
```

No checker fires. `checker.repetition` exempts a period-1 loop as a pedal point by design
(`_MIN_PERIOD_EVENTS = 2`, "a single reiterated pitch ... which the pedal exemption spares"), which
is right for a real pedal under a live surface and wrong for a voice drumming the tonic into the
final bar with nothing above it.

## Scope

**2-voice canons only.** Measured across every engine canon at C/1000: the longest same-pitch run is
**28** in `canon_third` and `canon_contrary` (both `voice_count 2`) and **1-2** in every 3-voice
accompanied canon. It is confined to the last two bars — the appended close — and the composed BODY
of all of them has a longest same-pitch run of **1**.

## Pre-existing, and independent of the span schedule

Composed on `master` @`aa621aa8` and on `s/canon-repeat` (the span-schedule rebuild, section 11.7):
the run is **28 notes ending bar 18 in both**, unchanged. The body around it changed completely
(body-only 8-gram coverage 52.0% -> 0.0%); the close did not. The close is not the canon solver's
output and the rebuild neither caused nor cured this.

## Evidence / repro

```bash
python tools/compose.py --genre canon_third --home-key C --seed 1000 --out <dir>
```

then read the dux (`track 1`) rows of the `.note` from bar 17. 0 errors, 0 warnings — it is
completely invisible to the fault machinery.

## Where to look

`cadence.close_append.append_final_cadence` and the cadence render pipeline, on the 2-voice path;
the unified close landed at `31c17bbf` (`docs/Tier3_Design/unified_close.md`). The question is why
the close's figuration collapses onto one pitch when there is no third voice to carry the harmony —
a 3-voice close does not do it. Related open close items: #0346 / #0347 / #0348.

## Related

- Finding #0349 and `canon_engine.md` section 11.7: the BODY's repetition, a separate root, fixed.
- Finding #0351: the repetition gate's real-Bach false positives, the other blind spot this
  session's measurements surfaced.
