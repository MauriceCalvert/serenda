---
id: 68
slug: episode-joint-solve-aborts-on-episode-infeasible-subject
severity: medium
disposition: open
scope: episode/episode_renderer, subject_generator/generate
rules: [D015, D008]
blocked_by: []
---

# Episode joint pair solve aborts the whole compose on a statement-clean but episode-infeasible subject

## Repro

After the #0027 allow-list removal (composer_gesture_steering.md 2.1):

```
python tools/compose_cli.py briefs/v1_freude_c.yaml --seed 13
```

aborts with an `AssertionError` from `episode_renderer.py:1858`:

```
Joint pair solve failed at rep 0 even at a full-octave follower window
-- a pinned leader/seed conflict (#0054)
```

With the allow-list still in place (baseline), the same brief+seed renders
33 bars, 268 notes, 0 errors. The shift: removing the allow-list admits the
gesture `rhythmic_dotted_4` for the Freude affect (it was in Majestaet/Zorn's
lists, never Freude's). That gesture now leads seed 13's subject; the subject
passes the D013/R015 statement walk (so subject generation accepts it), but
its episode development has no legal joint pair realisation at rep 0, even at
a full-octave follower window, and the renderer asserts.

**Scope is narrow.** The v1.6 acceptance corpus is clean post-removal:
`briefs/full.yaml` seeds 42 and 3331 render with 0 errors; the legacy
`briefs/v1_2_klage_am.yaml` seeds 99 and 2026 render with 0 errors. Only the
legacy `v1_freude_c` seed 13 regresses (and `full` seed 13, which is the
pre-existing #0030 retry-exhaustion case, independent of this).

## Cause

The episode renderer treats an infeasible joint pair solve as a FATAL
assertion (`episode_renderer.py:1858`). A subject that is statement-walk-clean
(subject generation has already returned it) but episode-infeasible has no
graceful path: generation cannot know episode feasibility, and the episode
layer aborts instead of signalling "this subject cannot be realised -- reject
it and regenerate." The #0027 allow-list incidentally kept each affect on a
small set of episode-feasible gestures, masking this. Removing the gate
(correctly -- it was a hard reject on a soft property, L003) exposed it.

This is a **D015 violation**: aborting on a musical/feasibility fault is
wrong -- the failure should be logged and the subject rejected/regenerated so
the full output is still produced for diagnosis. It is independent of the
gesture work; any episode-infeasible subject (however selected) hits it.

## Fix (design, deferred)

Episode infeasibility at rep 0 should propagate as a subject rejection (the
driver retries subject generation with the next seed/candidate), or the
episode joint solve should fall back to a guaranteed-feasible realisation
(D008: prevent at the layer that owns the constraint). Both are
episode-solver-domain changes, deliberately out of scope for the allow-list
removal that surfaced this. Filed so the regression is not silent.
