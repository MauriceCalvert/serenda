# brief

The **front door of composition**: resolving a terse brief into a fully specified
`ResolvedBrief`. Every knob the planner reads is decided here — nothing downstream guesses,
and external YAML is treated as faulty until validated.

- `brief_resolver.py` — the orchestrator: load the genre and affect files, overlay the brief,
  return the resolved aggregate. It reads the nested `duetto:` block itself, whose key set is closed
  (#0397, `_DUETTO_KEYS`), and hands the `surface:` block to `surface/surface_recipe.py`, which closes
  its own.
- `brief_resolver_genre.py` — the genre file and its genre-level knobs.
- `brief_keys.py` — the closed top-level key set of a genre file and of a brief (#0380): the keys each
  reader reads, and the refusal of any other at load.
- `brief_resolver_affect.py` — the affect file, parsed and validated. `load_affect_data` is the one
  read every affect reader goes through, `driver_scoring.resolve_tension_curve` included. It closes the
  key set (#0397): `AFFECT_KEYS`. It closed it at TWO levels until #0440 retired the nested
  `interval_vocabulary:` block and three sibling keys -- parsed, validated, and read by nothing
  that writes a note.
- `brief_resolver_journey.py` — home key, exordium, key journey, archetype.
- `brief_resolver_instrument.py` — the instrumentation / consort bindings, and the consort binding's
  single-line stems the canon's voice bodies read (`InstrumentResolution.line_stems`,
  `FormationBinding.single_line_stems`; nvoice_parts.md S10.6 item 158).
- `brief_resolver_tempo.py` — humanisation intensity and playback tempo.
- `brief_resolver_texture.py` — the genre's `texture:` preset: required on a Form that runs a tenure
  law (the spun-path Forms), refused elsewhere, and checked against the brief's voice count and
  contract and the Form's law (prelude_voices.md S4.3).
- `brief_resolver_lead.py` — the imitative lead strategy: a brief's `lead_strategy`, else the genre's
  optional, exact-keyed `lead: {strategy}` block (legal on every genre, stated by every imitative one, and
  validated whenever stated, even where a brief's `lead_strategy` overrides it), else `round_robin` (nvoice_parts.md S10.6 item 119, the parts core's K10). A genre FILE setting
  `lead_strategy` is refused in `brief_resolver_genre._load_and_overlay`, naming the block.
- `vector_resolver.py` — the Occasion / Form / Idiom vector triple from the genre taxonomy.
- `legality_matrix.py` — `data/taxonomy/legality.yaml` loaded, validated and queried. What the
  matrix *says*; `vector_resolver.py` decides what a given brief *resolves to* against it.
- `brief_dump.py` — the resolved brief serialised back out as a `.brief` YAML file, with the
  library subject the piece drew (`drawn_subject`).

## Outputs

One `ResolvedBrief` — the validated input contract for the planner. `brief_dump.py` serialises it
back out as a `.brief` for reproducing a run: the driver writes one per compose, at the subject
draw (so a compose the body refuses still names what it drew, #0377) and again after the body.
