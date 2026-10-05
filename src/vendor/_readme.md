# vendor

**Third-party and inherited code**, kept apart from the project's own source so the boundary is
visible. Vendored code is not held to the project's coding laws — it is opted out of the
lawcheck (`# lawcheck: vendored`) rather than rewritten.

- `barok/` — the inherited *barok* codebase: the corpus data layer, the `diatonic` analysis
  package, and a general MIDI/music utility library. **Read-only**: when project code needs
  different behaviour, it wraps or replaces the vendored call at its own edge rather than editing
  in place.
- `ly2video/` — [ly2video](https://github.com/aspiers/ly2video) (GPL-3), the score-video renderer
  behind `publish --video`. Unlike `barok/` it is a **maintained fork**: it was copied at upstream
  `23f7e5c` and is fixed AT SOURCE (Python 3.14, Windows, new options), every change listed in its
  own [`_readme.md`](ly2video/_readme.md) as the GPL requires. It is run only as a separate
  process (`python -m vendor.ly2video.cli`), never imported by Serenda code — that boundary keeps
  Serenda outside the GPL.

## Outputs

None of their own — `barok/` is a dependency, used by the corpus tooling and by analysis code that
predates the current harness; `ly2video/` writes the video file its caller names.
