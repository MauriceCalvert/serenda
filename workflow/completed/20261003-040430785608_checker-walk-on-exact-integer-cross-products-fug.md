## 2026-10-03 (04:04) — checker walk on exact integer cross-products: fugue4 compose -31% CPU, byte-identical

Lane a, the check_piece lever (the summary session's ask, landed after lane d's FOUR_ delivery).

_sounding_index_walk was 40% of a fugue4 compose (49 of 124 s CPU, fugue4 G seed 2), nearly all of it Fraction normalisation, rich-compare dispatch and ABC isinstance checks. It now compares exact integer cross-products of the unreduced (numerator, denominator) pairs, reading each note once as its pointer reaches it. The answers are the same by construction. Predicted ~30%; measured 124 -> 85.5 s (-31%), and the walk 49 -> 11 s.

Gate: Q1 (N2,I,X,DA,CN,B,CS,SD,AA,P) 855 files identical; fugue4 hpsi Dm 1/3 and G 1/2 plus organ Dm 1/3 byte-identical; walk tests 7 pass, and the new mixed-denominator check fails under a < for <= mutation. The remaining Fraction cost is scattered (sorted keys across many modules, ~14 s) and is not pursued.

Also tonight for lane d: 9 fugue4 pieces blind-read by Bob across d4eccf34a and the freeze 965c40c0a, all refused, nothing staged. Classes reported to lane d: middle entries rotated at one pitch level, the closing stretto smeared over a held inner note, inner players colliding on unisons, and weak closes.
