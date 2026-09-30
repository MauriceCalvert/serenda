# midi

**Subject serialisation and the per-subject demonstration** — relocated from `subject_generator`
in retirement Phase 3: load-bearing shared output infrastructure (the render, `exordium` and
`driver` paths draw its constants and helpers), not part of the retired subject generator.

**The demonstration layout (one source)**

- `subject_demo.py` — `build_demo`: the per-subject DEMO, one labelled section per capability (the
  subject alone, the countersubject alone, the upright pair, the certified double-counterpoint
  exchanges, the direct and mirror strettos with the leader playing its composed line, the inverted
  subject). The ONE source of the section layout: the MIDI/`.note` writers and the score writer
  (`output.subject_demo_pdf`) both read it.
- `subject_demo_seat.py` — tessitura seating by whole octaves, and the accidental-free canonical key of
  a subject's mode (C major / A minor).
- `subject_demo_timeline.py` — `DemoTimeline`: seated sections of note events, a one-bar gap apart,
  with each section's marker and clefs.
- `triple_demo.py` — the three-voice demo's seating of the certified S / CS1 / CS2 orderings
  (certification itself is `counterpoint.certify`).
- `subject_line_sheet.py` — the BARE-SUBJECT sheet for Bob's blind reads (subject_quality_first.md P1,
  2026-09-29): `subject_alone_rows(pair, brief)` returns exactly `build_demo`'s first section, "the
  subject alone", as note events on the lead channel from onset 0 — one track, taken from the one
  layout source (A007), never re-realised. `tools/bob_subject_sheet.py` writes them as single-track
  `.note` files under unguessable tokens with the shared `.note` writer
  (`exordium.exordium_writer.NOTE_WRITER`, `write_note`'s column layout).

**The writers**

- `subject_writer.py` — the facade: re-exports the public names of its siblings.
- `subject_writer_shared.py` — the tick / velocity / octave constants and the primitive voice helpers.
- `subject_writer_events.py` — `_build_events`, the demo event list (delegates to `build_demo`).
- `subject_writer_midi.py` — `write_mid` / `write_note`.

## Outputs

A subject pair's demo `.mid` / `.note` (the committed library's prize demos under
`data/counterpoint/subjects/`), and the bare-subject `.note` sheets of a Bob read.
