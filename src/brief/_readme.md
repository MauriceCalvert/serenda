# brief

The **front door of composition**: resolving a terse brief into a fully specified
`ResolvedBrief`. Every knob the planner reads is decided here — nothing downstream guesses,
and external YAML is treated as faulty until validated.

- `brief_resolver.py` — the orchestrator: load the genre and affect files, overlay the brief,
  return the resolved aggregate.
- `brief_resolver_genre.py` — the genre file and its genre-level knobs.
- `brief_keys.py` — the closed key set of a genre file and of a brief (#0380): the keys each reader
  reads, and the refusal of any other at load.
- `brief_resolver_affect.py` — the affect file, parsed and validated.
- `brief_resolver_journey.py` — home key, exordium, key journey, archetype.
- `brief_resolver_instrument.py` — the instrumentation / consort bindings.
- `brief_resolver_tempo.py` — humanisation intensity and playback tempo.
- `vector_resolver.py` — the Occasion / Form / Idiom vector triple from the genre taxonomy.
- `legality_matrix.py` — `data/taxonomy/legality.yaml` loaded, validated and queried. What the
  matrix *says*; `vector_resolver.py` decides what a given brief *resolves to* against it.
- `brief_dump.py` — the resolved brief serialised back out as a `.brief` YAML file, with the
  library subject the piece drew (`drawn_subject`).

## Outputs

One `ResolvedBrief` — the validated input contract for the planner. `brief_dump.py` serialises it
back out as a `.brief` for reproducing a run: the driver writes one per compose, at the subject
draw (so a compose the body refuses still names what it drew, #0377) and again after the body.
