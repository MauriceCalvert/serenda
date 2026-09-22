---
id: 526
slug: the-pile-schedules-a-stretto-one-bar-before-the-next-stamp-so-its-delay-has-nowhere-to-go
severity: high
disposition: implemented
scope: planner.entry_planner_build (the per-candidate overhang denial), planner.entry_planner_spans (the claimed-bar set), common.domain_plan.EntrySpec (the missing symmetric start_offset), development_placer (the pile's one-bar spacing)
rules: [D008, R016]
blocked_by: []
---

# The exhibition's pile schedules a delayed entry one bar before the next stamp, so its follower is cut

Id granted by the operator 2026-09-22. This is the live half of #0500, which is CLOSED and
`implemented`: that finding's ruling -- *"the first voice carries on its companion line while the
second finishes its statement past the barline"* -- IS built and works wherever there is room.
This is about there being no room, which its fix cannot reach.

## Problem

A delayed entry's follower opens `delay` in and still owes the whole subject, so the entry's
material runs `delay + subject_span` while `entry_bars` grants `ceil(subject_span / bar_length)`.
#0500 named the surplus `EntrySpec.overhang` and gave the FOLLOWING span a matching
`EpisodeSpec.start_offset` to yield with.

**It gave only the episode one.** There is no `EntrySpec.start_offset`. So when the next bar is
owned by another STAMP rather than an episode, the planner has no way to say "the next entry is
entered late", and `entry_planner_build` denies the overhang outright:

```python
overhang=(
    Fraction(0) if (bar + entry_bars) in claimed_bars
    else entry_overhang(pair=pair, delay=delay, entry_bars=entry_bars, bar_length=bl)),
```

The denial is CORRECT given that vocabulary -- granting the overhang anyway is the D008 co-onset
regression repaired at `84b38847`. The vocabulary is what is incomplete.

## The measurement

Eight duetti, `G/1000-1003` and `G/1005-1008`, composed at `ffd1fdecd` on 2026-09-22.
**Six of the eight contain a denial, and in every one the follower is cut.** All eight pieces are
error-clean, so this never reaches the checker -- it is an L2a entry-attest WARNING.

| piece | entry | follower sounds | overhang owed |
|---|---|---|---|
| G/1000 | bar 29 mirror_stretto v1 | 7 of 8 | 1/4 |
| G/1001 | bar 29 mirror_stretto v1 | 7 of 10 | 5/16 |
| **G/1002** | **bar 26 mirror_stretto v1** | **2 of 7** | **1/2** |
| G/1006 | bar 31 mirror_stretto v0 | 5 of 6 | 1/4 |
| G/1007 | bar 23 mirror_stretto v0 | 5 of 8 | 3/8 |
| G/1008 | bar 29 mirror_stretto v0 | 5 of 7 | 3/8 |
| G/1008 | bar 30 mirror_stretto v1 | 4 of 7 | 1/2 |

`G/1002` loses five notes of seven -- **the exact severity of #0500's original repro**
(`bar 23 mirror_stretto follower v0 2/7 notes`). The defect that finding is named for survives
unchanged in at least one piece of eight.

## The cause is the PILE, and it is unanimous

`todo.md` recorded this as "another stamp owns the next bar". Measured against the traces, the
stamp is always the same thing, and the population is 6 of 6:

| piece | stretto bar | cause there | next cause | kind |
|---|---|---|---|---|
| G/1000 | 29 | `pile` | 30 | `trade` |
| G/1001 | 29 | `pile` | 30 | `trade` |
| G/1002 | 26 | `pile` | 27 | `trade` |
| G/1006 | 31 | `pile` | 32 | `trade` |
| G/1007 | 23 | `pile` | 24 | `pile` |
| G/1008 | 29 | `pile` | 30 | `pile` (itself denied) -> 31 `trade` |

**Never a cadence, never the recap slot, never the exposition.** Every denial is the exhibition's
pile at the far point, which places `arrival`, `pile`, `trade` in three CONSECUTIVE bars. The
mirror stretto is always stamped on the pile bar, and the pile is by construction a run of
one-bar entries -- so a treatment whose whole point is that it needs more than its bar is placed
in the one schedule that guarantees it will not get it.

That matters for the fix: because the neighbour is always another development CAUSE, a symmetric
`EntrySpec.start_offset` reaches 100% of the measured population. A cadence or the recap could not
have been moved at all.

## Why this needed a home outside #0500

#0500 is closed and its ear release does not generalise. `duetto G/1005`, the piece blind Bob
released the fix on, is **one of only two clean pieces in the eight** (`G/1003` is the other).
The release therefore covers the case where the overhang IS granted and says nothing about the
six where it is not. Not anyone's fault -- it is the piece the finding was written on.

## Routes

1. **`EntrySpec.start_offset`** -- the symmetric field #0500 names and does not build. The next
   stamp is entered late and its material SLIDES entire (ownership untouched, as with the
   episode; only the moment of entry moves). Covers 6/6. **It cascades**: a slid entry overhangs
   further in its turn, and `G/1008`'s double pile reaches an accumulated 7/8 of a bar by bar 31,
   which displaces a subject onto the last eighth of its bar. The cascade always terminates at
   the episode after the pile, which absorbs any residue through the `start_offset` it already
   has. Whether the accumulated displacement is musically admissible is the ear's, not a
   session's -- it is what Bob must be asked.
2. **The pile leaves room** -- `development_placer` does not stamp a cause in the bar a delayed
   entry will overhang into. Spacing out the pile removes the device the pile exists to exhibit
   (the piling-up at the far point IS the dramaturgy), and it subordinates a cause placed for a
   musical reason to a mechanical one.

Do NOT re-propose widening `entry_bars`: that is the reverted 2026-09-20 attempt, and an entry
that claims a bar it does not fill leaves the remainder silent.

## Resolution

Route 1 built: `EntrySpec.start_offset`, the symmetric partner #0500 named and did not build.

**The mechanism.** `stretto_tail.slide_chain_admissible` walks forward from the entry's bar in
`entry_bars` steps, through the development's own cause bars, until it reaches a bar nothing
claims -- where the following episode absorbs the residue through the `start_offset` it has had
since #0500. It refuses the whole chain at its SOURCE if the walk meets a cadence, the recap slot
or an exposition entry, because a slid entry cannot give the time back and would have its own
material truncated instead: trading a cut stretto follower for a cut plain statement is the worse
of the two. It is bar arithmetic only, which is what lets it be answered before any entry of the
chain is built.

`entry_planner_spans` assembles `movable` (the development's causes) and `immovable` (cadences,
recap, exposition) once, up front, and carries the granted overhang forward in a `slides` dict
read one step later. `entry_overhang` gained `start_offset`, and the two terms simply add: a slid
entry SLIDES entire and is never compressed, so an undelayed entry that is slid owes back exactly
its slide. The renderers take the slid start and keep the end measured from the CLAIMED bar, so
`overhang` keeps its one definition -- time past the bars the entry owns.

**Result, the same eight duetti, same instrument.**

| | before | after |
|---|---|---|
| pieces carrying a denial | 6 of 8 | **0 of 8** |
| denials | 7 | **0** |
| worst follower | `G/1002` 2 of 7 | **whole** |
| pieces at 0 errors | 8 of 8 | 8 of 8 |
| checker warnings, total | 40 | 40 |

`G/1003` and `G/1005` -- the two pieces that never had a denial -- are **byte-identical**, which
is the inertness guarantee: the only behaviour that changed is a delayed entry whose next bar is
a development cause. `invention`, `prelude` and `sinfonia` at C/1000 all compose error-clean.

**The ear.** Blind Bob refused all three of `G/1002`, `G/1007`, `G/1008` -- and refused the two
BASELINE pieces too, for a list dominated by wholesale bar repetition, bars that tremble in place,
register plunges and a cadence that does not arrive. Every one of those is separately tracked
(#0513, #0415/#0404, and the #0414/#0417/#0435/#0515 register-authority root). The refusal is
FAULT-SCOPED and none of it is this.

What decides it is that Bob, blind and unprompted, named THIS defect in the baselines with the
attest's own numbers:

- baseline `G/1007`: *"Bar 23, beat 2.5 ... it stops dead after five notes"* -- attest,
  `bar 23 mirror_stretto follower 5/8`.
- baseline `G/1002`: *"Bar 26 is a hole. The lower voice has exactly two notes in it"* -- attest,
  `bar 26 mirror_stretto follower 2/7`.

In the AFTER reads that complaint is absent from both. The defect is audible, it was named
without being asked for, and it is gone. That is the pass, and it also settles the open question
under #0500 -- whose release came on `G/1005`, one of the only two clean pieces, and could not
have established this.

**One cost, and it is NOT this finding's.** `G/1007` gained a parallel unison at bar 23 beat 4,
which Bob named. It is the mirror stretto's own leader-against-follower vertical: the first of the
two unisons is byte-identical at master and the second exists only because the follower is no
longer cut. Revealed, not caused -- and unreachable by the seat search, since the voices coincide
in PITCH CLASS and every octave reseating gives a unison or an octave alike. The defect is in what
the certifier admitted at 3/8, which no rendering could contradict while the follower's tail never
sounded. Carried on the outstanding list in `workflow/todo.md`, not filed, and not to be laid at
#0526's door.

**Fixed in passing:** `stretto_tail.py` named `planner.entry_planner_sequence.grant_overhangs` as
the decider of this question. No such function has ever existed.
