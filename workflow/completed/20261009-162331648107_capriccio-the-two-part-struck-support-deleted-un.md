## 2026-10-09 (16:23) — Capriccio: the two-part struck support deleted -- unreachable once every body carries inner parts; every note unchanged

His answer to the cleanup's questions, 2026-10-09: "Delete the two-part support".

Every sectional body asserts inner parts (`sectional_chordal._homes`) before any support renders, so the two-part
struck support -- a lone bass whose candidate chord members the render certified against a runner it planned over
them (toccata.md S4, S6c.3, S6d.3) -- was reachable by no piece once the sequence body went. Deleted with what only it
read: `realize_support`'s two-part branch and `certify`; `support_runner`'s runner planner and `parallel_perfect`
(only `runner_onsets` stays); `support_paths`' `candidates`, `path_ok`, `last_run`; `support_plan`'s chord members
(`member_options`, `chord_members`, the `with_members`, `reach` and `max_simultaneous` arguments);
`Strike.members` and `BassWindow.reach`. `realize_support` now refuses a support span without inner parts
(`sectional_sections_test`, must-reject). The witness rows' strike and chord sizes (`struck_per_bar`,
`struck_sizes`) stay in `t1.yaml` as mined, now unread.

`capriccio_support_test` keeps the bass plan and the runner value (new: each bass its slot's root nearest the one
before, a span that lands nowhere, a bass outside its window refused); its member and certification checks went.

Screen: the same four works as the cleanup's, every `.note`, `.mid`, `.human.mid` and `.trace` byte-identical (52 of
52). Tests: the support, inner, walk-skip, chordal, arioso, body and sectional tests, 114 passed.
