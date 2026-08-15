# exordium

The **exordium** — a piece's opening statement, plus the listening-demo machinery built around
it. Two things live here: the exordium span renderer used by the imitative Form, and a
standalone writer that generates audition clips so the operator can judge opening material by
ear.

**The span renderer**

- `exordium_span.py` — the imitative model's exposition span.
- `exordium_span_assembly.py`, `exordium_span_events.py` — final assembly and per-event note
  materialisation.
- `exordium_span_octave.py`, `exordium_span_register.py` — per-event octave choice and
  per-voice register bands.

**Recipes**

- `exordium_recipe.py` — load and resolve an exordium recipe YAML into concrete events.
- `exordium_recipe_material.py` — resolve a material name into degrees, durations and pitch
  levels.
- `exordium_events.py` — interpret a recipe into a voiced event list.

**Octave and register math**

- `exordium_octave.py` — tessitura band arithmetic.
- `exordium_safe_octave.py` — collision-dodging opening-octave search.

**The demo writer**

- `exordium_writer.py`, `exordium_writer_cli.py` — write listening demos and the cell parade
  from a single generation.
- `exordium_cell_parade.py` — render the top vertical cell pairs as two-voice clips.
- `exordium_perf.py` — performance passes on the raw event list (chord roll, consort spread).
- `exordium_shape.py` — those passes applied in order, then the playability guard on the
  result: no voice may re-attack a pitch it is still sounding.
- `exordium_ccrender.py` — the target-agnostic performance channel: dynamic CC and friends.
- `exordium_buildmid.py` — the MIDI and `.note` writers.
The two runnable pieces moved out under A010: `tools/exordium/exordium_all_keys.py` (run
the writer across every supported key), `tools/exordium/exordium_checker.py` (an automated
quality check on a generated opening), and `tools/exordium/exordium_writer_cli_entry.py`
(the writer's argv entry). `exordium_writer.py` stays here as the FACADE its 24 importers
resolve public names through.

## Outputs

Exordium span notes for the imitative Form, and — from the writer — `.mid` and `.note`
audition clips of openings and cell pairs, in one key or across all of them.
