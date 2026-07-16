## 2026-07-16 (22:52) — Surface-algebra design doc (note-making primitive library)

2026-07-16: Wrote docs/Tier3_Design/surface_algebra.md -- the design for making a new
sub-genre a DECLARATION over reusable note-making primitives instead of a new set of
renderers (the "hours -> minutes" fix, prompted by the arioso build's 1.5M-token whack-a-mole).

Thesis: one recipe-driven render_surface replaces the 9 bespoke composition_model.render_body
methods; a genre YAML `surface: {rhythm, deployment, accompaniment, voicing}` block picks
primitives from declarative tables (A001/A002/A003/D005 finally reaching the last unshared
layer). Grounded on src/realizer/ (already a _REALIZERS table for figuration verbs) -- the
algebra generalises it to rhythm/deployment/accompaniment/voicing+register. Coverage proven
for the 5 lead+accompaniment/figuration genres; imitative/fugue (solver-voiced counterpoint)
are an honest boundary that keep their own render_body. Folds in the tractability discipline:
each primitive ships a construction contract (ensure at the mint point) + a standalone
isolation harness. Strangler-fig extraction seeded from the arioso primitives; acceptance =
next sub-genre as a recipe, timed in minutes. Design only -- no code yet.
