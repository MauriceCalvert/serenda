# figuration / melody_core

The **melody core** — the shared construction of a singable line, built in planes rather than
note by note: a tonal skeleton, a rhythm plane, an idiom fill, and a register trajectory.

- `melody_core.py` — the orchestrator.
- `melody_head.py` — the opening head gesture, drawn from the mined per-composer vocabulary.
- `head_from_subject.py` — adapt a generated subject pair into the spun material the figuration
  renderer consumes.
- `melody_skeleton.py`, `melody_skeleton_contour.py` — the tonal plane, the register frame, and
  the global-contour trajectory across the piece.
- `melody_rhythm.py` — the rhythm plane.
- `melody_fill.py` — idiom fill between skeleton pitches.
- `melody_bass.py` — the inherited bass the melody sits over.

## Outputs

A realised melodic line with its supporting bass — the raw material the gait, arioso and
figuration renderers dress.
