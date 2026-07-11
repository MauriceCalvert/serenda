## 2026-07-11 (15:16) — Gesture-stream deployment + first ear-probe (finding #118 D3 P3)

P3 down-payment (finding #118 D3): the deterministic grammar DEPLOYMENT + a first ear-probe.
On s/gesture-stream.

WHAT: analysis/gesture_deploy.py + tests/gesture_deploy_test.py. deploy_plane/deploy turn a
frozen GestureGrammar into a per-bar verb sequence DETERMINISTICALLY -- the freeze-not-sample
rule (gesture_stream_method.md S5): each step picks the (bar mod k)-th ordered_preference of the
previous verb's continuations (V001 position dispatch, top-3 spread), no RNG. Grammar-faithful,
deterministic, does NOT collapse to a fixed point (the design S9-#1 "reads mechanical" risk,
addressed at the logic level).

VERIFY: lawcheck clean; 6 tests (deterministic, opens on marginal top, stays within grammar,
does not collapse, marginal fallback, both voices/planes).

FIRST RENDER (ear-probe, D:\Downloads\gesture_deterministic\): drove the proven prove_v2
realisation frame with the DETERMINISTIC deployment (scratchpad probe, not shipped) for bach +
telemann. bach = 26 melody notes (sparse), telemann = 61 (busy) -- the grammar difference is
audible. Answers S9-#1 "does deterministic deployment sound mechanical?" by ear.

NOT DONE (D3 remainder, next session): the real verb->notes realiser over the shared grid +
GestureStreamModel (mirrors PeriodicModel) + GestureStreamPlan on the spec + registry + genre
YAML + render through compose(). See handoff prompt.

CHAZ: the deployment restores plan-first determinism (no runtime Markov); the realiser + model
are the remaining reuse-the-grid build, ear-gated.
