---
id: 376
slug: sinfonia-weave-search-takes-tens-of-minutes
severity: high
disposition: implemented
scope: weave
rules: []
blocked_by: []
---

## Problem

Operator ruling 2026-09-15: several minutes for a compose is unacceptable.
`tools/compose.py --genre sinfonia --seed 7` (BLAS caps set, worktree `s/pitch-tables-guide`) ran
19 minutes on one core without finishing and was killed.

Sampled live, the Python 3.14 `sys.remote_exec` stack and locals dumps show:

- **Where.** The worker was in `weaver._assemble` / `_try`, the Step-3 backtracking gate-repair.
  It was still on the FIRST subject (`_weave_body_substituting` `attempt=0`), with 15,250 of the
  20,000-node `_NODE_CAP` spent.
- **Node rate: about 13 nodes/s** (395 nodes in 30 s), so about 75 ms per node. Every node runs
  `_clean_with` → `gate_faults` → a full `check_piece` over a 6-bar window. The sampled frame was
  inside `piece_checker_timeline._sounding_walk` Fraction comparisons, under
  `exposed_second_over_sustain`.
- **Refusal is found only by exhausting the budget.** One refused subject therefore costs about
  25 minutes. `_weave_body_substituting` then draws the next pool subject and starts a fresh
  20,000-node search. That repeats up to `_WEAVE_SUBSTITUTION_CAP` = 256 times; the
  `4-4_1bar_bar_3v` pool holds about 180 subjects, and the 2026-08-31 ruling puts refusals at about
  40% of triples. The worst case is hours.

Not caused by the L002 pitch-table merge on that branch. It touches no checker or search code; the
weave tables it merged are value-identical, and `weave_realizer_test` is green.

## Repro

```
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
.venv/Scripts/python.exe tools/compose.py --genre sinfonia --seed 7 --out <dir>
```

It does not finish within minutes. While it runs, `sys.remote_exec(<worker pid>, <script>)`, with a
script that dumps `sys._current_frames()`, shows `weaver._try` and the draining `budget` list.

## Why its own session

The root is two design questions, not a constant; turning `_NODE_CAP` is a knob, which
way_of_working forbids.

1. **The per-node gate is a full checker run.** Profile `check_piece` on a window, and ask whether
   the gate can be incremental: only the pairs and bars the new block touches.
2. **Inadmissibility is discovered by exhausting a 20,000-node search**, not by upstream admission.
   `weaver_tables.py` says an inadmissible complex is refused there, upstream; this subject/itinerary
   pair was not. What cheap test predicts a refusal?

Acceptance is fresh (E008): the fix is judged on runtime and on the ear, never by diffing against
old woven output. The E008 carve-out `weave_realizer_test` must stay green.

## Diagnosis (2026-09-15, worktree `s/weave-speed`)

**Verdict.** Two defects multiply, and neither is a constant.
1. **The costly refusals are structural, and the search cannot tell.** Every one measured has a
   development entry with no candidate at all, under any prefix. The search reaches that entry within
   10-176 nodes. Chronological backtracking then re-enumerates every combination of the blocks in front
   of it: 6,500-8,900+ nodes, up to the 20,000 cap. Separately, the substitution loop re-weaves a
   subject it has already seen refuse: seed 7 draws the same subject at offsets 0, 1 and 2.
2. **`check_piece` is O(n^2) in the notes it gates.** Per-offset linear scans run under Fraction
   arithmetic. That makes each search node cost ~75 ms. For the piece that does play, it makes the
   grammar rest pass 79% of the whole compose: its ~60 full-surface gate calls cost 35 of 44 s.

Measured with `sys.remote_exec`-free in-process harnesses: the real `driver.compose` runs up to the
weave, then the same `realise_notes` / `weave_itinerary` runs with timers and counters. Everything was
under the BLAS caps. There were 85 full searches (the six seeds 7, 1000-1004 at draw offsets 0-4 in full,
plus the no-empty-station and probe-assert combos of seeds 1005-1024 at offsets 0-3), and a
fixed-station emptiness walk over all 110 seed x offset combos.

