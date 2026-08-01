## 2026-08-01 (22:27) — 0245 -- a false relation inside one line is now suppressed, and the malformed cell is gone

fix(theory): suppress a false relation inside ONE line, not only between two (#0245)

The malformed cell is gone: 108 four-semiquaver groups across the pin repro's
spun region, 0 that fail to return to their axis. The finding reported 2 of 208,
and bar 3 -- the bar it names, the first the engine generates -- now reads
[79, 70, 69, 70] and [67, 70, 69, 70], exactly the [X, Y, Y-1, Y] neighbour shape
it says the other 206 realise.

ROOT CAUSE, and it is neither of the two candidates the finding offers. Not the
seat snapping to chord tones (snap_strong reaches only notes an eighth or longer
on a strong beat; these are sixteenths), and not a cell seated against an
incompatible chord -- the diatonic positions are exactly right, and p2, p4, p6 and
p8 of a statement are the SAME position by construction.

It is grid_harmony_spelling. spell_line spares the raise where the line falls away
by step and applies it where it does not, so two occurrences of ONE diatonic
position came out a semitone apart -- and spell_lines, whose whole job is "one
mode per slot, no simultaneous or near false relations", was skipping the line
being spelled:

    for lj, (mj, _oj) in enumerate(lines):
        if lj == li:
            continue          # <- the defect

So a false relation was suppressed between two hands and PERMITTED inside one.
That is the wrong way round: a raised and a lowered form of one degree a
semiquaver apart in the same hand is the harder clash to hear away, not the
easier one. The finding's own evaluators heard it as "a cross-relation between the
raised and lowered sixth/seventh inside one hand" -- inside one hand, which is
precisely the case the skip exempted.

Removing the skip is the whole fix. It is safe by the existing predicate rather
than by a new one: the match requires the other note to be UNRAISED, so a note
can never suppress itself, and an arpeggiated dominant is untouched because there
the leading tone appears only in its raised form and there is no natural beside it
to stand.

Predicted before running, per way_of_working: bar 3's group would return to its
axis. It does. (The prediction also guessed p3 would revert to 68; it stayed at
69, correctly -- with p4 back at 70 the interval is a semitone, not an augmented
second, so _revert_augmented_seconds rightly leaves it alone. The shape [X, Y,
Y-1, Y] the finding documents is a SEMITONE neighbour, so 69 is the right answer
and the guess was wrong about the cell, not the mechanism.)

178 spelling/harmony/grid checks and 254 prelude/spun/elaboration checks green.

NOT AUDITIONED. This moves notes wherever a line previously emitted both forms of
a degree in one slot. Bob's correctness floor is met -- no new faults, and the
R015 dissonance-left-by-leap the finding reports is gone with the raise that
caused it -- but the ear has not heard it.

Co-Authored-By: Claude Opus 5 <noreply@anthropic.com>
