## 2026-09-20 (13:34) — The curated prizes are drawable, and the screen that keeps a pedal tail out of the draw

#0497's repair, built in `serenda-wt\f0497-prizes` (`s/f0497-prizes` off master `8cd49f47`), uncommitted.

## The root was not the promotion

Promotion copies a sweep's manifest verbatim, so the committed line frame was never wrong. A manifest's
`subjects:` span is the ranked body capped at `--manifest-limit` (500 of 4,095 survivors); `prizes:` is
the full grail stratum emitted whole so the cap cannot drop it. The writer's comment claimed a prize
"also appears, ranked, in `subjects:`" -- true only when the RANK floats it inside the cap. An invertible
frame groups grail-first, so every prize does; a LINE frame has no rung, so its prizes scatter and the cap
keeps 1 of 13.

So the library is the UNION of both spans, and reading `subjects:` alone was the defect. Three of the four
readers already said so in place -- `subject_dcp_layered` (operator ruling 2026-09-01, the IDENTICAL defect
fixed once in the CS2 path and never propagated: "1,716 grail subjects would never have been layered"), the
`_readme.csv` index, and the pinned-stem lookup. The blind DRAW was the last reader taking a proper subset.

## Built

`subject_dcp_spans.library_rows` (one definition, now shared by the draw, the pin and the index) and
`subject_source_tail_admits` -- the MOVING-TAIL screen, Bob's sentence read off a row: a trailing run
restriking or holding ONE pitch for >= half the subject's duration is refused from a blind pool. It cannot
be a rung: the rungs score certified CAPABILITY and a static tail makes every capability EASIER to certify,
so a higher rung draws MORE of them. 14 tests + 3 end-to-end regressions; lawcheck clean; docs corrected in
the same change (the writer's false parenthetical, `subjects/_readme.md`, `counterpoint_solver_legal_set.md`
S12, `algorithmic_fingerprints.md` W7).

Pools: line frame 272/228 -> 264/224 major/minor (union +12, screen -20); invertible 1-bar 290/210 ->
272/202; 3-voice 241/150 -> 224/142; **every 2-bar frame unchanged** (no prizes, no tails over 0.34).
Grail rows reachable on the invention's frame for the first time: 6 major / 7 minor, 5/7 after the screen.

## The result it did NOT produce

Reachability was necessary and is not sufficient. The invention ships at `intricacy: ordinary`, so the blind
seed still indexes the whole pool: C/1000 draws `subject_C_7_411` instead of `subject_C_12_334` -- both
1-bar, both {8,10,12}, both tail 0.25, neither strettoing, both 0 errors. Nothing musical was gained.

And the invention CANNOT ask for the grails it can now reach: `brief_resolver._resolve_invertible` refuses
any rung above `ordinary` on a line frame. That guard is the operator's own `invertible: false` ruling
(blind ear, 11-4), and it is a statement about what a line frame SELECTS for, not about what it holds. **The
binding constraint is the rung guard, and lifting it is W7's fork, not a repair.**

## Blind Bob, and the cost

Bob on invention C/1000: "Fit to audition -- narrowly, and on its architecture rather than its invention ...
nowhere in 37 bars do two statements of the subject sound at the same time." On the tail he confirms the
screen's premise and names its limit: the subject does not stop, but "the companion line stalls in the same
half-bar". Filed **#0498** (the screen reads one voice; the property is the PAIR's) with the measurements it
needs first. His restamping complaint is #0496 unchanged, and the engine's own entry-seat warning at bar 29
says it too -- #0466 / W5.

The duetto pays for it. It draws the invertible frame at `grail`, where the screen removes exactly one row
(`prize_C_10_07`, tail 0.625, the twin of the row Bob refused), so its pool goes 15 -> 14 and every seed
re-indexes. Seeds 1000-1004: **4 of 5 clean on master, 2 of 5 here.** No fault class is new (both crashes
are #0472's open crossing gate and #0499, filed from master's OWN seed 1004), and the same row is clean at
one seed and fails at another, so it is seed-dependent. But duetto C/1000 is no longer error-clean and by
E010 is not fit for audition until those land. Sinfonia C/1000: 0 errors, 0 warnings.

Awaiting approval to commit.