### Q1 -- where the per-node gate cost goes

- **A node runs ~9.6 `check_piece` calls, not one.** 300 profiled nodes of seed 7 made 2,868 calls.
  Only 300 were `_clean_with`'s window gate; the other 2,568 were `episode_notes` gating each dwell
  candidate while it generates a march candidate.
- **One window gate (n ~ 80 notes) = 43.6 ms:**

  | group | ms | kind kept by the weave gate? |
  |---|---|---|
  | `exposed_second_over_sustain` | 15.6 | yes |
  | `_check_exposed_seconds` | 14.1 | no (`exposed_second`) |
  | `_check_strong_beat_dissonance` | 5.5 | yes |
  | `_check_masked_resolutions` | 2.7 | yes |
  | `_check_voice_crossing` / `_check_voice_unison` | 1.8 / 1.8 | no |
  | `_check_parallel_perfects` | 1.7 | yes |
  | `_split_by_voice` (run twice) | 0.55 each | -- |
  | literal repeat, bar shape, pitch field, ranges | < 0.4 each | literal repeat, range |

- **The O(n^2) is four checks' per-common-offset `_note_sounding_at` / `_note_index_at` linear
  scans.** They sit in the two exposed-second checks, the strong-beat dissonance check (the two
  voices, every other voice, pedal, arpeggio and justification) and the masked-resolution masker.
  Each scan step allocates a Fraction (`onset + duration`) and compares through `Fraction._richcmp`.
  The profile shows 581,037 `_note_sounding_at` calls taking 59.7 of 107 s.
- **Growth on the woven surface.** At n = 60 / 120 / 180 / 240 notes the gate costs
  18 / 61 / 122 / 210 ms. At 240 notes: exposed sustain 80, exposed second 59, dissonance 42,
  masked 16; every linear group together is ~14 ms.
- **The piece that plays.** `compose --genre sinfonia --seed 1000` accepts its first subject in 32
  nodes and takes 44.4 s in-process (49.5 s from the CLI). Phases: `grammar_rest_pass` 35.1,
  search 3.3, `_demud` 1.2, final gate 0.6, outputs 1.7, gate-and-score 0.9, draw 0.9, plan 0.4.
  The rest pass runs ~60 full-surface gates at 0.58 s each.
- **Can the gate be incremental?** It already is, in effect. Of 29,451 rejections, 7,119 had every
  fault before the new block, and **all** of those lie within half a bar of it: seam faults, such as a
  prefix note resolved by leap into the block. None came from the window's left edge. An exact
  incremental gate would need a per-check read-set analysis inside shared checker code. Once (2)
  below holds, an accepted search is 17-984 nodes and the gate per node is no longer the bottleneck.
  **Not built.**
- **Kinds the gate discards** (`exposed_second`, `voice_crossing`, `voice_unison`,
  `bar_shape_repeat`, `monotone_pitch_field`) are ~45% of a window gate today and ~34% after the
  O(n) fix. A kind-selective `check_piece` needs a table-driven facade (`check_piece` is 28/30
  statements, M008), and after the fix it buys ~10% of the compose. **Deferred.**

### Q2 -- what predicts a refusal

- **Outcomes over 85 full searches.** 68 accepted, in 17-984 nodes (median 64). 10 refused in <= 11
  nodes: an exposition step was empty, or all its breath candidates were gate-dirty. **All 7 costly
  refusals had an empty fixed station** (seed/offset 7/0-2, 1000/3, 1001/1, 1002/4, 1003/0). The
  search reached it after 10, 10, 14, 15 or 176 nodes, then thrashed. 1001/1 exhausted its tree at
  7,537 nodes (479 s); the others were stopped still thrashing at 6,468-8,852 nodes; this finding's
  own run was at 15,250.
- **A fixed station** is an exposition step or a development entry. Its bar comes from the plan, and
  its candidate set does not depend on the prefix:
  - `exposition_candidates` reads only (cx, entries, k);
  - `statement_candidates` ignores `used`;
  - `stretto_candidates` / `inversion_candidates` only *skip* used coordinates, so emptiness is
    decided with `used = frozenset()`.

  Every complete assembly places every fixed station. So **a fixed station with no used-blind
  candidate proves that no assembly exists**, whatever the budget. A march is not fixed: its onset and
  copies follow the previous block's real end, which varies (an entry candidate can end at 3.875, 4.0
  or 4.25 bars).
