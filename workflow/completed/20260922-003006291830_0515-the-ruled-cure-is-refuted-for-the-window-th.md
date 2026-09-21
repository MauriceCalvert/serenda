## 2026-09-22 (00:30) — #0515: the ruled cure is refuted for the window; the root is the root-seat lattice

Measured #0515 rather than built it, and the measurement refutes the cure the operator ruled for.

Five inventions on 9710d4de0 (C/1000, C/1002, G/1001, Am/1000, Dm/1001 -- #0518's own invention
set), 74 episode-voices, tools/probe_episode_glide_hull.py.

THE ROOT. The register DP's episode window is 40% outside the notes at width 12; the band it
BORROWS that width from is 20% outside at the same width. episode_band_seats takes the band's
width and discards its centre, re-anchoring onto tonic-root octaves 12 apart -- a window as wide
as the spacing of the rungs it may sit on. The carrying is the defect, and it came in with this
finding's own 2026-09-21 partial fix, which measured the 65% -> 35% it bought and never measured
the 20% it was already beside.

THE GLIDE AS A WIDTH -- REFUTED. The plan states a glide hull for 74 of 74 episode-voices, but its
median width is 4 against a median realised span of 14, and 28 of 74 are 2 semitones wide or less:
the two seams agree, and an episode whose endpoints agree still roams. Opened by a reach it is
indistinguishable from the arc band at matched width (18 -> 7%/5%, 20 -> 4%/5%, 24 -> 2%/2%).

THE GLIDE AS AN ANCHOR -- CONFIRMED, THEN BOUNDED. Its centre is the truest of the three (1.5
semitones from the material, against the band's 2.2 and the DP's 4.2). It cannot be spent: the
seat it picks is a rung. frame.home 40%, band-centred home 30%, GLIDE-centred home 31%, the best
candidate 23% -- the ceiling on any home, still worse than the 20% the band reaches uncarried.
The glide beats a field _episode_span already holds by ONE point on 74 rows.

NO CODE SHIPPED. The only change the measurement supports is _episode_span's home, 40% -> 30%,
and it is not byte-inert: register_driver_step._body_floor reads the solved script's window lows
over the body bars and stamps them on the retrieved final's body_floor (#0417), so moving the
episode seats moves the close. An ear spent on a partial move to a number that stays 10 points
worse than its own source is the knob the method forbids.

NOT MEASURED, AND THE GLIDE MAY STILL OWN IT: the ruling's second purpose, the octave jump at a
statement/link seam. That is a LEDGER measurement (the nine 12-semitone reach rows) and nothing
above touches it. Also recorded: the per-rep glide is NOT statable at plan time -- episode_renderer
advances cumulative_offset by what each rep's PATH realised (#0499) -- while the HULL is, because
the interpolation and the compass hold are both monotone.

#0515 stays open with a corrected root and a do-not-re-propose list. register_authority.md S3 and
episode_band_seats' docstring moved with it. lawcheck 0, validate 0, 67 targeted tests green.
