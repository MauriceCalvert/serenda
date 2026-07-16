## 2026-07-16 (12:39) — Item 3 harder detectors: D.trade/imitate + R.roleBraid

Added the harder DETECT device/rule detectors on top of the item-3 core (@6439ec9). Branch
s/industrialise-analysis (worktree), uncommitted.

- D.trade -- the running/fortspinnung texture marker (>=2 voices each running the fast subdivision
  across a bar-run). The decorator tags the texture, not a literal carrier-swap
  (grammar_yaml_schema.md:130), so DETECT scopes it to that observable marker; single-voice pieces
  have no 2nd voice -> no trade (honest). detect_eval: D.trade R=0.85 (382/448 model bars) -- the
  biggest device recall win, and it validates the honest scoping (the marker matches how the model
  actually assigned D.trade).
- D.imitate -- a basic head-contour restatement in another voice after a lag (the real imitative
  core stays deferred, as in the executor). R=0.23.
- R.roleBraid -- >=60% of body bars braid a running voice with a held one.
- D.modulate DEFERRED (honest, L021): from home-relative degree labels there is no reliable
  key-area signal (ii/vi look like a tonicisation); a noise detector would be a degrading fallback.
  Needs real key-area tracking (a DB/harmonic enhancement).

Device micro-recall 0.07 -> 0.23. New module detect_texture; detect_devices/rules extended.
lawcheck clean; 65 analysis tests pass (no regression). Falsifiable fixtures: single-voice has no
D.trade; the bass restating the head -> D.imitate; a running+held bar-pair -> R.roleBraid.
