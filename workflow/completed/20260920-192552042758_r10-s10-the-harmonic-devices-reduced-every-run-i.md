## 2026-09-20 (19:25) — R10 S10: the harmonic devices reduced -- every run in the family turns on a falling fifth

Operator: "do the device reduction." Done. tools/mine_cello_prelude_devices.py reduces chains.yaml to
data/mined/cello_preludes/devices.yaml, promoted to data/grammars/cello_prelude/devices.yaml.

WHY IT WAS NEEDED, and it was found by trying to wire S9 rather than by planning. ModelPlan.devices
carries the drawn piece's period-2 runs AT THAT PIECE'S OWN BAR NUMBERS, so an archetype realised at other
bars has nothing to put there, and S6.4 had already recorded that nothing piece-free supplies them. I
composed one piece on the current path to answer "let me hear one" and it came back warned for NINE
DISTINCT PITCH CLASSES IN FORTY-TWO BARS -- on a path that still HAS its devices. Dropping them was the
most likely way to make that worse, so I stopped and told him rather than wiring a hobbled piece.

TWO OBJECTS SHARE THE WORD "SEQUENCE" AND I NEARLY CONFLATED THEM. S9's archetypes split on MELODIC
sequences -- a multi-bar melodic pattern arc.yaml names a phase by. A DEVICE is a HARMONIC period-2 run:
two root-motion classes alternating. BWV 1009 writes four of the first and six of the second, and its runs
fall in every phase type INCLUDING THE OPENING. The disagreeing counts are the evidence that they are
different objects.

THE LAW: 10 of 10 runs across the hand-read preludes contain a falling fifth, and it is the FIRST of the
two links in 8. So the spine is fixed, not drawn, and only its partner varies -- rising_step 5,
falling_third 2, falling_step 2, rising_fifth 1. Four partners over ten runs: an enumeration, same
discipline as S9's phase-length pools.

THE ARCHETYPES SEPARATE AGAIN, INDEPENDENTLY. spun: 4 runs, one per 26.25 bars, covering 0.219 of the
piece. sequential: 6 runs, one per 14.667 bars, covering 0.511 -- HALF the piece is a sequence. S9 split
them on melodic sequences and they separate again on harmonic density without being asked to, which is the
strongest corroboration the two-archetype split has had. And A RUN IS ABOUT ONE PHASE LONG in both (spun
5-6 against a 5.25-bar phase, sequential 6-10 against 8.8), which is why dropping devices would have left
every phase with nothing moving inside it.

THIN WHERE IT IS THIN: `sequential` rests on ONE prelude. chains.yaml is built on the hand-read root grid
covering 1007, 1008, 1009 alone; 1010 attests the archetype's SHAPE but not its devices. THE SAME LIMIT
BLOCKS S4's `tie` -- two separate rules now wait on the same three missing root grids, which makes
hand-reading 1010/1011/1012 one piece of work that unblocks both. Worth putting to him.

Also delivered this session: cello_prelude C seed 1002, 0 errors 0 warnings, 42 bars, rendered through
cello_solo and sent (d:\downloads\serenda\cello_archetype). That is the CURRENT path, not the archetype --
a reference point, and he was told so plainly.

Gates: R7 promotion + piece-free valve, 96 passed / 8 skipped; lawcheck --new-only clean; validate 456.
NOT WIRED still -- S10 exists so S9 CAN be wired, and that is the next instruction.
