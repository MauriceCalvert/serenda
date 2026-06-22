# Resume — gesture-extraction

Branch `claude/gesture-extraction` (worktree `.claude/worktrees/gesture-extraction`).
Last commit `178e765`. Barok venv: `D:\projects\Barok\barok\.venv\Scripts\python.exe`.
Run everything with `PYTHONPATH=.` from `gestures/`.

## Where we are

A self-contained gesture-mining workspace under `gestures/` + a lab integration.
Built, committed, working:
- **Miner** (`pipeline/`): mines opening head gestures from `corpus/*.db`, splits
  discovery (full corpus, coarse rhythm) from emission (notated 1/32 rhythm), ranks
  by cross-composer **distinctiveness**. Baroque baseline only (Bach's
  contemporaries lifted from `all.db`: handel/vivaldi/telemann/purcell/pachelbel/
  corelli/rameau + scarlatti). Keys via `InferKeySignature` fallback.
- **Lab panel** "gesture pool" (`tools/lab/static/index.html` + `serve.py`
  `/api/gestures/counts`): composer checkboxes (all/none), `min gestures` slider,
  `head window` slider (2–8), live `gestures/pieces`. Draggable, grid-width.
  Reads `out/gesture_counts.json` (regen: `python tools/gesture_counts.py`).
- **fluidsynth junction**: `gesture-extraction/fluidsynth` → master's; HQ render
  works (`hq:true`). On prune, remove link-only first (`cmd /c rmdir fluidsynth`).
- **Wiring** (committed, see below) to feed the pool into generation.

## Runners
- `run_mine_heads.py` — full-corpus Bach-vs-Baroque distinctiveness → `out/mined_head_gestures.yaml`
- `compare_composers.py` — per-composer top-8 distinctive → `out/<composer>.mid` + `out/composer_gestures.md`
- `run_mini.py` — fast smoke (bach_mini vs handel_mini)
- `tools/build_pool_yaml.py` — **materialise a loader-valid head_gestures pool** from a selection
- `tools/build_mini.py`, `tools/build_baroque.py`, `tools/gesture_counts.py`
- tests: `PYTHONPATH=. <venv> -m pytest tests -q` (21, all green)

## The wiring (commit 178e765)
The pool reaches the generator through serenda's existing `gesture_seeds` +
`GESTURE_POOL_BIAS`, via env (compose subprocess inherits the lab server env):
- `src/subject_generator/gestures.py`: `_GESTURES_PATH` honours `SERENDA_HEAD_GESTURES`.
- `src/subject_generator/sg_constants.py`: `GESTURE_POOL_BIAS` honours
  `SERENDA_GESTURE_POOL_BIAS`; `KM_MAX_NOTES_OFFSET` honours `SERENDA_KM_MAX_NOTES_OFFSET`.
- Pool built: `out/pool.head_gestures.yaml` (24 distinctive Bach gestures, lengths 3–5).
- Lab restarted with `$env:SERENDA_HEAD_GESTURES=<pool>` so composes use it.

### Key facts (load-bearing)
- `gesture_pool_bias = 0.5` (NOT 0 — stale code comments say "wire-but-zeroed"; the
  tunable is 0.5). So the hand-authored vocabulary was ALWAYS live. `bach_unmined`
  (saved baseline) = the **sérenda** pool at bias 0.5.
- `km_min = 3` (constant). `km_max = subject_length_bars + km_max_notes_offset`
  (offset tunable = 3; default subject = 2 bars → **km_max = 5**, admissible heads 3–5).
  To make the head-window slider drive it: `km_max_notes_offset = head_window − subject_length_bars`.
  Shared by `gestures.py` AND `rhythm_enum.py` (whole-kopf ceiling).
- Pool durations must be in `{1/16,1/8,3/16,1/4,3/8,1/2,3/4}` and ≥ 1/16, else seeds dropped.
- `sérenda` = the home composer = `data/subject_gestures/head_gestures.yaml` (curated;
  `gesture_counts.py` adds it, floor-independent). **Regenerate `out/gesture_counts.json`
  to make the widget show the sérenda row** (committed code, JSON not yet regenerated).

## BLOCKER — RESOLVED (2026-06-21, composer_gesture_steering.md Phase 2.1)
The affect `allowed_gestures` allow-list is **removed** (it tripped the
resolve-time assert on any swapped/mined pool, and was a hard reject on a soft
property). Gesture admission is now unconditional; a mined pool no longer
collides with a per-affect name list. See `docs/Tier3_Design/composer_gesture_steering.md`
§2.1 and the 2026-06-21 Phase-2.1 entry in `workflow/completed.md`. The footprint
below is the survey that was actioned (kept for the record); #0069 captures the
one regression it surfaced (an episode-infeasible subject hard-aborts the renderer).

Footprint (surveyed, NOT yet changed):
- `src/subject_generator/kopfmotiv.py:156` — the gate `if seed.name not in brief.allowed_gestures: continue` (+ docstring :76). Remove → all seeds admitted (still subject to hard gates/scoring/bias).
- `src/brief/brief_resolver.py:193–207, 382` — parse/validate/pass `allowed_gestures`. Remove.
- `src/common/domain.py:345` — `allowed_gestures` field. Remove.
- `src/subject_generator/generate.py:744`, `sg_constants.py:317` — comments/messages mention it.
- tests: `tests/brief_resolver_test.py` (4 checks: 323, 337, 351, 366) + `tests/sg_gestures_test.py` (param at 21/60, tests at 141/188). Update/remove.
- data: 9 affect YAMLs have `allowed_gestures:` blocks (freude/full/klage/majestaet/
  sehnsucht/seufzer/stolz/zaertlichkeit/zorn). Remove the blocks (Edit, not Python — CRLF).
- docs: `docs/Tier3_Design/affect_gesture_admission.md`, `subject_gestures.md`,
  `data/rules/sg_tunables.yaml:92` comment. Update.

**RISK to verify:** the allow-list also *suppressed* gestures that violate D013 in the
statement walk (finding #0028). Removing it admits them → may surface D013 failures or
infeasibility for some seeds/affects. Run the FULL serenda suite + a compose smoke
(seed 13, affect Full) after removal; if #0028-type breakage appears, report it.

## Lab state right now
Lab is running on :8765 **with `SERENDA_HEAD_GESTURES` set** → composes use the mined
pool and currently FAIL on the allowlist assert.
- To get working composes back NOW (sérenda defaults): restart without the env —
  `& gesture-extraction/server.ps1` from a fresh shell (no `$env:SERENDA_HEAD_GESTURES`).
- To resume the A/B after removing allowlists: rebuild pool if needed, set the env,
  restart, compose seed 13 → `bach_mined`, A/B vs saved `bach_unmined`.

## A/B definition
- `bach_unmined` (saved): sérenda vocabulary, bias 0.5, km_max 5. Already sounds like Bach.
- `bach_mined`: `out/pool.head_gestures.yaml` (mined Bach) via `SERENDA_HEAD_GESTURES`,
  same bias/km_max. Question: do mined Bach gestures match or beat the hand-authored ones by ear?
