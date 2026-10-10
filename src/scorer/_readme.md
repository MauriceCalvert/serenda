# scorer

The **evaluation dashboard** — per-piece measurements offered as information, explicitly *not*
a gate. There is no automated oracle for whether music is any good; the ear decides. These
numbers only say what the piece measurably does.

- `evaluation_scorer.py` — the dashboard driver.
- `evaluation_scorer_harmonic.py` — harmonic-interval quality by metric position.
- `evaluation_scorer_key.py` — Krumhansl key-profile correlation: how strongly the piece
  projects its key.
- `evaluation_scorer_smoothness.py` — voice-leading smoothness by pitch proximity.
- `tension_measure.py` — the tension curve the notes realise (register, density, dissonance per bar).

**Lines vs sonority** (G3d review R): smoothness, mean interval, harmonic quality and the tension
curve's REGISTER read each voice as its LINE (`theory.voice_line.voice_lines`, the line rule), so a
member struck with a line note -- a grip tone, a legacy chord member -- is never a melodic step nor
the voice's pitch. Density, dissonance and key correlation read every sounding note.

Compare `checker/`, which *is* a gate: it rejects law violations. Nothing here rejects
anything.

## Outputs

A per-piece score report. Read it, do not obey it.
