## 2026-09-24 (05:28) — S1.0 C28 (S1.1a prep): the register entry is every carrier change between adjacent spans

S1.0 C28 (S1.1a prep) -- the register's ENTRY event is every carrier change between adjacent spans, not only a spun->spun seam: inert on every shipped genre; it removes a bookkeeping re-entry the S1.1a reporter found on prelude_arch.

THE SURPRISE (S1.1a's dark reporter, 25 seeds, `c1a5d51fa`): the design predicted prelude_arch's bass-led SPIN walks move UP to the DP seat nearest 76. On 15 of 25 seeds (1003, 1006, 1007, 1010-1015, 1017, 1019-1022, 1024 -- audition seeds 1007 and 1021 among them) the register ladder fired instead, and its rung 1, which drops every bar's top candidate and stays in the returned script, moved 14-19 bars DOWN. No seed refused; figure, pedal, close and E010 unchanged everywhere.

UNDERSTANDING (way_of_working: a surprise is a full stop, and the cure is understanding): two causes.
1. A re-entry that is bookkeeping, not music. The script seats only the WALK voice per bar; the runner reads as None (TACET). When the SPIN's last turn is bass-led (walk = v0) and the GATHER pedal is soprano-led (walk = v1), v1 becomes scripted "after tacet" with no entry event, and `_reentry` fires. Entries came only from `span_frame.handover_bars`, a spun->spun SEAM-GESTURE question (the peer leading into the entry), which never sees a spun->pedal boundary. The runner was never tacet. Prelude and toccata never meet this: no census plan of theirs needed rung 2.
2. Apex supremacy on the walk. In a bass-led turn voice 0 is the walk, seated near 76, and its lane's top (target + 3) can exceed the frame's summit for voice 0; the gate asks rung 1. This is PRELUDE'S OWN RULE: 7 of 24 census prelude plans fire rung 1 the same way, seed 1 among them, which the operator approved at P4. The design's one-path principle (prelude_voices.md S5, "one path keeps one rule: prelude's, the more recent approval") keeps it for the arch.

DECISION (delegated, /goal 2026-09-23): fix (1) at its root, keep (2) as prelude's approved behaviour, the ear (Bob) to judge the arch's result. The seam gesture stays spun->spun.

FIX: `register_events._figuration_events` emits an `entry` at every span whose figure rides another voice than the ADJACENT span before it (`_carrier_changes`, `_span_ending_at`), a spun span into a pedal as much as a spun swap; the onset is the incoming span's first bar, as before. For spun->spun this is exactly `handover_bars`' set; the new events arise only where a pedal (unspun) span meets a spun span across a carrier change.

Prediction: every composed file identical (prelude_arch declares no register slice yet, so it has no register plan; no prelude or toccata plan meets such a boundary -- census: none needed rung 2); the census byte-identical. Q1, the full set (P + A + I + X + C, 23 pieces): 180 of 180 files byte-identical, the prediction. Census trial: run after the commit (it refuses an uncommitted draw path by design); recorded in the next entry.

Tests: register_events (a bass-led spun turn into a soprano-led pedal is an entry; must-reject: no entry at a same-carrier boundary, none across a gap) and the register tests (7 files, 78) green. M008: register_events 44 -> 45.
