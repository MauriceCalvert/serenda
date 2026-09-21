---
id: 430
slug: dwell-line-hugs-the-floor-of-its-lane
severity: medium
disposition: implemented
scope: weave
rules: []
blocked_by: []
---

## Problem

The woven episode's held middle voice is still not a LINE across the piece: its dwells sit at the bottom of
their lane, next to the lower weaving voice, while the same voice's entries seat up at its apex, so the
voice leaps up to two octaves at every seam between an episode and an entry.

Bob, reading the #0410 repro blind after the dwell lane landed (2026-09-16): "Between its quotations the
middle voice holds two notes a bar and goes nowhere. It then leaps as far as two octaves to deliver the next
one (bars 9->10, 15->16, 18->19, 29->30)"; under Direction, "Middle: flag. It has no line of its own. Its held
notes move by step, third, fourth and fifth within F3-G4 ... broken by two-octave jumps."

Cause. `weave_dwell.dwell_candidates` orders candidates nearest the previous dwell, and LOWEST first when
there is none -- and every march and stretto starts with none (`weave_episode.episode_notes` sets `prev=None`
for copy 0; `weave_stretto.stretto_notes` always passes `prev=None`). The lane's floor is the lower weaving
voice's attack (#0410), so the first dwell lands just above the left hand and the rest of the march steps
from there. The voice's entries seat to its planned apex (`weave_place.seat_to_apex`). Neither the order nor
the octave reach sees the voice's own previous note: `weaver_episode.march_candidates` and
`weaver_station.stretto_candidates` are not given the surface placed before them.

What Bach does (`tools/mine_sinfonia_dwell.py`, 303 inner-voice holds in the 15 sinfonias): a hold sits at
the line's own local register (median 0 from the median of the inner notes a bar either side, p10-p90 -4..+4),
and the line moves INTO it by a median step and never by more than an octave (302 of 302 approaches).

## Repro

```
.venv\Scripts\python.exe tools\compose.py --genre sinfonia --home-key C --seed 1002 --no-pdf --out output\f0430
```

