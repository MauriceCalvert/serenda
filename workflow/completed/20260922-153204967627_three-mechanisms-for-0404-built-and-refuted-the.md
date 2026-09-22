## 2026-09-22 (15:32) — Three mechanisms for #0404 built and refuted; the ear names a fourth root -- the BASS

The operator ruled the chord-statement mechanism down to the anchor rotation. Built, measured, and
NOT landed. Preserved at cb8516a60. src/ is identical to master.

WHAT IT DOES. `spun_anchor_states.kept_anchors` DROPS the anchors from which the cell cannot state
its chord, never below two -- the rotation exists so consecutive statements open on different
chord tones, and trading that away would repair #0404 by reintroducing #0415.

It has to DROP, not merely order, and that cost a build to learn: `spin_bar_figure` cycles through
every anchor it is handed, so an unclean one left in the list still sounds, and `rotation_anchors`
sorts the result ascending to keep the rising broken chord, discarding any ordering. The first
version preferred without removing and changed NOTHING -- seven of eight seeds byte-identical, the
share unmoved to three decimals. I nearly reported that as "the lever is inert".

THE MEASUREMENT. Within-statement leap-bounded chord tones over six prelude seeds: 0.616 -> 0.657
against Bach's 0.943. It closes 0.041 of a 0.327 gap. It is free -- note counts identical on all
six, warnings neutral, 0 errors, no refusals -- and nowhere near enough. Why it cannot do more,
measured: 38 rotations across four pieces, and the reachable set is the three chord rungs nearest
the seat -- two clean anchors available in 23, one in 12, NONE in 3. Where no reachable anchor is
clean the off-chord statement sounds regardless, because the cell's shape puts a leap-bounded note
on a non-chord degree from every anchor it can reach.

WHY NOT LANDED. Blind Bob read the piece it moved most (Bb/4, 0.524 -> 0.762) and did NOT confirm
the target fixed: he names the chord unclear in eleven bars, which is #0404's target area exactly.
Under the fault-scoping rule that is not a pass, so the change ends. I did not land a
notes-changing change that fails its own test.

AND HE NAMES A ROOT THAT IS NONE OF THE THREE MECHANISMS: "The cause is twofold -- a static figure
with a moving bass (1, 4, 12), and, from 17 onward, no third voice and no figure." Bar 1's figure
states Bb while the BASS walks G-A-Bb, so beat 1 sounds like G minor and beat 2 is a ninth. The
figure is not failing to project ITS chord; the support voice is sounding a DIFFERENT one
underneath it. #0404's title may be wrong in the same way its premise was -- it assumes the figure
is the voice at fault. That is measurable without an ear (for each bar, does the SUPPORT voice
sound a chord tone of the slot the figure is spun over?) and nobody has measured it. It should be
the next thing done, before a fourth mechanism is proposed.

THREE MECHANISMS, ALL RECORDED SO NONE IS RE-PROPOSED: (1) screen the cell inside the feasibility
sets -- collapses variety onto the octave-snap cell Bob refused, 237245a7a; (2) screen the cell at
the draw alone -- 5 of 8 refuse on companion_admits, and octave-blind it passes vacuous cells
while rejecting a real arpeggio for 1 window of 42; (3) drop unclean anchors at the rotation --
safe, free, worth 0.041 of 0.327, cb8516a60.

METHOD. Four stops fired in this one finding and every one was worth obeying. The pattern that
kept repeating: a mechanism that improves the METRIC while the ear names a different cause. That
is #0513's lesson -- the measure is not the mechanism -- arriving for the third time this week,
and the cheapest way to have known sooner would have been to ask Bob what he HEARS as the cause
before choosing which lever to build.
