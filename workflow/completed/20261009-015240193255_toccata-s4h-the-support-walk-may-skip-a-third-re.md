## 2026-10-09 (01:52) — toccata S4h: the support walk may skip a third (refusals fixed); t1/t2/seq re-mined

toccata_implement.md S4h and S4h.1, on DCML S6's handoff (three toccata-read tables held for this lane).

S4h, the struck support's refusals (D/1006, G/1001, D minor/1002; Gm/1005 under the re-mined half_bar_clock): the
refused requests searched EXHAUSTIVELY (no BRANCH cut, no budget) hold no hard-legal support -- the cause is the
step-only walk: a walk of n moves reaches only heads of its parity, and each passing prefix forced the walking part
onto one pitch with no tone of the next chord a walk away. Bach's walking support part skips a third between two
tones of its chord (911/1 b5 F3-Ab3, 910/1 b22 B3-G#3), which keeps the S6f.2 ruling (beat consonance, passing-tone
treatment). Built: realizer/support_walk_skips.py (one consonant skip a slot), support_inner.walk, the ranking split
out to planner/support_inner_rank.py, support_inner_search two passes -- steps alone wherever a support can be planned
so, the skip only where it cannot (a flat one-unit cost was measured first and moved all four baseline openings, his
arioso2 among them). Confirmed: the four baselines byte-identical to master; D/1006, G/1001, D minor/1002 compose,
errors 0. Tests: tests/toccata_walk_skip_test.py.

S4h.1, t1/t2/seq re-mined on the S1-S5 corpus: t1, seq stamps only; t2's 911 (now ends in v), 913/3 and 910/1 tours
moved; toccata_body_test re-pinned. E012 four: Gm/1005 and D minor/1009 identical as predicted; D/1004 moved from its
body (45%); C/1000 moved 76% -- a surprise, understood: its body's first area is now F, and the global harmonic plan
re-plans the opening's phrase toward the new seam. Bob, blind: C/1000, D/1004, D/1006 each 0 BLOCKERS (recurring FLAW:
the inner parts never lead). Delivered: d:\downloads\serenda\toccata_arioso_fugue_C_1000_h, toccata_work_D_1004_h,
toccata_work_D_1006_h (errors 0 each).

Not taken here: bach_finals (the close engine's; DCML landed it meanwhile, 21366d7ef; the delivered works predate it). half_bar_clock: the toccata-side cause
fixed; Gm/1005 under the re-mined clock is re-tested by the DCML session with the preludes slice's chain.
