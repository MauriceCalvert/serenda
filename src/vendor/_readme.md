# vendor

**Third-party and inherited code**, kept apart from the project's own source so the boundary is
visible. Vendored code is not held to the project's coding laws — it is opted out of the
lawcheck rather than rewritten.

- `barok/` — the inherited *barok* codebase: the corpus data layer, the `diatonic` analysis
  package, and a general MIDI/music utility library.

Treat everything here as read-only. When project code needs different behaviour, it wraps or
replaces the vendored call at its own edge rather than editing in place.

## Outputs

None of its own — it is a dependency, used by the corpus tooling and by analysis code that
predates the current harness.
