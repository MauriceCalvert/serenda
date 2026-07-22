## 2026-07-22 (19:13) — bach_clean decoration Tier 1 COMPLETE + Tier 2 key-area spine (anchored)

Implements docs/Tier3_Design/bach_clean_decoration_deterministic.md (Tier 1, fully)
and the first+hardest layer of bach_clean_decoration_interpretive.md (Tier 2 spine:
key-area map). Branch s/bach-deco-tier1. Operator ruling 2026-07-22: build Tier 1
first, then Tier 2 spine; home key ANCHORED to catalogue.

TIER 1 (deterministic, unattended, byte-reproducible) -- analysis/decoration/:
music, schema, rows, slices (O((N+B)logN) sweep-line), verticals, motion (parallel/
hidden-perfect flags), line (mel_interval/contour/beat_strength/home-key degree),
spans (ambitus/tessitura/register, vocabulary S6), metrics (density + dur histogram),
figures (shape + sequence candidates), decorate driver. Ran over bach_clean.db in 29s:
673k slices, 1.1M verticals, 896k motion, 1.04M notes decorated, 2547 voice-spans;
two runs byte-identical. Spot-check: BWV0772 opens degrees 1-2-3-4-2 in C major.

TIER 2 spine (calibrated + verified) -- analysis/interpret/: keyprofiles (Krumhansl-
Schmuckler), keyarea (windowed detection + catalogue-anchored home), schema (tKeyArea
with method/confidence/run_date), build driver. Calibration vs 756 catalogue keys:
raw detector 73% exact / 81% tonally-close; error mode = dominant/relative pull of a
whole-piece profile over modulating music -> hence spec S1 anchoring. After anchoring:
faithfulness gate PASSES (0/756 bar-1 mismatches); 268 openings flagged method=
anchored (detector diverged -> the low-confidence verify tail).

23 falsifiable tests (13 in this pair of files) green, each with a reject fixture
(parallel-fifth flag; passing-tone-opens-no-modulation; etc.); lawcheck clean.
Decoration tables live in bach_clean.db (gitignored); the operator runs decorate.py +
interpret/build.py against the real DB. NOT the byte-determinism of Tier 1 for Tier 2
(E008 dated snapshot).

REMAINING Tier-2 spine: harmonic grid (T2, chord segmentation + function over slices,
local key from tKeyArea) then NCT/cadence/form/theme/classification (T3-T6). The
harmonic grid was deliberately deferred until the key-area anchoring was adjudicated.
