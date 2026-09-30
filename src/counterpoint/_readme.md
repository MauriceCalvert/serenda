# counterpoint

**The subject-pair solver and its composers.** A CP-SAT model whose feasible set is exactly the
subject-legal set for a frame (`docs/Tier3_Design/counterpoint_solver_legal_set.md`): every hard
law admits the clean pairs, no stricter and no looser, and taste only REORDERS that set (the
objective), never removes from it. Beside it live the composers that construct lines instead of
solving them (a subject is composed, checked, then frozen), the certification of a solved pair's
invertibility, and the D3 episode exchange that seats certified pairs in a piece.

**The grid model**

- `frame.py` — the solve frame: the harmonic, register and rhythm context one solve runs in.
- `geometry.py` — the fixed-cell grid derived from a frame, computed once and shared by every law:
  how many cells, which are STRONG beats (`strong`), which are BEATS (`beat`, W4 — the
  `theory.metre_beats` model the checker walks), and which harmonic slot each cell falls in.
- `model_grid.py` — both voices' CP-SAT variables and the structural constraints.
- `vertical.py` — the per-cell realised-pitch verticals every vertical law reads.
- `melodic.py` (orchestrator), `melodic_steps.py`, `melodic_resolution.py`, `melodic_types.py` —
  the per-voice melodic flags (approached by step, moved, resolves down) the treatment laws read.
- `counterpoint_spelling.py` — realised-pitch spelling and the cell (pos, midi) table.
- `solve_register.py` — the register-neutral pitch domain (a subject pair is register-free).
- `duration_window.py` — the corpus-grounded legal duration set.

**The laws** — one module per hard constraint, each the CP-SAT translation of a `check_piece`
detector on the realised grid (§4 of the design doc lists them with their kinds):

- `laws.py` — `build_legal_model`: assembles the grid, the vertical and melodic layers, every
  subject-hard law below and the invertibility mode. Its docstring states why the subject standard
  is STRICTER than the piece checker's tiers and which kinds it leaves out.
- `law_parallels.py` — `parallel_perfect` (D013): two consecutive common-offset verticals both a
  perfect class reached in similar motion.
- `law_close.py` — THE CLOSE (2026-09-30, `docs/Tier3_Design/countersubject_close.md`): at the frame's last
  cell the close sounds the HOME chord or IV -- the primary chord holding the subject's last note where it lies
  in neither (`closing_chords`) -- three voices complete, two on two different notes of it (`closes`,
  `add_final_chord`). Added by the two countersubject fills (`solve_complex`, `solve_layered`), whose rhythm
  draws close with the subject (`rhythm_draw.draw_closing_durations`), and read by the constructed line
  countersubject (`cs_build_compose`), whose rhythm closes in `cs_build_rhythm`; never registered in
  `build_legal_model`, which also serves frames with no countersubject.
- `law_beat_octaves.py` — `beat_octaves` (W4): two CONSECUTIVE beat cells both an octave-class
  vertical with either voice's realised midi differing between them — similar, contrary and oblique
  alike; a held or re-struck octave is exempt. A WARNING in the piece checker, hard here; it is in
  neither `SUBJECT_CLASS_HARD_KINDS` nor `PAIR_GATE_HARD_KINDS`, which gate the seats and statements
  that PRICE the class. The committed subject libraries were swept before it: a pair keeps any beat
  octaves it has until its frame is re-swept.
- `law_dissonance.py` — `unprepared_dissonance` (R015), hard everywhere in the subject.
- `law_exposed.py` — `exposed_second`: a weak-beat literal second with a voice leap-isolated.
- `law_crossing.py` — `voice_crossing`: the lower-index voice never below the higher.
- `law_leading_tone.py`, `law_leading_tone_reify.py` — the minor leading-tone SPELLING (which pitch
  a degree sounds), with its reification primitives.
- `invertibility.py` — double counterpoint at the 8ve / 10th / 12th as a selectable constraint mode.
- `law_rhythm.py` — pins a drawn attack pattern onto one voice's span.
- `law_span.py` — the countersubject span bound drawn from Bach's spans (`span_draw.py` is its data).
- `law_freeze.py` — freezes a voice to a committed line's realised pitches (the layered CS2 and the
  complex solve).

