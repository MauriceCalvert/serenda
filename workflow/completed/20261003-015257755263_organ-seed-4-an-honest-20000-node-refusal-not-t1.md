## 2026-10-03 (01:52) — organ seed 4: an honest 20000-node refusal, not T1d.2h; gate context read once (13% CPU, byte-identical)

Lane a, organ trio C seed 4 (25+ min against 2 min for seeds 1-3, 5, 6). Master 7b70e1ac6.

ROOT CAUSE, measured: an HONEST node-budget refusal, not a T1d.2h regression. Seed 4's second pool subject has an itinerary that dies at the bar-14 fixed entry: 108 candidates, 60 faulting on their own, the rest at the seam (masked resolution at 13.875) against one bar-13 march that 30 of 32 earlier paths re-derive. The search spends all 20000 nodes (1721 s, ~86 ms/node) and then substitutes the subject, so the final piece is unchanged. Evidence: pairs-only fusion (T1d.2h undone) is node-for-node identical to every-pair fusion; the commit before T1d.2h is equally slow; before 9a2167eba it took 956 s with the same budget exhaustion, because that commit's ADDS gate doubled the per-node work. No fault is attributed to the wrong block: the seam faults are the block's own leap.

STRUCTURAL WALL (one attempt, recorded, not pursued): no sound prune exists. Every gate verdict reads the whole 6-bar window (literal repeat reaches 4 bars), and the arriving prefixes differ inside it, so neither a nogood memo nor backjumping can skip the re-enumeration. Reaching ~2 min would need a different search design (most-constrained-first placement of fixed entries, or nogood learning with explicit fault reach), which is out of scope.

BUILT (byte-identical): the context-only window faults are read once per station (`known` in _try), and the pair relations ride on WeaveVeto instead of being re-parsed per veto call. Predicted 35-45% less CPU; measured 13% over the same 2500 gated candidates. MISSED: the context-only window is the cheaper half, and check_piece over context+block dominates. Organ seeds 1-6 byte-identical; Q1 (I,X,DA,CN,CS,SD,B) 410 files identical; 40 targeted tests pass, with a must-reject fixture; lawcheck and validate are clean.

Wider cost: check_piece over the window (~70% of search CPU, Fraction-heavy _sounding_index_walk) is the lever for every woven batch tail, N=4 included.
