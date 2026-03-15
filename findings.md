# Andante Codebase — Comment Findings for Redesign

Extracted 2026-03-10 by scanning all Python files in `andante/` for
comments that document design decisions, workarounds, uncertainties,
and architectural observations.

---

## 1. Known Bugs & Workarounds

| File | Line | Comment |
|------|------|---------|
| `builder/phrase_types.py` | 176–177 | Workaround: `rhythm_profile` sometimes contains `rhythmic_unit` (e.g. `"1/16"`) instead of genre name. If genre is provided, use it; otherwise try to fix. |
| `builder/phrase_types.py` | 183–184 | "This is a workaround for a pre-existing bug in PhrasePlan creation." |
| `planner/planner.py` | 462 | `FIXME: voice_count from config` — hardcoded `range(2)`. |

These are the only explicit workaround/fixme markers in the codebase.
The `phrase_types` workaround indicates a data-integrity issue upstream
in PhrasePlan creation that was papered over rather than fixed at source
(violates D001/D008).

---

## 2. Hardcoded Assumptions & Magic Values

| File | Line | Finding |
|------|------|---------|
| `planner/planner.py` | 462 | Voice count hardcoded to 2. |
| `builder/bass_viterbi.py` | 256 | "Root-position assumption — imprecise when the…" (comment truncated). Bass pitch selection assumes root position. |
| `motifs/subject_gen/constants.py` | 9 | `HEAD_LENGTHS = (3, 4, 5)` — comment says "allowed head note counts; later (3, 4, 5)", suggesting this was once narrower. |
| `motifs/head_generator.py` | 27 | "Head duration should be ~0.5–0.67 of total subject for each metre" — ratio is baked in. |
| `motifs/subject_gen/cache.py` | 5–6 | "Navigate up 3 levels instead of 2 to maintain same cache location" — fragile path arithmetic. |
| `viterbi/costs.py` | 119 | `COST_VOICE_CROSSING_PER_SEMITONE = 3.0` — crossing depth penalty is a tuned constant. |
| `viterbi/costs.py` | 612 | "HC4 removed: tritone on strong beat is handled by soft COST_TRITONE=80.0." — dead constraint replaced by cost tuning. |
| `builder/cadence_writer.py` | 316 | "Use middle C (octave 4) as reference; will be octave-shifted later." |
| `planner/register_plan.py` | 35 | `_CS_SPACING_TIGHT = 10` mirrors `viterbi.costs.SPACING_TIGHT` — duplicated constant across modules (L017 risk). |

---

## 3. Architectural Layering & Order-of-Operations

| File | Line | Finding |
|------|------|---------|
| `planner/planner.py` | 1–14 | Six-layer pipeline documented: Rhetorical → Tonal → Schematic → Metric → Phrase Planning → Composition. |
| `planner/planner.py` | 238–302 | Imitative path branches at L3, skipping galant L3/L4/L5 and jumping to L6 composition. Two fundamentally different pipelines sharing one entry point. |
| `planner/metric/layer.py` | 1–8 | Three anchor levels (piece / section / phrase). |
| `builder/phrase_writer.py` | 427 | "Galant order: structural soprano → bass Viterbi → soprano Viterbi." |
| `builder/phrase_writer.py` | 412 | "There are tail bars: generate Viterbi fill (galant order)." |
| `builder/phrase_writer.py` | 924 | "This connects the pedal ascent to the cadence's first soprano note." |
| `builder/phrase_writer.py` | 949 | References `pedal_plan.prev_exit_upper` as "our high bias" — coupling between pedal and soprano planning. |

The two-pipeline fork (galant vs imitative) inside a single planner is a
significant architectural seam. A redesign could make these two paths
first-class strategies behind a common interface.

---

## 4. Constraint Relaxation Hierarchy

`shared/pitch_selection.py:25–38` documents the priority order:

| Priority | Constraint | Relaxable? |
|----------|-----------|------------|
| 0 | Hard invariants (range, duration) | Never |
| 1 | Voice crossing | Never |
| 2 | Parallel perfect intervals | Last resort |
| 3 | Cross-relations | Before parallels |
| 4 | Cross-bar repetition | Before cross-rel |
| 5 | Ugly melodic intervals | Before cross-bar |
| 6 | Consecutive same-direction leaps | Before ugly |
| 7 | Step recovery | First to relax |

This hierarchy is a core design document embedded in code. A redesign
should promote it to a first-class configurable structure.

---

## 5. Contracts & Invariants

| File | Line | Finding |
|------|------|---------|
| `builder/voice_writer.py` | 231 | `validate_voice`: hard invariant assertions on range, durations, gaps, total duration, melodic intervals. |
| `builder/thematic_renderer.py` | 103 | Time-window contract: drop/truncate notes outside `[start_offset, end_offset)`. |
| `builder/cs_writer.py` | 290 | Step 8: Apply time-window contract (truncate at `end_offset`). |
| `builder/cs_writer.py` | 157–215 | Boundary knots "always present — solver requires it." First and last knots are mandatory for the spline solver. |
| `builder/cadence_writer.py` | 4 | Cadential schemas use predetermined note sequences, not generation — guarantees correct resolution. |
| `motifs/countersubject_generator.py` | 340 | "Passing-tone constraint: dissonances must be approached and left by step." |
| `motifs/episode_kernel.py` | 458 | "Verify duration sum is unchanged (should always be true; defensive)." |
| `builder/imitation.py` | 47 | "accepting minor range overflow (L003: soft hints, not hard limits)." |

---

## 6. Viterbi Solver Design

