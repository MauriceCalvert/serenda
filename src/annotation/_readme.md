# annotation

The **rehearsal-mark layer**: turning a composed piece's plan into readable annotation — a
header block stating what was planned, and running marks and spans naming what the music is
doing bar by bar. Built as one pure function of the plan, so the annotation cannot drift from
the composition it describes.

- `model.py` — the annotation IR.
- `annotation_build.py` — the builder; `build_header.py` the plan header block, field by field;
  `build_running.py` the running marks (boundaries) and spans (roles). All three take the piece's
  FORMATION (`Scoring.formation`): a part is named by its label (`Formation.label_of`), and a
  figuration genre's Thematic spans sit on the first span's owner part (`lead_part`, else the
  formation's first part) -- nvoice_parts.md S10.6 items 87-88, since the parts core's K9a.
- `formation_line.py` — Bob's FORMATION line (which instrument plays each track, which tracks one
  player plays), derived from the formation binding (nvoice_parts.md S8.3). `formation_line_of_binding`
  is the one place it is built from a resolved binding (each instrument's `label:` read from its data
  file): the driver writes it beside every composed `.note` as `<stem>.formation` (since the parts
  core's K9c), and `tools/print_formation_line.py` prints it for a `.brief`.
- `tonal.py` — the tonal-plan derivations the header, marks and validator share.
- `tonal_bands.py` — the two piece-anchored band lines (S5a): the key journey with its
  extent, and one chord label per `HarmonicGrid` slot. Both folded from the grid.
- `provenance.py` — run provenance stamped into the header.
- `vocab.py` — the canonical surface forms, and the ASCII → glyph upgrade.
- `annotation_render.py` — the ASCII text sink.
- `validate.py` — the validator: the label must match the music. A mark that claims something
  the notes do not do is a fault, not a cosmetic slip.

## Outputs

The annotation IR, rendered as ASCII text or emitted into the engraved score through the
LilyPond annotation sink in `output/annotation_ly.py`; and the FORMATION line, which the driver
writes as the `<stem>.formation` sidecar (`driver_outputs._write_formation`).
