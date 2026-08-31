## 2026-08-31 (22:45) — reaper_render: LUFS-I loudness normalise to -23 LUFS

Replaced the render-edge leveling in tools/reaper_render.py: the fixed uniform
+11 dB makeup gain (_RENDER_MAKEUP_DB) is now a LUFS-I loudness normalise (ITU-R
BS.1770-4 integrated loudness, via pyloudnorm) to _TARGET_LUFS = -23.0 (EBU R128).

Still a SINGLE UNIFORM gain, so it preserves every per-voice level_db seat exactly
like the makeup it replaces (unlike a peak-normalise, which the operator rejected
2026-07-09 for re-pinning the loudest bass note). Difference: instead of a fixed
gain it applies the gain measured to hit -23 LUFS, so every render lands at the
SAME perceived loudness instead of a quiet render staying quiet. Kept the -0.5 dBFS
peak-ceiling clamp (a genuine safety net; at -23 LUFS it binds only on pathological
crest factors). Guards added: reject digital silence, reject a sub-0.4s render (too
short for a BS.1770 gating block), reject a signal that gates out to -inf LUFS.

Dependency: pyloudnorm==0.2.0 added to pyproject.toml (pulls scipy).

Docs updated in the same commit (no drift): workflow/runbook.md, src/publisher/_readme.md,
and the UNIFORM-gain rationale in data/consorts/harpsichord{,3,4}.yaml.

Verification (gate):
- validate.py: OK 338 findings valid.
- tests/reaper_render_test.py: 23 passed (3 new falsifiable property tests -- lands
  on target for a quiet AND a loud input; clamps a high-crest signal under the
  ceiling; rejects digital silence).
- lawcheck --new-only: clean; M008 SLOC not tripped by the additions.
- Real-material confirmation: a copy of an existing 86.7s sinfonia render
  (-23.06 LUFS) normalised to exactly -23.00 LUFS, peak -9.6 dBFS, PCM_16 subtype
  preserved.

Not run: a fresh REAPER render (needs REAPER; that is the operator's audition step).
The normalize function was confirmed directly on real rendered audio instead.