- **Why the entries are empty: the Orbit table.** It lists the register orders that certify under
  the weaver's per-line seating over two looped statements. An entry needs an order with the subject
  in the plan's lead voice, and the orbit lacks one:
  - seed 7's `prize_C_1018_20` in D certifies only (0,1,2) and (0,2,1), subject on top, while the plan's
    bar-7 Bm entry leads in voice 1;
  - seed 1000's `prize_C_1188_178` in A has no order with the subject in the bass, and its bar-10
    inversion leads in voice 2;
  - seed 1001's `prize_C_1102_108` in C has an **empty** orbit.
- **The upstream refusal `weaver_tables.py` claims does not exist.** `admissible()` is never called.
  Its predicate (orbit non-empty) would not catch seed 7 anyway: that orbit is non-empty, it just
  lacks voice 1. The real predicate depends on the plan's lead voices and keys, so it can only be
  evaluated per piece.
- **The cheap test is therefore "does this fixed station have any candidate"**, and the search already
  asks it, for free, the first time it reaches the station. Over the 110-combo walk: 67 have no empty
  station, 36 have one, and 7 hit a latent assert when probed ahead of the search. Every one of those 7
  that was searched refused earlier, at the exposition; they are filed separately, finding 0379. So the
  check must run **in search order**: evaluating entries ahead would turn those clean refusals into
  crashes.
- **Duplicate draws.** `_select_row` walks forward from `seed + draw_offset` to the first
  answer-clean row, so several offsets land on one row. For seed 7, offsets 0-2 are all
  `prize_C_1018_20`; seeds 1000, 1002, 1003 and 1004 have the same pattern. The weave is deterministic
  (A005), so re-weaving a refused pair against the same plan and scoring is guaranteed to refuse again.
  For seed 7 that is three thrashes before reaching offset 3.

### Design (built on this branch)

1. **Unplaceable fixed station (Q2).** When a fixed station's stream is empty and its used-blind
   stream is empty too, the search returns a frozen `Unplaceable(station)` refusal instead of `None`.
   It propagates through `_try`'s existing `if done is not None` without drawing another candidate,
   and `weave_itinerary` logs the station and returns `None`. Nodes before the first arrival are
   unchanged, so any exception is raised at the same point. After arrival the old search could only
   enumerate subtrees with no solution before also returning `None`. The one behavioural difference: an
   assert that the old search would have hit *during* that dead enumeration no longer fires. None fired
   in 7 thrashes of 6,468-8,852 nodes. The search moves to `weaver_search.py` (`weaver.py` is 77/80, M008).
2. **No re-weave of a refused subject (Q2).** The substitution loop keeps the weave material of every
   refused pair (`weave_complex.pair_material`: the three lines, key and metre, the only pair fields
   `from_pair` reads) and does not re-weave a repeat. It moves to `driver_weave.py`
   (`driver.py` is 78/80).
3. **O(n) sounding walks (Q1).** One index-carrying merge walk per voice pair,
   `_sounding_index_walk` / `_pair_vertical_indices`, replaces the per-offset scans in the four checks.
   The predicates gain index cores, and their position-taking wrappers stay for existing callers.
   Identical by construction: for onset-sorted notes the walk's index at *t* is exactly
   `_note_index_at`'s. Tests prove it within a run, and every hard kind keeps a must-reject fixture.

**No knob moves**: `_NODE_CAP`, `_GATE_WINDOW_BARS`, `_WEAVE_SUBSTITUTION_CAP` are untouched. **No woven
note changes**: for every seed the old engine finishes, (1)-(3) return the same surface. The seed-7
piece itself has never been heard, because it never finished.

**What the goal requires that this does not address.**
- A refusal with every fixed station non-empty that exhausts the 20,000-node budget would still pay
  the whole budget, about 6 min instead of 25. None was seen in 85 searches.
