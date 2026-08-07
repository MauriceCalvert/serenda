## 2026-08-05 (16:04) — Conversation table measured; wiring stops on _first_parallel_free

Re-auditioned invention_schedule on the merged engine (C/1000, G/1002, Am/1004, Dm/1006; 0 errors). Bob blind: 0 of 4 fit to audition, naming the peer's mod-4 rhythm clock and the figure's mod-3 relief grid unprompted.

Measured the engine against the mined conversation table with gesture_mine's own classifiers: bass plain .167 vs Bach .014 (it IS the mod-4 quarters entry firing every fourth bar), syncope .000 vs .020, imitation degree .660 vs .708 -- plus the density gap the table cannot see, per-bar onset ratio median 2.00 vs 1.50 and bars within 1.5x .275 vs .504.

Wiring NOT landed. Two reasons, both measured: Dist.spread() is exactly periodic at divisors of 100 (w=50 -> gap 2, w=25 -> gap 4), so a bar-index draw relocates the lock-step onto the rows at 1/3 and 1/2 -- a per-row cursor is the right shape; and _first_parallel_free returns ranked[0] after proving every candidate parallels (2 hard faults on master), which any rise in peer density meets, so the confirming compose would have run on a broken floor. Stopped at the way-of-working hard stop. Working tree discarded entire, no code committed.

Campaign section 8 #10 carries the measurements, the A009 layering trap for any composer-side consumer of a gesture mine, and the order agreed with the concurrent 5.17/5.18 session: _first_parallel_free first, then ONE combined pass over the peer (density bound + mined class selector).
