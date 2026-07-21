## 2026-07-21 (15:47) — Derivation prelude v2: fidelity pin + texture/hand churn + coda drive

Operator ear on v1 (2026-07-21): ideas not switching (6 bars of one idea), follower
has no ideas, coda quits after 2 bars -- and the ledger "is not what the music plays"
(every derivation rendered spun_gesture; the echo verb rendered a transposition).

ROOT CAUSE of the trace-vs-sound lie: figuration_spun_gesture._bar_fig_notes keys the
rotation-arch on BAR PARITY, so an echo at bar 2 of bar 1 reverses the anchor sweep --
identity verbs were scrambled at render.

Fixes (same worktree s/seed-audition):
- FigurationSpec.anchor_bar render-identity pin: echo/seq/recall key parity + rhythm
  relief off their SOURCE bar. Default None = byte-identical everywhere else
  (wtc_prelude + fortspinnung_form regressions 0 errors).
- Scheduler rework: 4 scheduled dimensions per bar (verb, source, texture family,
  leading hand), each churned -- opening exactly 2 bars then MOVE; lineage <= ~4 bars;
  texture changes every pair across gesture/dialogue/parallel (suspension EXCLUDED:
  its cross-bar preparation resets on 1-bar spans and would silently render held --
  the same lie class); bass-led pair forced after 4 soprano bars; coda = 5-bar
  diminished DRIVE (parallel-first, hands alternating) into the one cadence.
- Grid legality at source: ornament verb runs at the composed 1/16 unit (32nds are
  humanisation-land); diminish_cell refuses sub-grid halving (can_diminish pre-check;
  the coda drive verb picks diminish vs restate per material -- seed 2000's 16th-tail
  crash fixed at source, and the ledger names the verb that actually sounds).

Gate: 21 tests green; lawcheck clean except pre-existing M008 reds (+1 statement each
to domain_plan/figuration_spun_gesture for the pin). FIDELITY VERIFIED MECHANICALLY:
every same-degree echo/recall bar is pitch-identical to its source (3/3 both seeds).
Texture map GGDDGGDDGGPPGGPPDDPDDGGGGPPGGP; lead map SSSSBBSSSSBBSSSSBBSSSBBSSSSBBS;
density 6-13 body, coda 12-14 x5 bars, release into the final PAC.
Audition: d:\downloads\prelude-derivation-v2\ (F, seeds 1000/2000). No commit.
