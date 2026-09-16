## 2026-09-16 (12:11) — Prelude break plan B1b retired by ear: pedal_prelude removed from master

Operator on d:\downloads\serenda\pedal_preludes: "preludes2 were quite good. pedal_preludes are bad".
Ruling: option 1 -- remove pedal_prelude from master and move on to B3.

Reverted 9c932ab1's code entirely (genre, D.pedal.tonic, spun_pedal, held-degree walk, pedal swell
exemption, contract prefix, SELF_CARRYING_CONTRACTS, readmes, guide). Kept: finding #0415, re-anchored
on prelude itself (measured 1-3 whole-bar replays per piece on master da1806fe, bar 1 most often);
the todo residue; the B1b log; the design analysis in prelude_break_plan.md S5.3 B1 with the verdict.
The contract refusal messages and the genres readme now say the interlocked line was built and
retired. Source differs from pre-B1b master only in those strings, so prelude is unchanged.

The lesson recorded in the design doc: the A/B was confounded. Prepending three bars changed
body_bars, so the phrase plan, the spine phases and the break crests re-drew and only the last 2-4
bars of each pedal piece matched its prelude seed -- five new pieces, not preludes2 with an opening.
A future opening device must leave the body note-for-note or it cannot be heard alone.
