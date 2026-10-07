## 2026-10-06 (17:26) — D/37 bar 35: no Device D double over a leap (his ruling)

D/37 bar 35, his ruling 2026-10-06 ("No double over a leap"): Device D keeps a double only where its head -- the real lower-line note it doubles, in its own part -- is reached AND left by at most a step (PIECE_STEP_MAX_SEMITONES). The fourth at-source gate, episode.pseudo_third._drop_leapt, before the parallel certification. The 2026-08-24 tenth registration is unchanged.

- Measured before the build (every two-notes-at-one-onset on a part): D/37 3 doubles, all bar 35, all over a leap; duetto C and Am seeds 1000-1009 hold 12, the gate keeps 6 (C/1008 4/4, C/1001 1/3, Am/1003 1/2).
- Prediction held exactly on the one confirming compose (same checkout, master 9c1b451c7): D/37 loses A3, G3, E3 at bar 35 beats 3-4 and nothing else (787 -> 784 notes); C/1001 -2, Am/1000 -1, Am/1003 -1, Am/1009 -2, every removed note a dropped double; the other 16 duetti byte-identical; no fault line moved, 0 errors.
- Bob (D/37 AFTER, blind, alone, the standard prompt): NOT FIT on inherited faults only (the repeated-note episodes, the B-minor middle 17-23, leapt clashes 3/8/19/22/37, thinned arrivals); bar 35's left-hand tenths, named in every earlier read, are gone. Released.
- His ear: he kept the 2026-10-02 rulings version as the baseline ("Heard, keep it"). Render of the AFTER: d:\downloads\serenda\duetto_D_37_bar35\.
- Surfaced, not this change's: duetto Am/1005 carries 2 literal_repeat errors on master (bars 12-13: the `link` episode of bars 10-15 repeats one half-bar cell 4x over a changing harmony, C3 under V of E minor). His call.
- Tests: 2 new (bar 35's shape must drop all three doubles; a stepwise line keeps its doubles); duetto_devices + pseudo_third gate 38 passed; lawcheck --new-only clean.
- Docs: fingerprints_w1_form.md S4.7c (ruling, measurement, prediction), duetto_genre.md S3.3a (the fourth gate).
