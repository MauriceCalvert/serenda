## 2026-09-24 (00:11) — violin V1: the confirming compose -- four pieces, 0 errors, every fixed bar as predicted

The one confirming compose of V1 (`docs/Tier3_Design/violin_prelude.md` §11.10 step 6, §11.12). Each registered
pair was composed ONCE with `tools/compose.py --genre violin_prelude --home-key <K> --seed <N>`: (B, 1004), (G, 1006),
(B-flat, 1000) and (B minor, 1003). There was no recompose and no redraw. The comparison is against the prediction
file written before the compose, which was not edited.

- **Checker** (the pipeline's `check_piece`: grid, P1, spans): 0 errors and 0 warnings in all four, at 22, 29, 27
  and 24 bars (259, 343, 319 and 283 notes). The same notes read without P1 fire `literal_repeat` in G (2) and
  B minor (1) only, as predicted.
- **Frame:** each trace's five `L1 Frame` lines are the prediction's, verbatim.
- **Fixed bars:** every bar the placement fixes is §11.12's, note for note. That covers the heads and their
  returns, each pin passage on the root path the walk took, each section's first bar, the summit, the arrival's
  first bar and the last bar.
- **Root paths:** every section's root path is one of §11.11's exact census.
- **Landmarks:**
  - The apex sounds once, as the unique maximum.
  - The ranges are §11.12's.
  - D is the lowest note on the summit's slot 1, and T on the arrival's downbeat.
  - The cadence goes D to T in the bass.
- **Leaps:**
  - summit to arrival is -19 in all four;
  - arrival to return is +20, +20, +20 and +22;
  - leaps over an octave number 3, 3, 3 and 2 per piece, each below the 2,000-line mean.
- **§6.6 on the composed notes:**
  - No 4 bars share contour and roots with any of the 12 sources.
  - The only contour run of 4 or more is the predicted 5-bar M2 against 1009/1 bars 45-49, in G and in B minor.
    Its roots never agree over 4 bars.
  - The longest exact interval run is 9, below the 13 that must be reported.
- **Seen but not predicted, none of it at a landmark:**
  - The departure's free bass holds the new key's fifth in B, G and B-flat, so M1's tonic bars sound as a 6/4
    over it. In B minor it moves by step instead.
  - A repeated root writes two identical bars in a row, which happens in all four.
  - In B, the statement ends on IV, so E moves to E-sharp across the bar 6-7 seam.
- **Cello identity screen:** C, D, B-flat and Dm at seed 1000 are byte-identical.
- **Bob:** the four .note files are copied blind to `scratchpad/bob_v1/` as piece_A to piece_D.
