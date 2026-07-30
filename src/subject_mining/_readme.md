# subject_mining

**Mining a subject pair out of real Bach** — the injectable alternative to generating one. It
isolates the exposition voices of a two-voice imitative piece and recovers the subject, answer
and countersubject as an invertible pair.

- `source.py` — `MinedSubjectSource`, the injectable subject engine backed by mined Bach.
- `mine.py` — the miner: an invertible subject + answer + countersubject pair.
- `mine_voices.py` — isolate the exposition voices from a two-voice imitative `.note`.
- `note_parse.py` — the `.note` text reader.
- `degrees.py` — MIDI → diatonic degree, pitch level and chromatic alteration for mined lines.

Note the standing rule this sits under: subjects used in composition must come from the
subject generator. A mined pair is a source of study and a test input, not a shortcut past it.

## Outputs

A mined subject pair in the same shape the generator produces, so either can be injected into
the planner.
