## 2026-10-09 (19:27) — Capriccio S6u: the arioso's literal returns ranked last

Capriccio S6u (docs/Tier3_Design/toccata.md S6u): the arioso's literal returns, S6t.1's cause B, which recurred on both auditions (Bob: D "repeating itself literally", Gm "rocks back and forth on two notes").

Measured: a half bar restating the one before it at the same pitch, 2-4 per seed (Bach's ariosos 0-3 in 36-44). Two mechanisms, one shape (one chord or a common tone across the bar): plan_bass took the root octave nearest its last note, so a falling sigh restarted on the same root; the top's least-motion head after the quarter appoggiatura (which ends on its head) chose the same head.

Built, the arioso's strikes only (vary_from: the arioso's first strike, after the fast section where one comes first; the approved chordal body and fast section untouched): plan_bass ranks an octave whose figure returns literally after every other (a stable sort, a preference); chordal_cost._returns prices the top's literal return one unit.

Composed (fair BEFORE = branch without S6u): within-bar returns D 3->2, Gm 4->1, C 2->0, Dm 2->0; all literal returns D 10->8, Gm 10->4, C 4->1, Dm 7->6; moves only inside the arioso; openings, fast sections, fugues byte-identical; held unchanged; errors 0. D's two left are bass figures on E with one octave in the window (a preference never refuses).

Bob: no BLOCKER in either capriccio; Gm's rocking gone from his read; both ariosos still "inert" -- the half-note accompaniment, cause C, the chord-a-beat wall (S6s open item 3, his choice). One BLOCKER each in the FUGUES (D b46/b71, Gm b60), inherited (fugues byte-identical to master), handed to the capriccio fugue session. Delivered d:/downloads/serenda/capriccio_work_{D_1010,Gm_1005}_s6u.

Also this session: S6t landed 0f931aa52 after the S4n lane fixed the approach reserve its context exposed (S6t.8, c7eb8e116).
