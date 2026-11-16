# output

The **notation subsystem** — engraving a composed piece as a readable score. `engrave.py` is
its one entry point. Two backends are written from a single frozen input: MusicXML as the
interchange floor, LilyPond as the finish.

**Input**

- `score_source.py`, `score_types.py` — composed score → the frozen writer input.

**Spelling and accidentals**

- `spelling.py` — enharmonic letter spelling, the first thing a reader notices. Output is
  context-decided: a raised degree spells sharp, a lowered one flat, and a flat key spells with
  flats. `spell_member` spells a chord member by its own letter, with no neighbour rule.
- `score_spelling.py` — one part's spelling: its LINE notes (`theory.voice_line`) through
  `spell_voice`, its chord members through `spell_member` (G3d design S7.3).
- `pitch_letters.py` — diatonic letter arithmetic; `accidental_state.py` — the accidental state
  machine; `courtesy*.py` — cautionary accidentals and their per-bar triggers;
  `key_notation.py` — key signatures.

**Layout resolution** — physical position decides, never voice identity (a texture preset's HOME
staff is planned, `staff_home_planned`; its excursions still follow the sounding register):

- `staff_layout.py`, `staff_assign.py`, `staff_excursion.py`, `staff_geometry.py` — staff
  assignment by register, with excursions and ledger arithmetic; `staff_home_planned.py` — a
  texture preset's home staves from the plan (the register frame's home centre; a frameless one refused), never the median; `part_staff.py` — the
  staff a part's BODY seats it on where the register cannot say (an exact split, a rest-only voice): the
  body's first part upper, every other part lower; `staff_clef.py` — a solo
  (`single_staff`) part's ONE clef, read off its register and shared by the layout and both writers.
- `stem_assign.py` — stem direction by position (a chord by its farthest member, opposed by its
  top); `beam_assign.py`, `beam_units.py` — beam roles and groups; `chord_group.py` — same-voice
  chords (the lowest member the notation anchor, never the line); `chord_staff.py` — one staff per
  chord (every member on its anchor's staff, after A1); `cross_staff.py` — cross-staff flagging.
- `bar_geometry.py` — bar arithmetic with anacrusis; `rhythm_split.py` — beat-revealing duration
  splitting; `rest_fill.py` — gap filling; `layout_types.py` — the tag vocabulary and `ResolvedLayout` (the tags plus each voice's A1 home, the one
  home both writers read).

**Backends**

- `musicxml_writer.py`, `mx_measure.py`, `mx_note.py`, `mx_support.py`, `mx_front_matter.py`,
  `musicxml_file.py` — MusicXML 4.0, plain or compressed.
- `lilypond_writer.py`, `ly_score_frame.py`, `ly_staves.py`, `ly_voice.py`, `ly_note_tokens.py`,
  `ly_pitch.py`, `annotation_ly.py` — LilyPond, including the annotation sink.
- `pdf_compile.py` — compile the `.ly` to PDF at the IO edge.
- `engrave_book.py` — a multi-movement WORK as one book: each movement laid out by `engrave.laid_score` as a single piece is, its own `<stem>.m<k>.mxl`, and one `.ly` of the movements' scores in order under the work's title, each with its heading (the capriccio publish, `publisher/publish_work.py`).

**Validation and render-time**

- `layout_check.py`, `layout_check_rules.py` — the falsifiable REJECT validator.
- `ornament_realise.py` — ornament realisation into the rendered `.mid`, after the score.
- `note_lines.py` — the `<stem>.lines` sidecar beside the `.note` (G3d design S7.1): `write_lines` names each
  same-track chord's line note where it is not the group's lowest (no such chord, no file); `mark_lines` decodes a
  re-read `.note` with it (the line row unmarked, every other row of a chord a grip tone), read by
  `tools/check_piece_cli.load_note_csv`.

## Outputs

`.musicxml` / `.mxl`, `.ly` and the compiled PDF, plus the ornament-realised MIDI. The engraved
score is the determinism boundary: it must be byte-reproducible.
