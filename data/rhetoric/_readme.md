# rhetoric

**The affect / rhetoric layer's data home.** One file here, plus the `affects/` subfolder.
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

## affects/

One file per named affect (`freude.yaml`, `klage.yaml`, ...). Schema and consumer are
documented in `affects/_readme.md`.
