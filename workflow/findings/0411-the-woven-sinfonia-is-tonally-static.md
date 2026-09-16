---
id: 411
slug: the-woven-sinfonia-is-tonally-static
severity: high
disposition: open
scope: weave
rules: [D017]
blocked_by: []
---

## Problem

The woven sinfonia has nowhere to go. Bob, reading the score blind twice (2026-09-15 and 2026-09-16, two
different consorts), names the same binding fault both times and calls everything else downstream of it:

- **No accidentals at all** -- 584 notes, 27 distinct pitches, every one natural. The planned journey
  (`C@1 G@10 Dm@16 C@22` in the trace) never sounds: the weave transports the certified triple by a
  DIATONIC level inside the home scale (`driver_pipeline._gate_and_score`: "a modal journey"), so the
  entries at bars 10, 13, 16 and 19 are sequences, not departures, and no applied dominant is ever heard.
- **No prepared dissonance anywhere, and nothing tied across a barline.** Every dissonance is a passing
  semiquaver; there is not one suspension or 4-3 chain. The two baroque tension mechanisms -- chromatic
  inflection and prepared dissonance -- are both absent from the woven body (the cadence engine's
  suspensions, #0361, reach only the appended close).
- **The episodes are five two-bar descending-third sequences** (bars 8-9, 11-12, 14-15, 17-18, 20-21), each
  a bar and its repeat one step lower, then a reset -- "the minimum length at which a sequence is
  recognisable and the maximum at which it generates nothing".
- **The recapitulation repeats rather than returns**: bars 23-26 reproduce bars 1-6 voice for voice at pitch.
- **22 of 28 downbeats are attacked by all three voices at once**; no voice is ever mid-note across a bar
  line, so the parts differ only in pitch.
- **The close lands on the weakest beat** of bar 27, after which the top voice trills on the tonic over an
  already-resolved tonic chord; the final sonority has no fifth.

## Repro

```
.venv\Scripts\python.exe tools\compose.py --genre sinfonia --home-key C --seed 1000 --subject prize_C_1010_13 --no-pdf --out output\sinfonia
```

The checker passes it (0 errors), so nothing in the gate sees this.

## Coverage

Every woven genre -- the fault is in the weaver's plan, not in a consort or a register decision. Proof: the
operator-approved wind-trio anchor (`docs/Tier3_Design/weaver_design/composes/sinfonia_prize_C_1010_13/`)
carries the same subject levels, the same episode shape, the same absent accidentals and the same literal
recapitulation, and Bob's 2026-09-15 read of the flute+harpsichord piece and his 2026-09-16 read after the
register fix (#0400) name it identically.

## Impact

Bob fails the piece on it twice, with two different consorts and after two register fixes: "fix only the
merged voices and you get a clean but aimless loop". No consort, humanisation, balance or register change
reaches it. This is the "tonal treadmill" the operator ruled on 2026-09-15 should be filed; it subsumes it.

## Fix sketch

Its own session, and a corpus measurement first (`data/mined` before `canonical.db`): what Bach's fifteen
sinfonias actually do that this does not -- where they leave the home scale and by what device, how long a
sequence runs before it breaks, what proportion of downbeats are attacked by every voice, and how often a
line is tied over the bar. Then the weaver's key plan (a real applied-dominant departure at an entry, not a
diatonic level) and its episode variety, each with an ear gate. Distinct from #0410, which is the dwell's
register defect inside one episode.
