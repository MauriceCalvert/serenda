---
id: 408
slug: exordium-dodge-never-prices-a-voice-crossing
severity: medium
disposition: implemented
scope: exordium.exordium_span_octave, exordium.exordium_safe_octave
rules: [L004, L003, L031, D003]
blocked_by: []
---

# The exordium's octave dodge never prices a voice crossing

Filed 2026-09-16 from Bob's blind read of `duetto_G_1005`, the piece #0395 made composable. Bob's
worst fault in that piece is the counter-subject's entry, and the cause is a parameter never passed.

## Problem

`exordium_span_octave.dodge_octave` calls `_find_safe_octave` without `voice_below`:

```python
return _find_safe_octave(
    degrees=rev.degrees, pitch_levels=rev.pitch_levels, durations=rev.durations,
    other_events=overlapping, home_key=key, default_octave=octave,
    start=rev.onset, floor=voice_floor, ceiling=voice_ceiling,
    band_is_hard=is_own_body,
)
```

`voice_below` defaults to `False`, and it is the ONLY thing that enables the crossing charge:

```python
crossing: int = 0
if voice_below:
    crossing = _count_crossings(...)
```

So on the exordium path `_count_crossings` never runs and `_CROSSING_PENALTY` (500) never applies.
`_count_crossings` and that constant are dead code for every imitative genre's exposition. The one
remaining vertical guard is `_has_collision_with_events`, which fires only when two sounding pitches
are **closer than** `MIN_VOICE_SEPARATION_ST` (3) semitones -- so an exact minor third between the
voices, in either order, is free.

The result is a seat that is not merely crossed but inverted at the moment the ear is still deciding
which voice is which.

## Evidence (verified from the `.note`, not from the ear alone)

`duetto_G_1005`, the exposition. The recipe `standard_exposition` seats three events: subject (voice
0, onset 0), answer (voice 1, at `subject_end`) and `counter_subject_with_answer` (voice 0, at
`subject_end`). Only the third overlaps another voice, so it is the only event the dodge ever prices
(established in #0395).

| where | upper voice (track 0) | lower voice (track 1) |
|---|---|---|
| bar 1, beat 4.5 | D5 (74) | silent |
| bar 2, beat 1 | **E3 (52)** | **G3 (55)** |

The upper voice falls 22 semitones across the barline and sounds a minor third BELOW the lower voice
at the counter-subject's entry. The gap is exactly 3 semitones, so `_has_collision_with_events` does
not fire; no crossing charge exists to fire.

Bob, blind, on the same bar: "The two lines are jammed into three semitones at the bottom of the
texture at the precise instant the listener is trying to work out who is who." He rates it the piece's
most damaging fault.

## Repro

```
.venv\Scripts\python.exe tools\compose.py --genre duetto --home-key G --seed 1005 --no-pdf --out <dir>
```

Read bars 1-2 of both tracks in the `.note`. (Needs #0395's fix, `58cea384`, or the seed does not
compose at all.)

## NOT claimed here

Bob reports the same plunge at bars 6, 12, 18, 24, 30, 36 and 42. The exordium renders only the
exposition, so those are a different path (development entries / episodes) and their cause is
**unattributed**. Whether they share a root with this one is for the session to establish, not to
assume. The repetition and register faults he lists elsewhere in that piece are likewise not filed
from one piece.

**Attributed 2026-09-16:** a different path -- the entry planner's counter-subject seat -- filed as #0435 (section
"Bob's other plunges" below).

## Fix sketch