The original line pinned `--subject prize_C_1010_13 --consort flute_harpsichord` on a branch carrying
#0410 (`s/f0410-dwell-apex`). That stem exists in NO committed frame since the 2026-09-16 frame ruling
(`data/counterpoint/subjects/_readme.md`), so the pin now asserts on the subject library; the seed above
shows the same fault on the committed frame (C/1002, five marches, each entering its first hold from
-3 to -9 while the voice's entries sit an octave higher). The figures below are the original branch's and
are kept as the evidence that named the fault. Track 1: the dwells at 9.1/9.3 are G3/F3 and bar 10's
entry opens on F5 (+24); 15.3 A3 -> 16.1 D5 (+17); the entry's last note D5 (74) -> the 17.1 dwell B3 (-15);
74 -> the 20.1 dwell C4 (-14); the 18.3 dwell F3 -> bar 19's entry A4 (+16). Five seams between a dwell and
the voice's own line pass an octave. The +24 and +17 seams are byte-identical on master (0a62339d), where
#0410's floaters in bars 17-22 hid the pattern. The stepped trio mostly escapes it: `prize_C_1010_13` has one
such seam (into bar 13, +19), `prize_Am_1013_08` none.

## Coverage

Every woven genre: episodes (`episode_notes`) and strettos (`stretto_notes`) share the dwell law. It is
widest where the dwell voice's band reaches far above its lower neighbour (a keyboard right hand), narrowest
in the stepped wind trio.

## Impact

The middle voice reads as filler parked above the bass, not as a voice that goes somewhere, and its
episodes are entered and left by leaps past an octave -- Bach never moves into a held inner tone by more
than an octave, and out of one past an octave in 1% of holds. Bob fails the line on Direction.

## Fix sketch

Its own session, ear-gated: ordering a device's first dwell by the line would move the first dwell of most
episodes in all three approved trio anchors, `prize_Am_1013_08` included (its 8.1 dwell took G3 lowest-first
straight after an F4). Thread each voice's last sounding pitch from the search's prefix into `march_candidates` and
`stretto_candidates` (the novelty-blind fixed-station stream keeps it empty, so `Unplaceable` stays sound),
order a device's first dwell nearest that pitch instead of lowest, and bound the approach to an octave --
the corpus's two facts above. Measure first whether the entries' apex seat, not the dwell, should move: the
corpus's inner voice holds at its local median, so the question is which of the two registers is the line's.
Related: the stretto dwell is judged against the two subjects' first notes only, so the follower's second
attack can sit a tritone from it (bars 22 and 27 of the repro; Bob: "sour on beat 3").

## Operator ruling 2026-09-21

**MOVE THE HELD NOTES.** The middle voice holds near its OWN line's register instead of at the
bottom of its lane, and it never moves into or out of a hold by more than an octave.

Bach settles it: his inner voice holds at the line's own register in **302 of 302** cases. Bob
failed this voice outright on Direction -- it parks next to the bass between statements, then jumps
up to two octaves to deliver the next one, which is why it reads as filler rather than a line.

Moving the tune ENTRIES down instead is REFUSED: it is a much wider change that touches the
subject's register everywhere, not just the episodes, to cure a fault that lives in the holds.

Consequence, accepted and explicitly authorised: this moves the first held note of most episodes in
all three trio pieces the operator has ALREADY approved by ear. Those three are re-rendered and
re-heard. He has agreed to that price.

**READY FOR CODE.** This finding carries the operator's ruling and needs no further input from him before it is merged. A code session may take it end to end.


## Resolution

**Implemented on `s/f0411-weave2` -- the ruling's MOVE THE HELD NOTES, built exactly as its fix sketch
named and with no entry touched.**

### What changed

A device's first dwell had no previous note at all: `weave_episode.episode_notes` opened every march
with `prev=None` and `weave_stretto.stretto_notes` always passed `None`, so `dwell_candidates` fell to
its lowest-first order and took the lane's FLOOR -- the lower weaving voice's own attack. The march then
stepped from there, and the voice parked beside the bass between its statements.

- `weave_note.last_pitches(placed)` (new) -- each voice's last sounding pitch on a surface.
- `weaver_search._assemble` threads `last_pitches(prefix)` into `march_candidates` and
  `entry_candidates` as `last`; each producer reads its own dwell voice's entry and hands it to
  `episode_notes` / `stretto_notes` as the first copy's `prev`. The reach bound and the nearest-first
  order that #0410 already built then do the rest -- **no new knob, no new constant**.
- `Unplaceable` stays a PROOF: a fixed station's novelty-blind probe passes an EMPTY `last`, which drops
  the reach bound, so the blind stream enumerates a superset of what any prefix admits.
- The Stretto TABLE still certifies under the unbounded reach, so deployment now asks a strictly
  narrower question. A tabled delay whose lane holds no tone within reach of the line is not a stretto
  THERE: `stretto_candidates` skips it and the statement progression substitutes (design point 2). The
  table-vs-deployment assert is kept exactly where the two still ask the same question (`last` empty).

### Measured (sinfonia, seeds 1000-1011 x C/Am, 24 pieces, all 0 errors)

- **Every device now enters its first hold by a step or less.** C/1002, the five marches: bar 9 `into -9
  -> 0`, bar 14 `-3 -> +2`, bar 19 `-4 -> 0`, bar 26 `-5 -> 0`, bar 29 `-6 -> +1`. Bar 27's `F3 -> E4`
  (+11) is gone: that march now runs D4/E4/F4/C4 instead of restarting at F3.
- **1219 holds: not one approach into a dwell exceeds an octave**, first or subsequent.
- 9 DEPARTURES past an octave remain (0.7% of holds, against Bach's own 1%), and every one is the seam
  out of a device's last dwell into an ENTRY or an exposition step -- the entry register the ruling
  explicitly REFUSED to move. Nothing here is a hold's own fault.

### Cost the ruling authorised, and what could not be paid

Episodes re-draw where the floor dwell was the only one that certified, so marches change across the
genre (C/1002: 637 -> 629 notes, 32 bars, 0 errors either way). The ruling's *"those three trio pieces
are re-rendered and re-heard"* **cannot be paid**: all three anchor stems were retired from every
committed frame on 2026-09-16, so `--subject prize_Am_1013_08` (and the two C stems) asserts. The
`composes/` bundles are the record of what was approved, not a runnable regression --
`weaver_algorithm.md` sec 12 carried a closing line still claiming they re-compose byte-identically, and
that line is corrected in this commit.

Docs: `weaver_algorithm.md` sec 2.4 (the reach, both ends + the parked-dwell pitfall), sec 4.4 (the
table's unbounded reach vs the deployment's), sec 6, sec 9 pitfall 8, sec 12, sec 13.
Guards: `tests/weave_dwell_law_test.py` gains four, with the REJECT half (a line more than an octave
from every tone its lane offers refuses the device rather than dropping to the floor).