- A compose keeps a floor of about 7 s: interpreter start and worker spawn ~5 s, draws of 0.35 s
  each, plan, outputs.
- Upstream admission, dropping pool rows whose orbit cannot cover the plan's lead voices before the
  seed index, would skip even the 10-176 nodes. It changes which subject a seed draws, so it goes to
  the ear; not done here.

### Prediction for `compose --genre sinfonia --seed 7`

- **Wall time ~15 s (12-22 s)**, against more than 75 min today.
- Offset 0 (`prize_C_1018_20`) is refused as unplaceable at the bar-7 Bm entry, lead voice 1,
  after ~11 nodes.
- Offsets 1-2 repeat that subject and are not re-woven.
- Offset 3 (`prize_C_1020_22`) is unplaceable at the exposition's bar-2 step.
- **`prize_C_1022_24` plays (draw offset 4), in D, 18-bar body, 0 errors.**
- Phase estimate: start-up 5, draws and plan 2.5, refusals 1, the playing subject's search ~2 and
  rest pass ~2 (both the full-surface gate at ~1/8 of today's cost), downstream 2.

## Resolution (2026-09-15, `s/weave-speed`)

Built as designed:

1. **Proven refusal.** `weave/weaver_search.py` holds the Step-3 search, moved from `weaver.py`.
   `_try` returns `Unplaceable(station)` when a fixed station yields nothing even with an empty novelty
   set, and `weave_itinerary` logs the station and refuses.
2. **No re-weave.** `driver_weave._weave_body_substituting` moved from `driver.py`. It skips a draw
   whose `weave_complex.pair_material` has already refused. `from_pair` now builds from that material,
   so the key cannot drift from what the weave reads.
3. **O(n) walks.** `checker/piece_checker_timeline.py` gains `_sounding_index_walk`,
   `_pair_vertical_indices` and `_is_pedal_index`. The exposed-second, exposed-second-over-sustain,
   dissonance and masked-resolution checks read note indices from one walk per pair.
   `_is_pedal_at`, `_voice_leap_isolated` and `_dissonance_justified` stay as position wrappers.

**Confirming run**, `compose --genre sinfonia --seed 7` from the worktree with the BLAS caps.
Predicted ~15 s (12-22). Measured **12.8 s**.
- Offset 0 is refused at "the bar-7 statement entry (Bm, subject in voice 1)".
- Offsets 1-2 are not re-woven.
- Offset 3 is refused at "exposition step 2 (bar 2)".
- **`prize_C_1022_24` plays**: D, 20 bars including the close, 408 notes, **0 errors, 0 warnings**.

Every prediction held.

**Gate.**
- 181 targeted tests green: the three new modules (`piece_checker_walk_test`, `weaver_search_test`,
  `driver_weave_test`), the E008 carve-out `weave_realizer_test`, and the checker, weave and driver
  tests that exercise the changed code.
- `lawcheck --new-only` clean; `validate.py` OK.
- M008 measured directly (module statements / largest function): `weaver_search` 75 / 23,
  `piece_checker_timeline` 68, `piece_checker_dissonance` 67 / 27, `driver` 66.

**No knob moved.** The equivalence is proven within a run: the whole checker is run again with the walk
swapped for the linear scan, and the fault lists are equal; a wrong walk is shown to change them.

**No woven note changes** for any seed the old engine finished (see Design).

**Docs updated in the same change:**
- `weaver_algorithm.md` §3, §4.7, §7, §9 and §13;
- the `weaver_tables.py` docstrings (`admissible` is not called);
- `canon_engine.md`, `nvoice_checker_rules.md` and the `driver_pipeline` docstring.

**Follow-ups:**
- **#0379:** the level tables certify on the deployment seat, a latent assert.
- **Deferred:** a kind-selective `check_piece`, an exact incremental gate, and upstream orbit-coverage
  admission (which changes which subject a seed draws, so it needs the ear).

**2026-09-16:** the `4-4_1bar_bar_3v` pool was re-layered onto the re-swept invertible frame: 305 admitted triples
(was about 180), so the substitution arithmetic above changes with it.
