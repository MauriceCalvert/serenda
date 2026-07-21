## 2026-07-21 (21:11) — allgenres tool: one rendered piece per genre

New survey tool tools/allgenres.py: compose one piece of every genre preset
(data/genres/*.yaml) and deliver its audition bundle into <out>/<genre>/.

Per genre: compose ~32 bars (--bars), engrave a clean urtext PDF, render the
Werckmeister-III/415 FLAC through REAPER, then prune the .human.mid/.ly/.mxl/.rpp
intermediates so each folder holds exactly .flac/.mid/.pdf/.note/.trace. Seeds
start at --seed N (default 1000) and increment per genre in sorted order (stable
per genre, even under --only). A genre binding no ensemble renders through
--ensemble (default harpsichord; the ensemble-less genres are 2-voice). Serial
(FLAC = single-instance REAPER); resilient per genre via the pool future's
exception (L001, no try/except), writing allgenres_summary.txt.

Options: --out (default D:\Downloads\allgenres), --seed, --bars, --ensemble,
--home-key, --annotate (self-describing PDF), --no-flac (score-only), --only
(subset/testing). Modeled on tools/genresamples.py.

Validated: --only prelude --no-flac -> {.note,.mid,.pdf,.trace}; --only prelude
(full) -> exactly the five artifacts (REAPER FLAC rendered, .rpp pruned), 32 bars,
0 err. lawcheck clean.
