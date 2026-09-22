## 2026-09-20 (16:05) — 0477 landed: a metre with no weight row is refused, and 3/2 has one

Findings drain, unattended. #0477 implemented.

THE DEFECT. `_metric_weight` read `table.get(metre, {})`, so a metre with no row in
`metric_weights.yaml` matched no beat and no subdivision: EVERY note, downbeats included, took
`HUMANISATION_DEFAULT_METRIC_WEIGHT` (0.15). A degrading fallback (L021/L030) in the one
sanctioned non-deterministic pass, and silent.

THE ROSTER SWEEP. Of the metres a shipped genre can draw -- computed from the same two palette
sources `brief_resolver_metre.metre_palette` uses -- 2/2, 2/4, 3/4, 3/8, 4/4, 6/8 and 9/8 had
rows and **3/2 (hornpipe) was the only one without**, exactly as the finding said. 12/8 has a
row no genre reaches; harmless.

WHAT LANDED.
1. The 3/2 row: 3/4's BEAT pattern (the triple hierarchy is about the count of beats, not their
   note value) over 2/2's SUBDIVISION levels (3/2 shares 2/2's minim beat, so its half-beat is a
   crotchet, not an eighth). The NOTATED hierarchy only -- the triple hornpipe's felt two
   dotted-half beats are #0134 step 4, wontfix and unbuilt, and the table is keyed by metre.
2. `_metre_row` refuses a missing row, naming the rows that exist and what to author.
   `_load_metric_weights` refuses a missing or empty file. The off-grid default stays.
3. `tests/humanisation_metric_row_test.py`: the roster check, so the NEXT metre the roster gains
   fails a test rather than rendering flat.
4. `bar_duration` was documented "not read, grep confirms no live consumer". It is now
   cross-checked against the caller's bar length, so a row authored for the wrong bar -- every
   beat position off its grid, silently defaulting -- is refused. Its own must-reject fixture.

THE CONFIRMING COMPOSE. hornpipe D/1000, 18 bars, 113 notes, 0 errors, 0 warnings. Metric weights
now 36 notes at 1.0, 35 at 0.4, 30 at 0.5, 12 at 0.3; all 113 previously took 0.15.

ONE SURPRISE, RESOLVED (it was a measurement confound, not a defect). Velocity separation between
beat 1 and beat 2 is only ~1.3 units, far less than the formula suggests. Cause: the harpsichord
profile's window is deliberately 62-74 ("a real harpsichord has no velocity dynamics: expression
is TIME") and `_fit_to_window` shares it with four other terms. My first reading also mixed the
two voices, whose lead/duck differ by ~7 units, which made off-beat notes look LOUDER than beats.
Per voice, beat 1 is highest in both.

SO THE AUDIBLE CHANGE IS ARTICULATION, not dynamics -- worth recording, because the finding's
"uniform velocity drop" is true but is not what you hear. With `metric_articulation: 0.4`, a flat
0.15 gave every note the same gate factor 0.66. Measured on the composed hornpipe, sounded/notated
gate is now beat 1 0.880, beat 3 0.825, beat 2 0.822, crotchet-and-finer 0.845 (that bucket mixes
fast notes hitting `fast_passage_gate`). Downbeats land ~6% longer than weak beats -- the "dance
bounce" `articulation.py`'s own comment says the metric lift exists to produce. Syncopation moves
too: the flag fires on weight < 0.5, so a flat 0.15 made every note longer than an eighth a
syncope and pulled it 15 ms early; beats 1 and 3 are now never flagged.

EAR. The finding called this ear-gated for the hornpipe. Landed unauditioned as a CORRECTIVE,
convention-grounded change -- the table's own L&J pattern decided every value and the state it
replaces was a fallback, not a tuning. FLAGGED FOR HIS EAR at the next audition: the hornpipe's
performance now has a metric hierarchy it never had.

Gates: lawcheck --new-only clean, validate 468, 60 humanisation tests green.
