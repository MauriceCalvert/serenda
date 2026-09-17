# rhetoric

**The affect / rhetoric layer's data home.** Two files here, plus the `affects/` subfolder.
An *affect* (the named passion a genre is composed in) supplies mode, tempo character,
interval vocabulary and a default tension curve; the file here holds the named dramaturgic
arcs a piece may follow (`tension_curves.yaml`). The affect definitions themselves are one
file each under `affects/` — see `affects/_readme.md`.

Nothing here is auto-loaded; each file has a distinct consumer named below.

The kopfmotiv rhythm catalogue `km_rhythm_templates.yaml` is retired (#0419, 2026-09-16): its
selector had no caller once the joint subject path was deleted
(`docs/Tier3_Design/counterpoint_solver_legal_set.md` §11.14).

## tension_curves.yaml

**Named dramaturgic-arc templates** — piecewise-linear tension curves the arc planner
samples per bar. Loaded by `planner/arc_planner.py` (`load_tension_curve`) and selected by
`driver_scoring.resolve_tension_curve`: the brief's `tension_curve` field wins if present,
else the affect's `default_tension_curve` (see `affects/_readme.md`). The sampled curve
drives the `DramaturgicArc` (climax bar, register apices) and, through it, register and
episode-tension planning.

- **Top-level keys** — the curve names. The eight affects reference `arch`, `cumulative`,
  `dramatic`, `calm`, `dance`, `episodic`; any name a brief or affect cites must exist here
  or the load asserts. `dance` is by convention reserved for dance genres (header note); the
  reservation is not enforced in code.
- **`points`** — the only key under each curve. A list of `[position, tension]` pairs.
  `arc_planner.load_tension_curve` validates: at least two points; `position` runs `0.0` at
  the first pair to `1.0` at the last, strictly ascending; every `tension` in `[0.0, 1.0]`.
  Positions are normalised piece-position (0 = first bar, 1 = last); tension is interpolated
  linearly between control points and sampled once per bar.

## tempo_terms.yaml

**The tempo words and the speed each means** -- the one table `planner.tempo.derive_tempo_bpm` derives a
piece's playback bpm from (finding #0065), loaded and validated by `planner/tempo_terms.py`. Its words are
also the closed set an affect's `tempo_term` (or a genre/brief override) may name.

- `reference_notes_per_bar` -- the density the speeds are quoted at (prevailing notes per counted span: the
  bar of a simple metre, one dotted-quarter beat of a compound one).
- `terms` -- word -> quarter-note bpm at that density, **slowest first** (the loader refuses a word out of
  order). The slow end (Grave 54; Largo, Larghetto, Adagio in equal ratios up to Andante 84) was set by ear
  on 2026-09-17; the file's comments carry each value's history.
- `alla_breve_floor` -- `{half_bpm, term}`: the ear-set minimum half-note beat of a /2 metre, set on `term`;
  a slower word is floored below it in proportion, so the slow words keep their order.

## affects/

One file per named affect (`freude.yaml`, `klage.yaml`, ...). Schema and consumer are
documented in `affects/_readme.md`.
