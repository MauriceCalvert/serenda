## 2026-10-07 (03:46) — FRAGEN S8.13.15: walking-bass episodes ported into the engine, landed DARK

FRAGEN S8.13.15: the approved walking-bass episode texture (two run parts over a constructed walking bass) ported
from tools/fortspinnung/walk_* into the engine -- 23 weave modules (weave_walk_*, weave_run_*), the realisation record
kept consistent (march edits/spelling rows out, EpisodeOwner rows in), 40 tests, walk_run.py rebuilt as the engine's
measurement tool. Gated by the genre's episode_idiom (the brief stands at its M008 cap; the field was unread); the trio
genres dropped their unread line.

Port equivalence: identical to the prototype on every episode of fugue4/sinfonia C 1-2 but two, both a prototype defect
the port found and fixed -- its splice deleted an entry's notes running into the episode (a stretto follower's tail,
fugue4 C 1 bar 19, C 2 bar 22). Also found: the last episode had no aim (the final close is stamped after the weave);
driver_weave.final_close now hands it to a walking plan. And (the dry run tripped the verify assert, fugue4 C 4
bar 23): the bass LEAD-IN was passed to every check as history, so its own faults were never judged; now new material
of its first half bar. R3 completed: the spelling may move no run note either.

Measured (seeds 1-6, refusal policy, no march fallback): sinfonia C 1 composed fully walked in 126 s (its 17th subject);
sinfonia C 2 none within 20 min; fugue4 C 1-3 FAILED -- the pool exhausted (2-3 of 37 subjects weave; each hits a
PLAN-EMPTY episode). Causes: the landing when both run parts land (parallels by construction), the walk laws' empty
intersection on held-chord plans, the node budget on 4-9-bar episodes. Bob (blind) refused the walked sinfonia: three
faults new to the walk (bar 20 block slide of the last episode, bar 21 dissonant landing, bar 14 doubled leading tone).

Decision (registered before the composes): the walk lands DARK -- fugue4/sinfonia carry the switch commented out; 12/12
.note byte-identical to master (fugue4, sinfonia, invention, organ_trio, trio_sonata, duetto; seeds 1-2). His question
in the report. WALKPORT_sinfonia_C_1.mid + README in d:\downloads\serenda\fragen_walk\. Runbook: stopping a compose
must stop its pool worker (ten orphans found). Design: output/fortspinnung/design_fortspinnung.md S8.13.15.
