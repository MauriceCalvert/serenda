## 2026-10-09 (15:15) — Capriccio S6s: the chain's order (fast section, then the arioso) built; stopped on a slow fast section and a latent phrase-close refusal

Branch s/toccata-chain. docs/Tier3_Design/toccata.md S6s (S6r was taken by the fragment study's pointer). Read first: his "retire sequence" (S4i), so the slow section is the approved ARIOSO (S4f), not a shortened S6q body.

Study (S6s.1, toccata_seq_study / toccata_digest off canonical.db): Bach's fast non-fugal sections are SHORT (911/1 b5-11, 913/1 b7-14, 914/1 b6-13: 7-8 bars, home key, a tonic pedal, one figure developed, 0/7 and 0/8 bars restated, ending on V or a close) or CONCERTO (912, 915, 916: 50-56 bars, ritornello). 911/1 and 913/1 first movements: 33 and 32 bars.

Built: sectional idiom fast_arioso (constants, VALID_IDIOMS, legality.yaml); planner/fast_plan.py (FAST_BARS 7/8/8; one subject in four forms S I AS AI, two turns and a liquidation so no bar repeats a pairing of the three before it, exchanged or not); composition_model/sectional_fast.py (the subject: first in Bach's-count order whose half bars all play); layout (a home fast area, Layout.slow_start / arioso_start); the fast section's tonic first bar and half close (sectional_plan); the arioso and its struck entry from arioso_start; CellRow.exchanges / mirrored; suites capriccio_fast_arioso_fugue and capriccio_work chain fast_arioso (moves 1003, 1010 from arioso, 1005, 1009 from fast); tests/capriccio_fast_test.py; vocabulary.md S8. One critique round (1 FATAL: the 3-bar cycle wraps over 7-8 bars; 5 MAJOR; 4 MINOR), folded.

Composed once (output\s6s\after vs before, capriccio movement alone): D/1004, Dm/1002, Gm/1005 0 errors, +8/+8/+7 bars, one subject playing every half bar, 0 restated bars, the arioso's plan BEFORE's shifted, D and Dm openings byte-identical. STOPPED on two hard stops:
- SURPRISE: the fast section runs 1.81-2.53 onsets a beat against Bach's 4.09-5.29 and slower than the arioso on two seeds: every chosen subject had a held bass and its figure in the INNER line (the playability choice favours sparse tops). Correction: subjects whose figure is a running OUTER line (194 in the pool).
- C/1000 REFUSED in the root walk: a latent phrase_close_fit defect (a close's stated-before check skipped when the bar before the close is FIXED, not free); refuses under C/1000's content_rng even without S6s's roots. Fix at source filters only unwalkable closes.

Nothing delivered. For his word: the two fixes, then one recompose of the four.
