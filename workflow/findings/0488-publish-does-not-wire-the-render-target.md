---
id: 488
slug: publish-does-not-wire-the-render-target
severity: medium
disposition: open
scope: tools/compose
rules: []
blocked_by: []
---

# `--publish` cannot render through a target, so a sustained consort publishes a flat performance

`compose.py --publish --target vpo` refuses: *"--target is not yet wired into --publish (publish_piece
composes with no target)"* (`tools/compose_run.py`). The publish bundle's `.flac` is therefore always the
velocity-only render.

For a PLUCKED consort (harpsichord, organ) that is correct -- the path is velocity-only by nature. For a
SUSTAINED one it is not: only a cc-mode target (VPO, SINE) carries the CC1 dynamic curve, and
`reaper_render.py` refuses a sustained render without one, naming it *"this render would be dead-flat"*.
So the audition a listener approves and the bundle that gets published are different performances of the
same notes.

## Repro

```
compose.py --genre cello_prelude --home-key C --seed 1002 --tempo 59 --target vpo --publish   # refused
compose.py --genre cello_prelude --home-key C --seed 1002 --tempo 59 --publish                # flat
```

Found publishing `002_Cello_prelude_C_Major_Cello_solo` (2026-09-18): the bundle is correct in every other
respect (0 errors, full .note/.mid/.mxl/.pdf/.brief/.trace), and its `.flac` is the flatter reading.
