---
id: 478
slug: a-brief-stated-metre-or-subject-length-is-silently-ignored-where-the-genre-draws-it
severity: medium
disposition: open
scope: brief.brief_resolver_metre, brief.brief_resolver_subject_length, composition_model.device_schedule_model
rules: [L021]
blocked_by: []
---

# A brief-stated metre or subject length is silently ignored where the genre draws it

## Problem

Two brief keys are accepted and do nothing on the genres that draw them -- the "input that looks accepted
and does nothing" failure `tools/compose_brief_args.py` exists to refuse:

* **`metre`.** `brief_resolver_metre.metre_palette` treats the merged `metre` as the metre of a genre with
  NO figure pool. Where the genre has one (`prelude`, `toccata_prelude`, `prelude_arch`), the seed draws
  from the pool and a brief's `metre: [2, 4]` is never read.
* **`subject_length_bars`** on a device_schedule genre. `brief_resolver_subject_length` returns the
  model's `declared` length when the brief states one; `DeviceScheduleModel.resolve_knobs` supplies an
  inert 1 regardless of the brief, so a brief's value is dropped.

Every `.brief` a compose writes states both, so a re-compose from a `.brief` (`publish.cmd`) reads them
too: the pinned metre is re-drawn from the seed, which reproduces it only while the palette is unchanged.
When the palette changes -- as on 2026-09-17, when the prelude's close filter unlocked 2/2 and 9/8 -- a
re-compose silently draws a different metre than the `.brief` says, and only the note-identity check
catches it.

## Repro

`compose --genre prelude --seed 34` writes a `.brief` naming its drawn metre. Edit that metre to another
pool metre and re-compose from the file: the piece keeps the seed's metre.

## Fix sketch

A ruling first: should a brief PIN these on a drawing genre (then the pin must still pass the close
filter -- `final_coverage.final_drawable` -- and be refused, naming the gap, when it does not), or be
refused outright as meaningless there? Either way, never silently ignored.
