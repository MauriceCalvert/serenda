---
id: 477
slug: humanisation-gives-a-metre-with-no-weight-row-a-flat-default
severity: medium
disposition: implemented
scope: humanisation.analysis_metric, data/humanisation/metric_weights.yaml
rules: [L021, L030]
blocked_by: []
---

# Humanisation gives a metre with no weight row a flat default, silently

## Problem

`humanisation.analysis_metric._metric_weight` reads `table.get(metre, {})`. A metre with no row in
`data/humanisation/metric_weights.yaml` therefore matches no beat and no subdivision, and EVERY note --
downbeats included -- takes `HUMANISATION_DEFAULT_METRIC_WEIGHT` (0.15). The performance pass then has no
metric hierarchy to lean on: flat accent, flat articulation, and a uniform velocity drop. Nothing refuses
or logs it. That is a degrading fallback (L021/L030) in the one sanctioned non-deterministic pass.

The table holds 4/4, 3/4, 2/4, 6/8, 3/8, 12/8 and 2/2 (and 9/8, added 2026-09-17 with the 9/8 prelude).
Reachable metres without a row today: **3/2** (the `hornpipe` genre's declared metre). The peer-rhythm
profile also admits 6/4, 12/16 and 9/16, which no shipped genre draws yet.

## Repro

Compose any hornpipe seed with humanisation on; every note's metric weight is 0.15. Read-only proof:
`metric_weights.yaml` has no `"3/2"` key and `data/genres/hornpipe.yaml` declares `metre: [3, 2]`.

## Impact

Every rendered hornpipe (and, until 2026-09-17, every 9/8 `prelude_arch` piece) is humanised without a
metre. Audible, not a crash; it hides behind "the performance sounds a bit flat".

## Fix sketch

1. Author the 3/2 row on the table's own Lerdahl & Jackendoff pattern (three minim beats; the beat level
   of the 3/4 row, scaled to minims), as the 9/8 row followed 12/8's.
2. Make a missing row a refusal: `_metric_weight` asserts the metre is in the table, naming the file and
   the row to author. Keep the off-grid default (a note on no named grid) -- that one is a real weight.
3. A roster check: every metre a shipped genre can draw (the resolver's palettes) has a row, so the
   next new metre fails a test, not a render. Ear-gated for the hornpipe (the performance changes).

## Resolution

All three steps of the sketch, plus a fourth the data offered for free.

**1. The 3/2 row is authored.** Three minim beats. The BEAT pattern is 3/4's (1.0 / 0.4 / 0.5) --
the triple hierarchy is about the COUNT of beats, not their note value. The SUBDIVISION levels are
2/2's (crotchet 0.3, quaver 0.15), not 3/4's (0.2 / 0.1): 3/2 shares 2/2's minim beat, so its
half-beat is a CROTCHET and its quarter-beat a QUAVER, which carry more weight than the eighth and
sixteenth a crotchet-beat metre subdivides into. This is the NOTATED hierarchy; the triple
hornpipe's felt two dotted-half beats per bar are a separate overlay (#0134 step 4, wontfix
2026-08-25, unbuilt) and are deliberately NOT encoded -- the table is keyed by metre, never by genre.

**2. A missing row is refused.** `table.get(metre, {})` is gone: `_metre_row` asserts the row
exists, names the rows that do, and says what to author. `_load_metric_weights` likewise refuses a
missing or empty file instead of returning `{}`. The off-grid default stays -- a note on no named
grid is a real weight, not a missing one.

**3. The roster check.** `tests/humanisation_metric_row_test.py` reads the metres a shipped genre
can actually DRAW, out of the same two palette sources `brief_resolver_metre.metre_palette` uses
(the figure pool intersected with the peer-rhythm profile, less `metre_exclude`; a genre without a
pool offers its declared metre). The close filter can only narrow that set, so it is the superset a
render can reach. The next metre the roster gains fails a test, not a render.

**4. `bar_duration` is load-bearing now.** It was documented as "not read; grep confirms no live
consumer". `_metre_row` cross-checks it against the caller's `bar_whole`, so a row authored for the
wrong bar length -- whose beat positions would then ALL miss their grid and read as the default --
is refused rather than absorbed. It is its own must-reject fixture.

### The measurement

The roster sweep confirms the finding exactly: of the metres a shipped genre can draw
(2/2, 2/4, 3/2, 3/4, 3/8, 4/4, 6/8, 9/8), **3/2 was the only one with no row**. (12/8 has a row no
genre can reach; harmless, and it keeps the table complete over the profiled set.)

**Confirming compose**, hornpipe D/1000, 18 bars, 113 notes, 0 errors, 0 warnings:

| metric weight | notes |
|---|---|
| 1.0 (beat 1) | 36 |
| 0.5 (beat 3) | 30 |
| 0.4 (beat 2) | 35 |
| 0.3 (crotchet half-beat) | 12 |

All 113 previously took 0.15.

**Where it is audible is ARTICULATION, not dynamics** -- worth recording, because the finding's
"uniform velocity drop" is true but is not the part you hear. The harpsichord profile's velocity
window is deliberately tight (62-74: *"a real harpsichord has no velocity dynamics: expression is
TIME"*), and `_fit_to_window` shares it with the envelope, tension, contour and voice balance, so
the metric term lands as ~1.3 velocity units between beat 1 and beat 2. The gate is where it shows.
With `metric_articulation: 0.4` (the baroque style), a flat 0.15 gave EVERY note the same factor
`1 - 0.4*0.85 = 0.66`; measured on the composed hornpipe the sounded/notated gate is now

| position | mean gate |
|---|---|
| beat 1 (w 1.0) | 0.880 |
| beat 3 (w 0.5) | 0.825 |
| beat 2 (w 0.4) | 0.822 |
| crotchet and finer (w 0.3) | 0.845 (mixed: fast notes also hit `fast_passage_gate`) |

Downbeats now land about 6% longer than weak beats -- the "dance bounce" `articulation.py`'s own
comment says the metric lift exists to produce, and which the flat default had removed. The
syncopation flag moves too: `_is_syncopation` fires on `weight < 0.5`, so a flat 0.15 made EVERY
note longer than an eighth a syncope and pulled it 15 ms early (`agogic_syncopation_ms: -15.0`);
beats 1 and 3 are now never flagged.

**Ear note.** The finding called this ear-gated for the hornpipe, and the performance does change.
It is landed unauditioned as a CORRECTIVE change (no blind A/B for corrective, corpus-grounded
work): the table's own L&J convention decided every value, and the state it replaces was a
degrading fallback, not a tuning. The hornpipe is flagged for the operator's ear at the next
audition.
