---
id: 490
slug: interior-cadence-stamps-both-voices-so-it-halts-instead-of-thinning
severity: high
scope: cadence.cadence_render_pipeline (the interior slot's two-voice stamp), data/genres/invention.yaml continuous_flow
disposition: implemented
rules: [D017]
blocked_by: []
---

# An interior cadence stamps BOTH voices with the same slow rhythm, so it halts the piece instead of thinning it

## The ruling this comes from (operator, 2026-09-19, by ear)

Asked whether a two-part invention is a continuous genre or wants joints, on a render of
`invention C/1000` (2-bar subject) composed with `continuous_flow: false` -- delivered at
`d:\downloads\serenda\invention_joints\`, harpsichord, Werckmeister III, A4=415, temperament
verified -- he ruled:

> **Yes, but lighter than this.** The arrival is right but a bar of 4 attacks is too much of a
> stop. Keep them and make the gesture thinner -- **the motor should thin, not halt.**

So: **the invention is NOT a continuous genre.** It wants an audible interior arrival. What it does
not want is the arrival this engine can currently build.

## Problem

D017 already requires it: an interior cadence must be *"light: barely audible and not breaking the
flow ... the arrival elided or covered so the running surface spins on"*. **The implementation has
never honoured that clause**, and `continuous_flow: true` on the imitative genres is a workaround
for the breach, not a statement about the genre.

At bar 20 of the audition render the two voices are:

```
19.0  v0 F#5 dur=0.5   |  19.0  v1 D4 dur=0.5
19.5  v0 G5  dur=0.5   |  19.5  v1 G3 dur=0.5
```

Four notes in the bar. Both voices take the SAME two minims, in lockstep: a two-voice homophonic
block dropped into a two-voice polyphonic texture. The bar before it has 18 attacks and the bar
after it has 22. That is not a light cadence, it is the texture changing genre for one bar.

The cause is `cadence_render_pipeline`: an interior slot builds `sop_raw` and `bass_raw` from the
drawn TEMPLATE, so the template replaces BOTH lines' surface for its span. The "comma" template is
the lightest one there is and it still stops both voices dead. Shortening the template (the
2026-07-12 fix, which cut the final's 1.5-bar stamp down to a 1-bar comma) reduces how LONG the
halt is; it cannot make it stop being a halt, because the halt is the stamp's two-voice lockstep.

## The spec is Bob's sentence, not a mined ratio

**Operator, 2026-09-19, mid-session and twice: *"our aim is to produce nice music, not rigidly
following Bach's statistics"* and *"rely more on Bob's opinion and less on statistics."*** So this
finding does NOT carry an attack-rate target and no such measurement is to be taken. An earlier
draft of it said "measure Bach's attack-rate ratio across an interior cadence bar; that is the
number the fix is held to" -- **countermanded, and recorded here so it is not re-proposed.**

The spec is what Bob asked for, in his words:

> cadential arrivals with actual articulation -- **a held note against motion**, a rest, a break in
> the semiquaver stream -- roughly every four to eight bars.

and what the operator ruled by ear: **the motor should THIN, not HALT.** One voice holds, the other
keeps moving. The judge is Bob, then the ear; there is no ratio to hit.

Two corpus readings stay, and ONLY as diagnostics -- they say the device is real, they set no
target. `interior_cadence.yaml`: Bach's invention movements carry interior cadences (lower-bound
mean 1.13, max 3, mostly PAC at the `middle` station; the detector under-fires on elided ones, so
"none" was never what the corpus said) -- this is why the arrival exists at all.
`episode_material.yaml`: 18 of 89 invention episodes hold one voice while the other attacks -- this
is why "held against motion" is an idiomatic gesture rather than an invention. Neither number is a
quota.

## Fix sketch, and what makes it its own session

The interior arrival must be CARRIED by the running surface, not stamped over it: the cadential
harmony arrives, ONE voice takes the long note, and the other keeps moving through the bar.

`confirm_key_seams: true` (the elided applied-dominant pivot carried by the running figure) is the
half that already exists and is already on for the invention. It announces the key HARMONICALLY and
marks nothing rhythmically -- which is exactly why blind Bob heard the piece as never breathing.
This finding is the other half: the same arrival, given a rhythmic event the ear can land on.

**Two mechanical facts found while scoping it (2026-09-19), both of which make this a session of its
own rather than a wiring change:**

1. **The moving voice needs real pitch motion, and the only honest source is the episode's own
   figuration.** Subdividing the template's bass into the running value without new pitches is a
   restruck drum -- `literal_repeat` would catch it and Bob would say worse. So the non-held voice
   must be figured over the cadence's harmony, and the machinery that does that
   (`episode.render_certified_arpeggio`) is coupled to `_EpisodeContext` / `_RepFrame`: reaching it
   from the cadence path is a seam to design, not a call to add. Inventing a second figuration
   language instead would be the invented recipe the method forbids (A009).
2. **`cadence_render_pipeline.py` is at 80/80 SLOC and was added 2026-07-05, so M008 caps it hard.**
   The wiring cannot be added there until something moves out (`_deceptive_6_midi`, 2 statements, is
   the obvious sibling). A post-pass over the rendered notes is not an option -- a function that
   "fixes" the output is illegal, and this must be fixed at source.

**Only after this lands does `continuous_flow` come off the invention.** Flipping it first is what
produced the audition, and the operator has judged that result: right idea, wrong gesture.

## Repro

```
genre: invention
home_key: C
subject_length_bars: 2
continuous_flow: false
consort: harpsichord
```

```
.venv\Scripts\python.exe tools\compose.py <that brief> --seed 1000 --out output\f0490 --no-pdf --render
```

37 bars, 0 errors, 4 warnings. Interior cadences at bar 20 (G, PAC, s3, comma) and bar 27 (Dm, PAC,
s3, comma); a third at bar 12 demoted by the budget. Attacks per bar 18-30:
`17 18 4 20 17 18 17 20 21 4 20 17 20` -- the two 4s are the stamps.

## Bob, independently

Blind, on the CONTINUOUS build of the same cell (`output/bob_s2b_invention_C_1000_2bar.md`,
2026-09-19), his first and loudest fault: *"The piece never breathes ... zero rests exceeding a
semiquaver in either part ... thirty-six bars of unbroken semiquaver motor with no punctuation at
all."* His fix names the same device the operator did: *"a held note against motion, a rest, a
break in the semiquaver stream."*

## Built 2026-09-19, and blind Bob's verdict on it

`comma_corrente` shipped: the comma's bass clausula note for note (so the declared harmonic rhythm
is unchanged, #0393) with the soprano descending into the arrival in quavers -- four notes in 4/4
and 3/2, two in 3/4, because the approach fills the DOMINANT's span and a cadence soprano note must
stay >= 1/8 to carry a suspension (`cadence_voice_geometry` halves it against
`theory.sg_constants.VALID_DURATIONS`, whose floor is 1/16). Drawn per genre by
`carry_interior_cadence`; the invention takes it with `continuous_flow: false`.

One follow-on fault, fixed at source with the answer already in the tree: the 5-note descent folded
up an octave at bar 20 (`D5-C5-B4-A5-G5`) because `assign_octaves` prefers an in-register octave
over the line's own contour. `cadence_planner_octaves` already floors the register and anchors the
apex for a long descending FINAL (`cadenza_grande`, the "apex cut-off" P3 fix); `comma_corrente` is
a descent too, so the set is no longer final-only. Both cadence bars are now unbroken descents.

**Matrix, invention C/G/Am/Dm x 1000-1002: errors IDENTICAL in all twelve cells (9 of 12
error-clean, the same three faulty cells at the same counts), warnings DOWN in six and unchanged in
six (103 -> 85).** Duetto G/1 and sinfonia C/1000 byte-identical -- the change is confined to the
one genre that opts in. 2101 targeted tests green, lawcheck clean.

**THE RULING IS MET; BOB STILL REFUSES THE LANDING.** He confirms the halt is gone -- bars 20 and
27 are "the only holes in the wall", 5 attacked slots against 11-15 elsewhere -- and credits the
approaches: *"The approaches are sound... Credit for that."* Then he fails the arrival on three
counts (`output/bob_corrente_invention_C_1000.md`):

1. **The two arrivals are the SAME OBJECT.** *"Identical rhythm, identical contour, identical bass
   motion. The second is not a second event; it is the first one again, a fifth up."* One fixed
   template for every interior cadence is the same CONSTANT disease that S2b had just cured in the
   episodes, reintroduced one layer down. Cheapest honest fix, and it needs no new machinery:
   `draw_interior` already draws a `variant` off the cadence stream, so a small FAMILY of carried
   commas can be picked from exactly as `draw_final` picks among the final family.
2. **No release.** *"The minim is cut off by the barline and the semiquavers resume instantly, so
   the ear gets a pause in the attack rate but never a release."* He asked for a rest in his first
   report and the gesture still has none. **This cannot be done in the template layer at all**:
   `cadence_template` asserts every voice's durations sum EXACTLY to the bar and has no rest
   concept, so silence is not expressible in a cadence template. Giving the cadence format rests is
   its own change.
3. **Nothing is withheld.** *"The plainest cadential formula there is... nothing suspended, nothing
   delayed."* The suspension machinery exists (`cadence_voice_geometry`, `suspension_for`) and the
   interior weight model currently draws no tells; that is where a suspended interior would come
   from.

So the gesture thins the motor, which is what the ear ruled, and it does not yet ARRIVE, which is
what Bob wants. Items 1-3 are this finding's remainder. Bob's other faults on the same piece are
NOT this finding's and are already owned: the verbatim reprints and the bar-5 apex and bar-13
spacing are #0466, the mutated answer head is #0489, bar 36's chromatic collision is the close.

## Item 1 answered: the carried FAMILY (2026-09-19)

One fixed template for every interior arrival was the same constant S2b had just cured in the
episodes, one layer down. The gesture is now drawn from a family of three, and never repeats a
member while another is fresh -- W2's exhibition law, the third place it has been applied today
(the episode alphabet, the rhythm-transform schedule, and now the cadence gesture).

| member | the gesture | against the others |
|---|---|---|
| `comma_corrente` | four quavers descending 5-4-3-2, tonic held | the running descent |
| `comma_cantizans` | four quavers 4-3-2-7, tonic held | starts a third lower and resolves UP by semitone, not down by tone |
| `comma_puntata` | dotted crotchet on 2, quaver leading tone, tonic held | two approach notes against four, and the only dotted rhythm in the interior vocabulary |

Every member states the SAME bass clausula, deliberately: the bass line is the harmony (#0393), so
varying it would vary what the cadence MEANS rather than how it is said. Bob named "identical bass
motion" as one of his three identities and this is the one of the three that is refused on purpose.

`_carried_gesture` picks from the family members the METRE declares (`templates_for_metre`), so a
metre carrying one member gets it and nothing refuses; 3/4 declares only `comma_corrente`, because
its dominant spans a crotchet and the other two shapes would either duplicate `cadenza_semplice` or
need a semiquaver, which no cadence soprano may have (the suspension floor).

Invention C/1000 now takes `comma_puntata` at bar 20 and `comma_corrente` at bar 27 -- different
rhythm, different contour, different note count. All twelve matrix cells draw two different
gestures; errors are IDENTICAL to the pre-#0490 matrix in every cell and warnings are down in six.
2116 targeted tests green, 11 of them this finding's, lawcheck clean.

**Items 2 and 3 remain open** and are the reason this finding stays open: no release (the cadence
format cannot express a rest at all), and nothing withheld (no interior suspension).

## Item 2 answered: the release (2026-09-20)

Bob asked for it twice -- *"a held note against motion, a rest, a break in the semiquaver
stream"*, then *"the minim is cut off by the barline and the semiquavers resume instantly, so the
ear gets a pause in the attack rate but never a release"*. The earlier note here said it could not
be done in the template layer at all, because `cadence_template` asserted every voice's durations
sum EXACTLY to the bar. **That assertion was the whole obstacle, and it is the thing to change.**

A template may now end SHORT, and the shortfall is a trailing REST. Both voices give the tail of
the bar back TOGETHER -- a pause in one voice is not silence -- so the arrival is followed by real
air before the surface resumes. The tonic gives back the smallest LEGAL amount: a quaver in 4/4 and
3/4, a crotchet in 3/2, where 7/8 is not a duration the notation has. The loader refuses a
shortfall that is not a legal rest value, so a mistyped close still fails loudly instead of
silently shortening.

No rest CONCEPT was added -- no degree-0 sentinel, no new field. The bar's remainder is silence by
arithmetic, which is what it already was for any reader that trusted the onsets.

On invention C/1000 both voices now stop at 19.875 and bar 21 begins at 20.0: a quaver of total
silence at the arrival. **Matrix identical** -- 9 of 12 error-clean, the same three faulty cells at
the same counts and the same warning counts as before the release. Duetto G/1 still byte-identical,
so the change is still confined to the genre that opts in, and `comma` still fills its bar, which
is what a homophonic genre's medial must keep doing. 1913 targeted tests green, 3 new falsifiable
ones; lawcheck clean.

One test of this finding's own was asserting the wrong invariant and is corrected: it demanded the
carried bass match `comma`'s durations note for note, when #0393's contract is the DEGREES and the
onsets at which the bass MOVES. It now compares `bass_harmonic_rhythm` itself, which is both the
real contract and a stronger assertion.

**Item 3 (nothing withheld -- no interior suspension) is all that remains.**

**BOB ON THE RELEASE: it works, and he says STOP HERE** (`output/bob_release_invention_C_1000.md`,
2026-09-20). He credits both arrivals by name:

> Bars 20 and 27 are genuine arrivals: they sit on the two real harmonic pillars (G, then D minor),
> they are prepared, and the eighth of silence after them is **the only air in the piece**.

He prefers bar 27 to bar 20 -- *"the upper voice walks A-G-F-E-D into the landing over a held A, so
you hear it coming"*, against bar 20's *"arrival without approach"* -- which is `comma_corrente`
against `comma_puntata`, and is a ranking for the ear to confirm, not a defect.

And then, unprompted, about item 3 and anything else in this finding:

> **Do not treat this as a cadence problem.** Inserting rests or varying the beat-four octaves
> would give you a better-ventilated version of the same inert object. The fix is upstream.

So **item 3 is not to be built next.** The interior suspension would be a refinement of a gesture
that already does its job, on a piece whose binding constraint is elsewhere: #0496 (the subject is
welded to its countersubject as a block that can only be transposed and stamped) and #0466 (the
register, which makes the one inversion inaudible and the reprints literal). This finding stays
open at item 3 and is NOT the next thing to work on.

## Resolution -- the ruling is met, and the remainder is REFUSED (operator, 2026-09-21)

Landed: the interior arrival is carried on the running surface instead of stamped over it, so the
motor THINS where it used to HALT -- which is exactly the operator's 2026-09-19 ruling, *"Yes, but
lighter than this ... the motor should THIN, not HALT."* Commits `4a85b118`, `4e8563fc`,
`d57a6b33`.

The last open item -- varying the beat-four octaves / inserting rests at the joint -- is REFUSED
rather than deferred, on Bob's own reading: *"Do not treat this as a cadence problem. Inserting
rests or varying the beat-four octaves would give you a better-ventilated version of the same inert
object. The fix is upstream."* Upstream is the subject (W7) and the episode alphabet (W6); neither
is this finding's.
