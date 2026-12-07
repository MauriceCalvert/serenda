# surface

A surface recipe says how the parts move, accompany and voice their material. Its fields select register, rhythm, deployment, accompaniment, voicing and grip. The dispatcher combines the named operations over the span given by the Form.

- `surface_types.py` — the shared types and the five family interfaces.
- `surface_recipe.py` — load a `SurfaceRecipe` from a genre YAML's `surface:` block. The block's key
  set is closed (#0397): exactly the recipe's six keys (`register`, `rhythm`, `deployment`,
  `accompaniment`, `voicing`, `grip`, read off `SurfaceRecipe`). Any other key is refused, naming the genre
  file, the block, the key and the legal set.
- `surface_render.py` — the one dispatch that renders a recipe. It asserts nothing about the span's
  head or its `AriosoPlan` (#0372): **a precondition belongs to the primitive that READS the input.**
  Only `voice_led_cantabile` reads the head, and only it and `cantabile` read the plan; register,
  accompaniment and voicing read neither. A missing input is never defaulted — a default head is a
  fallback — so the refusal names the primitive that needs it.
- `surface_contract.py` — the primitives' construction contracts (and `assert_grips`, the grip family's, on its
  emitted notes).

**The sixth family, `grip`** (2026-10-09, G3d, `docs/Tier3_Design/scarlatti_grips/design.md` S6.5-S6.7): after the
accompaniment, the grip tones each part strikes with its line notes, handed to `spell_and_emit(grips=)` apart from
the lines (no line pitch can move).

- `surface_grip.py` — the `GRIP` table: `none` (no grip tone, the chordless surface) and `lockstep`, which builds
  the scene, the candidates and the search, checks the emission (`assert_grips`) and traces `L2g` with each "none"
  and its reason.
- `surface_grip_context.py` — the span's SCENE: the lines as `spelled_lines` will spell them, the planned onsets
  (`FigurePlan.grips`, asserted on line notes of exactly the planned value), each part's hand (`part_reaches`).
- `surface_grip_candidates.py` — the candidates at one onset (RH third/sixth/octave/fifth below its line, LH
  octave/third/fifth/sixth and the close triads above its bass), each at its window-mode pitch, dropped by reason
  (class, member, warrant, reach, unmeasured), priced in nats by the mined tables (`common.grip_classes`); the left
  hand's TARGET is marked afterwards by `surface_grip_target.py`.
- `surface_grip_target.py` — the left hand's TARGET shapes over a span's candidates (G3d.2a; ruling D2 restated):
  the plan's uniform through P(shape | bass role, band) over the onset's legal shapes (the band row in a sparse cell),
  or the previous target's class kept by the gated class chain (k_c, the 5% floor); the target costs 0, every other
  cost and the candidate set unchanged.
- `surface_grip_cost.py` — what one choice does against the other hand: the hard verdicts (a key in both hands, an
  unresolved struck 2nd, pending to the next planned onset) and the warning units it adds (crossing, exposed 2nd,
  cross relation), read through the checker's own per-vertical functions (`checker.piece_checker_sonority`: the
  literal 2nd, the exposed-2nd test, the raise with its line's ascent), never a copy. The candidates' role context
  is `common.grip_classes.chord_role` on the slot chord's stacked-third letters, the miner's one role reading; an
  octave grip carries its line note's degree.
- `surface_grip_search.py` — the exact joint DP over both hands per span, lexicographic (warnings, unstruck, style);
  "none" always legal, no budget, no greedy completion.

**The families**

- `surface_rhythm.py` — a bar's duration cells.
- `surface_deploy.py` — the lead voice's pitch line.
- `surface_accompany.py` — the lower voices.
- `surface_voicing.py` — the voicing service injected into accompaniment.
- `surface_frame.py` — per-voice ranges and the register frame.

**Specialisations**

- `surface_dance.py` — dance rhythm primitives, the family that makes a new sub-genre cheap.
- `surface_continuo.py`, `surface_companion.py` — continuo realization: the accompany producer
  for the three-voice continuo texture and its single monophonic arpeggiated inner voice.

- `surface_figure.py` — the head-derived right hand (the `essercizio` genre's keyboard texture,
  scarlatti_genre.md S4 G3): the `figure_cells` rhythm and the `sequence_head` deployment, both read off the
  piece's figure plan (`FigurationSpec.figure_plan`); the line itself is `melody_fill.fill_line`, with its landing
  (`melody_landing.py`) and its chord-tone reading (`melody_chord_tones.py`) split out unchanged.
- `two_tune_fill.py`, `two_tune_pairs.py` — one hand's TWO interleaved tunes (docs/Tier3_Design/scarlatti_two_tunes.md
  S5.2): a bar the figure plan marks (`FigurePlan.two_tunes`) is written by its rule pair by pair -- pair sequence,
  arpeggio, pedal, chord tones + a stepping tune, the up-down triple -- turning round at the compass edge, asserted
  a zigzag whose tunes never cross; `fill_line` calls `two_tune_fill.in_line` for it.
- `surface_beat_bass.py` — `beat_bass`, a left hand that MOVES, striking the planned lower-part cell: the gait's
  legal bass-line search with its moving preference (`GaitBassBeat.prefer_motion`), PRICED since G3d.2p
  (`gait.gait_bass_priced`): the least-warning legal line, hard on the checker's `literal_repeat` (#528).
- `surface_beat_bass_loops.py` — the literal-loop refusal of a `beat_bass` line (#528): the checker's hard
  `find_loops` on the bass as it will sound, continued from the bass placed before the span and into the stamp after.
- `surface_beat_bass_price.py` — the warning price of one `beat_bass` note (G3d.2p): the `beat_octaves` and
  `metric_parallels` arrivals it decides against the lead, through the checker's own pair finders, a two-note window.

Continuo is the one sanctioned exception to the standing two-voice rule.

**Live user (2026-10-09):** the `essercizio` genre declares the first live `surface:` block (operator ruling
2026-10-09: the surface algebra revived for this genre; the dances stay shelved). Every deployment takes
`departure`, the first lead pitch of the cadence stamp that follows the span, from `render_surface`.

## Outputs

The rendered notes of a span, produced from a declared recipe rather than from genre-specific
code.
