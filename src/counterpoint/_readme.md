# counterpoint

The composer supplies a subject line and freezes it. The CP-SAT solver finds the countersubjects a frame can carry. The hard set decides which combinations are legal, and the objective ranks those combinations. Certification records how they invert and overlap. The episode path uses that evidence when it seats a pair in a piece.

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
  draws close with the subject (`rhythm_answer.countersubject_durations`: the answering draw on a crotchet beat,
  `rhythm_draw.draw_closing_durations` on any other), and read by the constructed line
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
  The octave mode forbids crossing, an interval past the octave, a perfect fifth on a strong beat and,
  since 2026-09-30, PARALLEL PERFECT FOURTHS (two consecutive fourths in similar motion, both voices
  moving: they invert to parallel fifths, which the certifier hears; `_forbid_parallel_family(family=(5,),
  tag="p4")`); the triple mode inherits it (`counterpoint_solver_legal_set.md` §20.2).
- `law_rhythm.py` — pins a drawn attack pattern onto one voice's span.
- `law_span.py` — the countersubject span bound drawn from Bach's spans (`span_draw.py` is its data).
- `law_freeze.py` — freezes a voice to a committed line's realised pitches (the layered CS2 and the
  complex solve).
- `law_restrike.py` — R1's re-strike cap on a SOLVED countersubject voice (operator ruling 2026-09-29;
  subject_quality_first.md P7): `add_restrike_cap(gm, md, v, cap)` reifies each re-strike as an attack
  that does not move on the realised concert MIDI (the leading-tone raise included) and posts
  `sum <= cap`; a `None` cap adds nothing. Called for CS1 in `solve_complex` and CS2 in `solve_layered`,
  NEVER registered in `build_legal_model` (which would cap the frozen subject): an operator-ruled bound
  and a stated exception to the legal set's §2 commitment 3, §20 of the design doc.

**Solving and ranking**

- `solve.py`, `solve_pref.py` — enumerate / rank the legal set; the objective-ranked front.
- `objective.py`, `objective_attack.py`, `objective_attack_duet.py` — the preference objective
  (per attack, per voice, and the duet terms); `objective_realised.py` its realised-surface port.
- `solve_layered.py` — the third invertible line: S and CS1 frozen, CS2 solved against both, each
  new sounding pair carrying the subject-hard laws (`beat_octaves` among them) and invertibility.
- `solve_complex.py` — a countersubject grown against a frozen COMPOSED subject.
- `answer_interval.py` — `answered_at`: a pair answering at the brief's `answer_interval` (bound 2026-12-15).
  At the fifth it is the derived tonal or real answer, unchanged; at the octave the answer IS the subject (kind
  "octave", the home key), its second entry re-judged by `certify.answer_profile`. Applied to the pair a piece
  plays and to the draw's gates by `subject_source_answer` (src root).
- `solve_class.py`, `law_metric_class.py`, `law_shadow.py` — the metric class and then SHADOWING PRICED in that fill
  (M3c.2; shadowing lane C 2026-10-03, design doc §20.3): `solve_lexicographic` runs the plain solve, then minimises
  each priced family in turn under the bounds already set, then the preference objective under them all
  (lexicographic, never a weight, never a veto); `solve_priced` is the library fill's entry, and a MINOR draw also
  keeps its class-only countersubject so the minor grail rung keeps its capacity. `law_shadow` is the shadow (an
  attack of either voice on the octave class) as CP-SAT terms, its solved-value mirror and the row reader
  `pair_shadows`; `solve_layered` prices it on (S, CS2) when the library sweep asks (`price_shadow`).
  `law_off_chord.py` is the third family (2026-12-15, design doc §20.4): a countersubject SOUNDING off the
  skeleton's chord on a beat, struck or held, a one-beat suspension across a chord change excused; priced after
  the shadow on S x CS1 and, layered, on S x CS2. `law_metric_class` is the class for a frozen subject over its
  countersubject on the beat and first-subdivision grids (home and octave-inverted), as a CP-SAT lower-bound term
  and its exact Python mirror.
- `rhythm_draw.py` — the corpus-mix rhythm draws for the countersubject fills off the crotchet beat.
- `rhythm_answer.py` — the countersubject fills' rhythm on a crotchet beat: ANSWERING the subject beat by beat from Bach's mined figures (`cs_build_rhythm.draw_rhythm`), clear of the subject's and CS1's beat patterns.
- `library.py` — the offline subject-library fill; `pair_export.py` maps a solved pair to the
  engine's `GeneratedSubjectPair`; `extract.py` reads a solved grid back into realised material.
