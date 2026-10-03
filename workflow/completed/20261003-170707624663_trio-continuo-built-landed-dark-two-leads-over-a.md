## 2026-10-03 (17:07) — trio_continuo built, landed DARK: two leads over a support and a walking bass (Bob refused; 2 accompaniment faults open)

trio_continuo (his 2026-10-03 genre: two intertwined leads over a support and a walking bass) BUILT and landed DARK.
Bob refused it on three blind reads of C 4 and Dm 5; two accompaniment faults stay open. Record:
docs/Tier3_Design/trio_continuo.md (S3 as built, S5 measured, S6 the wall, S7 Bob by provenance).

Built (Chaz's general part-role contract, as he chose):
- formation part roles: `accompany: support | walk` on parts outside `eligible` (formation_rules._accompany); the
  imitative part rules read the THEMATIC set (companion / episode lead = the thematic foundation).
- two counts on the brief: `voice_count` (parts) and `thematic_voices` (the formation's eligible, RECORDED in every
  .brief); every imitative planning read, the subject frame (a two-line frame: not woven), the draw's consort gates
  (thematic_line_stems) and the episode carrier gate read the thematic count.
- the accompany stage (src/accompany/): once, after the body and close, before breaths and checker; key area by key
  area in each area's own key frame (soft closing knots chained by the realised pitch); the support first (a hard
  chord tone per beat, a common tone once, rests where neither lead attacks), the walk second (steady 8ths, a hard
  chord tone each beat, root pull at changes, anchored on the formation's drawn Bach bass home).
- the solve lifted out of canon_bass into canon_free_line/canon_free_neighbours (the canon's bass unchanged); four
  additive solver keywords (hard_chord_tones, free_repeats, forbidden_degrees; soft close + forbid_figure_loops used).
- the genre's length is genre DATA: `body_bars_range` (duetto's (44, 50) moved out of GENRE_BARS_RANGE, M010 debt -1).

Shared gaps it surfaced, fixed at source (each inert where it used to work):
- the close's foundation seat chosen jointly with the upper lines (a viol's C4 left the bass recorder no room);
- a minor retrieved final ending on its major third plans a Picardy tonic slot (the checker refused Bach's F#);
- the certified carriers gate a DISTINCT pair by part_fusion/part_collision (clears_part_faults) -- they gated only
  same-body pairs, so the emit gate refused whole pieces;
- carrier_texture counted the scoring's parts, not the thematic ones.

Measured: 8 of 16 seeds compose (C 1-8, Dm 1-8), every one 0 errors. The 8 refusals are the duetto core's own on two
distinct recorders a fourth apart (episode collisions on the free tail / transform / pedal paths, one entry fusion):
the two-lead twin with no continuo refused 14/16 before any accompaniment existed -- the wall, recorded, not attempted.
Leads' interlock 35-50% (Bach 30-46%): TC3 not owed. Walk on its home (median 46-48); still 81-86% stepwise
(prediction 50-65% MISSED). Identity screen vs pristine HEAD: duetto C1/Dm2, sinfonia Am1, fugue4 C2/Dm3,
canon_fifth_accompanied C1, trio_sonata C1 byte-identical.

Open (next stage): the walk's solve FRAME (targets +-2 steps collapses to a seventh: "wriggles inside a fifth") -- a
frame from Bach's bass range; the support doubling the walk in octaves on the beat; breathing (continuous_flow).
Pre-existing on master, untouched: development_ruler_test[fugue4], solo_line_engines_test build_spans stub; fixed here
(pre-existing breakage): driver_weave_test stubs (965c40c0a's interior stamps), entry_lead_cycle_test regexes.
