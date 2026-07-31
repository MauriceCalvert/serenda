"""The annotation subsystem (docs/Tier3_Design/annotation.md).

A generated piece is made *self-describing*: a plan header (what the piece was
meant to be) plus a running analysis (what the notes actually do), engraved into
the LilyPond `.ly` (and so the PDF). Everything here is a PURE,
deterministic function of the plan / brief / scores / note stream (A005, A008);
it lives at the output edge, imports domain types read-only (A009), and never
feeds back into composition -- a label can only report the plan, never change a
note. Tokens are stored ASCII-canonical (definitions.md S6) and upgraded to
pretty glyphs by each sink, so the same annotation round-trips through MIDI,
MusicXML and LilyPond without mangling.

Import from the concrete modules (`annotation.annotation_build`, `annotation.annotation_render`,
`annotation.validate`, ...); this package `__init__` stays empty (L018).
"""
