## 2026-08-23 (13:43) — V-opening: rooted-arrival exempts a monophonic opening (finding 0320 resolved)

Follow-up to the dominant-opening enablement, per operator ruling this session.

The E010 blocker found end-to-end (every V-opening piece fired a bar-1 unrooted_arrival)
was root-caused: check_rooted_arrivals treats the piece's first sonority as a structural
arrival requiring the lowest note to be the chord root. Bar 1 of an invention is the
subject entering ALONE (monophonic; second voice at bar 2), and a V-opening subject opens
on the dominant -- so a single note that is not the tonic root failed the rule. A single
note is not a chord and cannot be inverted.

FIX (src/checker/piece_checker_harmony.py check_rooted_arrivals): skip an arrival instant
where fewer than two voices sound. Voice-count-gated, not "a dominant bass is fine" -- once
a second voice sounds the opening is a real chord and an inverted bass still faults. Module
+ function docstrings updated; new positive fixture (monophonic V-opening exempt) and a
must-reject (two-voice dominant-bass opening still faults). 18 harmony-checker tests pass.

VERIFIED: composing dcp_C_0_01/08/12 (V-opening) no longer fires unrooted_arrival. The
residual bar-1 voice_crossing + parallel_perfect + masked_resolution are the pre-existing
#0314-family gap -- they fire on the tonic-opening baseline on the same uncurated sweep too,
so they are unrelated to opening degree and out of scope.

Finding 0320 flipped to implemented with a Resolution. Full affected-test gate: 93 pass.
Not committed -- awaiting operator approval.
