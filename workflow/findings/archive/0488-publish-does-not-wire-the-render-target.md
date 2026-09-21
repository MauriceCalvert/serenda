---
id: 488
slug: publish-does-not-wire-the-render-target
severity: medium
disposition: implemented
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

## Resolution

`--target` and `--humanise` now ride through `--publish`, and the bundle's render carries the
matching dynamics guard.

- `publish_piece` gained `target: str | None` and `humanise_profile: str`. It loads the target,
  hands it to `compose(target=...)`, and hands `render_flac` the guard decision. Defaults
  (`None` / `HUMANISATION_DEFAULT_PROFILE`) leave the old path unchanged.
- The rule the two edges shared by copy is now one function -- `humanisation.target.
  flat_dynamics_allowed(RenderTarget | None)` (L017). `tools/compose_flac.flat_dynamics_allowed`
  keeps its name-taking signature and defers to it.
- `tools/compose_run._run_publish` drops the refusal and passes both flags. It gained one:
  **`--mechanical` beside `--publish` is refused** -- a mechanical render carries no dynamic at
  all, so publishing one would ship the dead-flat reading by a second route.
- `publish.cmd` (`tools/publish_folder.py`) gained the same two flags. A `.brief` records
  neither -- they live past the engraved surface -- so a folder's performance pair must be
  re-stated there; this was the path the finding was found on.

**Confirming run** (predicted, then run once). `publish_piece(genre=cello_prelude, home_key=C,
seed=1002, tempo=59, target=vpo_ks, humanise=cello/cantabile)` into a temp publish dir:

| | |
|---|---|
| bundle | 42 bars, 643 notes, 0 errors, 0 warnings, 12.2 MB `.flac` |
| `.human.mid` CC through the target | **CC1 x 743**, CC7 x 2 |
| `.human.mid` CC with no target | CC7 x 2 only |
| engraved `.note`, target vs none | **byte-identical** |

So the dynamic curve reaches the published MIDI, the render kept `reaper_render`'s moving-CC
guard (`allow_flat_dynamics=False`) and still produced audio, and the target touches the
performance only -- never the notes.

Tests: `tests/publish_performance_test.py` (11 cases) pins the rule on both modes and on the
whole shipped target roster, both wiring seams (what `compose` and `render_flac` were handed),
and the two CLI refusals. Its must-reject fixtures are the cc-mode target that must NOT lift
the guard and the `--mechanical --publish` run.

Docs updated in the same commit: `workflow/runbook.md` S4, `src/publisher/_readme.md`,
`tools/composition_guide/digests.json`, and the stale "no cc dynamic target is wired into the
publish path yet" comment in `src/publisher/render.py`.
