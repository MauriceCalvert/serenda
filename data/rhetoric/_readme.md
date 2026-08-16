# rhetoric

**The affect / rhetoric layer's data home.** Two files here, plus the `affects/` subfolder.
An *affect* (the named passion a genre is composed in) supplies mode, tempo character,
interval vocabulary and a default tension curve; the two files here are the metre-agnostic
rhythm shapes a subject head may take (`km_rhythm_templates.yaml`) and the named dramaturgic
arcs a piece may follow (`tension_curves.yaml`). The affect definitions themselves are one
file each under `affects/` — see `affects/_readme.md`.

Nothing here is auto-loaded; each file has a distinct consumer named below.

## km_rhythm_templates.yaml

A **kopfmotiv (head-motif) rhythm catalogue**, keyed by `rhythmic_archetype`. Loaded and
validated by `theory/rhythm_km_templates.py` (`_load_km_templates`), then consumed by the
subject generator through `enumerate_km_rhythm_patterns` (`subject_generator/
generate_seed_setup.py`, `spun_cell.py`). Each template is a rhythmic CHARACTER, not a
pitched motif — a head's rhythm is a metre-agnostic PROPORTION and these lists are 4/4's
grid instantiation of it; for a metre whose authored set is empty the selector down-scales
the ratio onto that metre's grid.

- **Top-level keys** — the four `rhythmic_archetype` values, exactly the closed set
  `VALID_RHYTHMIC_ARCH` in `brief/brief_resolver_affect.py`: `running`, `dotted`,
  `suspensive`, `mixed`. An affect's `rhythmic_archetype` selects the bucket; a key here
  that is not one of the four is dead (never selected), a missing one starves that archetype.
- **Each value** — a non-empty list of patterns. A pattern is a list of duration strings
  (`["1/2", "1/8", "1/8"]`). The loader asserts the value is a list and each pattern is a
  list; every duration is parsed as a `Fraction` and **must be in `VALID_DURATIONS`**
  (`theory/sg_constants.py`) or the load throws. Patterns run 3 or 4 notes today (the
  `KM_MIN_NOTES` / `KM_MAX_NOTES_OFFSET` zone); the inline comments (`# held attack then
  run`, etc.) are documentation only, never parsed.

There is no default and no per-metre variant in this file: it is one authored grid
instantiation per archetype, and the selector derives every other metre from it.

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
