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

## Progress 2026-09-21 -- the station key is BUILT; the finding stays OPEN

**The first bullet's ROOT is repaired and the journey now sounds. The other five bullets are
untouched, and blind Bob on the error-clean piece still says NOT FIT, so this is not closed.**

### The root, named

`weave_place.realize_line` minted every note through the HOME key's root and scale, and a station
was reached by a diatonic LEVEL inside that one scale. A diatonic rotation of one scale is a MODE:
it cannot produce a pitch class that scale does not hold. "No accidentals at all" was therefore not
a decision that went wrong -- it was the identity of the pitch path, and no level, seat or episode
change could ever have reached it.

### Corpus ground (measured first, `vKeyArea` / `vNoteStrict` over `corpus/canonical.db`, 15 Sinfonias)

- **62% of Bach's sinfonia bars carry a pitch class outside the home scale** (348 of 544 body bars
  over the 15 pieces; **11.0% of all notes**). Per piece the range is **39% (BWV792) to 100%
  (BWV795)** -- zero is outside his entire range.
- A key area of **>= 3 bars sounds its OWN leading tone in 37 of 42 cases (88%)** and sounds a pitch
  class of its scale the home scale does not hold in 27 of 42 (64%). A "key area" that never sounds
  its own leading tone is not one.
- His sinfonias visit **5-24 key areas** each, every one a real key: BWV787 (C major) goes to E
  minor, G major, D major and F major -- D major in C needs F-sharp and C-sharp.

### The fix

`src/weave/weave_station_key.py` (new): a block is realised in its **STATION KEY** -- the
`local_key` of the plan's harmonic-grid slot covering the BLOCK's onset -- as a REAL transposition.
Threaded as `weave_itinerary(grid=plan.harmonic_grid)`; `weaver_search._assemble` draws each
block's candidates against the re-keyed complex. `Placed` gains `local_key`, stamped at every
minting site and read by `to_notes`, so the speller letters a station's degree in the station's key.
Design: `weaver_algorithm.md` sec 2.5. Spec status: `fingerprints_w8_weave.md` sec 3 (its per-NOTE
`realize_line_in_grid` was deliberately NOT built -- the grid holds sub-beat slots whose key differs
from the bar's, and a per-note re-root would re-key the material inside one line).

Why it is the transport and not a knob: between two keys of the same mode a real transposition is an
isometry, so the certificate transports VERBATIM -- strictly stronger than the diatonic level, which
re-metrizes the complex and survives only because the gate re-certifies it. The level axis SURVIVES
as the register fold and the deploy-or-substitute ladder inside the station key.

### Measured result (9 pieces, seeds 1000-1004 x C/Am, all 0 errors)

| | bars carrying a non-home pc | notes off the home scale |
|---|---|---|
| before, C/1002 body | **0 of 30 (0%)** | 0 of 609 (0%) |
| after, C/1002 | 12 of 32 (38%) | 28 of 637 (4.4%) |
| after, 9-piece matrix | 16-44% (median 38%) | 2.3-10.2% |
| Bach, 15 Sinfonias | 39-100% (mean 64%) | 5.7-33.6% (mean 11.0%) |

C/1002's prediction was exact: the station's scale differs from the home scale read from the
station tonic at exactly ONE degree, so the Dm and F stations gain B-flat and nothing else. Bars
1-12 kept every pitch; only 10 note DURATIONS moved there (the global rest pass re-chopping).
**Where a plan visits the DOMINANT the applied leading tone now sounds**: C/1000 bars 12-17 and
C/1004 bars 17-26 carry F-sharp across their G stations, Am/1000 bars 11-17 carry F-sharp across
its E minor station.

### Blind Bob, on the error-clean piece (C/1002), answering this finding's own three targets

- **(a) accidentals / departure** -- ANSWERED: *"B-flat enters at bar 13 ... continuous through bar
  24 ... this is a real tonicization of the subdominant, not a colour, and it is confirmed by the
  subject itself being restated in it at bar 18. That is the one genuine structural event in the
  piece."* He also names what is still missing: no cadence IN the new key and no re-transition out
  of it -- *"the B-flat simply stops occurring after bar 24"*.
- **(b) prepared dissonance** -- UNCHANGED, still none: 183 dissonances where a sounding note is
  made dissonant by a later attack, 67 resolving down by step, **zero struck on beat 1 or 3**.
- **(c) across the bar line** -- UNCHANGED: **exactly one note in 637**, and it is in the appended
  close.

**Bob's verdict is still NOT FIT, and his binding fault has MOVED**: it is no longer the treadmill
but the held middle voice -- two notes a bar on beats 1 and 3 in 21 of 32 bars, the same six-note
figure on all three occasions it moves, relocating by +8/+9/+11/+7 between two sustained notes. That
is **#0430**, and his prescription ties (b), (c) and #0430 into ONE edit: *"make the middle part
hold over the change instead of stopping on it, and the suspensions, the elisions and the third
line all become available from the same edit."* A dwell that ends exactly where the next harmony
begins cannot BE a suspension.

### What this finding still owes (nothing here needs a new finding; each is already specified)

1. Bullet 2 -- prepared dissonance and ties over the bar. Root now named above: the dwell releases
   on the change. Joint with #0430.
2. Bullet 3 -- episode variety (`fingerprints_w8_weave.md` sec 5, the plan-keyed march).
3. Bullet 4 -- the literal recapitulation (sec 6, the exposition's coordinate in the novelty set).
4. Bullet 5 -- downbeat coincidence, and bullet 6 the close: sec 1.2, out of W8's scope deliberately.
5. The pivot channel: a `V/x` slot's `raised_natural_pcs` is still unsounded, so a minor station
   sounds natural minor (no C-sharp in a D minor station) -- `fingerprints_w8_weave.md` sec 4.
6. Not the weave's: for C/1002 the PLAN's `subject_key_path` is `C C Dm F C` -- it never visits the
   dominant, which is why Bob says *"the dominant is never tonicized once"* on that seed. Other
   seeds' plans do, and those now sound it.
