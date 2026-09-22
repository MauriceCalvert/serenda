## 2026-09-20 (15:58) — 0488 landed: publish renders through its target

Findings drain, unattended (operator: commit/merge/ff/prune authority, Bob for musical calls).

#0488 is implemented and ff'd onto master at 5fc28adc.

WHAT WAS WRONG. `--publish` asserted `not args.target` and hardcoded
`humanise_profile=HUMANISATION_DEFAULT_PROFILE`, so a published `.flac` was always the
velocity-only render. For a plucked consort that is correct by nature; for a sustained one
only a cc-mode target carries the CC1 dynamic curve, so the piece the operator auditioned
through `--render --target vpo` and the bundle that shipped under its name were different
performances.

WHAT LANDED.
- `publish_piece(..., humanise_profile, target)`: loads the target, hands it to `compose`,
  hands `render_flac` the matching `allow_flat_dynamics`. Defaults unchanged.
- The rule the two edges held by copy is now one function, `humanisation.target.
  flat_dynamics_allowed(RenderTarget | None)` (L017). `compose_flac`'s name-taking version
  defers to it.
- Found in the same seam and folded in (way_of_working: a bug in the work at hand, not a
  finding): `--humanise` was silently ignored by `--publish` too, and `--mechanical` beside
  `--publish` was accepted -- it carries no dynamic at all, so it is now refused by name.
- `publish.cmd` (`publish_folder.py`) gained both flags: a `.brief` records neither, and that
  is the path the finding was found on.

THE CONFIRMING RUN (predicted first, run once, no surprise). Publishing cello_prelude C/1002
at tempo 59 through `vpo_ks` + `cello/cantabile`, into a temp publish dir:
  bundle              42 bars, 643 notes, 0 errors, 0 warnings, 12.2 MB .flac
  .human.mid, target  CC1 x 743 (the dynamic curve), CC7 x 2
  .human.mid, none    CC7 x 2 only
  engraved .note      byte-identical either way
So the curve reaches the published MIDI, the render kept reaper_render's moving-CC guard ON
and still produced audio, and the target touches the performance only.

TESTS. `tests/publish_performance_test.py`, 11 cases: the rule on both modes and over the
whole shipped target roster, both wiring seams (what `compose` and `render_flac` were handed),
and the two CLI refusals. Must-reject fixtures: the cc target that must NOT lift the guard,
and `--publish --mechanical`.

DOCS in the same commit: runbook S4, `publisher/_readme.md`, the composition-guide digest, and
the stale "no cc dynamic target is wired into the publish path yet" comment in `render.py`.

Gates: lawcheck --new-only clean, validate 468, 83 targeted tests green.
