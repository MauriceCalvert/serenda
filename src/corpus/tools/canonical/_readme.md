# corpus / tools / canonical

The **canonical Bach corpus build** — the only writer of `corpus/canonical.db`. It runs as a
numbered phase chain, entire or not at all, ending in a mandatory certify gate. The unit is
the **movement**; the read unit within a source is the `(track, channel)` stream, which is
given rather than inferred.

**The chain**

- `canonical_build.py` — the phase driver (invoked by `build_canonical.cmd`).
- `midi_load/` — phase 0: pure import of MIDI sources.
- `work_identify.py`, `catalogue_parse.py`, `foreign_names.py` — phase 1: `tWork` from the
  catalogue, including the non-BWV identity schemes (Wq, H, F, BWV Anh).
- `movement_segment.py`, `segment_plan.py`, `segment_writer.py`, `segment_index.py`,
  `source_names.py`, `ordinal_names.py` — phase 2: movement rows and encoding tick windows,
  with filename parsing and the ordinal traps a descriptive segment name sets.
- `canonical_quantise.py` and `quantise_*.py` — phase 4: the derived note columns. Duration
  comes from the inter-onset interval, never from the MIDI gate; the gate only detects rests.
  Grid recognition, the notated-duration table, segment-aware rebarring and stream splitting
  live here.
- `encoding_quality.py` — phase 5: the per-encoding quality vector.
- `canonical_select.py`, `selection_engine.py`, `canonical_reselect.py` — phase 6:
  `is_canonical`, decided by a data-driven rule engine with a stored reason.
- `canonical_certify.py` and `certify_*.py` — phase 7: the twelve invariants, from no-silent-loss
  and partition sanity to field discipline, determinism and full count crosschecks. Never omitted.

**Schema and data**

- `canonical_schema.py`, `canonical_views.py` (`vMovement`, the header/membership surface),
  `canonical_dbio.py`, `canonical_constants.py`.
- `movement_rules.yaml`, `selection_rules.yaml`, `source_exclusions.yaml`, `operator_pins.yaml`
  — the rules as data.

There is deliberately no `vPiece` view and no voice surface: a stale reader fails loudly
rather than misjoining, and voice separation is refused work, not deferred work.

## Outputs

`corpus/canonical.db` — sources, works, movements, encodings, tracks and notes, plus the
optional facts held as relations (`tNoteJunk`, `tNoteReleaseDoubt`, `tSegmentReject`) and the
`vMovement` / `vNoteStrict` views — together with the certify report that gates the build.
