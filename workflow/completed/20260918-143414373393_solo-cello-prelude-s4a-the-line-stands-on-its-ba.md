## 2026-09-18 (14:34) — Solo cello prelude S4a: the line stands on its bass

S4a of the cello-prelude build (docs/Tier3_Design/cello_prelude.md S8.14, S8.15): the line itself. One
tile per figure window of the drawn model's own figure -- 1007's half bar, 1009's beat -- drawn as a
chain and carried on `FormalPlan.line`, so the render only spells and emits it. `solo_line_body`'s S1
skeleton figure is gone.

The move (exact repeat / re-fit / new shape) comes from the model's own counts by harmonic context and
bar position; the seating from the family's seam sizes; the chain as a whole from a backward pass, the
same exact conditioned sampling the walk and the bass already use.

FOUR THINGS THE MEASUREMENT SETTLED, each of which killed the obvious reading of S8.14:

1. Silence is the SHADOW of a struck multi-stop chord -- 21 of 21 silent tiles across all three
   preludes sit in a bar whose first tile is one, held. S4a writes no multi-stops, so it draws no
   silent template; the one pool that then empties is 1007's close inside the bar, and the one rest
   S4a writes is therefore the one Bach wrote, where he wrote it.
2. The per-context seam histogram is too sparse to be a filter (344 / 34 / 127 seams over 30 / 19 / 21
   sizes) and refutes itself on the first piece: 1007 in C bar 6 offers one seam, a rising minor third,
   which the family makes 11 times under one root but never rising when the bass moves. The three rows
   summed are the family's whole seam census, and that is what weighs a seating.
3. A tile STANDS ON its bar's bass. Read as "any octave, the seam picks one", the line walks up to its
   ceiling by bar 2 and only 12 of 42 bars ever sound the bass the plan drew them. Seated on the anchor
   -- and, at a bar line, drawn from the templates whose lowest note takes the anchor's own class --
   the bass is struck in 41 of 42 bars and the opening IS 1007's, transposed.
4. A seam is a JOIN, so a tile is constrained at both ends. Drawn greedily, 1007 in C composed on 4
   seeds of 20 and 1009 in F on 1 of 20; with the backward pass, both compose on every seed but four,
   which are rejected outright (L030) because their two anchors are further apart than any tile of the
   bar can bridge.

Bach's SAME-ROOT re-fit is not built: his keeps the shape id while each slot's chord-tone status
changes, which S8.14's rule does not describe and nothing measures yet. It is the largest gap in the
texture and S4b's first measurement.

GATE. 37 targeted checks over 200 draws per model, 161 neighbouring tests, lawcheck and validate clean.
Confirming composes in C: seed 1000 (the 1007 model) 42 bars, 656 notes, 0 errors, 0 warnings; seed
1001 (the 1009 model) 88 bars, 982 notes, 4 errors, every one `literal_repeat` -- the beat repeated
three times inside a 3/4 bar that section 2.13 measured on Bach's own 1009 in seven bars, so S5 lands
before S4's error-clean gate is judged on that model.

BOB, on seed 1000: it reads as a cello prelude, and the dominant block's pedal alternation falls out of
seating every tile on the held bass rather than being programmed. Four faults, none in S4a's scope: a
foreign colour where the template carries a seventh the triad grid does not (S4c); no register arc, so
the apex at C5 is never reached (S4b); a one-note tile repeated (the `literal_repeat` class, S5); and
the whole piece an octave low because S3d drew C2 rather than C3 for the opening pedal -- its octave
was never gated, and S4a has made it audible.

Owed: S4b, S4c, the run into 1009's closing pedal, S3c, S5, S6.
