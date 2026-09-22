## 2026-09-22 (18:33) — The L010 amendment's measured cost: one errored piece in twelve, and the melodic 6th has no warrant

The `v` half is on master and this is what it costs, measured rather than assumed, plus a repair
that was BUILT and REVERTED because it turned out to delete a contracted behaviour.

COST: 1 error in 12 non-dance pieces (duetto x5, invention x3, sinfonia x2, prelude x2). Only
`duetto G/1007`, which was 0 errors at `18a3d777f` and 1 at `0f48e1c17`: bar 32 beat 2.5,
`unwarranted_chromatic`, bass F#3 in the `iv (PD)` slot of A minor.

THE MECHANISM, traced end to end. Bar 32 is `Am iv` then `Am V`, and that V is new from the
amendment. Pass 1 of `spell_line` correctly raises the G to G# under the V's warrant. Pass 2 -- the
"ascending submediant" -- then sees the natural 6th stepping up into it and raises F to F# to kill
the augmented second, reading `slots[i]` for the key and NEVER ASKING WHAT THAT SLOT WARRANTS. The
F is in the `iv` slot, which warrants nothing.

AND L010's FIGURAL AMENDMENT CAN NEVER RESCUE IT. A figural chromatic must step by a SEMITONE to a
licit tone. Pass 2 exists to turn an augmented second into a WHOLE TONE. The very interval it is
built to produce is the one that disqualifies it from the only licence available. That refutes, by
construction, the cure this finding proposed three hours earlier.

BUILT AND REVERTED: gating pass 2 on its own slot's licence. It works -- G/1007 goes to 0 errors
and a twelve-piece batch is clean -- and it is not a bug fix. Pass 2 is CONTRACTED: a named
docstring clause and two dedicated tests, one of which
(`check_spell_lines_keeps_raises_when_voices_agree`) builds the V of A minor with
`raised_natural_pcs = {7}` and asserts the line spells to an F#. So the tree contracts the speller
to mint exactly what it contracts the checker to fault. Deleting a tested musical convention
unattended is not a session's call.

The repair also had its own follow-on fault, which is the hard stop that ended it: withdrawing the
6th leaves the augmented second, so `_revert_augmented_seconds` reverts the LEADING TONE too, and
`duetto G/1007` bar 24 and `prelude Bb/33` bar 16 traded the error for `cross_relation` warnings.

THAT EXPOSED SOMETHING WORTH MORE THAN THE REPAIR. `spell_lines`' false-relation suppression is
UNIT-scoped while a false relation is SLOT-scoped. Nine independent call sites, each spelling only
its own unit's voices; `pseudo_third.py:150` passes a SINGLE line, so its cross-voice suppression
is vacuous by construction. Meanwhile `piece_checker_chromatic.py:28` says "Generation prevents
these (spell_lines coordination)" -- asserting a coordination the architecture does not deliver
across units. It was masked here because the bass's unwarranted F# happened to AGREE with the
soprano's warranted one: the piece was clean by accident.

THE CURE THAT SURVIVES, and the code anticipates it. Let the minor forced-dominant slot DECLARE the
melodic 6th raised beside the 7th. `spell_line`'s own pass-1 docstring says the kept condition
exists "because a future producer that declares a raise NOT backed by a chord tone would want
exactly this behaviour". The melodic-minor 6th is that producer. Not taken: `raised_natural_pcs`
has one producer today and it derives from the CHORD, so a second channel changes what a warrant
is, and a warrant is slot-wide -- declaring the 6th licenses it for every voice, not only the
ascending one. Put to the operator as one question in #0411.

ALSO FIXED, unrelated and clean: `cell_transforms.can_subdivide` gated on the LENGTH of the source
note where the question is what the HALF is. 19 committed cells passed it and halve off
VALID_DURATIONS (eleven to 3/32, seven to 5/32, one to 9/32). `thematic_transform.can_diminish`
already solved the identical case the identical way, citing #0195 by name -- so this was #0195's
own rule never reaching the second of the two predicates that needed it. New test with four reject
fixtures; one existing test edited because it required `sub+`/`sub-` of a head ending on a dotted
quaver, i.e. it encoded the defect.
