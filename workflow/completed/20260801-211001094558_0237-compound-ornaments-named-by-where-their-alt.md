## 2026-08-01 (21:10) — 0237 -- compound ornaments named by where their alternation begins

fix(analysis): name the compound ornament by where its alternation begins (#0237)

A trill or mordent is an ALTERNATION and the sign belongs on the note the
alternation is ON. Where the whole group alternates that is its first note, which
is the rule this pass already applied and is right for every simple ornament the
corpus holds. A compound ornament is an approach figure -- a slide, an Anschlag --
running INTO the alternation, so its main note is one the group ARRIVES at, the
first pitch sits a third or a fourth away, and the whole group was refused.

Anchoring on where the alternation BEGINS names all four measured groups and
agrees with the sources in each: 71 for the two 71/73 groups, 74 for 72->74/75,
76 for 74->76/77.

This finding rejected "anchor on the alternating pair" because the groups do not
agree about which pitch they END on. True, and the wrong question: the rule keys
on which pitch the alternation begins on, which is defined for all four and
reduces to today's answer when the approach is empty.

The other rejected candidate stays rejected. Widening the reach from a step to a
third would swallow BWV 783's 76 80 76 73, exactly as the finding warns. _REACH is
unchanged; what changed is the note it is measured FROM, and
check_a_sub_floor_arpeggio_is_still_spared is that reject fixture.

STRICTLY ADDITIVE, which is what makes it safe: the alternation is consulted only
after the first-pitch anchor has failed, so no run this pass used to collapse can
change its answer. The first cut lacked that property and immediately regressed
lone grace notes and 3-note turns into refusals -- [43], [48], [66, 64],
[67, 69, 67] all stopped collapsing. That was caught by running the pass over the
live Inventions, not by the unit tests, which is why the corpus run came before
the write-up.

THE PREDICTED COST WAS WRONG AND SAYING SO IS THE USEFUL PART. This finding
expects six parallel_perfect errors to clear. One did. R6 over the 15 Inventions
goes 10 errors to 9.

The other five were never ornament-caused. BWV 773 at 5/2, 45/2 and 49/2 are
parallel OCTAVES -- two voices moving up a semitone together, no trill involved
and no naming could make either oblique. BWV 786 at 7/4 and 14 are fifths between
structural notes. So five of the six are findings about the notes Bach wrote
rather than about the reader, and whether they are real or an artefact of reading
two ACTUATORS as two voices is a separate question for a separate finding.

Six groups remain refused over the Inventions and each is genuinely unnameable:
2- and 3-note turns with no alternation, and one 34-note group whose alternation
breaks at the end.

19 checks in ornament_collapse_test; 703 analysis + corpus checks green.

Co-Authored-By: Claude Opus 5 <noreply@anthropic.com>
