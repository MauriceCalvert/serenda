## 2026-09-02 (03:14) — Unified close Stage 3: append the final for every genre (worktree, awaiting operator ear)

Worktree s/unified-close-stage3. The close engine now APPENDS the final cadence past the declared
body AT PLAN TIME, inside every model's spine (close_append.append_final_cadence), for all genres --
one placement mechanism, replacing the block carve-out and the woven-only Stage-2 append.

- plan_cadences / the periodic + ritornello spines plan the final AT the body's last bar; close_append
  moves it to body_bars+final.bars. formal_planner sets total_bars=piece_total_bars, pads the arc
  (pad_arc_to), hands build_spans the piece total, and runs the now-wired S5.10 gate
  (assert_declared_total_matches_spans; its reach now counts imitative ENTRIES).
- plan_spine renamed total_bars->body_bars; device_schedule body excludes the walk's terminal D.close
  (body_devices), the length-targeted walk fills the body only; driver._append_woven_close deleted;
  ritornello truncation excised (replay.truncated_at / _truncation_seam / grid_builder._truncated gone,
  da-capo replays whole).

Verified (one confirming compose per genre, seed 1000, all predictions held, no surprise): canon +
prelude BYTE-IDENTICAL to master; block genres grow by final.bars (invention 35->37, duetto 46->48,
prelude_arch 35->38, minuet/bourree 16->19, hornpipe 16->18, sarabande 27->29); the 3 sinfonia anchors
stay 28 bars but the body is re-planned (peroration 22->23, +1 stretto entry, the former 2-bar hole
filled) so they DIFFER from the approved refs -- regenerated for re-approval. Every piece 0-error
(invention/duetto seed 1000 carry master's pre-existing bar-2 range fault; auditioned clean seed 1003).

Tests: 375 targeted pass (close_append_test new, E007; body_length/formal_planner/device_schedule_walk/
periodic/ritornello updated). Lawcheck clean on every touched file.

Task B (thin minor 3-voice pool): measured -- 1 minor-4/4 final survives (bwv 578). Both handoff
relaxations measured against the real vocabulary (bias-to-third = 0 extra, relax-surface admits only
slow chorale/tutti closes) -> filters LEFT AS RULED; the root is miner DATA (finding #0347).

Adversarial 5-lens review (32 agents): 4 confirmed doc/hygiene findings, all fixed (bwv1054_genre.md
truncation drift, _MIN_TOTAL_BARS refs in 3 specs + constants comment, a stale test comment, a dead
plan_devices import). Bob (5 isolated .note reads): minuet/invention/C_1010 fit; the Am+C_1022
"not fit" flags (bar-3 pinned-subject apex, bare-octave finals, C_1022 all-diatonic) are byte-identical
to the operator-approved refs = pre-existing, not Stage 3.

11 audition FLACs delivered to d:\downloads\serenda. Findings filed: #0346 (--bars/mined length ~3 bars
short), #0347 (thin minor pool + bare-octave close), #0348 (device_schedule_executor.md pre-existing
drift). NOT committed -- awaiting the operator's ear on the byte-broken genres and commit approval.
