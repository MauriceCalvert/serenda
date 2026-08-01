---
id: 0236
slug: literal-repeat-exempts-only-period-1-pedals-so-real-bach-figuration-is-flagged
severity: medium
disposition: implemented
scope: src/checker/repetition.py, src/checker/repetition_scan.py
rules: [E007, D012]
blocked_by: []
---

# `literal_repeat` flags real Bach: its bariolage exemption reaches only period-1 pedals

`checker/repetition.py`'s own docstring states the exemption it intends:

> Literal per-voice loops are near-absent in real Bach; the residue is pedal points and
> **bariolage** (a single reiterated pitch, period 1) which `_MIN_PERIOD_EVENTS` exempts.

The parenthesis is where the two halves part company. Bariolage is not period 1 -- it is the
rapid alternation of a held pitch with a moving one, and Bach writes it with a period of 2 or
3. The code exempts only the period-1 pedal, so the figure the docstring names as the thing
to spare is the thing it catches.

## Repro

After the #0235 ornament collapse, four `literal_repeat` errors remain over the 15 two-part
Inventions, and all four are on-grid figuration -- quavers and semiquavers, not ornaments,
so no ornament pass can or should touch them:

```
tools/analysis/corpus_check_cli.py --catalog BWV --work-genre invention
  BWV 774 v1 bars 6-10   3-event cell x4   [57, 45, 57] @ 1/8   -- octave drum, 12 semitones
  BWV 774 v0 bars 47-51  3-event cell x4   [74, 74, 62] @ 1/8   -- octave drum
  BWV 783 v0 bars 13-14  4-event cell x5   [76, 80, 76, 73] @ 1/8  -- arpeggio figure
  BWV 783 v0 bars 14-15  4-event cell x5   [73, 76, 78, 76] @ 1/16 -- arpeggio + neighbour
```

BWV 774's two are bariolage exactly as the docstring means it: two distinct pitches an octave
apart, one reiterated against the other. BWV 783's two are arpeggiated figuration over a
static harmony.

