## 2026-10-11 (12:33) — capriccio: head_sets and each set's playability memoised on the request -- byte-identical, 30-48% faster

A capriccio_work profile (A/1010, 170 s) spent 128 s in the chordal body's plan, 94 s of it in head_sets: the executor,
the next strike's reading (_next_plays) and the landing fact (completes) asked for the same sets again, and every set's
playability (the held-key rule, the hands over every onset, the struck-2nd and joint facts) was recomputed wherever it
recurred. Both are pure functions of the request, now memoised on it (ChordalRequest.sets, .steps). Same checkout,
before and after, 24 --genre capriccio seeds: every .note byte-identical; times 30-48% lower (A/1010 68 -> 46 s,
Am/1001 78 -> 44 s, Gm/1019 77 -> 40 s).
