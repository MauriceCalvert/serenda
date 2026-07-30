# corpus / pipeline

The **head-gesture miner** — the pipeline that turns a composer's opening bars into a mined
gesture vocabulary. It reads the `.note` samples, not the DB: openings are the one place the
`.note` route is the right one.

- `notesload.py` — the `.note` reader (a `## key value` header plus a note-per-row CSV of
  offset, duration, bar, beat, pitch).
- `opening.py` — the opening-window value types and grid helpers shared by loaders and miner.
- `collect.py` — the per-composer chain: load → mine → collapse → score.
- `mine.py` — aggregate opening windows by signature; discovery and emission kept separate.
- `distinctiveness.py` — cross-composer distinctiveness, the component that makes a gesture
  characteristic rather than merely common.
- `quality.py` — the junk gate on mined figures.
- `bridge.py` — bridge a mined pattern into a `head_gestures.yaml` entry.
- `vocab_emit.py` — emit mined contour figures as the `vocab/*_gestures.yaml` documents.
- `render.py` — render mined shapes to MIDI so the operator can audition them.
- `inferred_keys.py`, `corpus_io.py`, `constants.py` — key helpers, the sample-generation DB
  special case, and the miner's tunables.

## Outputs

`vocab/<composer>_gestures.yaml`, `head_gestures.yaml` entries, and audition MIDI of the
mined shapes.
