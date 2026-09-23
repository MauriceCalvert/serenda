## 2026-09-23 (18:40) — Prelude 15 lockstep: 8ths in 3/8 refused by ruling; peer rates stay metre-keyed (the split)

Operator heard prelude 15 (Bb, 3/8, all-8th figure) as "weird, lots of parallel rhythm": its peer, drawn from
the metre-only profile (in effect Bach's peer against 16ths), struck the figure's onsets in 15 of 29 bars.

Measured (canonical.db, figure currency = modal onset gap, common.figure_currency): against an 8th figure Bach's
peer keeps the beats, strikes the 8ths between less (3/4 .21 vs .46 pooled) and 16ths almost never; 3/8 8ths
hold exactly 100 bars, 74 from BWV 848/777/830, two averaged textures.

Rulings 2026-09-23 (operator): (1) 8ths in 3/8 REFUSED for a dialogue piece, by ruling
(data/grammars/peer_rhythm_refusals.yaml; re-ruled after 96 -> 100 on the engine's own currency rule);
(2) SPLIT: the (metre, currency)-keyed peer draw was built, but blind Bob + Chaz found 8 new clashes in
prelude 24 (spun_peer never checks a held note against figure onsets it sounds through) -- rates stay
metre-keyed, the split is mined and read by no draw; (3) a one-bar relief breath is exempt.

Built: serves_figure gate in seat_spun_cell.seats, _rederive_cell, prelude_arch draw_cell; stamp asserts;
cell_currency single authority in common/figure_currency; mine split in peer_currency_profile (pure);
refusals loader with reject fixtures; piece_currency throws on an empty feasible set naming every gate.

Confirmed by before/after compose: prelude 1,3,6,8,22,23,24 + arch 1000,1001 note-identical; prelude 4
bars 17-19 only; prelude 15, arch 1014, 1015 redrawn as 16th (lockstep 15/29->0/29, 25/36->4/36,
20/41->3/41); 0 checker errors. Seed 15 delivered to d:\downloads\serenda\p4_prelude_15_peerfix for re-hear;
Bob refuses it on engine-wide faults (homed in prelude_break_plan.md), not rhythm. 222 targeted tests.
