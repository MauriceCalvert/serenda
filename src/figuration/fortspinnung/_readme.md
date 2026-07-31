# figuration / fortspinnung

The **Fortspinnung prelude generator** — spinning a head gesture around a circle-of-fifths
harmony for the length of a piece. It has its own planner, its own form recipes as data, and
its own audition path.

**The spin**

- `figure.py` — ride a head's contour on a chord's tones: the spin itself.
- `heads.py`, `head_space.py`, `head_gate.py` — the head vocabulary, the exhaustively
  generated head space, and the fitness gate that decides which heads are usable.
- `period.py`, `period_threads.py`, `period_cadence.py` — assemble one period: a figure ridden
  around a harmonic circle, the per-chord state threaded across it, and the period's closes.
- `events.py` — the period event type shared by the pure core.
- `grain.py` — the package's note value: the running 16th every figure, answer and bass is
  counted in, declared once (#0198).

**Harmony and voice**

- `keys.py` — the map: the circle of fifths. `scale.py` — diatonic scale and triad math.
- `engine_library.py` + `engines.yaml` — the harmonic-sequence engines, as data.
- `voicing.py` — the chord-voicing spine.
- `bass.py`, `bass_engines.py`, `bass_ornament.py`, `bass_veto.py` — the bass as a first-class
  figure with an intensity knob, its accompaniment engines beyond the broken chord, and the
  anti-parallel vetoes.
- `answer.py` — the voice-led imitative answer; `dialogue.py` — the carrier-swap dialogue where
  the running figure migrates between voices.
- `fill.py` — the optional pseudo inner voices over the Vordersatz.
- `textures.py`, `slot_figure.py` — per-span texture and the metric-slot figure rider.
- `arch.py` — the soprano's slow registral trajectory across the whole piece.

**Planning and form**

- `forms.yaml`, `forms_recipe.py`, `forms_load.py`, `forms_parse.py`, `forms_legality.py` — the
  prelude form recipes as data, defensively parsed, with per-leg engine legality.
- `journey.py` — head → journey projection; `plan.py` and `plan_data.py` — the planner's
  compiler and its data loaders.
- `prelude.py` — the planned-prelude executor; `full_prelude.py` — compose one full-length
  prelude end to end; `tower.py` — the tower's plan/render split.

**Audition**

- `audition.py`, `planner_audition.py` — serialise a generated or planned prelude into an
  audition batch.

## Outputs

Full-length prelude note streams, and audition batches of planned preludes for the ear to
judge.
