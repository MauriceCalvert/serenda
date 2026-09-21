---
id: 486
slug: tempo-density-counts-per-bar-not-per-beat
severity: high
disposition: implemented
scope: planner/tempo
rules: []
blocked_by: []
---

# The tempo's density pull counts notes per BAR, so the bar LENGTH sets the speed

`planner.tempo` derives a piece's playback bpm as `term_bpm * sqrt(reference_notes_per_bar / npb)`
(`data/rhetoric/tempo_terms.yaml`, reference 6, finding #0065). `npb` is the prevailing note count per
**bar** in a simple metre. A bar is a unit of NOTATION, not of time, so the derivation cannot tell a dense
surface from a long bar -- and it slows the long bar as if it were dense.

## Repro

The same running-semiquaver surface, barred three ways. Every one of them is **four notes to the beat**:

| metre | notes/bar | notes/beat | derived bpm (Andante 84) | semiquavers/min |
|---|---|---|---|---|
| 4/4 | 16 | 4.0 | **51** | 204 |
| 3/4 | 12 | 4.0 | **59** | 236 |
| 2/4 |  8 | 4.0 | **73** | 292 |

A 2/4 prelude of semiquavers therefore plays **41% faster per note** than the identical music written in
4/4. Nothing about the music differs; only the bar line does.

## How it was found

Operator ear, 2026-09-18, on three solo cello preludes (`output/s3e_audition`, all Andante, all running
semiquavers):

- seed 1001, 3/4, derived **59** -- *"tempo is perfect"*
- seed 1002, 4/4, derived **51** -- (he named a different fault, the tessitura)
- seed 1004, 4/4, derived **51** -- *"awfully plodding ... simply because the tempo is slower"*

He identified the cause unprompted and correctly: 1002 and 1004 are the same tempo as each other and 15%
slower per note than 1001, purely because a 4/4 bar holds 16 semiquavers where a 3/4 bar holds 12.

## Root

`reference_notes_per_bar: 6` is quoted as *"an eighth-ish running line in 4/4"* -- a per-bar figure -- and
`planner.tempo` divides by the per-bar count. The intended quantity is the SURFACE DENSITY (how fast notes
go by), which is notes per unit of beat, not per bar. Counting per beat makes the three rows above
identical at 4.0 and gives them one speed, which is what the ear expects.

The compound-metre path already counts per beat, not per bar: the docstring says the counted span is *"the
bar of a simple metre, one dotted-quarter beat of a compound one"*. So the beat-based reading is already
half-implemented, and simple metres are the half that was not.

## Blast radius (why this is its own session, not a patch)

Every genre with a simple metre changes speed, and the reference value has to be re-quoted against the new
unit or every piece in the engine gets faster at once. The tempo words themselves were ear-set by the
operator (2026-09-17 for the slow end, 2026-08-19 for the alla-breve floor), so re-basing the reference
re-opens numbers his ear already fixed -- it needs his ruling and an A/B, not a code change. The
alla-breve floor interacts with it (a /2 metre is felt in half notes and is already special-cased).

## What must NOT be re-proposed

Flattening the density pull altogether. It is there on purpose and the docstring defends it: a denser
surface genuinely does take the beat slower, gently, and the sqrt damping is deliberate. The defect is the
UNIT the density is measured in, not the existence of the pull.

## Operator ruling 2026-09-21

**COUNT PER BEAT, AND ANCHOR ON 59.** Two parts.

1. The density unit is the defect: counting notes per BAR makes identical running music play up to
   40% slower purely because the bar is written longer. Count per BEAT.
2. Re-anchor the speeds on the render the operator's ear approved: seed 1001 in 3/4, derived 59 --
   *"tempo is perfect"*. Not on today's 4/4, which produced seed 1004 at 51 -- *"awfully plodding
   ... simply because the tempo is slower"*. Anchoring on today's 4/4 would slow the one render he
   called perfect, which is why it is refused.

Consequence, accepted: every 4/4 and 2/4 piece gets faster (4/4 running lines about 15%); 3/4 stays
where he liked it. No A/B -- he judges B alone.

**READY FOR CODE.** This finding carries the operator's ruling and needs no further input from him before it is merged. A code session may take it end to end.


## Bob delegation, 2026-09-21 -- and why this one still reaches the operator

Operator ruling: *"for everything that needs my ear, i delegate to bob"*. Bob is now the gate; a
clean Bob read releases a change and nothing waits on the operator.

**This finding is one of the four exceptions, and the reason is capability, not authority.** Bob
reads the `.note` -- the NOTES. He is blind to the FELT speed of a render; his own 'awfully plodding' was an audio judgement, which is where this finding's question lives, so
delegating it to him would not be a shorter route to an answer, it would be no answer at all.

So it proceeds WITHOUT blocking: build to the measurement, render, and DELIVER to
`d:\downloads\serenda\` with a one-line note of what changed and what to listen for. Do not wait
for a verdict and do not park the finding on him. He vetoes asynchronously if he disagrees, and the
finding closes on delivery.

## Resolution -- a simple metre counts per QUARTER; compound is untouched (2026-09-21)

Built to the operator's ruling, NARROWED after a measurement refuted the first reading of it.

**What landed.** `planner.tempo._counted_density` returns `(notes counted, its own reference)` for
the metre's own span. A SIMPLE metre counts per QUARTER NOTE against
`reference_notes_per_quarter: 2`; a COMPOUND /8 metre keeps its dotted-quarter beat against
`reference_notes_per_compound_beat: 6`, unchanged. Two references, because a density means nothing
apart from the span it was counted in.

| Andante, running sixteenths | before | after |
|---|---|---|
| 4/4 | 51 (*"awfully plodding"*) | **59** |
| 3/4 | 59 (*"tempo is perfect"*) | **59** |
| 2/4 | 73 | **59** |
| 2/2 | 64 | 64 (its own floor already held it) |
| 3/8, 6/8, 9/8, 12/8 | 84 | **84** |

**WHY IT IS NARROW, and this is the part that must not be re-litigated.** The ruling as first put
to the operator was "count per beat", and I recommended counting per QUARTER EVERYWHERE. Both are
REFUSED, on his own prior ear:

- Per BEAT slows every compound piece 84 -> 48 and leaves 3/8 at 84 beside 6/8 at 48 -- the same
  barline artefact one level down, since beats are not the same length either.
- Per QUARTER EVERYWHERE takes a 6/8 Andante of sixteenths to dotted-quarter **39**. He rejected
  **40** as *"half speed"* on 2026-09-17 and approved **56** as *"brisk"* on 2026-08-25. Both
  rulings were recorded in `tempo.py`'s own comments and I had not read them when I framed the
  options; he ruled narrow once they were on the table.

Compound was already fixed, by his ear, before this finding existed. The bug was only ever in the
simple metres and so is the fix.

**Falsifiable half.** Three fixtures in `tests/tempo_term_test.py`, each run against the
regression it exists for and each REJECTING it: counting per bar again; moving the simple anchor
off 59; unifying the two references (the tempting tidy-up, which would undo the September ruling).
`tests/metre_seed_test.py`'s two stale expectations (4/4 = 51, 2/4 = 73) are updated to the ruling
-- its compound assertions are untouched and still pass, which is the independent proof that this
change left compound alone.

**Gates.** 52 targeted tests (tempo, tempo_terms, metre_seed), lawcheck exit 0, validate clean.
Pipeline run and read: prelude Bb/1, 29 bars, 252 notes, 0 errors, 2 warnings.

**OWED: the ear.** This moves the playback speed of every simple-metre piece in the engine. It is
not fit to publish until heard.

### EAR-APPROVED 2026-09-21 -- the owed listen is done

Operator on both, delivered at `d:\downloads\serenda\f0486_tempo\`: **"both correct"**.

| | metre, surface | before | after |
|---|---|---|---|
| `prelude_Bb_3` | 4/4 Andante, sixteenths | 51 | **59** |
| `invention_C_1000` | 4/4 Allegro, sixteenths | 81 | **93** |

Both are the case he named -- 4/4 running sixteenths, slowed because a 4/4 bar holds more notes
than a 3/4 one. `invention_C_1000` is the same piece as published slot 004, so he judged it
against a direct memory of it at 81.

`reference_notes_per_quarter: 2` is therefore EAR-SET, not merely derived to hit 59. It joins the
tempo words themselves as a number his ear fixed: do not move it to make some other piece sit
better, the way `keyboard_bass_seat_db` was moved for one consort and silently shifted another
(#0485).

**A note for whoever renders the next tempo audition.** The first prelude drawn for this was
`Bb/1`, which came out in **3/8** -- one of the metres this change deliberately does not touch. It
would have sounded identical and demonstrated nothing. Seed 3 was substituted after reading the
brief. Asking for "a prelude" does not guarantee rendering the thing under test; check the metre
against what the change actually moves.
