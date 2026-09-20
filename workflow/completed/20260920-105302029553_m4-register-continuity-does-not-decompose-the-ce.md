## 2026-09-20 (10:53) — M4: register continuity does NOT decompose the cello preludes into voices

Built the assignment miner S18.5 asked for: tools/mine_cello_prelude_voices.py, writing
data/mined/cello_preludes/voices.yaml, reproducible byte for byte. Design + result: cello_prelude.md S20.
Branch s/cello-soprano, UNCOMMITTED.

THE RULE. Inside each window the struck tones are cut into k CONTIGUOUS register groups minimising each
group's squared deviation from its own mean (exact 1-D k-means, every cut enumerated -- no initialisation,
no tolerance, no iteration). Strand i is the i-th lowest. Across windows a strand is that register ORDER
and nothing else: no nearest-continuation, no reach limit, no retirement window. Only parameter is k;
every part published at k=2,3,4 with none chosen. Every reported quantity (step/leap, span, silence,
drift, weave, middle-strand chord function) is therefore unconstrained by the objective -- the shape
S18.9 demanded. Notes, windows and chords all come from the strands mine (A007, one reader).

VALIDATION. The strands mine's hand-read passages: 30 of 30 ASKED agree. Three are not asked and are
named -- two BWV 1008 windows hold fewer notes than strands, and one's "top" is HELD IN from the window
before, so it was struck and assigned there.

THE ANSWER IS NO. Against a null that keeps each window's note count, extremes, tessitura and span and
redraws only the interior:
 - band gaps never beat the null (1007 real 4,2 vs null 3,3; 1009 4,3 vs 3,4; three parts WORSE than null)
 - the strands are not bands: 1007's come out C2-B3, F#2-E4, B2-G4 -- two octaves each, overlapping
 - no strand ever rests, 0.000 everywhere, and that is forced by the rule. S18.5 named resting as the
   test of a voice; the rule cannot produce one.
Only conjunctness beats the null, and only in 1007 (leap 0.178/0.155/0.145 vs null 0.258/0.298/0.249);
1009's lowest strand is LESS conjunct than the null. So it is a property of one piece, not of the
decomposition.

A SECOND NULL HAD TO BE THROWN AWAY, and it is kept in the file as a recorded failure. A GLOBAL pitch
shuffle draws each window from the whole piece's three octaves where a real arpeggio spans one, so it
separates BETTER than Bach (1007 gaps 5,4 against the music's 4,2). It is the mirror of S18.6's first
null: that one preserved the structure it meant to test, this one relaxed a structure the test depends
on. Twice on this campaign now. A null holds everything constant except the claim.

WHAT IS REFUTED: that the surface can be labelled note by note into soprano/bass/filler by register.
S18.4's first requirement is now answered by the only rule S18.9 left open. NOT refuted: the operator's
redirection (a claim about what it sounds like), the WINDOW-grain reduction and its seventh-resolution
proof, the S18.3 rate argument, or that filler exists (417 of 1007's 654 onset groups; the middle strands
take 0.35-0.42 here) -- what is refuted is that the filler is a third VOICE rather than arpeggiation.

NEXT (S20.5): either assign by voice-leading OBLIGATION rather than position -- the resolution proofs are
already measured in register, and coverage would be the finding -- or stop looking for a third voice and
model the two window strands plus an arpeggiation whose grammar is already mined. The second is cheaper
and is what S19.6 needs anyway.

lawcheck --new-only clean, validate 456. No audition.
