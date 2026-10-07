## 2026-10-08 (01:36) — Walking-bass episodes by construction (S8.14): two exact DPs, no budget; Bob passes both

His request (2026-10-07): "take a step back. the algorithm is inappropriate and faulty. rethink from scratch a deterministic solution." Design S8.14 (revision B after two critique rounds; build record S8.14.10, Bob S8.14.11).

Built beside the S8.13 search (`weave_walk_fill.CONSTRUCTION` selects it; the walk stays DARK in the genres):
- pass 0: each bar's run nodes at every compass seat, and bitsets of which nodes each walk note admits (treatment, R23, the spelling witness, one mode a slot, the landing's resolutions);
- pass 1: the walk, an exact Viterbi over half bars, batched in numpy, with a three-bit state and a lower bound on the uppers' cost;
- pass 2: the uppers, an exact Viterbi over bars, every admitted node read exactly by the checker;
- both passes enumerate whole paths best-first, and the verify reads each candidate once.
There is no budget.

Dry run, twelve captures, against S8.13.20: 104/104 episodes walk (old 103). Traced costs fall from 166 to 74. Every episode takes its first walk and first upper path. Wall time 156 s.

Composes with the walk lit, each 0 errors:

| piece | old (s) | new (s) |
|---|---|---|
| fugue4 C 1 | 468 | 113 |
| sinfonia C 2 | 301 | 330 |
| fugue4 Am 1 | 61 | 74 |
| sinfonia Am 1 | 80 | 29 |

fugue4 C 1 loses no walked subject to R16 any more, so Q1 and Q2 dissolve.

Bob round 1 found two BLOCKERs, both in thinned landing bars, and both causes became hard laws:
- one mode a slot (R3): the walk's G-sharp against the lander's G natural;
- a resolution must land on a consonance.

Round 2: both pieces PASS. They are delivered to d:\downloads\serenda\walk_construction_s814\. Awaiting him: his ear, lighting the walk, and deleting the S8.13 engine.
