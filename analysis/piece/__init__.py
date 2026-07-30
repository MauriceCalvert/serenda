"""Single-piece structural digest: the form-agnostic evidence layer.

Where `analysis.form.form_digest` walks a WORK-SET and emits a 4-bar-window timeline
per piece, `analysis.piece.piece_digest` interrogates ONE piece and reports what can
be measured without assuming a form: surface continuity, texture (crossings, octave
doubling, dovetailing), bar-level recurrence under transposition and voice exchange,
registral landmarks, and encoding hygiene.

The split follows the M008 cap: `piece_profile` (grid / occupancy / compass /
landmarks / hygiene), `piece_texture` (voice interaction), `piece_recurrence` (the
self-similarity engine), and `piece_digest` (orchestrator + CLI).

It deliberately reports NO harmonic reading. A triad-template reduction was measured
against BWV 855 and discarded -- a chromatic subject poisons every pitch-class window
(docs/Tier6_Reference/bwv855_analysis.md). Harmony stays a human/agent judgement; this
package supplies only what is countable.
"""
