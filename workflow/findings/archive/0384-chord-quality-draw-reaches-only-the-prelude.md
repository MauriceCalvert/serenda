---
id: 384
slug: chord-quality-draw-reaches-only-the-prelude
severity: medium
disposition: superseded
scope: composition_model
rules: [D018]
blocked_by: []
---

## Problem

The mined chord-quality draw (`planner_authority.md` S10.3c, #0290) reaches one genre family.
`plan_harmonic_grid` takes `quality` as an opt-in (`src/planner/harmonic_planner.py:251-256`; the
default None leaves "every existing genre unchanged"). The only caller that passes it is
`device_schedule_model` (`src/composition_model/device_schedule_model.py:328`), which is the
prelude. The other five grid builders plan every diatonic slot as the single triad its degree
implies:

- `composition_model/imitative.py:284` (invention, duetto, sinfonia)
- `composition_model/periodic.py:285`
- `composition_model/prelude_arch.py:329`
- `canon/canon_spans.py:98`
- `composition_model/canon_engine_model.py:172`

So an invention plays plain diatonic triads on roots where Bach draws 18 chord types.

**In a major key the extension adds no chromatic notes.** Since `0c4d6f20` the draw's palette is
`locally_complete_qualities`, and a MAJOR key unions a single scale form, so every quality drawn in
major is diatonic (`planner_authority.md:929-938`). In MINOR the harmonic and melodic forms raise the
6th and 7th, and the route does add non-diatonic pitch classes. That is where an A/B can be heard.

A stale comment rides along: `device_schedule_model.py:319-322` still says the two callers passing
`quality=` are in `composition_model/figuration.py`. That module was deleted at `ea2e17f3`.

## Ruling (operator, 2026-09-15)

Extend the draw genre by genre, as an ear A/B, the invention in a minor key first. Canons are
excluded (closed 2026-09-14). The decision is recorded in `planner_authority.md` §11.7e.

## Repro

```
git grep -n "quality=quality_context" -- src
git grep -n "plan_harmonic_grid(" -- src
```

The first shows one caller. The second shows six grid builders.

## Fix sketch

1. Predict first, on paper: the invention's `distinct_pcs` and which slots gain a non-diatonic
   pitch class at one minor-key seed (e.g. `invention Am 1000`). Read them from
   `result.plan.harmonic_grid`, never from the trace labels.
2. Pass the quality context from the imitative model's grid build for the invention only. Duetto and
   sinfonia share that builder, so gate them out until each has had its own A/B.
3. One confirming compose, the checker at zero errors, Bob then Chaz, then the operator ranks the
   A/B. Correct the stale comment in the same change.
4. Next genre only after the invention's verdict.

## Progress (2026-09-16, branch `s/f0384-invention-chord-quality`)

**Built:** the genre opt-in `draw_chord_quality:` (default false, a non-boolean refused;
`brief_resolver._resolve_draw_chord_quality`, `ResolvedBrief.draw_chord_quality`, `brief_keys`), read by the
imitative model's grid build. No shipped genre sets it, so every genre is byte-identical, and the duetto and
sinfonia stay out until their own A/Bs. The A/B sets it by a BRIEF overlay on the invention, same seeds. The stale
`device_schedule_model` comment is corrected.

**Predictions, written before the confirming composes** (invention in A minor, seeds 1000-1004; A without the draw,
B with it; slots read from `result.plan.harmonic_grid`):
- P1 every piece composes on both sides with the checker at zero errors. The risk named in advance: S18's grid
  invariants (Q2, Q3) have only ever validated prelude grids, and an imitative grid's authored dominant pairs and
  cadence slots may trip Q3 -- that is a hard stop, not something to route around.
- P2 in B at least 30% of the drawn slots carry a seventh quality (the minor rows: V dom7 59%, VI major7 59%,
  iv minor7 30% / dom7 26%, ii halfdim7 34% / minor7 24%); in A none do.
- P3 every B piece has at least one slot whose chord pcs leave the natural minor scale (a raised 6th or 7th the
  melodic/harmonic forms place).
- P4 the entry bars' notes are identical in A and B: the subject and countersubject are fixed, and no entry or
  exordium code reads a slot's chord.
- P5 the episode bars differ, and B seats no more certified exchanges than A: `render_certified_chord._slot_stated`
  requires a drawn seventh to SOUND in a certified seat, so more reps fall through to the joint solve.

**Results (2026-09-16; worktree `output\f0384_ab\quality_ab.jsonl`, `run.txt`, `run2.txt`).**

| seed | errors A / B | seventh share A / B | slots off the natural scale A / B | entries identical | episode bars differing | certified developments A / B |
|---|---|---|---|---|---|---|
| 1000 | 0 / 0 | 0 / 4.9% | 9 / 13 | yes | 5 of 22 | 8 / 8 |
| 1001 | 0 / 0 | 0 / 9.8% | 9 / 15 | yes | 10 of 22 | 0 / 0 |
| 1002 | REJECTED without the draw | -- | -- | -- | -- | -- |
| 1003 | 2 / 2 (the same two) | 0 / 10.2% | 10 / 16 | yes | 6 of 21 | 2 / 4 |
| 1004 | REJECTED without the draw | -- | -- | -- | -- | -- |

- **P1 held for the draw, and exposed the plain invention.** The draw caused no error and no refusal. Without it, A
  minor fails at three of the five convention seeds on master. Seeds 1002 (`subject_Am_79_466`, episode bar 31) and
  1004 (`subject_Am_64_471`, episode bar 5) are refused with "no rhythm transform yields a clean two-voice texture",
  the class #0377 records and whose seats follow the drawn row. Seed 1003 carries two `unwarranted_chromatic` errors,
  a G-sharp in the bass at bar 35 in a iv slot, identical on both sides. The draw adds warnings there (9 against 3).
- **P2 FAILED: sevenths are 5-10% of slots, not 30%.** Root, from `quality_draw.draw_quality`: a chord whose span is
  at or under `MIN_SEVENTH_SPAN` (3/4 of a whole note) may not draw a seventh. The invention's grid is about
  61 slots over 37 bars, and its half-bar and cadence slots all draw triads. The prediction quoted the per-degree
  rows and never applied the span gate.
- **P3 held,** but was too weak. The plain side already has 9-10 slots off the natural scale (the key-seam pivots);
  the draw adds 4-6.
- **P4 held:** the entry bars are note-identical on all three composed seeds.
- **P5 half-failed.** The episode bars differ (5-10 of about 22). On seed 1003 the draw seated MORE certified developments
  (4 against 2), so the prediction that stated sevenths would push reps to the joint solve is wrong in direction.
  With few sevenths drawn, a changed triad can make a certified candidate fit where the plain one did not.

**Audition set:** only the two error-clean pairs, seeds 1000 and 1001, in `d:\downloads\serenda\f0384_invention_minor_ab`
(blind names, `pairs.txt`; the key and seed 1003's error-carrying pair are in the worktree's `output\f0384_ab`).

**Bob's isolated read of those four files (2026-09-16, blind, notes only; decoded against `output\f0384_ab\key.csv`).**
He picked the PLAIN side both times -- `0960b1` (A, seed 1000) over `136063` (B), and `4757e9` (A, seed 1001) over
`598c93` (B) -- each at medium confidence, and he did not know a pair shared a seed or what separated them. He
nonetheless located the draw unprompted: "two chord qualities (bars 17 and 20, D natural against D sharp)".

What decided it for him was NOT chord colour, and that is the result worth keeping. He grants B the better material
in both pairs -- 136063's bar 20 climbs B4-C5-D5-D#5-E5 to the top where A "drops an octave and marks time", and
598c93 has "a shaped descending line at bars 4-5 and a leading-note dominant into the bar-9 entry, both of which
[A] replaces with filler". He votes A anyway because B breaks the TEXTURE: in 136063 the lead plunges twenty
semitones into the bass's band at bar 11, quotes the closing cadential gesture eighteen bars early and leaps back
out; in 598c93 the lead stops for two beats at bar 17 (two bare quarters in a piece running sixteen to a bar) and
then at bar 32 both voices trace F-G-A-G in double octaves a sixteenth apart, immediately before the final entry.
His rule: "faults that sound broken outrank passages that merely sound dull."

**So the draw is not only recolouring the grid -- it is perturbing the episodes, and that is where it is losing.**
The measurement already said so and its significance was missed: the entry bars are note-identical (P4) while 5 of
22 episode bars differ at seed 1000 and 10 of 22 at seed 1001 -- and seed 1001, the one with twice the episode
churn and the higher seventh share (9.8%), is the one whose B side Bob calls outright faulty. Nothing in this
finding predicted that a changed triad could cost a two-voice texture its second voice for two beats. It is a
prediction for the next session, not a conclusion: the two dropouts must be read from the result object at bars 17
and 32 of seed 1001 B, and traced to the episode seat that changed, before any of it is believed.

**This is Bob, not the ear gate.** Two pairs, medium confidence, and the operator's own ranking is still owed
(below). It is recorded as evidence, not as a verdict on the draw.

**Owed to the operator:** (1) the ear on the two pairs; (2) whether a draw whose sevenths the span gate holds to 5-10%
of the invention's slots is the draw he meant to audition, or whether `MIN_SEVENTH_SPAN` -- tuned by ear on the
prelude's accompaniment, per its own comment -- must be re-examined for a running two-voice texture first; (3) the
plain invention in A minor fails 3 of 5 convention seeds on master, which bears on any invention A/B; (4) whether
this A/B should be judged at all before #0404 lands. **#0404 (filed the same day, from three blind reads of the
toccata-prelude) says the table this draw reads is mined at the wrong GRAIN** -- `P(quality | degree, mode)` per
chord ROW of tHarmony, applied to whole-bar slots, so Bach's transient passing sevenths become bar-long ones. The
invention is a second consumer of exactly that draw. Here the span gate masks it (5-10% of slots, P2's failure),
so this A/B is auditioning a draw that is both mis-grained AND mostly gated off -- arguably the worst of both, and
a reason to regrain first and re-run the A/B after, rather than rule on these two pairs.

## Why its own session

It changes the harmony of a live genre, so it needs its own prediction and an ear A/B. The survey
close-out that surfaced it only filed it.

## Resolution — superseded 2026-09-21 (commit on `s/f0404-quality`)

**Superseded by #0404's span-gate item.** Measured, the route this finding wants extended is very
nearly switched off at the grain every imitative genre plans at, so extending it genre by genre
cannot deliver what the Problem section asks for.

`tools/probe_prelude_downbeat_seventh.py --draw-quality <genre> <key> <seed>` composes each seed
twice -- as it ships, and with the genre opt-in `draw_chord_quality: true` forced on -- and compares
the two harmonic grids slot by slot. On master, in the minor keys the 2026-09-15 ruling asked for
first, and in C major as a control:

| piece | slots | drawn 7th off | drawn 7th ON | slots whose chord differs |
|---|---|---|---|---|
| invention C/1000 | 76 | 0/76 | **0/76** | 7/76 0.09 |
| invention C/1001 | 77 | 0/77 | **0/77** | 0/77 0.00 |
| invention C/1003 | 72 | 0/72 | **0/72** | 2/72 0.03 |
| invention Am/1000 | 74 | 0/74 | **0/74** | 12/74 0.16 |
| invention Am/1001 | 74 | 0/74 | **0/74** | 3/74 0.04 |
| invention Am/1003 | 72 | 0/72 | **0/72** | 6/72 0.08 |
| duetto Am/1000 | 96 | 0/96 | **0/96** | 17/96 0.18 |
| duetto Am/1001 | 103 | 0/103 | **0/103** | 11/103 0.11 |
| sinfonia Am/1000 | 53 | 0/53 | 3/53 0.06 | 8/53 0.15 |
| sinfonia Am/1001 | 71 | 0/71 | 7/71 0.10 | 21/71 0.30 |

**10 sevenths in 768 slots (0.013), all ten in the sinfonia; 87 of 768 slots (0.113) change at all,
and every one of those is a triad swapped for another triad.** The invention and the duetto plan
every slot at a half note or shorter, so `MIN_SEVENTH_SPAN` (3/4) vetoes every seventh-bearing
quality before the draw; only the sinfonia has any slot long enough. The September measurement in
this finding read 5-10% on the invention; today it reads zero, and the cause is the same gate.

Against Bach, measured the same day by `tools/probe_chord_span_quality.py` over the `preludes`
slice the table is mined from: he plays a seventh in **5,279 of the 9,021 chord spans at or under a
half note (0.585)** -- the span band the invention and duetto plan in -- and **5,497 of 9,379 at or
under 3/4 (0.586)**. The route, extended, offers 0.013. So "an invention plays plain diatonic triads
on roots where Bach draws 18 chord types" stays TRUE and extending this route does not change it.

**The work is the span gate, and it lives in #0404**, whose 2026-09-21 measurement section records
it with the numbers: `MIN_SEVENTH_SPAN` is an authored cliff with no corpus support which also makes
the quality drawn depend on the METRE, contradicting the 2026-08-24 ruling quoted in
`draw_quality`'s own docstring. Until it is settled, "extend the draw genre by genre" spreads a
route that draws almost nothing.

**The 2026-09-15 operator ruling ("extend genre by genre, each as an ear A/B, the invention in a
minor key first") is not carried forward as an A/B.** Two later rulings retired that mechanism: he
judges B alone and never an A/B (2026-09-19), and Bob is the ear (2026-09-21). Bob has already read
the only pair this finding produced and picked the PLAIN side twice, naming texture faults the draw
introduced. Nothing is parked on the operator.

**Kept, not reverted:** the genre opt-in `draw_chord_quality:` (default false, refused if
non-boolean) and its wiring in `composition_model/imitative.py` stay exactly as built and off in
every shipped genre, so no genre changes. The stale `device_schedule_model` comment this finding
corrected stays corrected.
