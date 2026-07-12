## 2026-07-12 (12:36) — Suspension idiom: carrier-swap (7-6/2-3) + continuous_flow (no interior cadence)

Two operator complaints on the enriched suspension audition: "the voices don't
swap" and "once again you've put a fucking cadence at bar 18". Fixed both.

CARRIER-SWAP (increment 2): the family now alternates the held/running roles
between the voices each short segment (Bach's Sinfonia-2 carrier-swap):
  - EVEN segment = 7-6: the UPPER holds a seventh over the bass, resolves to a
    sixth; the LOWER runs the complement below (runs DOWN).
  - ODD segment  = 2-3: the LOWER (bass) holds a second under the upper, resolves
    to a third; the UPPER runs the complement above (runs UP).
Both derive from one descending line pos[k]: 7-6 holds pos[k] over pos[k]-6th;
2-3 holds pos[k]-6th under pos[k]-6th+3rd. Verified the 2-3 is a genuine bass
suspension (Bm b6: bass A3 held under B3 = M2 -> resolves to G3 = M3). The running
voice anchors on its structural note at the downbeat/resolution/last-pulse (so
verticals + boundaries stay correct/imperfect) and runs AWAY from its held partner
(bass dips below, upper arches above -- no crossing, no parallel PERFECT). Per-bar
dump confirms the runner migrates between hands every ~4 bars.

NO INTERIOR CADENCE (D017): the durezze suspension chain is a CONTINUOUS genre --
it must flow to one final cadence, not be stamped mid-piece. Added
CONTINUOUS_FLOW_IDIOMS={suspension_chain} in constants_taxonomy; brief_resolver now
defaults continuous_flow True for those idioms (an explicit YAML `continuous_flow:`
still wins), so plan_cadences skips ALL interior candidates. The Bm audition now
has ONLY the bar-25 final PAC (was an interior DC at bar ~18/19).

TESTS: 12 in figuration_suspension_test (added check_carrier_swaps_between_voices
+ check_something_runs_every_bar; generalised _suspension_stats to the HELD voice
so it validates both 7-6 and 2-3 resolutions). 79 pass across figuration/brief/
idiom suites. 10 major+minor keys 0-error. lawcheck clean.

Re-auditioned per SOP: Seufzer / Bm / 100bpm / seed 1000, HUMANISED render,
delivered mechanical .mid + .flac (no .rpp) to D:/Downloads. Still on
s/suspension-chain, uncommitted.