- The re-strike cap is threaded, never defaulted (L031): `solve_complex.solve_frozen_subject`,
  `solve_layered.solve_layered` and `library.fill_library` each take a REQUIRED `restrike_max`; the
  library sweep passes `LIBRARY_LINE_RESTRIKE_MAX`, an imported subject's countersubjects pass `None`.
  The class price is threaded the same way: `solve_frozen_subject` and `fill_library` take a REQUIRED
  `price_class`, the library sweep True, an imported subject's fill False.

**Composing, not solving**

- The CANONS' subject composer: `gesture_compose.py` (the composer; canon only since 2026-09-29, its one
  caller the closed canons' on-demand subject), `gesture_head.py`, `head.py`,
  `gesture_class.py`, `gesture_source.py` (the head), `gesture_spin.py`, `gesture_shape.py`,
  `gesture_figure.py` (the spin operations and their mined currencies), `gesture_rhythm.py`,
  `gesture_rhythm_table.py` (its rhythm), `gesture_close.py` (the close) and `gesture_legal.py`
  (single-line legality: realised and checked, never solved; the library composer reads it too).
- The LIBRARY's subject composer (subject_quality_first.md P6 and addendum, 2026-09-29): what the DCP
  sweep builds every row's subject with. `subject_library_draft.py` -- one DRAFT: Bach's head
  (`draw_library_head`), the close's values drawn first (`library_close.draw_close_values`), the operation chain
  over exactly the time between (`spin_chain.draw_chain`), then the close (`library_close.library_close`);
  a step that cannot be met is a NAMED refusal (`DRAFT_REFUSALS`), and the draft carries its operations, drawn k,
  hold and recipe (`gesture`). `subject_library_compose.py` -- `draft_faults`, the whole-line refusals on
  the finished line (legality WITHOUT `arrives`, E1; zones; R1's re-strike cap; no cell stated three times;
  A7's metre, seams, tritone into the final, leading-note duty and broken chords); `library_attempts`, the
  one attempt loop; `compose_library_subject`; and `compose_batch` (moved from `gesture_compose`), subject
  i of a unit on `library_schedule` and its own stream `hashdraw.stream_rng(home_key, opening_degree,
  seed, i)` (A8; `unit_calls`). The canon never reaches any of it
  (tests/counterpoint/subject_library_isolation_test.py).
- TWO HEAD SOURCES, one arithmetic (subject_quality_first.md P3, 2026-09-29). `gesture_class.py`
  carries three public cores over any head table — `prior_of` (pooled class shares),
  `class_weights_over` (a prior under an archetype's bias) and `schedule_over` (the spread Hamilton
  quota) — and `corpus_prior` / `class_weights` / `schedule` are those cores over the canons'
  `head_source`, behaviour-identical. `gesture_head.py`'s private `_draw_from` is the one head draw
  over given shape and rhythm tables: `draw_head` passes the canons' tables, `draw_library_head` the
  library's. `gesture_figure.CLASS_FIGURE` (moved from `gesture_compose`, identically) names the figure
  a head class spins in.
- `subject_heads_library.py` — the LIBRARY's head source: loads `data/mined/_corpus/subject_heads.yaml`
  (J.S. Bach's heads read voice-faithfully). The POPULATION (Q1) is the imitated and one-part rows;
  `library_prior` is Bach's class shares over every population head BEFORE the repeat cap (R3);
  `library_schedule(n, archetype)` is `schedule_over` at that prior. The DRAWABLE heads (R2) are the
  population rows with at most `LIBRARY_LINE_RESTRIKE_MAX` repeats and no same-letter chromatic pair;
  the shapes are served from them, and the RHYTHMS only from those Bach started ON A BEAT
  (`lends_rhythm`: `start` in `LIBRARY_RHYTHM_STARTS`, downbeat or beat; 2026-09-29), because the
  library seats every head on its frame's downbeat and a pickup rhythm seated there displaces the
  metre. Shapes and `library_prior` are unchanged by that filter. Every row is checked on load
  (class, repeats, start), naming the regenerate command. The canons never read it. The library composer
  draws its heads from it (`gesture_head.draw_library_head`) and its classes by `library_schedule`, and
  `library_prior` orders the library (`subject_generator.subject_dcp_result_rank`).
- `spin_table.py` — the LIBRARY's spin table: loads and checks `data/mined/_corpus/subject_spin.yaml`
  (one table per head length h = 3..6). It REFUSES a bigram or transition section, a list-valued leaf,
  a negative count, a `SPIN_OPERATIONS` operation missing at some h, and an operation whose roles and entries disagree
  (addendum A9, replacing the unison-only entry refusal). `SpinTable.entries` never offers the unison;
  `SpinTable.offered` leaves out the two-pitch alternation and `seq_new` kind `other`;
  `SpinTable.drawable` is false for an operation with no role mass or no non-unison entry at that h. `band_of` / `SPIN_BANDS` put a continuation's duration in the half-bar
  grid (cut at 1/2, 1, 3/2 whole notes). Read by the library composer's operation chain.
- `subject_endings.py` — the LIBRARY's ending draws from J.S. Bach's measured SUBJECT ENDINGS
  (operator ruling 2026-09-29, library path only), the `endings` section of `subject_spin.yaml`.
  `read_endings` refuses a table without the section, a missing cell of the 7 x 7 `by_opening` grid, a
  bad count or a wrong total, naming the regenerate command; `ending_weights(arrival_degrees,
  opening_degree)` is the opening degree's row restricted to `arrival_degrees` and renormalised, in
  degree order, refusing a set Bach never ends on (never a uniform default). As first ruled the set
  was the final slot's chord tones; ruling E1 widened it to ALL seven degrees (the library passes all
  seven), so a library subject may end OFF the final chord. The canons keep `gesture_close`'s uniform
  chord-tone arrival. It also loads the `close` section beside it (addendum A5): `read_close` returns a
  `CloseTable` (the unison and the irregular bucket kept as measured) and refuses a total that does not sum,
  an approach whose semitones run against its steps, or a close offering nothing but the unison;
  `close_approaches` serves every measured (steps, semitones) approach but the unison (R1), and
  `close_value_pairs(admissible)` Bach's (lead, final) value pairs, as whole-note Fractions, whose both values
  the caller admits -- empty when he closed with none of them, and the caller refuses its draft (D008). Read
  by the library composer's close (`library_close`).
- THE LIBRARY'S SPIN (subject_quality_first.md P5/P6 and addendum A1-A7, 2026-09-29/30; operator ruling
  R4): after the head, a drawn chain of authored spin operations, the operations' parameters drawn from Bach's spin
  table at the head's length h, restricted and renormalised, never a new number.
  - `spin_seam.py` — the CONTRACT every operation keeps where it joins the line, drawn under and never repaired
    (D008): `SpinContext` (the head's levels, values and class, the key, metre, h and the spin table),
    `draw_entry` (an operation's entry interval by Bach's count, the unison never offered), `realised` /
    `line_degrees` (the line spelled from the head's first note as `gesture_legal.realise` spells it,
    anchor-free; the identity is pinned in its test, A007), and `admissible`: on the JOINED line the operation's
    first note moves and it holds no zero interval (R1 by construction), no x,-x,x (D006), a CLEAN seam on the
    realised MIDI (`theory.melodic_leap`; an octave refused at a restatement entry, LEAP_FILL's seam-form
    rising seventh admitted), no broken leading-note duty (`theory.leading_tone_duty`, an open duty carried,
    the head's interior exempt), and the realised ambitus and re-strike count within their caps. `clean_seam`
    judges one seam, a SEQ_NEW's inner block seams included. No compass pre-check: the whole-draft legality
    check refuses a compass fault.
  - `spin_lay.py` — LAYING on the metric grid (A2): `lay_values(*, currency, n, remaining, state, unit,
    rng)` draws n values one at a time from the figure's mined currency RESTRICTED to what the running
    `theory.metric_grid.MetricState` admits, summed against the time left (L028), None on an overrun (the
    caller redraws); no run cap, and the weighted draw is ONE core with the canons' `gesture_spin.Currency`
    (`on_grid`, `weighted_key`). `lay_restatement` offers a restatement's KEPT rhythm only when it seats and
    fits, then draws kept or fresh at `rhythm_kept`'s odds. THE HOLD -- `hold_seats` (on-beat notes the
    breath may lengthen with the line still seated), `draw_hold` (presence at `hold[band]`'s held:total odds
    only when a seat exists: never drawn and then dropped, L021), `apply_hold` -- lengthens one laid value and
    inserts nothing.
  - `spin_line.py` (RUN; LEAP_FILL, seam or inside form, a falling seventh never drawn; SEQ_NEW, a fresh
    run / neighbour / turn cell stated in exactly `SEQUENCE_STATEMENTS_MAX` blocks, and `block_seams`, the ONE
    enumeration of its inner restatement seams), `spin_figure.py` (NEIGH: neighbour, turn4, turn5; OSC: a
    pedal only, never the two-pitch alternation; ARP: 3-4 tones of a drawn triad or seventh, never a chord
    holding the one triad the head lies in -- Bob's "outlines a single triad"), `spin_restate.py` (the
    head's MOTION cell, its zeros dropped: SEQ stated once at a step drawn over every A3 exclusion, INV,
    RETRO, SEQ_MOD, FRAG at h >= 4 stated once; `kept_values`, the source values a kept rhythm reuses) — the
    OPERATIONS. Each takes `(*, incoming, rng, ctx)` and returns its own pitch levels (level 0 = the head's first
    note), or None when its restricted parameter set is empty (the caller redraws or strikes the kind, L021);
    it enters by a non-unison drawn entry, holds no zero interval and lays no value.
  - `spin_chain.py`, `spin_chain_kinds.py`, `spin_chain_leftover.py`, `spin_chain_extend.py` — THE CHAIN (A6,
    as amended 2026-09-30). `draw_chain` fills exactly the time between the head and the close.
    `spin_chain_kinds`: k DISTINCT operations drawn from `spin.k[band]` (never 0), each new kind by POSITION ROLE
    (no transition table) among the kinds `SpinTable.drawable` at h, then NON-ADJACENT reuse of a laid RUN,
    NEIGH, LEAP_FILL or OSC, and at most ONE broken chord (`broken_chords`: ARP, and after an arpeggio or
    octave_frame head any restatement). Each slot is drawn and laid up to `_OPERATION_TRIES` (8) times under
    `spin_seam.admissible`; a kind that cannot be laid is STRUCK. `spin_chain_leftover.absorb` takes the
    leftover in TIME -- the hold, or the absorbing slot (the chain's last RUN, else its last NEIGH) re-laid to
    the exact leftover (`lay_exact`). Failing that, `spin_chain_extend.extended` continues the absorbing RUN
    by step to a longer length drawn from Bach's `run.length` at h, every later slot moved with it, and
    REPLAYS the line: every slot's entry seam under `admissible` and every moved SEQ_NEW's block seams under
    `clean_seam` (the 2026-09-30 fix: a moved block seam had been re-spelled into a diminished fourth).
    Otherwise the chain is refused and the draft redrawn.
  - `library_close.py` — THE LIBRARY'S CLOSE (addendum A5, ruling E1); `gesture_close` is untouched, so canon
    isolation holds by structure. `draw_close_values` draws Bach's (lead, final) value pair BEFORE the chain
    (time first), over the pairs that seat backward from the frame's end; `library_close` then draws the final
    degree from `ending_weights` over all seven degrees and seats EXACTLY ONE lead: reached from the chain by a
    step or clean leap, reaching the final by one, under the seam contract, every leading-note duty paid over
    the closed line; a final on the subject's first pitch gives way to another qualifying seat of its degree
    (Bob: "comes back to the note it left"); the approach is drawn by Bach's `close_approaches` count over the
    seats that stay (`close_seats`). None when nothing qualifies: the draft is refused.
- `line_restrikes.py` — the ONE re-strike count (R1): `restrikes(pitch_levels, alteration)` counts
  adjacent notes equal in level AND alteration (a same-letter chromatic step moves);
  `sounding_pitches` is the one "MIDI pitch as an equal (level, alteration) pair". Read by the fault
  ledger, the constructed-CS state, the sweep gates, the operations' seam contract and the library composer's
  `restruck` refusal.
- The constructed line countersubject: `cs_build_compose.py` (the composer), `cs_build_rhythm.py`,
  `cs_build_walk.py`, `cs_build_state.py`, `cs_build_figure.py`, `cs_build_tone.py`,
  `cs_build_envelope.py`, `cs_build_clash.py`, `cs_build_motion.py`, `cs_build_draw.py`,
  `cs_build_table.py`, `cs_build_line.py` and `cs_build_pairs.py`. `cs_build_state.LineState` carries
  R1's re-strike bound beside the span bound: a `place()` is refused once the placed positions
  re-strike more than `restrike_max` (recounted at every placement, so `undo` needs no bookkeeping).
  `constructed_pairs`, `compose_countersubject`, `walk` and `LineState` take a REQUIRED `restrike_max`
  (`None` = uncapped).
- `answer.py`, `answer_transposition.py` — the tonal / real / octave answer and its accidentals (exact), and the
  countersubject's against it (exact at the fifth, the home key's own step at the fourth: ruling 2026-09-29).
- `answer_countersubject.py` — the step each countersubject note takes against a tonal answer: the fourth
  only where a fourth run holds it at its attack and its metrically strongest point, else the fifth.
- `inversion_counter.py` — the free counter-line an inversion entry sets against the inverted
  subject (#0368). Compose-time, so it passes `restrike_max=None` (R1 caps the library sweep only).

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
  (`tools/research/mine_entry_seam.py`), so the law and its numbers cannot drift apart. Read by
  `episode.render_entry_seam`.

## Outputs

The committed subject library under `data/counterpoint/subjects/` (`_readme.md` there), and, on
the compose path, certified seated pairs for the episode renderer's carriers.
