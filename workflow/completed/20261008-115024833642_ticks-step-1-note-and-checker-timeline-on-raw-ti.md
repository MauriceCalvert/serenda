## 2026-10-08 (11:50) — Ticks step 1: Note and checker timeline on raw ticks, arithmetic never refuses; byte-identical; paused

Operator 2026-10-08: migrate profile-led, checker timeline first (every compose uses it), each step byte-identical by E011; then the walk's pass 0/1 (weave_ep_*). Then: pause when current work is completed.

Step 1 built in serenda-wt/ticks-migrate (branch s/ticks-migrate off master 3c57ebc4b): Note.onset/duration are Ticks with __post_init__ as the migration seam; piece_checker_timeline walks on raw .ticks ints (_position_ticks the second seam for metre's Fraction grid positions); applicator / voice_line / beat_octaves sort by TICKS_KEY; breath_report, brief_dump, mined_report accept Ticks; tempo_seconds takes the product as a Fraction.

Design change forced by the first screen: weave_rest_pass divides a cell by its piece count for a nearest-note target (a seventh of a span) and the strict rule refused it. Now ARITHMETIC NEVER REFUSES: an off-grid result is the exact Fraction, a result back on the grid a Ticks; only constructing a time off the grid (Ticks(1,7), a Note) refuses. Ticks / int count is time, Ticks / Fraction|Ticks a ratio (Fraction). definitions.md S1.1 and ticks_duration.md S2 say so.

E011 screen (patch recipe, four seeds in parallel): fugue4 C 1, sinfonia C 2, invention C 1000, duetto D 1000 -- every .note and every other output bit-identical. Gates: identity suite 891, touched-module set 571 + 282 (breath/tempo), lawcheck green, validate OK. No walk-seconds number: the walk session's in-process harness is not committed; wall clock of the parallel composes unmoved (the site was ~10% of the walk). Not committed; paused on his word. Next: step 2 theory.metre grids, step 3 weave_ep_* (ticks_duration.md S6).
