## 2026-09-29 (19:32) — N-voice parts core K10: the imitative path by part, restated (no note moved)

**Verdict:** K10 is built and gated: the imitative path (invention, duetto, sinfonia) reads parts, not voice ranks, and no note moved. Q1 (every set, performed pass) is 1622 files identical with identical exit lines, on master `0b52a7ca0`, before and after the transient witnesses were stripped; the plan mirror (82 plans) and the chromatic probe (32 files) are identical; 39 witness sites fired 0 times; 171 targeted test files pass (2638 passed, 16 skipped).

**Decided first, by analysis (design S10.6 items 117-131):**
- The owner-turn EMISSION (`entry_rotation`), its causes, item 39's mix precedence and the report tool's imitative proof MOVE TO T1: nothing reads the turns before it (the mix would refuse them, the report tool proves turns against trace lines the imitative Form does not print). `assert_voice_coverage` stays a HARD invariant until T1's emitter states it (folding it into the `report`-mode guarantee would weaken it).
- Five design rows were not faithful as written and are restated: "within a body" / "over `order_pairs()`" / "home-group and order pairs" (empty between separate players: would move every duo_2 duetto, the sinfonia's trace band lines, and stop two refusals) -> consecutive parts in part order ACROSS bodies (the within-body restriction joins M4); "the part's own actuator band" (would move the organ, piano and clavichord duetti) -> the default binding's first row, 53-84.
- The `lead:` genre block holds `strategy` only, OPTIONAL on every genre (the legality matrix composes a preset on another Form), validated whenever stated; a brief's `lead_strategy` overrides it; `.brief` bytes unchanged.

**Built:** `common/imitative_parts.py` (lead cycle, companion, episode lead, vertical order); `EpisodeSpec.follower_voice` planned once and read by plan and render (A8); the entry planner, episode plan/render, exordium and compass overlap by part; the episode crossing gates on the formation (`episode_scope`); `is_woven` and the draw's arch gate on the complex's own line count; M011's allow-list EMPTY; `brief/brief_resolver_lead.py`; dead code deleted (the voice-order switch and salt, `other_outer`, `lead_for_gap`, `bodies_scope`, `WOVEN_VOICE_COUNT`, the `_WEAVE_VOICE_FLOOR` duplicates, the `SUBJECT_MIDI_*` frame, dead parameters). The spec was reviewed adversarially before code (9 material findings folded) and the built diff reviewed afterwards (its fixes applied: an 11-parameter function, a dead parameter, the block's validation order, named refusals, stale docs).

**Found and fixed on the way:** master's `praeludium` rename left `data/mined/nvoice/plan_census_2v/plan_population.yaml` naming `toccata_prelude`, so the plan mirror and five kept census tools refused on master; the input is corrected (item 130).

**Master's own moves, measured (not this lane's):** the Philharmonia cello landing moved 78 `.human.mid` files across the sets (the new MIDI dialect); no `.note`, exit code, mirror line or chromatic file moved.

**Owed to the operator:** (1) widen the M011 lint to catch an instrument file path (`"<stem>.yaml"`) -- it would reword M011's ratified enforcement sentence, so it is his call (no such literal is left in `src/`); (2) an INVALID `lead_strategy` value is now refused with an assertion instead of a `ValueError` (no valid input changes).

Next: K11 (the periodic Form by part: tests only).
