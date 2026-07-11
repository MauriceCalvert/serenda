## 2026-07-11 (16:02) — rameau_moto pick-1 + pedal_leap bass idiom (ear-approved)

Built Rameau opening pick 1 (docs/Tier3_Design/rameau_clavecin_analysis) as genre
data/genres/rameau_moto.yaml -- the carrier-swap perpetuum mobile in A minor, on the
fortspinnung tower. The pure-data pick was byte-identical to fortspinnung@Am, so on
operator steer ("invest in the bass idiom") added a GATED tower idiom bass_idiom:
pedal_leap: the carrier-swap-tied Rameau bass -- a held PEDAL while the RH carries, a
wide-LEAP arpeggio when the LH takes the figure. Corpus-grounded in L'Egyptienne (9479)
and the Gigue en rondeau (9483).

Mechanism (no slot-rider surgery, no lifting the dialogue-classic rule): a leaping head
ridden through ride_figure's leap_reach. Threaded like figure_trading -- bass_idiom on
ResolvedBrief <- genre YAML <- brief_resolver; plan_tower -> plan_full_prelude builds
TowerPlan.leap_head; dialogue rides it when the low voice carries + forces follower=held
(the pedal). Default "none" => byte-identical for every existing genre.

VERIFY: fortspinnung@Am seeds 13/42 0-diff vs the pre-change baseline (independently);
rameau_moto timing byte-identical (only pitches move); falsifiable test
tests/fortspinnung_pedal_leap_test.py (leap span 24>octave vs stepwise control 9;
guard-both-ways); 54 fortspinnung + 45 resolver tests pass; lawcheck clean.

BOB (perceptual): the bass gains a two-state life -- a held pedal under the running RH
(bars 3-4, 7-8), a wide octave-plus arpeggio sweep when the LH carries (bars 5-6, 18) --
the echange-de-mains the walking bass lacked; a real gain over plain fortspinnung@Am.
Ear-approved on seeds 13/42/3331 (harpsichord4, Werckmeister/415). On leap bars the top
holds (operator chose this over a light answer). Character comes and goes with the form's
dialogue legs; #0141 parallels untouched.
CHAZ (architectural): gated opt-in, byte-identical off; reuses the existing rider (A007),
determinism intact (A005), threading mirrors figure_trading; falsifiable test ships.
#0152 planner-convergence interaction is a parked future consideration.
