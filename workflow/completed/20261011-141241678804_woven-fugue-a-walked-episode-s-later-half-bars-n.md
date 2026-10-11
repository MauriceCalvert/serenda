## 2026-10-11 (14:12) — woven fugue: a walked episode's later half bars no longer joined to the note before the walk -- capriccio_work 18/24

weave_ep_content.contents required EVERY walking half bar's figure to join the bass note before the walk -- its own
docstring says that note is read at the first half bar only, and the walk's DP joins each later half bar to the one
before it. Found measuring plan_execute phase 2 (S7.3.1): at Fm/1011's last half bar all 445 figures that survived the
other filters were refused for not joining a note five half bars back (Bb/1012: 571), the episode admitted no walk, and
the weave refused the subject (on master: a substitution walk; on the phase 2 branch: an assert). Fixed: only the first
half bar reads it. Test: check_only_the_first_walking_half_bar_joins_the_note_before_the_walk (red without the fix).
capriccio_work 24 seeds on master: 18 compose (17 before; F/1018 now does), all 0 errors; many faster (Am/1001 152 ->
87 s, G/1020 108 -> 59 s, Dm/1003 161 -> 107 s). Weave tests 635 passed. Bob, blind: F/1018 and Bm/1013 works, no
BLOCKER (FLAWs: a busy unled episode b37-44 in F/1018; murky fugue verticals and tonic-bound entries in Bm/1013).
