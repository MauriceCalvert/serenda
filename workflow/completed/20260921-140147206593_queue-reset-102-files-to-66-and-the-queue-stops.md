## 2026-09-21 (14:01) — Queue reset: 102 files to 66, and the queue stops asking for work nobody can do

Take-stock (own entry) found the open-findings stock had risen on EVERY day for eight days --
9 (09-14) to 68 (09-21), never once down -- and that 68 is 5.2x the 13 open on 2026-09-03, the
day the operator said "don't file findings, we're drowning in them", and 2.3x the previous
all-time high of 29. On 2026-09-01 it was ONE. This is the mechanical half of the response.

FOUR THINGS, none of them a musical judgement.

1. cleanup.py had not run since 2026-09-16, so 34 CLOSED findings were sitting in
   workflow/findings/ and the directory read 102 where the open work was 68. Ran it: findings
   102 -> 68 files, live log entries 203 -> 44.

2. Closed two findings whose own text says they are dead, as `superseded` (terminal, no code),
   each with a ## Resolution naming what replaced it and why:
   - #0466 -> #0521. Its own verdict: "This finding's whole premise does not survive the
     measurement ... #0521 is where that work belongs." probe_hand_gap puts master inside a
     semitone of Bach at every quantile, so "steady the gap" asks for something Bach does not
     do, and the built fix (#0520) moves every quantile 2-3 semitones WIDER. It had eight
     commits of analysis and was still listed as READY medium work.
   - #0503 -> #0511. Its hypothesis was tested to destruction by its own experiment (the
     half-bar frame swept, three pieces composed, blind Bob refused all three) and every
     consequence it reached is settled in it or owned by another finding.
   Both bodies are kept verbatim in archive/ so neither is re-proposed.

3. blocked_by was set on 1 of 68 findings although several name their blocker in prose. Set
   two the findings state themselves: #0497 -> [511] ("Read #0511 before designing it"),
   #0515 -> [518] ("#0518 turned out to BE the rest of S3").

4. THE REAL ONE. `assignee` is in the schema, is parsed by findings_lib, and was read by
   NOTHING -- the same defect #0440 describes. So seven findings whose next action is the
   operator's were printed under READY, telling every session to act on work it cannot:
   #0405, #0415, #0420, #0475, #0476, #0485, #0486. Marked `assignee: operator` and todo.py
   now prints a third section, AWAITING OPERATOR. The distinction is deliberate and narrow:
   NOT "ear-gated once built" (almost every fix is that), but "nothing can start until he
   answers". Reject fixtures in tests/todo_queue_test.py pin it, including that a blocked
   finding stays BLOCKED whatever its assignee, so a finding appears in exactly one section.

PREVENTION, so it cannot lapse again. workflow/README.md states the invariant -- cleanup
moves closed findings out "so the live finding dir holds only open work" -- and nothing
checked it, which is why five days of drift went unnoticed. validate.py (what the pre-commit
hook runs) now reports a closed finding left in findings/, one message per finding, each
naming the one command that fixes all of them. Falsified on the real tree: flipping #0440 to
wontfix in place produces "#440: wontfix but still in findings/ -- run: ... cleanup.py", and
restoring it returns OK. Four unit fixtures cover the terminal dispositions and both no-op
directions.

QUEUE: 67 ready / 1 blocked  ->  56 ready / 7 awaiting operator / 3 blocked.
GATES: validate 485 valid; lawcheck --new-only and full both exit 0; 15 targeted tests pass
(todo_queue_test 6 new, validate_findings_test 4 new + 5 existing). todo.py 19 module
statements / worst function 12; validate.py 32 / 16 -- both measured directly, both well
under the M008 caps.

NOT DONE, deliberately: the canon findings (#0353, #0363, #0364, #0365) stay open and READY
because the operator's standing instruction is to leave them there, even though canons were
closed 2026-09-14 -- flagged rather than actioned. And #0516 parks itself explicitly ("nothing
downstream waits on it") with no way to say so; the schema still has no "not actionable now"
state short of a blocker or an assignee.
