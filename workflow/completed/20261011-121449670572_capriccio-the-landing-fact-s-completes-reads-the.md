## 2026-10-11 (12:14) — capriccio: the landing fact's completes() reads the strike alone -- capriccio_work Dm/1003's capriccio back inside 180 s

chordal_lands.completes built every set with the JOINT fact (strike_clean -> joint_lands -> head_sets at k+1), which,
memoised on every distinct ending, multiplied through the strikes: capriccio_work Dm/1003's capriccio spent most of
180 s in that recursion (stack samples). completes() asks only whether a head belongs to a set the strike can play
ALONE, so it now reads the strike alone (head_sets(joint=False)); the joint fact stays the executor's, on the set it
takes. Screens: --genre capriccio 24/24, 0 errors; capriccio_work 24 seeds, no capriccio assert, 15 compose inside
180 s with master's weave (13 before). plan_execute.md S7.3.1 records it.
