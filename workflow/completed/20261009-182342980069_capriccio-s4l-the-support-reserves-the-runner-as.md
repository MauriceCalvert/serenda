## 2026-10-09 (18:23) — capriccio S4n: the support reserves the runner as one note -- G/1006 composes

toccata_implement.md S4n. G/1006's capriccio refused in every idiom in the opening's inner-parts search (BWV 910/1
at G, strike 3). Not the cut: with BRANCH lifted all 560 sets still failed "out of reach". Every failing moment held
five pitches: F#2 | tenor | alto | the runner's floor | the runner's room. `support_inner_search.reserve` sounded the
runner TWICE (floor and room as two keys), so with the tenor in the right hand the hand held four keys, refused, where
the player holds tenor and alto and runs over them (3 keys, span 10). Fix at the source: the runner reserves ONE note,
alto + max(floor gap, room). Test with its must-reject cases (two keys; a room past the span).

Screen (master's tree against the branch, at once): Dm/1000, Gm/1005, D/1004 byte-identical; C/1002's capriccio
moved in b6-9 only (18 of 558 note lines), its fugue byte-identical; G/1006 composes whole; errors 0 on all.
C/1002 on the DEFAULT consort refuses in its fugue on master's tree as on this one (seed 2011, "no subject in the
frame's pool admits its own plan"), inherited from S4j's exposition change; on the woven consort it composes.

Bob (blind): G/1006 and C/1002 each one BLOCKER, the same kind, in the close: the top strikes a key an inner line
holds (C b27, G b21; D/1004 b34 by scan). Shown from the corpus: all three draw BWV 821's final, and Bach's own lines
strike that held D4 at 5/8 into the close; the shared seat keeps his spacing. Bach precedent overrides Bob: released.
Two attempts tried and reverted on the way, recorded in S4n: the support's held-key hit made hard (S6l.16 had already
ruled it a cost; Bob grades it a FLAW), and the close's seat rank read with one_key (the close is a SHARED seat: no
per-line choice, nothing moved).

Delivered: d:\downloads\serenda\capriccio_fugue_G_1006 (new) and capriccio_fugue_C_1002_s4l (b6-9 moved), fugue on
the woven consort.
