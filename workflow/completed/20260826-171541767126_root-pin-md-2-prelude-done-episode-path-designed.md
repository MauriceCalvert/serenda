## 2026-08-26 (17:15) — root_pin.md §2: prelude done, episode path designed

Continued root_pin.md §2 "finish the construction" (handoff v2) from master/maurice @ b7950f6d.

STATUS re-diagnosed (analysis-only, no code change):
- Prelude / device-schedule path is DONE: seeds 1-24 recompose 0 errors, chord_not_stated-free.
  All three honest-ceiling gaps are dormant there (device-schedule sets no anchor_bar, builds no
  episodes, the weave never declines).
- anchor_bar-keyed relief rung = DEAD CODE: derivation_scheduler.py (sole producer of anchor_bar)
  is unwired (imported only by its own readme). Nothing to build until it is revived.
- The last LIVE chord_not_stated class is the INVENTION / EPISODE path (seeds 1/6/7/8 fault),
  almost all root-missing on a beat-3 half-bar slot. Root-caused: a 2-voice episode is dispatched
  to the chord-stating arpeggio path first (render_certified_arpeggio), which FALLS THROUGH
  (candidates rejected by seam-parallel #0321 / range / cross-rep) to the grid-blind figure/knots
  joint solve; the only net there, render_knots_complete.complete_understated_slots, is an ADVISORY
  retarget with three defects (tries one knot; counts knot degrees not sounding pcs; solve can price
  the target away). Instrumented seed 1: 4/5 faults are _retarget_knot "no safe pl" vetoes, 1 is a
  coverage over-count (lead_cov claims the root the leader's figure never sounds).

Corpus warrant (data/mined/inventions/decorated/): root omitted 0.00% (root_pin.md); mechanism
in the 2-voice episode = the lower/companion voice sounds each half-bar root at its strong onset,
either as an arpeggio (inv 13) or as a running line's structural anchor (inv 1349).

DELIVERED: docs/Tier3_Design/episode_root_statement.md — the corpus-first design (companion to
root_pin.md): E1 make the arpeggio path seam-robust (root-third opening where the root-octave
parallels), E2 companion-voice hard root pin on the fallback (post-realization, counts sounding
pcs, tries every onset), E3 feasibility ladder (reassign/slow/reject), E4 fold into Stage-5 throw.
Open question flagged: post-realization episode weave (recommended) vs pre-solve pinned knot.
Cross-linked from root_pin.md Stage 5.

OPERATOR RULINGS this session:
- Direction: design the episode root-statement corpus-first (done; build is the next, ear-gated session).
- Finding 0332: the weave SUPERSEDES `want` -> REMOVE it (recorded in 0332; its own session, ear-gated
  on the prelude texture, not bundled with the episode work).

No code changed; no compose/audition owed. Awaiting operator go for the ear-gated episode build.
