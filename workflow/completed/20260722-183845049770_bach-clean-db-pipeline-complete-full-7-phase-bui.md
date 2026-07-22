## 2026-07-22 (18:38) — bach_clean.db pipeline COMPLETE — full 7-phase build green + deterministic

The bach_clean.db cleaning pipeline (docs/Tier3_Design/bach_clean_spec.md) is fully
implemented on s/bach-clean-build and runs end-to-end, deterministically, green.

RESULT (bach.db 1883 pieces -> bach_clean.db): 882 pieces, 756 named (86%), 126
flagged (name NULL, review), 1,040,073 notes. Two consecutive builds byte-identical
(same pieces/notes/name-hash) -- reproducible, no RNG (A005/A008).

Phase tallies: scope deleted foreign 133 / modern-or-pad 468 / bad-tracks 333 /
no-bwv 7 / collection 1; segment split 5 whole-P&F-with-seam files (most P&F already
stored per-movement); dedup removed 64 redundant encodings across 57 clusters;
hygiene populated 882 time-signatures (0 fallback), set 859 catalogue keys, stripped
optimalquantiser, rebuilt vNote/vPiece + new vWork.

Certify HARD invariants all pass: no note outside [21,108]; every piece has a meter;
every voice label in {S,A,T,B}; no non-period instrument survived; 0 malformed names.
Spot-verified: 882/882 pieces register-monotonic (mean S>A>T>B), trackcount ==
distinct-voice-count everywhere, split movements rebased to bar 1.

Modules (gestures/tools/bach_clean/): constants, keys, classify, occasion_data,
occasions, catalogue, identity, voice, plan, dbio, views, p1_identity..p7_certify,
build. 15 falsifiable tests (each with a reject fixture) green; lawcheck clean
(L016/L019/M008/A001/A009 etc.); guard-worktree honoured.

KEY BUG FOUND+FIXED mid-build: title-count over-counted movements for files already
split per-movement (filename keeps the WORK title "Prelude and Fugue" + a "- 2.Fugue"
movement suffix) -> now scans the MOVEMENT SEGMENT (after last " - "), so a split
fugue reads [fugue] not [prelude,fugue]; fugue count 35 -> 81, balanced vs prelude.

Three earlier spec-gap rulings incorporated (title-count split oracle; extended
occasion vocab; keep-whole containers). Build targets scratch for now; NOT committed
and the main-checkout gestures/corpus/bach_clean.db NOT overwritten (awaiting operator
approval, ruling 2026-07-03). Operator points build.py --target at the real path when
ready.
