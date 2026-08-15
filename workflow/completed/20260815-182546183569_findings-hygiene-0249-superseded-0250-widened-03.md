## 2026-08-15 (18:25) — Findings hygiene: #0249 superseded, #0250 widened, #0304 filed, #0134 re-scoped

## Why

Operator asked what open findings need addressing. Reading the queue turned up three
entries that had gone stale under later rulings, and one real red that nothing tracked.
Queue hygiene before anyone picks work off it.

## #0249 passacaglia-ground-degrees -> SUPERSEDED, archived

Every object it names is gone. `tests/variation_ground_test.py` was DELETED at `ca21c0b0`
(the M010 commit), which is M010 working as written -- a test that cannot exist without
naming a genre is deleted, not repointed. `data/genres/passacaglia.yaml` went with the cull
(roster is now 7). The surviving `GROUND_DEGREES` is `(1, 4, 5, 1)` -- neither of the two
sequences the finding argued between. `passacaglia` now lives only as a CORPUS genre label,
a different namespace per M010.

Kept in the Resolution: if a ground genre returns, the strong prior is the descending
tetrachord `(1, 7, 6, 5)`, distinct from the chaconne's.

## #0250 domain_plan -> WIDENED, low -> medium

Filed against M008 alone (88 statements vs cap 80). `check_l028` and `check_l029` have since
shipped and both report on the same file: L028 at line 56 (`order[index % len(order)]`, the
rotating-entry lead), L029 at 119 and 132 (`contour: str = "arch"`, `density: int = 0`).

Both new reds are probably JUSTIFICATION sites, not code changes -- the modulus is a
rotation identity rather than a clock, and the two L029 hits are dataclass field DEFAULTS
whose own comments say the value is seed-drawn. But which reading holds is a named review
gate (E007), so the finding records both readings and explicitly forbids prejudging: a
blanket `# lawcheck:` over three sites to green the run is the laundering L029 exists to
catch.

## #0304 m006-duplicate-basenames -> FILED

`lawcheck_test.py::check_m006_holds_across_the_project` is RED on master and nothing tracked
it. Three collisions, six files, all post-2026-06-29 so none grandfathered:
`detect_eval.py` (src/analysis/device vs tools/analysis), `roundtrip.py` (src/analysis/proof
vs tools/analysis), `spun_cell.py` (src/realizer vs src/subject_generator). Each pair does
genuinely different work, so it is a NAMING defect, not duplicated logic.

Worse than an unwired checker: the suite carries a known failure, and the next real M006
violation lands in a test that is already red. Filed with the decide-first question -- does
M006 mean to reach a src/ <-> tools/ mirror at all, or does the law need that exemption
written in.

## #0134 dance-overlay -> RE-SCOPED to the 7-genre roster

Two separate staleness problems, both fixed in place; the finding's ARGUMENT survives both.

1. **Four of its six dances no longer exist.** M010 culled allemande, courante, gavotte,
   rigaudon. The live dance occasions are sarabande, bourree, hornpipe (all three still name
   #0134 in their own genre headers). Consequence for the build: step 3 loses its motivating
   case. The finding leads with the GAVOTTE's half-bar upbeat as the reason to relax
   `_resolve_anacrusis`'s `anacrusis <= beat_unit` assert (still live at
   brief_resolver_journey.py:158) -- but the bourree's upbeat is a quarter, which that assert
   already permits. Relaxing it is now speculative work for a genre that does not exist.
   Wire `upbeat_beats` to the anacrusis the resolver ALREADY accepts and leave the assert.

2. **The chosen lever moved.** The 2026-08-01 note names `rhythm_budget._metric_fit`.
   There is no `rhythm_budget` in src/ any more and no `_metric_fit` anywhere -- the gait
   rename took it. The mechanism is now `src/gait/rhythm.py`
   (`_strong_beat_offsets` / `_attacks_all_strong_beats` / `_statement_candidates` /
   `_cadence_candidates`), and its ranking is by rhythmic VARIETY (asymmetry, D006), not by
   duration-on-strong-beats as the old note assumed. So the accent bias is a NEW ranking
   term, not an extra argument to an existing one: re-derive, do not transcribe.

The 2026-08-01 ruling that matters is untouched and restated: `is_strong_beat_onset`
(src/theory/metre.py) must NOT become dance-dependent -- it is the metric-consonance
authority and `gait/dev_span.py` + `gait/gait_span.py` read it on top of the checker paths.

## Gates

validate.py OK (297 findings, 22 ready, 0 blocked, 275 closed). No code touched, so no
compose and no Bob/Chaz: this is queue prose only.
