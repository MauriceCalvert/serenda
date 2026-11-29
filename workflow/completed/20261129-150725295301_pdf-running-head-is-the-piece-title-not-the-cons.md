## 2026-11-29 (15:07) — PDF running head is the piece title, not the consort

The engraved PDF's running head on pages 2 and on is the piece title, not the consort (operator 2026-11-29).

Cause: the .ly header sets instrument = the consort, and LilyPond's default oddHeaderMarkup / evenHeaderMarkup print header:instrument on every page after the first ("2 Clavichord").
Fix: ly_score_frame's \paper block defines both header markups to print header:title (LilyPond 2.24: \unless \on-first-page-of-part), the page number at the outer edge. Page 1's title block is unchanged and still names the consort beside the composer.
Checked on Gm 4513: pages 2-5 read "2 Duetto in Gm", "Duetto in Gm 3", ...; before, "2 Clavichord", "Clavichord 3".
