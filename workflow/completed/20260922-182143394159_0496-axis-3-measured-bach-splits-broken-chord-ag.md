## 2026-09-22 (18:21) — #0496 axis 3 measured: Bach splits broken-chord against a line in one episode bar in five, we do it in nine in ten -- and the dominance is an ORDER

#0496 axis 3 was recorded as blocked on W6's diatonic matcher. It was not blocked: it asks a
TEXTURE question (does one voice break the chord while the other does not?), not a quotation one,
so the semitone-exact caveat on episode_material.yaml never reached it. The committed figure-family
classifier answers it as it stands.

New instrument: tools/probe_episode_texture.py -- the corpus's own tTheme episode spans, the
committed decorated .txt set, and analysis.device.figure_shapes.classify per voice per bar. It
invents no classifier and no threshold, breaks no tie (the result is a strict..loose band), and
excludes partial bars. The DB-offset and .txt-bar coordinate systems are PROVED identical per
movement by comparing every bar's per-voice note count both ways; the refusal fired on none of the
19 movements.

BACH, inventions: 15 two-voice movements, 102 episodes, 161 two-voice episode bars. Division of
labour 27..33 of 161 = 16.8..20.5 %. Duetti 0..17 of 91 = 0.0..18.7 %.

OURS, re-verified on master 0f48e1c17: invention C/1000 52 of 58 reps (89.7 %) and 21 of its 23
episode bars (91.3 %); duetto G/1005 27 of 35 (77.1 %). Both reproduce the finding's table to the
row. About four and a half times Bach, on the same unit.

THE CONTROL IS THE RESULT NOBODY PREDICTED. Over EVERY bar of the same movements Bach reads
16.1..20.6 % -- identical to his episode figure. Division of labour is a steady one-bar-in-five
habit across his whole movement, not an episode device. Ours is episode-exclusive. And F.arpeggio
is LOWER inside his episodes than outside them (.079 against .086 of notes), in both slices.

THE DOMINANCE IS AN ORDER, not a draw, a pool or a filter. render_repetition.py:59 is
len(ctx.scoring.assignments) == 2 -- a pure texture predicate with no weight, no table and no RNG;
:166 gates on that alone; :183-190 returns on a seat, so the transform loop at :228 is unreachable
whenever the arpeggio seats. 89.7 % is a SEAT RATE, not a preference. There is no weight to lower,
no pool to widen and no downstream rejection to relax -- the three cures the finding implied are
all void, and the only seams are the gate and the carrier's position in the cascade.

Next step named, NOT built and not a budget: narrow the gate to the fault the carrier was built for
(#0314's chord_not_stated), which is fix-at-source rather than a ratio -- and it inverts the
cascade, so it needs the operator under "additive, never replacing". Before it can be judged by
measurement, one small new extraction is owed: splitting deco_context.build's three DB lines into a
build_from_rows so our own output reads through the SAME instrument as Bach's.

No composed note moved. disposition stays open -- axes 1 and 2 are untouched.
