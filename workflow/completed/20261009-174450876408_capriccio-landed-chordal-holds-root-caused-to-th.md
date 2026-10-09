## 2026-10-09 (17:44) — capriccio landed; chordal holds root-caused to the fixed cell plan (a wall)

Landed s/capriccio-clean (sequence idiom deleted, two-part support deleted, occasion/slice renamed): the landing
screen held as predicted -- capriccio_fugue C/1002 and Dm/1000, capriccio_arioso_fugue Gm/1005,
capriccio_fast_arioso_fugue D/1004, master's exported tree against the branch, 48/48 .note/.mid/.human.mid/.trace
files byte-identical, checker exit 0 on all; lawcheck --new-only and validate green. ff to master e22439c9e, maurice
rebased, worktree pruned.

Then his "root-cause the chordal fallbacks" (toccata_implement.md S4k), analysis first. The capriccio's plan swept
(seeds 1000-1011 x C, Dm, G, Gm x chordal, arioso, fast_arioso; 144 plans, no compose), every strike with no passing
choice instrumented: 109 half bars held in 57 plans. The prompt's premise (Dm/1000 strike 15 died on a hard check in
_price) was wrong: in context strike 15 has NO head set. 79 holds are one mechanism: a part's half bar ends on a
dissonance, which forces the next strike's head to the one or two within a step, and the next CELL from that forced
head fails the top's filters (54) or lands on the bass's / another part's key (25). Others: 17 moved holds, REACH 6,
PRE 4, literal repeat 3.

One attempt, reverted: an exact onward test (a dissonant ending only where the part can resolve it at the next strike,
recursing). Refuted on the same 144: 237 pre-search holds (cascades, arioso C/1001 strikes 1-28) and the plain holds
MOVED earlier (Dm/1000 15 -> 11), not removed. It measures the wall: the cells are fixed before the head search
(idea_plan, S6n), and a cell sequence the top cannot chain has no exit but a hold. Recorded and abandoned (one attempt
at a structural wall); the cure -- cells chosen with the top's chain -- is his call (S6 item 7). No code change lands.

Noticed: G/1006 refuses in all three idioms in the opening's support_inner_search (BWV 910/1 at G), a refusal of
another search; recorded in S4k.