**Solving and ranking**

- `solve.py`, `solve_pref.py` — enumerate / rank the legal set; the objective-ranked front.
- `objective.py`, `objective_attack.py`, `objective_attack_duet.py` — the preference objective
  (per attack, per voice, and the duet terms); `objective_realised.py` its realised-surface port.
- `solve_layered.py` — the third invertible line: S and CS1 frozen, CS2 solved against both, each
  new sounding pair carrying the subject-hard laws (`beat_octaves` among them) and invertibility.
- `solve_complex.py` — a countersubject grown against a frozen COMPOSED subject.
- `rhythm_draw.py` — the corpus-mix rhythm draws for the countersubject fills.
- `library.py` — the offline subject-library fill; `pair_export.py` maps a solved pair to the
  engine's `GeneratedSubjectPair`; `extract.py` reads a solved grid back into realised material.

**Composing, not solving**

- The subject composer: `gesture_compose.py` (the composer), `gesture_head.py`, `head.py`,
  `gesture_class.py`, `gesture_source.py` (the head), `gesture_spin.py`, `gesture_shape.py`,
  `gesture_figure.py` (the spin verbs and their mined currencies), `gesture_rhythm.py`,
  `gesture_rhythm_table.py` (its rhythm), `gesture_close.py` (the close) and `gesture_legal.py`
  (single-line legality: realised and checked, never solved).
- The constructed line countersubject: `cs_build_compose.py` (the composer), `cs_build_rhythm.py`,
  `cs_build_walk.py`, `cs_build_state.py`, `cs_build_figure.py`, `cs_build_tone.py`,
  `cs_build_envelope.py`, `cs_build_clash.py`, `cs_build_motion.py`, `cs_build_draw.py`,
  `cs_build_table.py`, `cs_build_line.py` and `cs_build_pairs.py`.
- `answer.py`, `answer_transposition.py` — the tonal / real / octave answer and its accidentals (exact), and the
  countersubject's against it (exact at the fifth, the home key's own step at the fourth: ruling 2026-09-29).
- `answer_countersubject.py` — the step each countersubject note takes against a tonal answer: the fourth
  only where a fourth run holds it at its attack and its metrically strongest point, else the fifth.
- `inversion_counter.py` — the free counter-line an inversion entry sets against the inverted
  subject (#0368).

**Certification and the episode exchange**

- `certify.py` — a solved pair's invertibility PROFILE, the single source of truth.
- `certify_slice.py` — certifies a realised two-voice slice against the D3 episode standard, at
  its SEATED register (`seat_faults`).
- `false_relation.py` — the simultaneous false relation of a library pair (#0463).
- `episode_exchange.py` — construct-and-select for the D3 voice exchange: `rank_seated` /
  `rank_seated_refusing` certify each figured pairing at its seat and rank it fewest W4 beat
  octaves first, then by the realised objective (the count is taken on the pair that will be
  SEATED — the interval lift when one seats — at the rep's own beat phase; a seat is priced, never
  refused for it). Used by the certified exchange, the plain arpeggio and the compound carrier.
- `diminish.py`, `diminish_walk.py` — diminish a realised fragment into a flowing figured line.
- `arpeggiate.py`, `arpeggio_alteration.py` — the chord-outlining arpeggio carrier and the chromatic
  delta its seat gate judges.
- `stretto_tail.py` — the leader's continuation under a delayed entry (#0500).
- `entry_seam_law.py` — the ENTRY-SEAM law (fingerprints W1 S4.7c): how an episode may hand its
  two voices to the stamp after it. A positive law, stated as what is allowed -- each voice by a
  step, a consonant leap (by its letters, in the arrival's key), a repeat into an opening that then
  moves, or a dissonant leap the stamp's next note leaves by step; never an augmented second, never a
  repeat into an opening that repeats its first note; no parallel perfect into the stamp's opening
  vertical. `join_move` is the classifier the Bach measurement uses too
  (`tools/mine_entry_seam.py`), so the law and its numbers cannot drift apart. Read by
  `episode.render_entry_seam`.

## Outputs

The committed subject library under `data/counterpoint/subjects/` (`_readme.md` there), and, on
the compose path, certified seated pairs for the episode renderer's carriers.