| File | Line | Finding |
|------|------|---------|
| `viterbi/costs.py` | 27 | `INFINITY` sentinel — transition is forbidden (hard constraint). |
| `viterbi/costs.py` | 402 | "Moderate beats: 3× the weak-beat cost." |
| `viterbi/costs.py` | 472 | "Mild cost between 10st and 12st." |
| `viterbi/costs.py` | 599 | "Soft cost (COST_SPACING_TOO_FAR) already penalises >24st." |
| `viterbi/generate.py` | 66 | "Handle final marker (duration < 0): extend previous note instead of creating new one." Negative duration as sentinel. |
| `viterbi/mtypes.py` | 69 | `weight: float = 1.0` — multiplier on `COST_CONTOUR`, travels with contour params through call layers (M001). |
| `viterbi/pathfinder.py` | 190 | "DP tables: `dp[t]` maps State → cost, `bt[t]` maps State → predecessor." |
| `builder/cs_writer.py` | 1–5 | CP2: Uses CS contour as structural hints (knots) + CS rhythm as grid, letting Viterbi choose pitches. |

The Viterbi solver uses negative-duration sentinels and an `INFINITY`
cost sentinel. A redesign might replace sentinels with typed enums.

---

## 7. Imitative (Fugal) Path

| File | Line | Finding |
|------|------|---------|
| `planner/imitative/subject_planner.py` | 2–10 | IMP-2: Reads declarative `entry_sequence` from YAML, walks entries top-to-bottom, produces BarAssignments. EPI-1: Episode length scales with semitone distance (2/3/4 bars). |
| `planner/imitative/subject_planner.py` | 29–31 | `_UNSUPPORTED_ROLES = frozenset({"link"})` — IMP-5: link role not yet implemented. |
| `planner/imitative/subject_planner.py` | 488 | "Compute per-entry bar costs." |
| `planner/imitative/subject_planner.py` | 526 | EXP-1: When `answer_offset_beats > 0`, answer enters mid-bar. |
| `planner/imitative/subject_planner.py` | 805 | "odd offsets = voice 0 runs, voice 1 holds." |
| `planner/thematic.py` | 124, 294 | TD-1: Place `entry_sequence`; skip stretto entries for TD-1. |
| `motifs/episode_kernel.py` | 126–127 | Warning when pool has <2 kernels — all episodes fall back. |

The "link" role gap (IMP-5) is a known missing feature.

---

## 8. Warnings & Runtime Diagnostics

| File | Line | Finding |
|------|------|---------|
| `motifs/episode_kernel.py` | 126–127 | `[EPI-6] WARNING: pool has N kernels (need >= 2); all episodes will use fallback.` |
| `motifs/subject_gen/planned_selector.py` | 293 | `WARNING: no candidates survived contour filter.` |
| `motifs/subject_gen/planned_selector.py` | 397 | `WARNING: no candidates with stretto.` |

These use bare `print()` rather than a logging framework. A redesign
should route diagnostics through structured logging.

---

## 9. Caching & Performance

| File | Line | Finding |
|------|------|---------|
| `motifs/subject_gen/pitch_generator.py` | 16 | "In-memory layer avoids redundant disk I/O within a single run." |
| `motifs/subject_gen/planned_selector.py` | 122 | Segment rhythm cache. |
| `motifs/subject_gen/cache.py` | 5–6 | Fragile 3-level path navigation for cache directory. |
| `planner/planner.py` | 513–523 | "Priority: 1) library subject from YAML, 2) cached output, 3) generate." |
| `builder/figuration/loader.py` | 340 | "Cache for loaded data." |
| `scripts/yaml_validator.py` | 105 | YAML load cache. |
| `scripts/yaml_validator.py` | 8 | `--force` flag to ignore timestamp cache. |

Cache invalidation is ad-hoc (timestamp-based in YAML validator,
in-memory elsewhere, disk-based for subjects). A unified caching
strategy would reduce fragility.

---

## 10. Retired / Dead Code Markers

| File | Line | Finding |
|------|------|---------|
| `shared/constants.py` | 303 | `PHRASE_VOICE_BASS retired — use TRACK_BASS (=3) instead.` |
| `viterbi/costs.py` | 612 | HC4 removed; tritone handled by soft cost instead. |

---

## 11. Design-Pattern References in Code

| Tag | Where | Meaning |
|-----|-------|---------|
| A001 | `motifs/subject_gen/melody_generator.py:68` | C/P pattern table = data, not if-chains. |
| L003 | `builder/imitation.py:47` | Soft hints, not hard limits. |
| L004 | `builder/galant/bass_writer.py:69,235` | Soprano/bass crossing forbidden. |
| L013 | `shared/constants.py:268` | MIDI gate time 95%. |
| L017 | `shared/constants.py:182` | Single source of truth for interval naming. |
| M001 | `viterbi/mtypes.py:74` | Optional affinity/contour bundled into dataclass. |
| D001/D008 | `builder/phrase_types.py:176` | Workaround violates validate-don't-fix. |

---

## Summary: Top Redesign Signals

1. **Dual pipeline (galant/imitative) in one planner** — fork at L3 suggests two strategies behind one interface.
2. **Workaround in phrase_types** — upstream PhrasePlan bug not fixed at source (D001/D008 violation).
3. **Hardcoded voice count** — `range(2)` with FIXME.
4. **Root-position assumption** in bass Viterbi — limits inversion support.
5. **Sentinel values** (negative duration, INFINITY cost) — could be typed enums.
6. **Bare print() warnings** — no structured logging.
7. **Duplicated constants** (`_CS_SPACING_TIGHT` mirrors Viterbi constant).
8. **Fragile cache paths** — 3-level parent navigation.
9. **Constraint hierarchy embedded in code** — should be configurable data.
10. **Missing "link" role** (IMP-5) — known gap in imitative path.
