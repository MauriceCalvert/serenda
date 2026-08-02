## 2026-08-02 (19:19) — Check 3 cannot choose a metre -- #0263's gate corrected, and the tool built for it thrown away

A relayed operator instruction asked for three things. Two were already done and the
third turned into a negative result worth more than the tool it killed.

## What was already done

#0252, #0253, #0254 and #0261 are `disposition: implemented` with a `## Resolution`
each, on master at `fda26513`. The relay was reading a pre-close-out state -- it cites
`fa3f91db`, which is this branch's own merge commit BEFORE it was amended, now dangling.
No action.

The relay's observation about `validate.py` is right and worth keeping: it rejects an
`implemented` finding with no Resolution, and never an implemented FIX whose finding is
still open. Nothing catches that direction.

## What was actionable in it

Two corrections to #0252's Resolution, both fair:

* it attributed rule 2 to `c1cdcbe8` (identity-before-quality). Rule 2 and #0261 both
  landed in `abe3df7a` -- verified by `git log -S`. Corrected, and the ordering
  constraint recorded as SATISFIED rather than skipped: both in one commit, so the
  window never opened.
* it did not record that `is_work_container` matches the `-and-` CONNECTIVE rather than
  enumerating. That matters because the ruling explicitly weighed and ACCEPTED a
  denylist-staleness risk, and the structural match retires the half of it that carried
  the risk -- the enumeration would already have been short, since `tWork.genre` holds
  nine compound genres and #0261 listed seven.

## #0263 -- attempted, and the attempt is the finding

The rebuild is spent, so folding #0263 into Stage 0 was no longer possible; what WAS
possible was deriving the 27 missing metres from the notes, which #0263's check 3
appears to license: *"under a WRONG bar length the signatures misalign and recurrence
collapses. Check 3 is the gate."*

**It does not work, and I threw the tool away.** Measured over all 27 unbarred movements
of BWV 806-811 + 1025 with `piece_recurrence.recalls` unmodified:

* as a SEARCH it returns the shortest admissible bar in 14 of 27, and the answers are
  wrong in a way this repertoire makes obvious -- five allemandes came out 3/8 or 2/4,
  courantes at 160-192 bars;
* a per-bar RATE does not rescue it: on BWV 806/8 the literal-match rate climbs
  0.047 -> 0.812 -> 2.932 as the bar goes 1.5 -> 1.0 -> 0.5;
* nor does comparing against the NEIGHBOURING bar lengths, which was the second attempt:
  BWV 806/2's Allemande passes under 4/4 (36 pairs against 16 at twice the bar) AND under
  2/4 (96 against 36).

The mechanism is that a bar's signature is `(slot, semitones from the bar's first note)`,
so a shorter bar carries a SHORTER signature, which is less constraining and matches more
easily. The count is confounded with the bar length: it ranks candidates by how permissive
their signatures are, not by how well they fit the music.

So check 3 is a valid REFUTATION (no literal pair at all means recurrence really has
collapsed) and cannot choose between a metre and its half or double -- which is the
commonest way a metre is wrong. #0263 carries the correction with the numbers.

**No tool shipped, deliberately.** A checker that passes both 4/4 and 2/4 for the same
allemande is worse than none: it would launder a guess as a verification. The 27 metres
need a score, or someone who can read one.

## The stop

This was a surprising result and the way of working says a surprise is a full stop. It
was: the tool is deleted rather than tuned, and what is committed is the diagnosis.