1. **Decide what the exordium wants, before passing anything.** `voice_below` is a hard directional
   contract ("this voice must stay below the others", L004). The exordium's voices are not ordered
   that way a priori: the counter-subject sits above the answer here, and the answer below the
   subject. So the fix is probably NOT "pass `voice_below=True`" -- it is to give the dodge the
   register RELATION the exposition intends for that pair, which the caller knows (`ctx.layout` /
   the scoring's top and bass) and the dodge does not.
2. **Measure before choosing a weight.** How often does a Bach two-part exposition cross its voices at
   the counter-subject's entry, and by how much? Crossing is idiomatic in places; a blanket 500-point
   charge would be a knob chosen by taste. `data/mined` has no table for this.
3. **A must-reject fixture either way**: a candidate octave that inverts the pair at the entry must
   not be the cheapest seat when an uncrossed one exists.
4. Whatever is chosen changes which octave the dodge picks, so it **changes notes** in every imitative
   genre's exposition -- prediction, confirming compose, byte-identity check over the seeds that
   compose today, then the ear.

## Why its own session

It changes the exposition's register for every imitative genre, so it needs its own prediction and an
ear verdict. #0395 (the same function, a line leaving MIDI) is a different root: that one was a crash,
this one is a seat that sounds wrong. #0395's screen neither caused nor cured it.

## Corpus (2026-09-16, fix sketch step 2): Bach never seats the counter-subject on or across the answer

Measured read-only over `canonical.db` with the countersubject mine's own window
(`analysis.device.extract_countersubject`: voice A sounds first, B next, L = onset(B) - onset(A), window
[onset(B), onset(B) + L)), over its 78 movements plus the duetti BWV 802-805 and the fughetta BWV 961.
Script and output: `output\pruned_worktrees\f0408-exordium-crossing\f0408\measure_exposition_register.py` / `.out` (main checkout).

| population | windows | counter-subject crosses the answer anywhere in the window | at the answer's entry |
|---|---|---|---|
| inventions BWV 772-786 | 6 (9 skipped: B enters with A) | **0** | on its side in 6/6, by 12-29 st |
| duetti BWV 802-805 | 3 (804 skipped) | **0** | on its side in 2/2, by 19 and 31 st |
| fughetta BWV 961 | 1 | **0** | on its side, by 16 st |
| WTC fugues BWV 846-893 | 48 | 6 (856, 879, 883, 885, 886, 892): a brief dip at least a bar after the entry, 4-9% of the window's two-voice time | on its side in **45/45**, by 3-19 st |

The inventions the window skips (both voices open together) were read another way: every two-actuator
movement (15 inventions, 4 duetti, BWV 855, BWV 961), the four bars from the second voice's first note.
**21 of 21 movements, 1,035 verticals: 0 crossed, 0 unisons**, the closest approach 2 semitones (BWV 773,
783). The whole-piece rate #0358 measured (6 crossings in 5,795 shared attacks, never deeper than 4
semitones) therefore lives outside the openings.

**The negative result: there is no target interval.** The entry gap runs from 3 to 31 semitones and the
closest approach inside a window from 2 to 18. Only the ORDER is invariant -- in two-voice writing the
counter-subject stays strictly on its own side of the answer for the whole of the answer's statement,
and in every repertoire measured it is on its own side at the entry. A weight, or a seat aimed at a
gap, would be aiming at a number Bach does not observe.

## Design (2026-09-16)

Not "pass `voice_below`": that is a price (500 per crossed note), one-directional, and defaulted off --
the defaulted-off parameter IS this defect. Priced at 500, G/1005's crossed seat (50 + 500) would still
beat the uncrossed one (1075). The corpus says the order is not a cost to trade against register; it is
a property of the seat. So the dodge SCREENS, as #0395's MIDI screen does, and refuses by name when
nothing survives:

- **The relation comes from the caller's scoring, required, never defaulted (L031).** `dodge_octave`
  takes the `Scoring`: `voice_bodies()` for the topology (L004 keys crossing by body), the canonical seat
  order `common.voice_layout.from_scoring` (index 0 the highest seat -- the order `choose_octave` stacks
  and the L004 checker reads), and `voice_compass()` for the hard compass the checker gates with.
