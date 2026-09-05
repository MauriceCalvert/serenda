---
id: 354
slug: keyboard-bands-seat-every-canon-as-an-octave
severity: high
disposition: implemented
scope: canon.canon_compass
rules: [D010, L021]
blocked_by: []
---

## Problem

`canon_compass._keyboard_bands` seats **every** keyboard canon as if it were the OCTAVE canon:
voice 0 in the instrument's upper tessitura and voice 1 exactly an octave below. Its own docstring
says so — *"voice 1 an octave below (the octave canon's two images seat an octave apart)"* — but the
function is reached by `notional_compass` for any genre whose consort is a keyboard, with no regard
for the pair interval the preset actually declares.

The bands are not a report. They are the compass the solver **seats and gates in**, at the draw and
at the render, so a pair whose declared interval disagrees with the seating has its images placed
where they collide. Almost every candidate then fails the window gate, and the depth-first search
grinds through its whole node budget on subject after subject.

`canon_third_accompanied` is the case that surfaced it. Its pair is `{level: 2}` over `{level: 0}` —
a third canon — and its consort is `harpsichord3`, so both voices are seated an octave apart by a
rule written for a canon at the octave.

## Repro

```
compose.cmd --genre canon_third_accompanied --home-key C --seed 1000 --no-pdf
```

Does not complete in 5 minutes. The draw's own progress lines (`canon_progress`, added 2026-09-05)
show it inside the second subject's solve and never reaching either outcome:

```
L1 CanonDraw 1/40: rejected by the breathing filter -- 20 notes, fast run 6 against cap 4
L1 CanonDraw 2/40: solving 15 notes, 117 cells, 18 spans, cap 4, budget 2000
```

It is bounded, not hung: 2000 nodes per solve, at most 40 draws, so it terminates eventually.

## The measurement that isolates it

The variable is the CONSORT, and nothing else. `canon_third` and `canon_third_accompanied` declare
the **identical** pair spec and differ only in which consort they name:

| genre | pair levels | consort | bands | wall clock |
|---|---|---|---|---|
| `canon_third` | **+2 / 0** | `violin_cello` | real per-instrument | **12 s** |
| `canon_third_accompanied` | **+2 / 0** | `harpsichord3` | keyboard (octave-apart) | **stuck** |
| `canon_engine` | 0 / −7 (an octave) | `harpsichord3` | keyboard (octave-apart) | 8 s |
| `canon_fifth_accompanied` | +4 inverted / 0 | `harpsichord3` | keyboard (octave-apart) | 7 s |
| `canon_contrary_accompanied` | 0 inverted / 0 | `sinfonia_trio` | real per-instrument | 14 s |

So the free bass and the inferred harmonic grid are **exonerated**: `canon_contrary_accompanied`
runs both in 14 s, and the bare `canon_third` runs the same pair spec in 12 s. The octave canon fits
the octave-apart seating by construction, and the inverted fifth survives it; a plain `+2`
transposition does not.

## Suspected root

`_keyboard_bands` derives the two bands from the instrument's own hands (which is right, and is the
fix for the earlier fixed-absolute-band footgun) but then applies **one authored interval** —
`_OCTAVE` — between them. The preset already declares what the interval between the images IS
(`voices[].pitch.level`, plus `inversion`/`axis`), and the seating ignores it. A canon at the third
wants its two bands a third apart, not an octave.

This is D010's shape: the generator is constructing a seating the gate must then reject, over and
over, instead of preventing it.

## What must NOT be done

- **Not a knob.** Widening the bands, raising `node_budget` or loosening `_DUX_ARCH_SPAN` are all
  forbidden by `canon_breathing_solution.md` §8, and none of them addresses the root.
- **Not a silent reseat.** Any change here moves where three genres SOUND, so it is ear-gated
  (`canon_engine`, `canon_third_accompanied`, `canon_fifth_accompanied` all name `harpsichord3`).
- `canon_engine` and `canon_fifth_accompanied` currently compose in 7–8 s under the present rule, so
  a fix must keep them composing and must be A/B'd against them rather than only against the genre
  that fails.

## Scope note

