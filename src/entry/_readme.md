# entry

The **entry renderer** — stamping a planned subject entry into absolute-time notes. The
planner decides which voice enters where, in which treatment and octave; this package
realises that decision faithfully and adds nothing of its own.

- `entry_renderer.py` — the renderer: an `EntrySpec` → `Note`s; `entry_raw` is an entry's unspelled sound, which the
  harmonic planner reads (#0462), rendered into the entry's window (`common.entry_window`) on the parts
  `common.imitative_parts.entry_parts` names (the lead, then the companion the plan seats); `rendered_strettos` records each planned
  `stretto` and `mirror_stretto`'s two parts onto its entry for the mix (`EntrySpec.sounding_parts`, the block
  path's record; nvoice_parts.md S10.6 item 164).
- `entry_renderer_treatments.py` — per-voice raw-line emission for each entry treatment
  (inversion, augmentation, and the rest of the transform vocabulary).
- `entry_renderer_register.py` — register seating and chromatic spelling for the rendered
  entry.

## Outputs

Absolute-time notes for one entry, seated in register and spelled — the exposition and
development material of every imitative Form.
