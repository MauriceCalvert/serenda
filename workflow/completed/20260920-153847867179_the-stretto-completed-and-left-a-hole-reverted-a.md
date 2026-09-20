## 2026-09-20 (15:38) — The stretto completed and left a hole -- reverted; and Bob says the subject could not stretto anyway

Operator on the delivered duetto: *"bar 45 is a complete fail, unacceptable."* He is right. The
entry-footprint half of the #0500 work is REVERTED; the tiler (#0502) and the attestation gate
(#0500 step 1) are kept.

## What I got wrong

`_occupied_bars` rounded an entry's SPAN up into a whole number of BARS. A stretto on a 1-bar
subject at a 1/4 delay occupies 1 1/4 bars of music; it claimed 2 bars of territory; `_find_gaps`
covers `range(entry.bar, entry.bar + entry_bars)` and handed it both whole; the remaining 3/4 bar
was written by nobody. Silence.

That is the SAME error he had refused an hour earlier in its first form -- reasoning in bars. I
took "the episode must be N-bar general" and then quietly re-introduced a bar-count on the entry
side. The entry occupies a span; rounding a span to a bar-claim is the defect in different clothes.

Measured over both voices, silent windows where nothing at all sounds:

| piece | master | with the change |
|---|---|---|
| duetto C/1000 | **none** | bar 30 beat 2 -> 31, bar 45 beat 2 -> 46 (3/4 each) |
| invention C/1000 pinned | two 1/8 at bars 20, 28 (pre-existing, at cadences) | those + bar 34 beat 3 -> 35 |

Three delayed entries, three holes. Reverted; duetto C/1000 is back to master's exact surface (820
notes, 0 errors, 2 warnings, no gaps).

**I shipped it without looking for holes.** The attestation gate I had just built reports whether a
planned line SOUNDS; nothing reports whether the piece has silence in it, and I did not check by
hand either. The checker has no fault for a hole -- a bar of nothing is error-clean today.

## What the hole says the real fix is

When the follower runs past the leader's bar, **the leader must keep playing.** `_emit_stretto`
emits exactly two lines and nothing else, so when the leader finishes the texture is one voice and
when the follower finishes it is none. Bach's stretto does not stop -- the first voice continues in
free counterpoint against the second's tail. The entry owes a CONTINUATION over
`[start + span, start + delay + span)`, and only then does it genuinely fill what it claims. That is
composition (what does the leader play there?), ear-gated, not plumbing.

## And it would still not be enough

Blind Bob read the delivered duetto -- the version in which BOTH strettos sounded their full lines
-- and refused it, for a reason upstream of all of this. **#0503 filed:**

> The subject outlines a single triad for its entire length ... Stacked against itself at the
> octave, the subject can only yield thirds, sixths, tenths and octaves ... **No suspension is
> possible, because there is no dissonance to prepare.** A stretto subject needs successive notes
> that imply *different* harmonies; this one implies one.

> Two voices arpeggiating the same chord a beat apart is doubling with a delay, not counterpoint.

And the library's stretto test cannot see it: viability is a CONSONANCE reading, and a single-triad
subject is trivially consonant against a delayed copy of itself at every offset -- so it certifies
easily, at many offsets, with high quality. **The same trap as #0497's static tail, one level up:
the measure of a device's viability is maximised by the property that makes the device inaudible.**

He also independently found the two holes, the consecutive octaves at bars 2->3, and the bar-17
spike, none of which the checker faults.

Open: #0466, #0472, #0481, #0489, #0490(3), #0492, #0496, #0497, #0498, #0499, #0500, #0501, #0503.
