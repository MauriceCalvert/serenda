# vendor / barok / diatonic / core

The **representation** the diatonic package works in — everything else here is built on these
three types.

- `note.py` — a diatonic note: scale degree plus alteration, not a semitone.
- `key.py` — key representation, with Krumhansl-Schmuckler key finding.
- `pattern.py` — a diatonic pattern: the sequence form the discovery algorithms match on.

Working in degrees rather than semitones is the point: a pattern recognised this way survives
transposition and mode change.

## Outputs

None — value types.
