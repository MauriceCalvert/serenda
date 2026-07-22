---
id: 0186
slug: gestureseed-missing-minor-affinity-field
severity: high
disposition: implemented
scope: src/theory
rules: [E008]
blocked_by: []
---

# GestureSeed is missing the `minor_affinity` field its own selector reads/writes

`src/figuration/melody_core/melody_head.py` **constructs** `GestureSeed(...,
minor_affinity=_minor_affinity(g.get("habitat")))` (line 76) and **reads**
`s.minor_affinity` in the head selector (line 154), but the `GestureSeed` dataclass
(`src/theory/gestures_seed_build.py`) never declared the field — an incomplete change.
Any compose path through `melody_head` (melody-core genres: `prelude_arch`,
`prelude_fortspinnung`, arioso, …) therefore crashed:

```
TypeError: GestureSeed.__init__() got an unexpected keyword argument 'minor_affinity'
```

## Repro

```
python tools/compose.py --genre prelude_fortspinnung --home-key C --seed 1000 --out <dir>
```
crashes in `melody_head._seed` (and `tests/prelude_arch_form_test.py`,
`tests/melody_core_test.py`, `tests/gesture_vocab_port_test.py` all fail on collection/run).

## Resolution

Fixed at source: added the missing field to the frozen dataclass with a `None` default
so the mode-bias is optional and the other construction sites (arioso_renderer,
melody_core, surface_render, gestures_seed_build) are unaffected:

```python
minor_affinity: float | None = None
```

This activates the *already-written* head selector filter (melody_head:154,
`s.minor_affinity is None or (s.minor_affinity >= 0.5) == target_minor`), which biases
seed choice toward the target mode — previously dead because the genre crashed before
reaching it. `prelude_arch_form_test` (9), `melody_core_test`, and
`gesture_vocab_port_test` now pass. This is a **behaviour-activating** fix (melody-core
genres compose where they previously crashed), independent of the verb→figure rename in
the same branch. It exposes a separate pre-existing quality issue —
[[0187-spun-applied-dominant-register-leap]].