Register/seating design is explicitly parked in `canon_breathing_solution.md` §7 (*"Bob's
'corridors' wait for a register design, not a knob"*), which is why this is a finding and not a fix
folded into the canon breathing build. It needs its own analysis, a corpus reading of how Bach
spaces an accompanied canon's pair on one keyboard, and an ear gate.

## Consequence while open

`canon_third_accompanied` is one of the four audition genres. Until this is resolved it cannot be
composed in reasonable time, so the canon breathing ear gate runs on three of four.

---

## Resolution (2026-09-05)

**The finding named the right variable and the wrong mechanism.** The bands do not make the images
collide; they make a cage the third canon's pair cannot move inside. The intersection of the two
authored bands is 14 semitones for the third against 18 for the octave, and the subject already
occupies 10 to 15 of it, so nearly every candidate failed the RANGE gate and the search visited its
whole domain at every node. The octave canon lives in the same cage with two more semitones of
slack, which is why it composed and the third did not. Authoring the two bands a *third* apart --
the finding's own suggestion -- would have kept both the lottery and the gate.

**Root, one cause.** `_keyboard_bands` did two jobs. It chose the SEAT, which is a register plan and
belongs to the tessitura anchor; and it defined the GATE's range, which on a keyboard is an
invention -- the instrument's compass is the whole keyboard, `Scoring.voice_compass` already unions
the two hands for the render gate, and the register is chosen, never clamped. And it applied one
authored interval, an octave, where the preset's map already states the interval.

**Fixed at source, in `canon_compass`, as two functions.**

1. `notional_compass` -- the hard GATE compass. A keyboard voice's is the INSTRUMENT's, read off the
   very `Scoring` the render gates through (`driver_scoring.keyboard_scoring` /
   `scoring_from_consort`, i.e. `_resolve_scoring`'s own keyboard branch). Draw and render then agree
   by construction rather than by a second derivation that can drift (L017). Harpsichord: `(29, 89)`.
   Distinct-body consorts are untouched.
2. `seat_centres` -- the SEAT, by the map. The upper image voice centres on the tessitura anchor
   (`voice_planning_band`'s ceiling less 9 = 75, exactly where the former upper band's centre sat).
   Every other image voice is transported from it by `real_semitones` of its offset difference, the
   offset being `image_position(m, pos=0)` -- which reads a direct map as its level and folds an
   inverted map's mirror about the axis into the same number, so one rule serves both cases.
   Distinct-body consorts keep the band centre they always had.
3. The admission test keeps `seatable`, now against the instrument compass: a subject wider than the
   keyboard is still refused, a 15-semitone one is not.
4. `canon_admit.admits` became `canon_admit.refusal`, returning the REASON. A burnt draw now says
   which gate refused it -- breathing filter, seat, or clash -- instead of one line naming neither
   (L031's D003 corollary, as `canon_progress` already does for the other two).

The node budget, the dux arch and the preset bands are untouched; nothing was widened.

### Measured, 20 drawn subjects per genre, C/1000 (predictions from the ruling, filled)

| | seated OLD | seated NEW | pair gap NEW | ruling predicted |
|---|---|---|---|---|
| `canon_engine` (octave) | 20/20 | 20/20 | 12 st | seats identical |
| `canon_third_accompanied` (+2) | 14/20 | **20/20** | median **3** st (range -8..4) | 3 to 5 st |
| `canon_fifth_accompanied` (+4 inv) | **2/20** | **20/20** | see #0355 | verify, not predict |

The ruling's table read 7 of 20 refused for the third; measured here it is 6 of 20 -- and the
fifth-by-inversion, which the ruling did not measure, was refusing **18 of 20**. It composed in 7 s
only because the draw redraws forty times and two subjects happened to seat. Median free room for
the whole walk: 6 st old, 48 st new.

The fifth's pair gap has no honest number in this table, and that is finding **#0355**: for an
INVERTED map the seat probe measures `line` transposed by `level`, not the mirrored image
`canon_image` actually mints, so both the old and the new code seat that follower against a pitch set
the piece never sounds. The 18-of-20 refusals were the old narrow bands catching the mis-seat as a
`range` fault; the instrument compass no longer does. Pre-existing, not introduced here, and NOT
fixed here -- the fix reseats three further genres that are already ear-approved, and #0354's own
*What must NOT be done* forbids a silent reseat.

**Confirming compose, all seven engine canons, C/1000, 0 errors.**

| genre | before | after | solve |
|---|---|---|---|
| `canon_third_accompanied` | **did not complete in 5 min** | **12 s**, 18 bars, 420 notes | **81 nodes** |
| `canon_engine` | 8 s | 8 s, 10 bars, 204 notes | 32 nodes |
| `canon_fifth_accompanied` | 7 s | 8 s, 10 bars, 211 notes | 33 nodes |
| `canon_third` / `canon_fifth` / `canon_contrary` / `canon_contrary_accompanied` | 12/7/13/14 s | 12/7/13/14 s | distinct-body, untouched |

"Tens of nodes at the design's node cost" -- confirmed. The realised pair in the composed piece:
`canon_third_accompanied` v0 65-88 / v1 60-84 (median gap **4 st**, a third, one register, crossing);
`canon_fifth_accompanied` v0 59-79 / v1 48-74 -- but read that one against #0355 before the ear
gate: its planned centre is 75 and it sounds a median of 69, because the mirror is seated blind.

**`canon_engine` is byte-identical, not merely near.** With the seats held and only the gate widened,
the same context solves to the SAME seats (5/5), the SAME node count (32) and an identical placed-note
sequence. The cage never rejected a candidate the octave canon wanted, so the octave canon is a true
no-op and the ear gate is really an A/B on the third and the fifth only.

### Residual, measured and NOT fixed here

`weave_place.seat_octave_for` quantises the seat to the OCTAVE. With the two centres now 3 semitones
apart (the third) instead of 12, a near-tie can put the follower an octave BELOW its centre, inverting
the declared interval. Measured: 1 of 20 draws for the third (draw 19); it is not the draw the genre
composes, and the old bands hid it only because they were exactly one octave -- the seat quantum --
apart. Fixing it means seating the pair JOINTLY rather than each voice independently, a change to a
primitive the weaver and the episodes also use and a mechanism the ruling did not specify. Stated
here, not reached for.

### Surfaced by this change, filed separately

- **#0355 -- an inverted image is seated against a line it never sounds.** Pre-existing and
  load-bearing only now that the compass no longer accidentally catches it. High; it is the reason
  the fifth-by-inversion has no trustworthy gap number above.
- **#0356 -- a declared canon crossing is still reported as unplanned.** The two non-octave keyboard
  presets declare `crossing_exempt: true` and their pairs now genuinely cross (which is the point),
  but the flag dies at load: it is read only by `canon_spec_refuse`'s R-4 refusal, `CanonSpec` has no
  such field, and `driver_spans` marks only ENTRY spans -- which a canon plan has none of. 24
  warnings on `canon_third_accompanied` and 13 on `canon_fifth_accompanied`, against 4 on
  `canon_engine` and 10 on the distinct-body `canon_contrary_accompanied`. `voice_crossing` and
  `voice_unison` are excluded from the hard sets, so all seven pieces are 0-error and E010 holds.