`_HARD_OSCILLATION_MAX_DISTINCT = 2` already spares a 2-distinct-pitch cell -- but only when
it spans fewer than `_MIN_LOOP_BARS = 3` bars, and Bach's drums run five. A cell with more
than 2 distinct pitches (BWV 783's four) is caught at any span at all.

## Why it is not fixed inside #0235

An ornament pass that ate these would be over-collapsing, which is the failure mode #0235
exists to avoid: they are written ON the composed grid, and the categorical cut that makes
the ornament detector safe is precisely that ornaments are written below it. Widening the
ornament detector to reach them would destroy real material. This is a second cause and takes
a second fix (A007: one cause, one fix -- not one detector stretched over two).

## What a fix must not do

The gate's value is that it rejects the collapsing generated tails without rejecting real
Bach; the 2026-07-04 study (250 real Bach pieces vs 18 flagged generated preludes) is the
evidence for its current shape. Any relaxation ships with that study re-run, and with a
reject fixture holding a generated ostinato the relaxed gate must still catch (E007). A
change that merely raises `_MIN_LOOP_BARS` until these four go quiet is the tuning
`way_of_working.md` forbids.

## Measured 2026-08-01 -- the false-positive population is LARGER than four, and it includes BWV 999

Re-run on the rebuilt corpus. The four Invention flags reproduce exactly as filed. Widening the
sweep past the Inventions -- which this finding never did -- changes the picture materially:

```
tools/analysis/corpus_check_cli.py --catalog BWV --work-genre {invention,prelude,fugue,...}
```

| work | voice | cell | copies | bars | distinct |
|---|---|---|---|---|---|
| BWV 774 | v1 | 3-event | 4x | 6-10 | 2 |
| BWV 774 | v0 | 3-event | 4x | 47-51 | 2 |
| BWV 783 | v0 | 4-event | 5x | 12-13 | 3 |
| BWV 783 | v0 | 4-event | 5x | 13-14 | 3 |
| **BWV 999** | **v1** | **3-event** | **4x** | **3-7** | |
| **BWV 999** | **v0** | **9-event** | **4x** | **7-10** | |
| **BWV 999** | **v1** | **3-event** | **3x** | **16-19** | |
| **BWV 999** | **v1** | **3-event** | **3x** | **39-42** | |
| BWV 998/2 | v0 | 8-event | 3x | 59-60 | |
| BWV 1080/4 | | | | | |

**BWV 999 is flagged four times.** It is the archetypal broken-chord prelude -- one arpeggio
figure held while the harmony travels beneath it -- and it is exactly the piece
`prelude_fortspinnung` is written to imitate. A gate whose stated value is "it rejects the
collapsing generated tails WITHOUT rejecting real Bach" rejects the model.

### What this rules out

**Period length does not separate.** Bach's flagged cells are 3, 4, 8 and 9 events long, which
spans the whole range a generated collapse would occupy. Any rule keyed on period alone would
either keep flagging BWV 999 or stop catching anything.

**Distinct-pitch count does not separate either.** The two BWV 774 drums are 2-distinct and are
caught only because they run five bars (past `_MIN_LOOP_BARS`); BWV 783's are 3-distinct and
are caught at any span. Widening `_HARD_OSCILLATION_MAX_DISTINCT` to 3 would spare BWV 783 and
still flag BWV 999's 9-event cell, and it is a knob turned until the red goes away -- the
tuning `way_of_working.md` forbids and this finding explicitly warns against.

### The candidate the evidence actually points at, and why it is not landed here

Every real-Bach case above is ONE voice locked to a figure while the OTHER voice moves. The
module docstring records that as a deliberate choice:

> The rule is OR across voices, not AND: a single hand locked in an ostinato is audibly
> repetitive even while the other hand moves, so we warn on ANY voice that loops.

That choice is what flags BWV 999, and it is a RULING, not an oversight -- so reversing it is
the operator's call and not a repair. The measurement above is the new evidence for revisiting
it: when the ruling was made, the cost was believed to be a handful of marginal Invention
cells; it is in fact the model prelude, four times.

### What is still missing, and it is the half that cannot be faked

The finding requires any relaxation to ship with the 2026-07-04 study re-run -- 250 real Bach
pieces AGAINST the 18 generated preludes the operator flagged. The real-Bach half is done and
is above. **The generated half is not available:** those 18 pieces are not in the tree, and
without them a relaxation cannot be shown to still catch what the gate exists for. Building the
relaxation now would be asserting the one thing that has not been measured.

So the next step is concrete rather than exploratory: regenerate (or locate) a set of collapsing
preludes, run both halves, and put the OR-across-voices ruling in front of the operator with the
number attached. Disposition stays **open**; nothing was tuned.

## 2026-08-01 (later) -- the generated half WAS available, and it REFUTES the candidate

Two corrections to the section above, both of which matter more than the measurement did.

### Correction 1: the generated fixtures are in the tree

That section says the 18 flagged preludes "are not in the tree, and without them a relaxation
cannot be shown to still catch what the gate exists for". Wrong. Four of them are committed at
`tests/fixtures/repetition/reject/` -- `full_prelude_engines_C/G`, `full_prelude_suspend_C/G`
-- and `check_reject_fixtures_all_flag` runs the gate over every one. The study's generated
half was one directory away the whole time.

### Correction 2: the candidate relaxation is REFUTED, by those fixtures

The section above concludes that what every real-Bach case shares is ONE voice locked while the
other moves, and points at the OR-across-voices ruling as the thing to revisit. That was built
and measured:

* over real Bach it works -- **all four Invention flags and all four BWV 999 flags clear**,
  with a `_MIN_LOOP_BARS` overlap floor so two consecutive figures meeting at one bar do not
  read as both hands locked;
* over the generated rejects it is a **disaster**: all four fixtures drop to **ZERO warnings**.

So the generated collapses are one-voice-locked too. "One voice locked while the other moves"
is TRUE of every real-Bach case and equally true of the pieces the gate exists to catch, which
makes it a description rather than a discriminator. Reverted; the OR ruling stands, and it
stands on evidence now rather than on precedent.

### What this leaves

The finding is still real -- the gate flags BWV 774, 783, 998/2, 1080/4 and BWV 999 four times,
and BWV 999 is the model `prelude_fortspinnung` imitates. What is now known is that three
candidate discriminators are dead, each for a measured reason:

| candidate | verdict |
|---|---|
| period length | Bach's flagged cells run 3, 4, 8 and 9 events -- the whole range a collapse occupies |
| distinct-pitch count | widening to 3 spares BWV 783 and still flags BWV 999's 9-event cell |
| **is the other voice moving** | **refuted: the generated rejects are one-voice-locked too** |

Whatever separates them is not in the loop's own shape, nor in the other voice's activity. The
next candidate has to come from somewhere else -- the most likely being HARMONIC: BWV 999's
bass holds a figure while the harmony beneath it travels, and a collapsing tail repeats over
static harmony. The gate's docstring rejects harmonic monotony as a SOLE criterion ("Bach's own
preludes score equal or worse"), which is not the same claim as rejecting it as a secondary one
applied only to an already-flagged loop. That is the measurement to run next, and it is now
cheap: both halves of the study are in the tree.

Disposition stays **open**. Nothing was tuned, and one plausible answer is now closed off with a
number attached rather than left for the next person to re-derive.

## 2026-08-01 (final) -- FIVE candidates measured, all dead, and the framing is probably wrong

With both halves of the study in hand, every structural discriminator that suggests itself was
measured against the 8 real-Bach flags AND the 4 generated rejects. All of them fail, and the
pattern in HOW they fail is the useful part.

| candidate | real Bach | generated rejects | verdict |
|---|---|---|---|
| period in EVENTS | 3, 4, 8, 9 | 14 (all four) | separates *on this sample* -- but it is a threshold fitted to four pieces |
| period in BARS | sub-bar | **0.88 bars** | dead: both are sub-bar cells, the generated ones just use finer values |
| distinct pitches in the cell | 2-3 | -- | dead: widening to 3 spares BWV 783 and still flags BWV 999's 9-event cell |
| is the OTHER voice also looping | one voice locked | **one voice locked** | REFUTED -- the relaxation takes all four rejects to zero warnings |
| does the harmony TRAVEL beneath | yes | **yes** (3/4 and 3/3 distinct pc-sets per bar) | dead: the generated collapses modulate under their loop too |

**On every structural measure tried, a collapsing generated tail and a real Bach held figure
are the same shape.** The difference the ear hears is not in the loop, not in its length, not
in its pitch content, and not in what the other voice is doing.

### Which suggests the finding is aimed at the wrong thing

This gate is a PRE-AUDITION gate on GENERATED output -- that is what it was calibrated for and
what the reject fixtures measure. It meets real Bach only when `corpus_check_cli` runs the
whole checker over the corpus, which is an ANALYSIS use it was never tuned for.

So "the gate flags real Bach" may not be a defect in the rule at all. On generated output it
does its job: all four reject fixtures flag, all four pass fixtures are clean. On the corpus it
reports a real property of the music -- BWV 999 *does* hold one figure for five bars -- and
calling that an `error` in an analysis report is a reporting decision, not a detection one.

The next move is therefore a question about SEVERITY and AUDIENCE rather than another
discriminator: should `corpus_check_cli` report `literal_repeat` over real Bach as an error at
all, when the property it names is one the repertoire genuinely has? That is cheap to change
and needs no new rule -- and it is the operator's call, because it decides what an analysis
report means.

Disposition stays **open**. Five candidates are now closed off with measurements attached, so
the next person starts from evidence rather than from the same five ideas.

## Resolution -- a SEVERITY fix at the reporting boundary, not a sixth discriminator

`literal_repeat` now reports as a **warning** on rung R6 (`analysis.proof.corpus_check`), not
as an error. Measured after the change:

```
inventions   errors 9 -> 5    literal_repeat:warning 4   (was error 4)
preludes     errors 7 -> 5    literal_repeat:warning 5   (was error 5)
```

The finding stays VISIBLE -- every flag is still reported, still names its bars and its cell --
and stops being counted as a fault in Bach's music.

### Why this rather than a rule change

Because the rule cannot be narrowed into agreement, and that is now measured rather than
supposed. Five structural discriminators were tried against the real-Bach flags AND the four
committed generated rejects together:

| candidate | real Bach | generated rejects | verdict |
|---|---|---|---|
| period in bars | sub-bar | **0.88 bars** | dead -- both sub-bar |
| distinct pitches | 2-3 | -- | dead -- widening spares BWV 783, still flags BWV 999 |
| other voice also looping | one locked | **one locked** | REFUTED -- takes all four rejects to zero |
| harmony travels beneath | yes | **yes** (3/4 pc-sets) | dead -- the collapses modulate too |
| period in events | 3, 4, 8, 9 | 14 | separates, but is a threshold fitted to four pieces |

On every structural measure a collapsing generated tail and a held Bach figure are the SAME
SHAPE. So the difference is not in the loop, and a sixth attempt at describing the loop better
was not the answer.

### The precedent is in the same file

Rung R6 already downgrades `unprepared_dissonance` for exactly this reason, and says so in its
own docstring: D012's severity has no cadence windows here, so a rule scoped to cadence spans
cannot report as an error over material that carries none. `literal_repeat` is the same
species -- a gate calibrated on 18 collapsing generated preludes, reporting over repertoire it
was never tuned against -- and D012 is the law that already sanctions context-dependent
severity.

### The gate itself is UNCHANGED, and that is the point

All four generated reject fixtures still flag, all four pass fixtures are still clean, and the
piece checker still raises `literal_repeat` as an ERROR on composed output, which is the
operator's 3-in-a-row ruling and is untouched. 36 repetition/checker/proof checks green.

What changed is one thing: when the ANALYSIS harness runs the engine's checker over Bach, a
property Bach's music genuinely has is reported as a warning rather than an error. BWV 999
really does hold one figure for five bars.

### What is deliberately NOT claimed

That the underlying question is settled. If the operator wants the gate itself to spare this
shape on generated output too, that needs a discriminator, and five are now closed off with
measurements attached so the next attempt starts from evidence. This resolution says only that
Bach's music is not a defect list.
