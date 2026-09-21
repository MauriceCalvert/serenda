## 2026-09-21 (23:29) — The stretto follower completes: #0500 built, heard and closed

The keystone. Three sessions had bounced off #0500 and it blocked #0496.

## The idea

Every previous attempt foundered on the same false choice: widen the entry's CLAIM
(and leave a bar partly silent, which the operator refused by name -- *"bar 45 is a
complete fail, unacceptable"*) or write past it (and collide with whatever owns the
next bar). Both horns assume an entry's TERRITORY and its SOUNDING TIME are one
quantity. They are not. Separating them costs one field on each side, both defaulting
to zero: `EntrySpec.overhang` (how far past its claimed bars the entry sounds) and
`EpisodeSpec.start_offset` (how far into its first bar an episode is entered).
Ownership stays in bars, so the plan's integer partition still tiles exactly and
`assert_coverage`, `_bar_owners`, `DPSpan.bars` and every annotation/mix/tracer
consumer are untouched.

## WHICH slice of the companion line is not a choice

The pair is certified double counterpoint note-against-note, so at subject offset `t`
the line proved legal against `subject[t]` is `cs1[t]`. Over the overhang the follower
sounds the subject's LAST `delay` of span -- so the leader must sound cs1's TAIL, and
the vertical heard there is one the pair already certified rather than a new one. That
is why the ruling names the companion line and why a freshly-solved free line was
refused.

## Measured

Follower **2/7 notes -> 7/7** at both delayed entries of duetto G/1005; leader 7 -> 8;
**all four L2a entry-attest warnings gone**; 0 errors throughout. Inert off the delayed
path, verified not assumed: invention C/1000 and prelude C/1000 byte-identical to
master, and 45 of duetto G/1005's 49 bars byte-identical -- the four that move are
24, 25, 46, 47.

## The ear

Blind, told nothing about strettos, Bob named the bar-45 stretto *"a real piece of
craft and it is the best thing in the file"*. Asked to name every place a voice stops
part-way through a statement it began, he named bars 14 and 34 and NEITHER delayed
entry. His refusal names bar 43, whose -14 st drop is byte-identical on master and
belongs to #0414. Fault-scoped PASS.

## The follow-on, stated because the number moved the wrong way

The lead's vault out of the low register over bars 22-26 widens **+14 -> +17 st**. The
follower is SEATED low; before this change only 2 of its 7 notes sounded there, so the
seat was barely heard. Completing the statement makes it audible for a full bar. Bob
read the cause correctly -- *"the purpose is sound... the execution is a register
dump"* -- and ranked the passage 7th where it was 4th before. The seat is NOT touched:
reaching for it to quiet a reported fault is the named hard stop, and it is #0435's
open residue. The change did not create that seat; it stopped hiding it behind a
truncation.

## Two corrections paid for in the building

- An early draft asserted the overhang below one bar, reasoning `delay` is a within-bar
  offset. **It is not** -- the octave canon imitates at a whole bar's delay, and
  `formal_planner_test` caught it. Bound removed, lesson pinned in a test.
- The first before/after diff was taken against a baseline composed BEFORE #0435
  landed, which made five unrelated bars read as this change's doing. Rebuilt on
  current master. That is the fourth reading this drain whose INSTRUMENT was wrong
  rather than its subject.

## Residue, measured rather than estimated

`grant_overhangs` withdraws the overhang where the next bar is another entry's or a
cadence's, since only an episode can be entered late. The finding estimated three of
six delayed entries are followed by another entry; measured over five pieces there
were **0 withdrawals**. Far rarer than feared. Closing it needs a symmetric
`EntrySpec.start_offset`, which cascades.

#0496 is released.
