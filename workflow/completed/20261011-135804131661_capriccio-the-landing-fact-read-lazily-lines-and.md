## 2026-10-11 (13:58) — capriccio: the landing fact read lazily, lines and bass spans memoised -- byte-identical, another 25-35% faster

capriccio_work Cm/1021 (an arioso body) spent 160 s of 170 in the chordal plan, nearly all in the landing fact's
completes(): it built every set for a fixed head to learn under which walkers one exists, re-rendered the same top
lines and walks a million times, and filtered the whole bass line at every strike (29 million Ticks additions). Now:
completes() reads each walker to its first playable set (chordal_suspend.walkers_playing); top lines, walks, options
and each strike's bass notes are memoised on the request; options moved to planner/chordal_options.py (M008). Same
results by construction; 24 --genre capriccio seeds byte-identical to master; 25-35% faster again (A/1010 46 -> 31 s);
Cm/1021's capriccio 160 s -> 66 s profiled -- that work now overruns in the fugue's search (phase 2's target).
