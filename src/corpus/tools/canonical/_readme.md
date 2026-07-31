# corpus / tools / canonical

The **canonical Bach corpus build** — the only writer of `corpus/canonical.db`. It runs as a
numbered phase chain, entire or not at all, ending in a mandatory certify gate. The unit is
the **movement**; the read unit below it is the **actuator**, into which `(track, channel)`
is elided at load and then dropped (E5/E6).

**The chain**

- `canonical_build.py` — the phase driver (invoked by `build_canonical.cmd`).
- `midi_load/` — parsing: one file to given rows, no judgement.
- `work_identify.py`, `catalogue_parse.py`, `foreign_names.py`, `source_names.py`,
  `ordinal_names.py` — identity: `tWork` from the catalogue, including the non-BWV schemes
  (Wq, H, F, BWV Anh), plus filename parsing and the ordinal traps a descriptive name sets.
- `file_plan.py`, `segment_plan.py`, `plan_actuators.py`, `plan_metre.py`, `plan_titles.py`,
  `instrument_map.py`, `file_writer.py`, `load_pass.py` — the merged **load** pass (E17):
  parse → identify → segment → elide → write, or refuse with a named rule. One pass, because
  the entity chain makes three impossible: a note cannot be stored before its file has been
  identified and segmented.
- `canonical_quantise.py` and `quantise_*.py` — the derived note columns. Duration comes from
  the inter-onset interval, never from the MIDI gate; the gate only detects rests. Grid
  recognition, the notated-duration table and movement-scoped rebarring live here.
- `movement_quality.py` — the selection vector, computed and never stored (E14).
- `canonical_select.py`, `selection_engine.py` — `tMovement.preferred` over the
  `(work, ordinal)` sets (E18), decided by a data-driven rule engine with a stored reason.
- `canonical_decorate.py` + `decorate_*.py` — phase 8, the deterministic Tier-1 layer.
- `canonical_interpret.py` + `interpret_*.py` — phase 9, the calibrated Tier-2 layer.
- `canonical_certify.py` — phase 7, the mandatory gate, run LAST: ten structural invariants
  in the module itself plus three layer gates — `certify_fields.py` (inv 11, field
  discipline), `certify_decoration.py` (inv 13), `certify_interpret.py` (inv 14). Never
  omitted. *(The older `certify_*` battery — agreement, counts, junk, structure, selection,
  loss, recount, determinism — was written for the retired `tSource`/`tEncoding`/`tTrack`
  shape and is DELETED, not ported; finding 0222 records the four rules that died with it.)*

**Schema and data**

- `canonical_schema.py`, `canonical_views.py` (`vMovement`, the header/membership surface),
  `canonical_dbio.py`, `canonical_constants.py`.
- `movement_rules.yaml`, `selection_rules.yaml`, `source_exclusions.yaml`, `operator_pins.yaml`,
  `gm_instruments.yaml` — the rules as data.

There is deliberately no `vPiece` view and no voice surface: a stale reader fails loudly
rather than misjoining, and voice separation is refused work, not deferred work.

## Outputs

`corpus/canonical.db` — composers, catalogues, works, files, movements, actuators and notes on
one foreign-key chain, plus the optional facts held as relations (`tNoteJunk`,
`tNoteReleaseDoubt`, `tActuatorInstrument`, `tMovementMetre`, `tFileReject`) and the
`vMovement` / `vMovementStrict` / `vNoteStrict` views — together with the certify report that
gates the build.
