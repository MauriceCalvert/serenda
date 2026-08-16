## 2026-08-16 (09:50) — Design note: idiom as a Form-scoped schedule (proposal against axes.md)

Wrote docs/Tier3_Design/form_scoped_idiom.md -- a PROPOSAL (analysis only, no code) capturing
the operator's design question: should the per-span `figure_family` on device_schedule be
recognised as `idiom` at its native cardinality, since "a piece can have 1 or more, same vehicle"?

Thesis: axes.md already classifies idiom as a DISTRIBUTION "scheduled across the piece" (:60,
:108), so "one or more per piece" is the axis's native shape and the single-value case is the
collapsed one. device_schedule does not "admit no idiom" (#0306 Route A's wording) -- it carries
a SCHEDULE of idioms, realised span by span by figure_family. #0306's fix stays correct (no genre
prints a surface its notes lack); only its framing is challenged.

The proposal rests on ONE ruling: is idiom a single global vocabulary (VALID_IDIOMS, ratified
stable API per genre_taxonomy.md 9.2) or a per-Form vocabulary? It requires the second -- shapes
for ritornello/periodic, spin-families for device_schedule -- which retires the global list, a
Tier-1 API change. legality.yaml already keys legal_idioms by Form, so the machinery half-exists.

Honest gaps recorded: idiom would name a different KIND of value per Form (shape vs texture); it
does NOT give the prelude arpeggios (that is the cell/grammar slice, orthogonal); header/annotation
format for a span schedule is unspecified; migration cost unestimated; the distribution WEIGHTING
is unmeasured.

Needs an operator ruling against axes.md before any code. Not implemented, deliberately.
