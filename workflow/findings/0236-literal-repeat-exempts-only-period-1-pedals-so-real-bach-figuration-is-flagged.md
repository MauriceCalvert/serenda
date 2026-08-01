---
id: 0236
slug: literal-repeat-exempts-only-period-1-pedals-so-real-bach-figuration-is-flagged
severity: medium
disposition: open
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