- **A seat keeps its register order against every voice sharing its body**: strictly below each
  overlapping note of a voice seated above it, strictly above each note of a voice seated below. A unison
  is excluded with the crossing (the boundary case, #0325; 0 in 1,035 two-voice opening verticals). A
  voice on another body constrains only collisions -- register inversion between instruments is idiomatic
  (L004), so every distinct-body consort is untouched.
- **A seat sounds on the instrument**: every note inside `voice_compass()` (L003: a physical bound
  excludes, it is never priced). This is not scope creep: before the order screen the superlinear ceiling
  price kept a far octave from ever winning; once the crossed seats are gone it can (duetto G/1004 would
  seat F#6/G6 above the harpsichord's F6), so the screen that makes the order safe must come with it.
- **Pricing is unchanged** for the seats that survive: collision, ceiling, floor, gap. The dead
  `_count_crossings`, `voice_below` and `_CROSSING_PENALTY` are removed, not kept beside the screen.
- **No seat -> refuse**, naming the line, the onset, the default octave, the compass and each octave's
  reason.

**What it does not address.** The answer is still seated blind (`choose_octave` stacks it) and never
re-seated, so when the answer itself climbs out of its register no in-compass seat can keep the order,
and the piece refuses instead of being seated jointly (the #0318 "joint 2-voice seat"). Wide spacing is
not bounded (the gap price is untouched). The body entries, which seat their counter-subject through the
entry planner, are a different path (see "Bob's other plunges" below).

## Predictions (written before the build)

Batch, as the baseline: duetto G 1000-1009, invention C 1000-1004, invention Am 1000-1004, `--no-pdf`.
Each seed's exposition was REPLAYED from its drawn library row through the current `choose_octave` /
`dodge_octave` (the replay reproduces every composed `.note`, and asserts its own sweep argmin equals the
dodge), then the proposed screens applied to the counter-subject's sweep by hand
(`output\pruned_worktrees\f0408-exordium-crossing\f0408\predict_exordium_seats.py`, `.out` beside it).

- **P1 byte-identical** (`.note`, `.mid`): duetto G 1000, 1001, 1002, 1003, 1006, 1007, 1008; invention
  C 1000-1004; invention Am 1000-1003. Their seats already keep the order (closest approach 3 to 15
  semitones) inside [29, 89]; a screen only removes octaves, and removing octaves that are not the argmin
  changes neither the argmin nor the early exit.
- **P2 duetto G/1005 changes in bar 2's upper voice only**: E3 D4 A4 D5 (52 62 69 74) becomes E4 D5 A5
  D6 (64 74 81 86), same onsets and lengths; every other note of both voices unchanged. Octave 2 (priced
  50) and 1 invert the pair; octaves 4-7 leave the compass (4 reaches D7); octave 3 (1075: 2 semitones
  over C6, mean gap 27.75) is the only seat. The counter-subject then enters a major sixth above the
  answer's G3. Checker errors 0.
- **P3 duetto G/1004 refuses in the exordium** (it composes today, 0 errors, with bar 2 upside down: the
  counter-subject at B2-G3 two octaves under an answer that climbs to A5). Octaves 1-4 invert the pair
  against the A5; 5-7 leave the compass (5 reaches G6 = 91). The message names the seat and every
  octave's reason.
- **P4 duetto G/1009 refuses identically** (episode free tail, bar 17): its seat (octave 3) already keeps
  the order, so its exordium is unchanged.
- **P5 invention Am/1004 refuses identically** (episode bar 5, rep 3) although its exordium CHANGES
  (octave 2, under the answer, becomes 4, above it): the bars 4-5 episode reads only the seams of the
  bar-3 and bar-6 entries (`driver_pipeline._render_episodes`), never the exposition.
- **P6** the must-reject fixtures fail on the old code and pass on the new: the cheapest octave inverts a
  shared-body pair while an uncrossed one exists; a distinct-body pair keeps its cheaper crossed seat; a
  line with no seat refuses.
- **Unreachable, not composed:** the sinfonia (the woven path, `driver._is_woven`, never calls
  `render_exordium`, so the three weaver anchors cannot change), and every non-imitative genre.

## Result (2026-09-16): every prediction held on the one confirming batch

- **P1 held.** 48 of 48 score files byte-identical (`.note`, `.mid`, `.human.mid`) across the 16 pieces named, and
  all 20 seeds' `.brief` files.
- **P2 held.** duetto G/1005's `.note` differs in exactly four notes, bar 2 track 0: E3 D4 A4 D5 became E4 D5 A5 D6,
  same onsets and lengths. Its `.trace` differs only in four aggregate scores. 49 bars, **0 errors**, 5 warnings as
  before.
- **P3 held.** duetto G/1004 refuses in the exordium, and the `.trace` names it: *"no opening octave seats this line
  -- opening degree 3, key G, onset 1, default octave 4, compass [29, 89]"*, octaves 1-4 meeting or crossing the
  voice sharing its body, 5-7 outside the compass.
- **P4, P5 held.** duetto G/1009 and invention Am/1004 refuse with `.trace` files byte-identical to the baseline's.
- **P6 held** (`tests/exordium_register_order_test.py`): 5 fixtures, each asserting the crossed octave is the cheaper
  price before asserting the screen overrode it.
- **Pre-existing, unchanged:** invention Am/1003 carries 2 checker errors (`unwarranted_chromatic`, bar 35), byte-
  identical to master. That is #0406, whose root #0394 is another session's work.

**What changed audibly:** only duetto G/1005, the piece that did not exist before #0395. No invention in the batch
changed; invention Am/1004's exposition changed but the piece refuses either way. One piece that composes on master,
duetto G/1004, now refuses by name -- its bar 2 was upside down (counter-subject B2-G3 two octaves under the answer).
Of the 20 expositions replayed, 3 had a crossed seat (G/1004, G/1005, Am/1004).

## Bob, blind, on G/1005 after the change -- and Chaz

**Bob: NOT FIT.** The bar-2 seat is no longer his worst fault. His #1 is now the inversion entries (bars 9, 18, 30,
36). The entrance at bar 2 is his #2, for a different reason: the upper voice "dives a seventh (D5 to E4) and lands
a sixth above" the entering G3 -- above it, where it had been a minor third below -- then climbs E4 D5 A5 to D6, while
the answer "falls a full octave (G3 to G2)", so the gap widens to "three octaves and a sixth (D6/F#2)".

**Chaz.**
- Bob says the upper voice lands a sixth above the entering voice. Cause: `_seat_line` excluded octaves 1-2 (they
  break the order against voice 1) and 4-7 (outside the compass), leaving octave 3. This is the change, working.
- Bob says the answer falls an octave and the spacing widens to D6/F#2. Cause: `theory.harmony_degrees.
  answer_pitch_levels` wraps the tonal answer's +4 step to -3, displacing the answer's tail an octave down (G3 to G2)
  against the contour the counter-subject was transported for. A separate root in every tonal exposition: **#0436**.
  The counter-subject's own span (library row `prize_C_15_23`, 13 diatonic steps in one bar) leaves no in-compass seat
  that keeps the order and stays close. `_GAP_EXCESS_PENALTY` prices the mean gap (27.75) but has no narrower seat to
  choose.
- Bob says the inversion entries clash, and that bars 18, 30 and 36 open with the top voice under the bass. Causes:
  the verticals are **#0368** (CS1 sounded against a mirror it was never certified with); the seat is **#0435** (below).
- Bob says bar 3 replays bar 1, and names episode grinds (bars 10-11, 22, 31-35) and figuration tics. Not this path
  (`render_entry`, the episode renderers); not attributed or filed from one piece here.

## Bob's other plunges (bars 6, 12, 18, 24, 30, 36, 42): a different path, filed as #0435

They are exactly G/1005's development entries led by the LOWER voice (`L2 Entry bar N ... voice=1`). Those entries
are planned by `planner.entry_planner_lines._fit_and_assign` and rendered by `render_entry`. The exordium dodge never
runs there, so this fix does not reach them. The planner seats the upper voice's counter-subject a sixth (or an octave,
a tenth...) above the lead's first pitch, whatever the upper voice was playing, so the voice falls 12-19 semitones
into every one. Under the three inversions (18, 30, 36) it opens a minor third UNDER the lead: this finding's shape,
through another planner, where `_search_anchor_grid` drops `voice_crossing` from its tally (the #0318 exemption).
Across the batch: 12 of 105 lower-voice-led entries fall an octave or more (six pieces, up to 24 semitones in
invention Am/1003 bar 6), and 3 open under the lead. **#0435** carries it, with #0318's ruling to revisit.

## Resolution

Closed as `implemented` 2026-09-16, landed on master as `d2e9e51d`. It merged ON PRINCIPLE, with no A/B:
- no invention or sinfonia changed;
- every piece the fix cannot reach stayed byte-identical (48 of 48 files);
- the one audible change, duetto G/1005's bar 2, moves toward what Bach does in 54 of 54 expositions.

The `output\f0408\...` scripts cited above, and in #0435 and #0436, are preserved in the main checkout at
`output\pruned_worktrees\f0408-exordium-crossing\f0408\`.

- **Fix.** The exposition's octave dodge prices only SEATS. A seat is a line inside MIDI and its instrument's compass
  (`Scoring.voice_compass`, L003). It keeps its register order, strictly, against every voice sharing its body
  (`Scoring.voice_bodies`, the canonical layout `voice_layout.from_scoring`, L004). No seat refuses by name.
- **Required inputs.** `dodge_octave` takes the `Scoring`. `_find_safe_octave` requires `compass`, `events_above` and
  `events_below` (L031: the defect was a relation defaulted off).
- **Removed.** The dead `voice_below`, `_CROSSING_PENALTY` and `_count_crossings` are gone. The pure predicate
  `exordium_octave._breaks_register_order` replaces them.
- **Grounding.** Bach's two-voice openings never cross or meet, and at the answer's entry his counter-subject is on
  its own side in 54 of 54 expositions (Corpus, above). There is no target gap, so no weight is involved.
- **Result.** P1-P6 held. G/1005 is error-clean, and its counter-subject now enters above the answer. G/1004 refuses
  (its answer climbs to A5, #0436).
- **Not fixed here.** The development entries' seat is #0435. The answer's octave displacement is #0436, and it is what
  still widens G/1005's bar 2.
