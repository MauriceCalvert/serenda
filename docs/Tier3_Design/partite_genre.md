# Partite: a given tune stated whole, a different setting each time

**Status:** AS BUILT and approved 2026-10-05, Bob's craft notes worked 2026-10-06 (S12, Bob FIT, S12.8 overrides
S11 where they differ) -- **S11 is the design that shipped and overrides everything above it**,
which stays as the record (v2 design, critique rounds 1 and 2, then the operator steering it by ear). Worktree
`serenda-wt\partita`, branch `s/partita`, master `26f404bb0`. Prompt `serenda-wt\_prompts\design_partita_genre.md`.

His answers to the shape questions:
1. **partita**: the tune stated whole N times, each statement a different texture;
2. **ornamented, florid**: the tune itself may be ornamented;
3. **any tune**: any imported monophonic tune.

## 0 . Verdict

1. **The model is the chorale partita, not the Italian aria variation.** His answer 1 ("stated whole") is the
   cantus-firmus practice: the tune sounds entire in one voice and the setting around it changes.
   - Bach's Partite diverse BWV 766-768 and 770 are catalogued but not loaded; the Orgelbuchlein and BWV 769 are.
   - BWV 989, the *Aria variata*, dissolves the tune into the harmony: it keeps 23-60% of the aria's notes (S1,
     fact 2). It supplies the ladder of figuration, not the model.
2. **A variation is a SETTING:** which voice carries the tune, whether the tune is ornamented, and the ONE note
   value the counter-line runs at for the whole variation, spun from ONE motive (S1, facts 1 and 3). Variety is
   real, not surface:
   - each variation has its own HARMONISATION of the tune (a distinct import skeleton);
   - its own line and speed;
   - its own side;
   - in the last, the tune's own rhythm.
3. **P1, built here: two voices, four variations, the last one ornamented.** A new Form `partite` lays N whole
   statements of the imported tune in the home key, back to back, without a halt. Each statement sounds against:
   - its own certified line, drawn at the import at a fixed level with a frozen motive; or
   - in the ornamented variation, a free quaver bass solved against the ornamented tune.

   The close engine's final cadence ends the piece. New: a level and a frozen motive on the line draw, a lead-in
   close for level lines, the Form, the ornament, and the genre.
4. **Not reached (S8):** three voices, a canon on the tune, compound-metre tunes, `yesterday.mid`.

## 1 . Corpus facts (canonical.db; nothing in `data/mined` covers variations or chorale settings)

1. **One note value per accompanying voice per setting.** In the Orgelbuchlein the tune is in the soprano, and
   every other voice runs at one level:

   | BWV | inner voice(s) | bass |
   |---|---|---|
   | 639 | semiquavers, 287 notes, 100% of IOIs | quavers, 100% |
   | 606 | semiquavers, 83% and 76% | quavers, 91% |

   606's tune is itself figured: its modal value is the semiquaver (39%) ahead of the crotchet (30%). 622 runs its
   inner voices in quavers (65%, 63%) and its pedal in crotchets (83%). The bass in BWV 989 variations 1-9 is
   quavers in seven of nine.
2. **The Italian aria variation dissolves the tune.** For each attack of the 989 aria's top line, the probe asks
   whether the variation's top line sounds the same pitch class at that onset (ON) or anywhere in the note's span
   (IN). Variations 1-10: ON 10-45%, IN 23-60% (V9: 10% / 23%). Not "stated whole".
3. **The running line is motivic: one CONTOUR and its inversion.** Each beat's 4-note direction pattern
   (u/d/r) in steady-semiquaver lines:

   | line | beats | contour + inversion | top contours |
   |---|---|---|---|
   | 639 inner | 71 | 60% | `uud` 39%, `ddu` 21% |
   | 606 alto | 15 | 79% | `duu` 53%, `udd` 26% |
   | 599 soprano | 13 | 84% | `udu` 46%, `dud` 38% |

   - The motive is the contour, not the exact intervals: 639's most common exact interval triple covers 4 of 71
     beats, because the intervals bend to the harmony.
   - The mine's figure CLASSES (`turn`, `mixed`) are wider than a contour: `turn` admits all six reversing 3-move
     contours, 60 of 639's 71 beats, and `cs_build_figure` redraws the contour on every beat.
4. **Ornamenting keeps the tune note inside its span.** The 989 aria writes out its ornamented repeats (bars 5-8
   ornament 1-4; 17-24 ornament 9-16). Of 103 plain notes, the ornamented line sounds the same pitch class INSIDE
   the plain note's span **96%**, ON its onset **74%**, at **1.8** notes per plain note.
5. **Each variation is a closed statement in the home key, and nothing halts at the joint.**
   - **Keys:** BWV 989: aria and all 10 variations in A minor, each 12 bars, the theme's length. Goldberg: every
     variation in G except three in G minor. BWV 769: every variation in C.
   - **989 variations 1-8:** the final lands on bar 12 beat 3 while another voice keeps running (V1's bass: C#3 E3
     C#3 A2 A1). The longest silence of motion in those eight is 0.5-1.0 beat; only V9 and V10 hold at the end.
   - **Orgelbuchlein (639, 606, 604, 599):** the longest gap before the final is one semiquaver, and every long tune
     note at a phrase end has 7-26 notes of the other voices inside it.
6. **The figuration ladder is not monotonic; the climax is late; the set closes fuller.** 989's figured-voice
   levels by variation:
   - V1: 1/16 + 32nd sextuplets
   - V2: sextuplets
   - V3: 1/16, both voices
   - V4, V5: 1/16
   - V6: mixed
   - V7: 12/8 quavers
   - V8: 1/16 in the bass
   - V9: 1/16, both voices (97% / 92%)
   - V10: chordal, four voices
7. **The levels are Bach's own beat patterns** (`countersubject_figures.yaml` `beat_patterns`, 16th grid):
   - crotchet `1000`: 59 of 75 one-attack beats;
   - quavers `1010`: 52 of 67 two-attack beats;
   - semiquavers `1111`: 46 of 46 four-attack beats.

   The crotchet level is NOT used (S2: the keep-moving rule refuses it, and he called note-against-note crotchets
   "bland").

## 2 . The form and the default ladder

- **Body** = N statements of the tune, `entry_bars` each, back to back from bar 1, in the home key.
- **Close** = the close engine's final, drawn by the Form (the periodic precedent, `periodic.py:204-209`) and placed
  by `append_final_cadence`.
- No exordium, no episodes, no key journey, no interior cadence stamp.
- **No halt at a joint** (fact 5). Every line runs its level through the tune's last note and LEADS INTO the next
  variation's first downbeat (S3.3). The tune's last note (Scarborough: A4, a dotted half, the fifth over `i`) is
  heard UNDER motion, not as a dead bar.
- **The ladder is the genre file's** (a brief may override):

  ```yaml
  variations:
    - {tune: top,  level: quaver}
    - {tune: bass, level: quaver}
    - {tune: top,  level: semiquaver}
    - {tune: top,  level: quaver, ornament: true}
  ```

| # | setting | why |
|---|---|---|
| 1 | tune top, quaver line below | the tune presented, a moving bass under it (989's bass, 606/639's pedal) |
| 2 | tune bass, quaver line above | the tune heard in the bass at a level it is not smothered at; tune-bass is quaver-only (S4) |
| 3 | tune top, semiquaver line below, one motive | the climax (989 V9, late) |
| 4 | ornamented tune top, free quaver bass | his answer 2; the tune's own rhythm changes, the cheapest real variety; calmer and fuller to close (fact 6) |
| + | final cadence | |

**Each variation has a distinct harmonisation** (S4). With Scarborough, the piece is 4 x 8 + 2 = 34 bars of 3/4,
about 1'20" (his "keep it short", 2026-10-05).

## 3 . The level line (variations 1-3): drawn at the import

### 3.1 The level and the frozen motive

`cs_build_rhythm` gets `draw_level_rhythm(*, level, subject_durations, metre, n_bars, rng)` as its OWN function,
beside `draw_rhythm` (which is at 24 of 30 statements). Every beat strikes `LINE_LEVELS[level]` (`1010` quaver,
`1111` semiquaver), the last beat included (S3.3). `compose_countersubject` takes `level: str | None = None`:
- `None` calls `draw_rhythm` before any other rng use, exactly as today;
- a level calls `draw_level_rhythm`.

**The motive.** A level line draws ONE move tuple per draft, `motive`, with the line's first beat's figure verb
(`cs_build_figure._verb`). The class is drawn once from `figures_by_attacks[attacks]` without `repeat`
(`figures_by_attacks[2]` holds `repeat: 4`; a line of repeats is not a motive). `figure_moves` gets
`fixed: tuple[int, ...] | None = None`:
- given one, every beat's candidates are `[motive, mirror(motive)]`, then the class's own redrawn verb;
- `None` is today's code path.

A draft is ACCEPTED only when at least **60%** of its running beats play the motive or its mirror. That is Bach's
floor, fact 3 (639: 60%); the partner beats are the minority Bach also writes. Below that, the draft is refused and
redrawn. This is the rule shape he set: a spine plus a short partner list, stated n/n.

### 3.2 What still certifies it

Every existing gate:
- `evaluate_pair`: statement clean, motion floor, `answer_clean` (a HARD gate, kept: fewer rows, no special case);
- invertibility at 8, which every LINE row certifies;
- `keeps_moving`, which a quaver or semiquaver line passes by construction on any held tune note.

### 3.3 The lead-in close (level lines only)

`law_close` (the line's last note and the tune's are two notes of one close chord, then a hold) is the INVENTION's
close. A level line instead:
- keeps striking its pattern through the last bar;
- ends on a note a step from a tonic-triad degree, which is the next variation's opening harmony (every variation
  opens on the tune's first note in the home key);
- is spelled as today.

The joint's real voice-leading is checked at COMPOSE time against the next variation's actual first notes (S4,
seam test), because the import cannot know which row follows.

### 3.4 The false relation (the dorian raised 6th)

- **Where it comes from.** The scarborough8 row's skeleton (`i III V VI iv VI V i`) puts VI, a B-flat chord, in bar
  6, and the tune sounds B natural in bar 7: Bob's "B-flat/B at every meeting".
- **Why the checker misses it.** `_check_cross_relations` reads one harmonic slot only, and the line's spelling
  (`cs_build_line.spelled`) reads its own melodic direction.
- **Level imports only** (so no existing piece moves; `inversion_counter` also calls `compose_countersubject` at
  compose time). Every tune note the import alters (+1: raised 6 or 7 in minor) bars:
  - its own slot and the adjacent ones from holding the natural form as a CHORD TONE (a skeleton filter in the
    level import);
  - the level line from spelling that degree natural in those slots (the line takes the tune's alteration).
- **The test it must reject:** a level row whose line sounds B-flat within one slot of the tune's B natural.

### 3.5 The import

`tools/dcp_subject_import.py` gets:
- `--level {quaver,semiquaver}`, LINE frame only, so `--invertible false` is required with it;
- `--draws-per-mode N`, overriding `IMPORT_CS_DRAWS_PER_MODE` for this run.

Rows:
- **Stems** are `import_<name>_<level>_NN`.
- **Merge drop.** `existing_rows` drops only rows matching exactly `^import_<name>_<level>_\d\d$` for a level
  import, and `^import_<name>_\d\d$` for a plain one. So `import_scarborough8_00` survives every level import, and
  the prefix bug it has today (a plain `scarborough8` import also wiping `scarborough8_q*`) is fixed in the same
  place.
- **Tags.** `cs_level` and the row's `harmonic_skeleton` ride `DcpSubjectResult`, so they survive
  `result_from_survivor` / `emit_survivor` across later merges. `emit_survivor` is at 30 statements and is split.

## 4 . The Form `partite`

`composition_model/partite.py`: `PartiteModel(ImitativeModel)`, modelled on `CanonModel`. Models are shared
singletons, so the variation material is derived by a PURE function, `partite_rows(brief, pair) -> tuple[Variation,
...]`, called by every seam that needs it. Nothing is stored on the model.

| seam | partite |
|---|---|
| `prepare_exordium` | `None` |
| `journey_labels` / `align_journey` | `[tonic]` / unchanged |
| `minimum_body_bars`, `journey_bounds` | the self-sized body (else the inherited imitative floor, about 46 bars for an 8-bar tune, overrides it and `assert_declared_total_matches_spans` fails) |
| `body_bars` | `len(variations) * entry_bars` |
| `generate_pair` | asserts `subject_library == "imported"` and a `subject_stem`; else refuses: a partite needs a given tune. Then the inherited pinned draw. |
| `plan_spine` | `[(1, home)]`; the final drawn here (periodic precedent) and appended |
| `build_spans` | per variation, an `EntrySpec(treatment="statement")` at bar `1 + k * entry_bars`, SEATED by `entry_planner_build._build_entry` with that variation's pair (the anchor-grid search, register and octaves); `lead_voice` = the bass part for `tune: bass`. Sounding built from `entry_raw(spec, pair_k)` per spec (not `entries_sounding`, which reads the first entries as an exordium). The ornamented variation's bars get a `FigurationSpec` whose `progression` is its skeleton's roots (the canon's ground-grid precedent, `canon_spans.canon_cycles`). One `plan_harmonic_grid` over all of it. |
| `render_model_body` | `render_entry` per level variation with its pair; the ornamented variation per S5. No `split_exposition`. |

### 4.1 `partite_rows`: choosing the rows

For each level variation, a row of the import with:
1. the pinned subject (degrees, durations, alteration);
2. `cs_level` equal to the variation's level;
3. a `harmonic_skeleton` used by NO other variation;
4. for `tune: bass`, a skeleton whose LAST chord has the tune's last note as its ROOT, so the joint is a root-position
   close in the bass:
   - Scarborough's A needs `V` (a half close), not the `i` with the fifth in the bass that the scarborough8 row
     gives;
   - "Ah, vous dirai-je"'s C over `I` is already one.

The ornamented variation takes a further distinct skeleton among the import's admitting skeletons (it needs only
the harmony, not a line). The choice is a deterministic depth-first search in ranked order that also passes the
**seam test**: at each joint, the last note and first note of each part pass the pair gate's parallel and
dissonance laws.

When no assignment exists, the compose refuses, naming the folder, the missing level or skeleton, and the
`dcp_subject_import --level ... --draws-per-mode ...` command that would supply rows (L021, no fallback). The
`.trace` gets one `L1 Variation` line per variation (stem, level, skeleton, side), for D003 provenance.

### 4.2 Seating the line above a bass-led tune

The LINE certificate measures the octave inversion with the line lifted WHOLLY above the tune. `_build_entry`
seats by its own anchor search, which may put the line closer, and no planner reads `inversion_shifts`. So the
CHECKER is the gate for `tune: bass` variations, not "already certified". A crossing is an E010 error, and the cure
is to seat at the certified shift (`inversion_shifts[8]`). That is the predicted path if `_build_entry`'s seat
crosses (S7.5).

## 5 . The ornamented tune over a free bass (variation 4)

**Ornamented tune** (`partite_ornament.py`), at the variation's level (quaver):
- each tune note keeps its pitch on its own onset;
- each later BEAT inside its span takes a chord tone of that slot's skeleton chord, the one nearest by step from
  the previous beat tone;
- each off-beat quaver is a passing or neighbour note between consecutive beat tones (`diminish_walk.stepwise_walk`);
- the last tune note's span runs on into the close's first beat.

So the tune's pitch is on its onset in 100% of its notes; Bach's 74% leaves room for an appoggiatura, a later
refinement. Its notes per tune note equal the level's attacks over the span (Scarborough: about 3 at quavers;
989's 1.8 is on an already florid tune). Deterministic: no rng. The only choice is "nearest by step", with the
upper neighbour on a tie.

**Free bass:** `canon_free_line.solve_free_line` against the ornamented tune as the fixed line.
- Steady quavers.
- A hard chord tone on every beat, pulled to the root at each harmony change: the trio continuo's walk grid
  (`accompany_grids`).
- Anchored in the bass part's compass, over the skeleton's grid.
- An unsolvable line is the solver's loud refusal.

## 6 . The genre

`data/genres/partite.yaml`:
- `occasion: partite`, `form: partite`, `voice_count: 2`, `consort: harpsichord`;
- `invertible: false` (the LINE frame);
- `exordium: none` (or the resolver's legal no-exposition value; `standard_exposition` is the default and must
  not be what is recorded);
- `variations:` (S2);
- every key `ImitativeModel.resolve_knobs` reads: `subject_length_bars`, `inversion_distances: []`,
  `stretto: none`, `opening_degree`, `archetype_bias`, `metre`, `harmonic_rhythm: bar`, `scope`, `idiom`.

Plumbing:
- `legality.yaml`: the occasion and the form.
- `formal_planner`: `_FORM_DEFAULT_MIN_BARS` / `_FORM_DEFAULT_BARS_RANGE`.
- `brief_keys`: allows `variations`.
- Validation lives in a NEW module, `brief/brief_resolver_variations.py` (`brief_resolver_genre.py` is at 72 of 80
  statements). Each item is a mapping; `tune` in {top, bass}; `level` in {quaver, semiquaver}; `ornament` a bool
  only with `tune: top`; `tune: bass` only at quaver; at least 2 items.
- `ResolvedBrief.variations` lives in a NEW domain module (`domain_brief.py` is at 78).
- `LINE_LEVELS` goes in a new constants module (`constants_figuration.py` is at 80 of 80).

**Name:** `partite` (Bach's title, *Partite diverse*; `tGenre` holds `partite`). `partita` is a suite assembly
occasion (`legality.yaml:158`). His first word, "improvise", is free if he prefers it.

**Briefs:**
- `_prompts\scarborough8_partite.brief.yaml`: `genre: partite`, `home_key: Dm`, `metre: [3, 4]`,
  `subject_length_bars: 8`, `harmonic_rhythm: bar`, `subject_library: imported`,
  `subject_stem: import_scarborough8_quaver_00`.
- `vousdirai_partite.brief.yaml`: C, `[4, 4]`, 12 bars.

## 7 . Prediction (registered before code)

1. **Imports.** Command: `--midi _sources\scarborough4.mid --key Dm --name scarborough8 --metre 3/4 --bars 8
   --harmonic-rhythm bar --invertible false --level {quaver,semiquaver}`, with the scarborough8 row's provenance
   (it came from `scarborough4.mid`).
   - Each level writes **at least 2 rows on distinct skeletons**, one quaver row's skeleton ending on `V`.
   - **Risk:** the drawn import kept 1 of 5 pairs from 9 skeletons.
   - **ONE step:** `--draws-per-mode` raised (12 -> 48). Still short is a WALL at that level (record it; the
     ladder drops that setting; move on).
   - "Ah, vous dirai-je" (`_sources\vousdirai.mid`, C, 4/4, 12 bars) imports the same way.
2. **Nothing existing moves.** The level paths are new functions, and `level=None` / `fixed=None` take today's
   code before any new rng use.
   - `import_scarborough8_00` survives both level imports, row identical (diffed).
   - Invention and duetto seeds 1000-1011: `.note` and `.trace` byte-identical before/after (the patch recipe).
   - Any moved byte is a HARD STOP.
3. **Scarborough compose** (seed 1000): 34 bars, Dm throughout.

   | bars | tune | other voice | other-voice notes, approx. |
   |---|---|---|---|
   | 1-8 | top | quaver line below | 48 |
   | 9-16 | bass | quaver line above | 48 |
   | 17-24 | top | semiquaver line below | 96 |
   | 25-32 | ornamented (about 48 quavers) | free quaver bass | 48 |
   | 33-34 | final close | | |

   - Four distinct skeletons, one per variation; the `L1 Variation` lines name them.
   - Every semiquaver beat in 17-24: at least 60% motive or mirror.
4. **Must NOT appear:**
   - a beat of no motion in either voice anywhere before bar 33 (no halt);
   - a line beat off its level;
   - two variations on one skeleton or one row;
   - a modulation or an interior cadence stamp;
   - `cross_relation`;
   - `error_count > 0`.
5. **E010.** Error-clean before Bob. The predicted error, if any, is a crossing in 9-16 (S4.2), cured by seating at
   the certified shift. Any other error class is a surprise: STOP.
6. **Bob (blind), predicted remarks:**
   - the tune four times (his ruling 1, the genre);
   - the A at each joint heard as open (Scarborough's own ending, now under motion);
   - in 25-32, a possible "the ornament walks by step too much", the cheap first ornament.

   A named fault inside a variation's counterpoint (parallels, a smothered tune, a false relation, noodling in
   17-24) is this change's and ends it, unless Bach writes it (shown from the corpus).
7. **Hard stops:** any existing piece moved; a surprise refusal; a follow-on fault; a second recompose.
8. **The second tune** ("Ah, vous dirai-je", after Scarborough passes): 4 x 12 + 2 = 50 bars of 4/4 in C, the same
   predictions 3-6. Its last note C roots `I`, so its bass-led variation takes any skeleton ending `I` (S4.1 item
   4): a perfect close at every joint, against Scarborough's open fifth and half close.

### 7.1 The gate

1. Targeted tests (S8.1).
2. The byte screen (prediction 2).
3. The two composes, each error-clean.
4. **Bob** (blind) reads Scarborough; **Chaz** attributes.
5. FLAC of both to `d:\downloads\serenda\partite\` (harpsichord, Werckmeister III, A4 = 415).
6. Log it. Commit only on his word.

## 8 . What the goal requires that P1 does not address

- **Three or more voices** (tune + semiquaver inner + quaver bass, the Orgelbuchlein texture).
  - Voice count is fixed per piece (`axes.md` S8).
  - CS2 has produced 0 triples on either 3/4 Scarborough phrase.
- **A canon on the tune.** Every Scarborough row has `stretto_offsets: []`, and nothing sets a fixed tune in canon
  with itself (`material: cantus` is declared and unread).
- **Compound-metre tunes.** A level is a crotchet-beat pattern of the mine; the 6/8 wall of
  `long_subject_invention_form.md` S9 holds.
- **`yesterday.mid`.** It opens on degree 2 (`subject_import_build`: the opening degree must be 1 or 5), and its
  G-sharp has no slot warrant in C. The second tune is "Ah, vous dirai-je, maman" (trad., 1761; K. 265's theme),
  `_sources\vousdirai.{mid,note}`, 12 bars, strains A B B A, opening and ending on degree 1.
- **An ornament with appoggiaturas** (Bach's 26% of tune notes not on their onset), and a tune paraphrased
  rather than diminished.
- **More than four variations, or a ladder drawn rather than declared.** Declared is the composer's plan, as in
  Bach.

### 8.1 Tests (written with the build, run at the gate)

- **`draw_level_rhythm`:** every beat strikes its pattern. Must REJECT a quaver-level draw with a `1111` beat.
- **Today's path:** `compose_countersubject(level=None)` and `figure_moves(fixed=None)` reproduce today's output for
  a fixed rng (stated against the code path, not a golden file).
- **The motive floor:** a draft under 60% motive beats is refused (a hand-built fixture line must be rejected).
- **Merge:** a level import keeps `import_<name>_NN` rows and other levels' rows; a plain re-import keeps level
  rows; `cs_level` and the skeleton survive a merge.
- **The false-relation filter:** must reject a skeleton with VI next to the tune's raised 6th, and a line spelling
  B-flat within one slot of the tune's B natural.
- **`partite_rows`:** refuses a missing level, a reused row or skeleton, a bass variation whose last skeleton chord is not rooted on the tune's last note (Scarborough: `V`)
  skeleton, and a seam with parallel fifths.
- **The genre / brief:** refuses a drawn subject, a one-item ladder, `tune: bass` at semiquaver, `ornament` on the
  bass, and an unknown key.
- **The ornament:** the tune pitch is on every tune onset; every beat tone is a chord tone; every off-beat is a step
  from both neighbours.

### 8.2 Docs

- `axes.md` (the Form).
- `genre_taxonomy.md` (the stale `variation` line -> `partite`).
- `data/genres/_readme.md`.
- `imported/_readme.md` (`--level`, `--draws-per-mode`, stems, the stale `scarborough4` line, `vousdirai`).
- `counterpoint_solver_legal_set.md` (level lines, the motive floor, the lead-in close).
- `src/composition_model/_readme.md`, `src/counterpoint/_readme.md`.
- The runbook (the partite compose).

## 9 . Critique round 1 (2026-10-05), folded

**Build critic (2 FATAL, 10 MAJOR).**
- FATAL: the crotchet level is always refused by `keeps_moving` (`cs_build_motion.py:202-218`). DROPPED from the
  ladder.
- FATAL: a level import deletes `import_scarborough8_00` (`subject_dcp_import_write.py:50-51`, prefix drop, stems
  restart). Level stems and exact-match drop, S3.5.
- MAJOR, all folded:
  - `answer_clean` is a hard gate (S3.2);
  - `cs_level` does not survive a merge (S3.5);
  - the inherited length floor (S4);
  - `entries_sounding` is exposition-bound (S4);
  - the EntrySpec seat (S4, S4.2);
  - the singleton model (S4, pure `partite_rows`);
  - one class is not one shape (S3.1);
  - the spelling cure moves existing pieces (S3.4, level-only);
  - missing genre keys (S6);
  - M008 caps (new modules, S3.1, S6).
- MINOR: INVERTIBLE threading dropped; `--invertible false`; `--draws-per-mode`; no `repeat` motive; the vacuous
  invertibility criterion replaced by the root-close one; the final's drawer named; a trace line per variation;
  the source path.

**Music/gate critic (2 FATAL, 5 MAJOR).**
- FATAL: one figure class still noodles. The frozen motive, S3.1.
- FATAL: v1's claim that Bach's variations halt was wrong (fact 5 now carries the measurement); the line runs
  through the joint, S2, S3.3.
- MAJOR, all folded:
  - the crotchet opening is "bland";
  - the semiquaver line over a bass tune smothers it (tune-bass is quaver-only, its last chord rooted on the tune's last note);
  - the cross-barline false relation (S3.4);
  - the same harmony four times (distinct skeletons, S4.1);
  - the ornament belongs in P1 (variation 4, S5).
- MINOR: 606's tune is figured (fact 1); the close built under the tune's own last note (the line runs into the
  final); 34 bars kept.

## 10 . Critique round 2 (2026-10-05), folded -- these OVERRIDE S3-S7 where they disagree

One critic, both roles; 2 FATAL, 5 MAJOR. No third round: process weight allows a second round only after a FATAL,
and both FATALs here come with their cure.

**FATAL 1: a distinct skeleton was inaudible.** The constructed line never read the skeleton: its only harmony
input was `frame.slots[-1]`, and at compose time an entry's harmony is re-read from what sounds. Rows "on distinct
skeletons" differed only by seed.

**Fold: the level line SOUNDS its skeleton.**
- On the level path, the walk receives the frame's resolved slots, and each beat's FIRST attack is restricted to
  the triad degrees of the chord its slot holds. This is an envelope rule, and it is the Orgelbuchlein's practice
  (on-beat chord tones; fact 1's lines).
- The tune's own onsets already hold their slot's chord (`holds_its_onsets`). So every beat sounds the skeleton's
  chord in two voices, and the compose grid, re-read from the sounding notes, recovers it.
- Distinct skeletons are now distinct harmonisations by construction. S0.2, S4.1 items 3-4 and S3.4's skeleton
  filter stand on this.
- **Test:** must REJECT a level line whose beat-1 note in a `VI` slot is not 6, 1 or 3.

**FATAL 2: the dominant prep restamped variation 4.** `_prep_zone` stamps the figuration-owned bars before a final
that does not prepare itself, so bars 31-32 would carry V/V-V against the ornament's skeleton: a certain cross
relation (the tune's G natural against the grid's G sharp), and two harmony sources in one variation.

**Fold:**
- `plan_harmonic_grid(authored=frozenset(<the ornamented variation's bars>))`;
- the ornament reads the GRID's slots, not the row's numerals, so the tune and the bass share one harmony;
- the final's own preparation is the close engine's.

**MAJOR 1: the lead-in target.** It is the tune's first degree +-1 ({7, 2} for a tune opening on 1). At compose
time, each level variation is seated by `_build_entry` with the previous variation's notes as `context_notes`
(`entry_planner_build.py:105-108`). The seam test (S4.1) requires, in each part, a step INTO the next variation's
first note when that part next plays the tune.

**MAJOR 2: the quaver motive was vacuous** (a 2-attack figure is one move, so "motive or mirror" was every step).
At quaver level the motive spans TWO beats: the pair of within-beat moves of two consecutive beats, mirrored
together. The 60% floor counts beat PAIRS.

**MAJOR 3: a semiquaver "motive" could be a scale** (`run`, uuu/ddd, none of fact 3's contours). At semiquaver
level the motive class is `turn` only (a reversing 3-move contour, fact 3's every top shape).

**MAJOR 4: no invariant validator fits a mixed plan.** `PartiteModel.build_spans` asserts its own coverage: every
body bar owned by exactly one entry or the ornament's figuration span, the final's bars by the cadence, nothing
else.

**MAJOR 5: the final's running value.** `partite.yaml` declares `base_subdivision: 8` and the archetype.
`final_drawable` was CHECKED before code: (minor, 3/4, 1/8, 2 voices) and (major, 4/4, 1/8, 2 voices) are drawable,
authentic frame or not.

**Smaller:**
- **The lead-in close is enforced in three places.** The walk's `arrival_degrees` (`cs_build_walk.py:66-67, 80`)
  and `compose_countersubject`'s re-check (`:75-76`) take the lead-in set; `closes` is skipped on the level path.
- `_ROMAN_ROOT_DEGREE` gets a public accessor for the figuration's root progression.
- `partite.yaml` declares no accompanied formation part, no `register_slice` and no `texture`, so the accompany
  stage, the register script and the breath report stay off.
- The free bass's `Placed` notes go through `weave_note.to_notes`.

## 11 . AS BUILT (2026-10-05) -- the operator steered it by ear; this section OVERRIDES S0-S10

S0-S10 are the record of how it got here. What shipped is this, approved by his ear ("great, partita approved")
and by blind Bob (FIT, narrowly: "the counterpoint is clean ... the faults cap its quality but do not refuse it").

### 11.1 The piece

`_prompts\scarborough8_partite.brief.yaml`, seed 1000: 50 bars of 3/4 at crotchet 100 (93 s), D minor
throughout, six statements of the tune then the close engine's two-bar final.

| # | bars | tune | the other line |
|---|---|---|---|
| 1 | 1-8 | top; its first half ALONE (his word: "the bass starting only at 'parsley'") | a quaver walk below |
| 2 | 9-16 | bass | a quaver walk above |
| 3 | 17-24 | top | a walk in the ANSWERING, SYNCOPATED rhythm below |
| 4 | 25-32 | bass | the syncopated walk above |
| 5 | 33-40 | ornamented, in the bass | a walk above, in crotchets wherever the ornament runs plain quavers |
| 6 | 41-48 | ornamented, on top -- the finale he approved | the same walk below |

The Form is `cantus_variation` (named for the technique, M009); the genre file is `data\genres\partite.yaml`.

### 11.2 What each element is, and why

- **Every line is a WALK** (`accompany.accompany_line.solve_line`, the trio continuo's solver): a hard chord tone
  on the beats it strikes, free between, against the tune as a fixed line. Its register FALLS bar by bar through
  each phrase of the tune and starts again at the next (Bob: "they tick over"). The import-certified level lines
  of S3 are GONE (11.4).
- **The answering rhythm** (`cantus_answer_rhythm`): per beat two to four attacks at the countersubject mine's
  weight for the tune's rhythm there (`beat_attacks`, `beat_patterns`), SYNCOPATED -- on a beat the tune strikes,
  the line ties over it and enters after; drawn by stable hash, so realisation stays deterministic. His words:
  steady semiquavers were "continuous rumbling, too dense, needs rhythmic variety"; then "try syncopation?".
- **Prepared ties** (`cantus_ties`): a note tied over a beat must be a tone of that beat's chord (Bob: "C#3 still
  sounding when the tune arrives on D4").
- **The harmonisation is planned BEAT by beat** (`cantus_beat_grid`): each variation takes one of the tune's own
  skeletons (`admitting_skeletons(tune_raises=True)`), and every beat whose tune note lies outside the bar's chord
  takes a triad that holds it (the next bar's chord, else a neighbour chord, never diminished); a raised tune note
  keeps the bar's chord that licenses it. A triad 'holds' a note as it will SOUND: in minor the dominant is spelled
  major, so it never holds the tune's natural 7th (a tune C under A-major, bar 6 beat 3 -- fixed after the approved
  v8 was published, moving 10 upper-line notes in bars 14, 30, 38). This is the ROOT cure of the on-beat clashes: three patch rounds (free
  the beat, prepare the tie, consonance sets) were whack-a-mole -- his word -- and were reverted. On-beat seconds
  and sevenths between the hands fell 11 -> 5, the five being the tune's own B natural over the V that licenses it.
- **The ornamented tune** (`cantus_ornament`): each tune note on its onset, its span filled in quavers (beat tones
  from the beat's chord, off-beats passing or turning), and on each held note ONE run -- his figure ("a 1/16th, 4
  1/32nds in the middle finishing with 2 16ths, with bass supporting the 1st and last"): canonical.db holds 120
  in 37 works, 62 starting on a beat's last semiquaver; written as Bach's two commonest contours. The piece's last
  tune note is held into the close (Bob: the run's B-flat fell a tritone into it).
- **Under the ornament the bass never doubles the treble's rhythm**: an off-beat sounds only where the treble
  does not strike a plain quaver with it, each note held to the next (his: "parallel rhythm in bars 29-31 is
  clumsy").
- **The harmonisations of Scarborough**: two. The checker's warrant licenses its dorian B natural only over V
  (`subject_dcp_tune_raises`), so bars 7-8 are `V i` in both; bar 4 takes `VI` or `i`. The last variation chooses
  first, so a change elsewhere never moves the finale.
- **Tempo 100** (`partite.yaml`): at the drawn 132 the runs went by at 17 notes a second, and six statements at 100
  are his "maybe 1m30".

### 11.3 Shared code touched (all byte-neutral elsewhere)

- `accompany`: `walk_grid(unit=)`, `Voicing.slot_relations`, `AreaGrid.avoid` -- opt-in, default off.
- `subject_dcp_import.admitting_skeletons(tune_raises=)` -- default False; `skeleton_refusal` now names the
  onset rule when no spelling fault is the cause (it named an empty list of notes for "Ah, vous dirai-je").
- `subject_dcp_import_write`: a re-import drops EXACTLY its own stems (a prefix match deleted every import whose
  name extends it -- a live bug, fixed and tested).
- `canon_grid_infer.close_protos` made public (the partite's grid reuses it); `subject_dcp_bridge.numeral_root_degree`.
- **Screen:** invention and duetto seeds 1000-1011, 24 pieces, `.note` and `.trace` byte-identical before/after
  (baseline = exported HEAD via PYTHONPATH, probed).

### 11.4 Tried and abandoned (the record; not to be re-proposed for this Form)

- **Import-certified level lines** (S3): the crotchet level fails `keeps_moving` by construction; the QUAVER level
  is a wall of the LINE envelope (0 lines from 400 drafts with every added rule removed); semiquaver lines
  certified, but one frozen motive was "one neighbour-note turn after another", and a semiquaver bass was
  "continuous rumbling"; an answering rhythm on the constructor could only step and shuttled ("complete fail,
  try something else"); leaping figures seated 0 of 300 drafts. The constructor cannot write a line that goes
  somewhere against an 8-bar song tune; the walk can. The code and its rows were removed.
- A motive floor as a GATE (a Bach ratio as a target -- his "too focussed on getting matching statistics").
- A figure FALLBACK chain ("fallback is forbidden!!").
- Crotchets under the whole ornamented variation (he preferred the walking version, "much better").

### 11.5 Open (his ear, not faults)

- Bob's remaining craft notes: worked in S12; Bob FIT on the result (S12.8). The operator, 2026-10-06:
  "address bob's issues with scarborough".
- Tempo for Scarborough: 110 (the operator 2026-10-06: "a little faster, try 110"), then 120 on approving v9 ("republish
  at bpm 120"); pinned in its brief, not the genre (the genre keeps 100).
- The second tune: "Ah, vous dirai-je" needed `--harmonic-rhythm half_bar` (its 2-1 close inside one bar) and is
  superseded by his next ask -- a modern tune youngsters know: Korobeiniki (the Tetris theme, folk, public domain).
  `cantus_beat_grid` reads one chord per BAR; a half-bar import needs its slot index taken from the skeleton's own
  slot length -- the first step of that piece.

## 12 . Bob's four craft notes (2026-10-06)

The operator: "address bob's issues with scarborough". Each note traced to one cause; the corpus says which are
faults.

### 12.1 "The syncopated cell recurs for sixteen bars"

- **Cause.** Variations 3 and 4 drew their attacks with one hash key per BEAT of the statement
  (`{seed}|cantus.answer|{b}`) against the same tune, so variation 4's rhythm was variation 3's, beat for beat.
  A fresh key would not cure it: the mine has exactly two syncopated patterns (`0011`, 14; `0111`, 17), so any
  syncopated draw is the same cell.
- **Bach.** One figure per variation is his (S1 facts 1 and 3); the same figure across two variations is not.
- **Cure.** Variation 4 takes the answering rhythm STRUCK: every beat strikes, its attack count still answering the
  tune's (`beat_attacks`), from the struck patterns (`1010`, `1001`, `1011`, `1110`, `1111`). Variation 3 is
  unchanged, bit for bit. The ladder holds each answering rhythm once (asserted), so the per-beat key cannot copy
  one variation into another.

### 12.2 "Every section ends on the tune's own A"

- **Bach.** Every variation ending on one note is his practice: all 31 Goldberg movements but the minor V15
  end on G in the bass, and all ten 989 variations on A (canonical.db). That part of the note is discounted.
- **The fault underneath.** In the BASS-led variations (2, 4, 5) the tune's last A is held in the bass for a
  whole bar under `i`: a six-four as the section's end (bars 16, 32, 40). Every skeleton ends `V i`, since the
  dorian B natural pins bar 7 to V. So `_misfit`'s wish for a bass-led close on the tune's last degree can never
  be met, and the beat grid kept `i` because A is in it.
- **Cure** (`cantus_beat_grid`). In a bass-led variation whose tune ends on the dominant and holds it past one
  beat, the held note's first beat keeps the bar's `i` (the cadential six-four) and its later beats take `V`.
  The section half-closes, and the next variation's first downbeat is the tonic it resolves to.

### 12.3 "The run is stamped on beat 2"

- **Cause.** One run per held tune note, on its first interior beat. Scarborough's held notes all start on beat
  1, so every run sat on beat 2: bars 33, 34, 36, 40, 41, 42, 44.
- **Bach** (canonical.db, every stream, the run figure 16th + four 32nds + two 16ths, 308 runs). Of the runs
  within two bars of the one before, 91 of 118 sit at a different place in the bar.
- **Tried and ABANDONED: a structural wall** (2026-10-06, one attempt). Rule tried: a run sits on a beat, never at
  the bar position of the run before it in its statement.
  - What it did: variation 5 kept one run of four. Bar 36's beat-3 run found no landing in bar 37's chord, and
    bar 40's landing fell under the new half-close V.
  - So its treble walked crotchets for bars 34-40 (S11.1's crotchets under plain quavers). Bob: "the right
    hand wriggles in place ... crotchet three-note wobbles".
  - Bar 44's beat-3 pick-up repeated the quaver before it (E4 E4).
  - **The wall:** a run lives INSIDE a held tune note. Every held note of Scarborough is a half note or
    longer, starting on the downbeat, so its only interior beat is beat 2. The run code is reverted to its
    approved form; the note stays the tune's.

### 12.4 "The retrieved Bach final is modal (no C sharp, a repeated E)"

- **Cause.** The close drew BWV 1002's final. Its two landing lines are B-minor `E F# B` under `C# C# B B`; the
  leading tone lived in a voice the landing frame drops. The authentic-frame gate checks only the bass's 5-1.
  Of the 6 drawable minor 3/4 quaver finals, 3 (1067, 1002, 814) sound no leading tone in their two lines.
- **Bach.** All 19 two-voice inventions and duetti (BWV 772-786, 802-805) sound the leading tone in their last
  two bars, 17 in the last bar.
- **Cure** (`finals_clausula.states_leading_tone`, inside the authentic frame). The pair must sound the leading
  tone. Coverage: at the inventions' semiquaver surface every metre keeps a drawable final, so no metre draw moves.
  Lost entirely: minor 6/8 and 12/8 at a quaver surface, minor 3/4 and major 3/8 at a demisemiquaver surface.
  No current genre draws those.

### 12.5 Prediction (registered before code)

- Bars 25-32 (variation 4): the upper walk's rhythm changes on nearly every beat. There are no ties over a beat,
  and every beat is struck with one of the five struck patterns. Bars 17-24 are bit-identical.
- Bars 16, 32, 40: beats 2-3 sound `V`. The line against the held A sounds C# and/or E, and the next downbeat is D.
- Runs: variation 5 at bar 33 beat 2 and bar 36 beat 3 (bar 40 at beat 2 if its landing sits under the new `V`);
  variation 6 at bar 41 beat 2 and bar 44 beat 3. Bars 34 and 42 go plain quavers.
- Bars 49-50: a different final, from 839, 929 or 934, that sounds C#.
- Must NOT appear: a checker error, a new on-beat clash against the tune, a tie into a struck tune beat in variation 4.
- Invention and duetto seeds 1000-1011: only the close bars of a seed that drew a final without a leading tone may
  move. Everything else is byte-identical.

### 12.6 What the confirming compose showed

It is error-clean. Variations 3, 4 and 6, the half-closes and the final are as predicted.
- **Variation 5 kept one run of four** (bar 33). Bar 36's beat-3 run finds no landing in bar 37's chord, and
  bar 40's landing now falls under the half-close's V. Its treble therefore walks in crotchets for bars 34-40
  (S11.1: crotchets wherever the ornament runs plain quavers). The checker warns `bar_shape_repeat` at bar 34.
  Bob judges it.
- **A follow-on: parallel octaves at the 16-17 joint** (A4/A3 -> D4/D3). The half-close made A the walk's last
  tone over the tune's A.
  - Root, older than this change: each walk was solved before the next variation's walk existed, so its closing
    move never saw the other part's move across the joint. The baseline's beat octaves at bar 40-41 were the
    same fault.
  - Cure: the walks are solved last-first (`render_model_body`), so each one's closing knot sees the next
    variation's opening in both parts. A walk followed by a walk in its own part (variation 4 into 5) now closes
    onto that walk's real first note.
  - Prediction: the bar-17 octave is gone, bar 32 may move, and nothing else moves.
  - Confirmed: one note moved (bar 16 beat 3.5, A4 -> C#4, the leading tone into variation 3's D4), and the
    octave is gone.
- **Screen:** invention and duetto seeds 1000-1011, 24 pieces, `.note` and `.trace` byte-identical (baseline =
  exported HEAD via PYTHONPATH, probed).

### 12.7 Bob (blind, first read): NOT FIT -- the two follow-ons, resolved in S12.8

Credited: the bass-led endings ("bars 16, 32 and 40 have an A in the bass and do open up"). The sixteen-bar
cell is no longer named.

Discounted:
- The tune alone in bars 1-4 is the operator's "Parsley" ruling.
- The syncopated bass of 17-24 is approved and unchanged.
- The B natural grit, the bar-11 fourth and the soft top-led endings are inherited.
- The bar-29 struck fourth (D5 over the tune's A3) is new to variation 4 but the same class as the inherited
  bar 11: a walk over a bass tune on its chord's fifth.

Open:
1. **Bar 50: the bass reaches D on beat 2, the dominant held over the final downbeat** -- BWV 839's frame.
   - Not Bach's: in 839 the bass's D3 is a crotchet, it RESTS on the final downbeat, and the tonic chord sounds
     in the inner voice the frame drops (canonical.db, bars 43-44). The vocabulary stretched the bass to the next
     onset.
   - Root: the authentic frame checks the 5-1 and now the leading tone, but not that the pair ARRIVES together.
   - Proposed cure: the frame's bass sounds the tonic at the downbeat where the top arrives. Coverage must first
     be measured at the imitative request: no invention or duetto may move. 929 and 934 both pass.
2. **Bars 40-41: C#5 drops a seventh to D4.**
   - The half-close puts V under the treble walk's last beat, and the walk ends on its third, C#5.
   - The ornamented variation 6 then enters an octave lower on the tune's D4.
   - The same joint at 16-17 resolved (C#4 -> D4) and 32-33 too (C#5 -> D5). So the fault is the walk's
     choice of octave at a joint where the next note in its part is the tune an octave below its band. Not
     yet analysed further.

### 12.8 Resolution (2026-10-06, unattended under his /goal): Bob FIT

1. **Bar 50: the pair arrives together** (`finals_clausula.arrives_together`, in the authentic frame). The bass
   is on the tonic when the top's last note strikes.
   - Of every authentic frame drawable in any metre and surface, it refuses 839 alone, so no invention or
     duetto can move.
   - The partite now closes on BWV 929's frame: `F E D C#` over `D G A` into `D`, on the downbeat.
2. **Bars 40-41.**
   - **Root:** the walk under the ornamented tune held one register (anchor C5) to its end, so its last chord
     tone over the half-close V was C#5, a seventh above the next tune note. Closing onto a real next note, its
     LAST BAR now takes the falling register's floor (`band[0] + _FALL`), as a plain walk's last bar does.
   - **That exposed the joint's octave** (A4/A3 -> D4/D3), whose pitches the approved v8 carried as beat
     octaves. Where a joint lands in octaves -- the walk's close and the other part's next note one pitch
     class -- the walk's last beat may not double the note the other part sounds into it (`cantus_joint`).
     Only bar 40 moved. The treble now leaves E5 for the tune's D4, which Bob calls a "jolt" (low).
   - **Tried and reverted:** pinning the walk's closing knot when the close is a real note. It moved nothing,
     so the soft knot was not the octave's cause.
3. **Bob (blind, third read): "FIT for audition, just. Nothing in it fails on its own."**
   - Minor notes:
     - one eight-bar loop six times, never leaving D minor (the Form's: one key, the tune stated whole);
     - no breathing space from bar 25 to 48;
     - the syncopated bass of 17-24 (approved, unchanged);
     - the right hand circling C#5-F5 in 35-40;
     - the bare opening (his ruling);
     - a short coda;
     - the bar 40-41 ninth.
   - Render: `d:\downloads\serenda\partite\scarborough_partite_Dm_1000_v9.{flac,mid}`, at crotchet 110.
4. **APPROVED by his ear (2026-10-06): "partite v9 is best so far".** Republished as
   `publish\013_scarborough_fair_partite_D_Minor` (with video) at crotchet 120, replacing the v8 bundle.

## 13 . A tune with a pick-up, opening anywhere: "Non più andrai" (2026-10-06)

The operator: "let's have fun by borrowing a tune from mozart". The tune is Figaro's "Non più andrai" (K. 492,
No. 9), the one the film *Amadeus* has Mozart improvise out of Salieri's march of welcome. Asked how to get it past
the importer, he chose "extend the importer".

### 13.1 The wall, and why it is not the partite's

The import (`tools\dcp_subject_import.py`) refuses this tune twice:
- **It opens on an upbeat.** "Non più" is a dotted pick-up, G G, into the bar.
- **Its first downbeat is degree 3.** The E of "an-drai".

Both rules belong to the FUGAL row. A row seats a subject from degree 1 or 5 (`subject_dcp_render` rebuilds the
opening as 1 or 5, and `build_search_brief` asserts it), and its countersubject, answer and stretto are solved on a
frame that starts on the downbeat. The partite uses none of that.
- It reads `pair.subject_*` and nothing else.
- It seats the tune from its own first degree (`cantus_variation_render.tune_base`).
- It enumerates its own harmonisations at compose time (`cantus_variation_rows._harmonisations`), not the row's
  skeleton.

So solving a countersubject for a tune the Form never counterpoints against it is pure cost, and it is the only
reason the fugal rules apply to a tune at all.

### 13.2 The design

1. **A TUNE is read from its source at compose time, by the importer's own reader** (`subject_import_tune`).
   - The brief names `tune: <name>`, the `.mid` in `data\counterpoint\imported\_sources\`. Its own key
     signature names the key it is written in (`subject_import_read.declared_key`); one without is refused. A
     brief `tune_key` was built first and dropped: the second `ResolvedBrief` field took `domain_brief` over M008's
     cap, and a source that names its own key is the better contract anyway.
   - No countersubject is solved and no row is written. The fugal rules (opening degree, ambitus) are not applied.
   - The pair is subject-only (`subject_source_dcp.pair_from_subject`, the canon family's, made public).
   - `subject_stem` pins stay valid, so 013 and 014 recompose as published. A brief names one or the other,
     never both.
2. **A pick-up is read as the corpus reads one.** The `.mid` pads the pick-up into a bar 1 of its own: the first
   attack falls inside the first bar, and the tune proper starts on the second bar's downbeat
   (`corpus\tools\suite_split.py`'s convention).
3. **The pick-up is carried at the END of the tune's frame.** Every onset is rotated to `(onset - bar) mod span`.
   - In a partite the statements run back to back, so statement k's pick-up IS the last beat of statement k-1.
     The rotated tune tiles the body from the downbeat exactly as Scarborough does, and the grid, the walks, the
     joints and the ornament need no anacrusis.
   - Refused, with the fix named: a pick-up of a bar or more; a downbeat the tune does not attack (a pick-up tied
     over the bar); a last note sounding into the frame's final pick-up span.
4. **Two places in the piece differ from the rotation, and the Form handles both** (`tune_pickup(brief)`, the
   number of rotated notes that are the next statement's pick-up):
   - **The first statement has no pick-up.** Nothing precedes bar 1, and the engine has no anacrusis bar (no
     `\partial`, no offset bar numbering). The piece opens on the downbeat E. That is the wall, stated rather
     than hidden.
   - **The last statement drops its pick-up.** Its final note (C, "d'amor") is held into the close, as
     Scarborough's last note is. A pick-up into the cadence would announce a seventh statement that never comes.
5. **The harmonisation's arrival is the tune's last note before the pick-up**
   (`admitting_skeletons(pickup=)`, default 0, byte-neutral). The rotated line ends on the pick-up's G, which the
   final slot must not be chosen to hold.
   - `_misfit` reads the same arrival degree.
   - In the last statement the beat grid reads the held C where the pick-up would sound.
6. **A tune's harmony may stand across a bar line** (`prolong`, through `enumerate_harmonic_skeletons`,
   `enumerate_sweep_skeletons` and `admitting_skeletons`, default False). Found at the first test, before any
   compose: no skeleton admitted the tune.
   - **Why.** The subject progression graph (`theory.sg_constants_tables.MAJOR_PROGRESSIONS`) never holds a chord:
     I->I and V->V are not in it. A swept subject changes harmony every slot, so that cost the sweep nothing.
   - **Where Mozart's march meets it.** Bar 2's downbeat G sits under I or V. Bar 3's D needs ii or V. Bar 4's
     downbeat F, a semiquaver turn over V7, needs ii or IV. V cannot reach ii or IV, so every path dies.
   - **Scope.** `prolong` is on for a tune read from its source (`tune:`) and off for a pinned row, so 013 and
     014 recompose unchanged. Scarborough moves every bar and never needed it; switching it on there would widen
     its harmonisations and move the approved piece.
7. **The source.** W. Hamilton, *Universal Tune-Book* vol. 1 (Glasgow 1844) p. 109, "Non più andrai", in A major,
   via abcnotation.com (Chambers' transcription). It is transposed to C, the aria's key. Its range, C to E a tenth
   above, is the aria's (C3-E4 sung, Wikipedia). The 8 bars are the first period: "Non più andrai, farfallone
   amoroso, notte e giorno d'intorno girando; delle belle turbando il riposo, Narcisetto, Adoncino d'amor". They
   close on C.

### 13.3 What the goal requires that this does not address

- **The first "Non più"** (S13.2.4). A piece-level anacrusis is engine-wide work (the bar grid, engraving,
  the checker's metric laws, humanisation).
- **Mozart's harmony.** The tune is harmonised by the partite's own beat grid (S11.2), triads only. Derived from
  the graph and the downbeats (S13.2.6), every harmonisation opens `I I ii ii`. Bars 3-4, Mozart's V7, are
  harmonised as ii (D F A holds both the D and the F), so the dominant prolongation reads subdominant. Bars 5-8
  vary: I or V, I or vi, I or V, I or vi.
- **The ornament has little to fill.** The tune moves in crotchets and dotted pairs, so the ornamented variations
  (5, 6) find few spans of a crotchet or more to fill in quavers, and no held note for a run.

### 13.4 Prediction (registered before code)

- **The piece:** 6 x 8 + 2 = 50 bars of 4/4 in C major.
  - Bar 1 opens on the downbeat E (G4 or G5 octave per side).
  - Statements 2-6 are each preceded by the G G pick-up on beat 4 of the bar before (bars 8, 16, 24, 32, 40).
  - Bar 48 holds the tune's last C through beat 4, into the close.
- **Every skeleton opens `I I ii ii`** (S13.3).
- **Scarborough brief, seed 1000:** `.note` byte-identical before and after (the pin route and every default are
  untouched). **CONFIRMED.**
- **Invention and duetto seeds 1000-1003:** byte-identical (the new keywords default off). **CONFIRMED**, all 8
  (baseline = exported HEAD via PYTHONPATH, probed).
- **Variations 5-6:** the ornament changes under a third of the tune's notes.
- **Must NOT appear:** a checker error, a pick-up sounding in bar 48, a tune note missing from statements 2-6.

### 13.5 The first compose REFUSED (hard stop), and the cure

- **What happened.** `cantus_ornament._quavers` asserted "a tune note of 3/16 is off the quaver grid the ornament
  fills". The ornament diminishes a tune into quavers, so it assumed every tune note was a whole number of them.
  Scarborough's are. Mozart's march is already FIGURED: dotted quaver-semiquaver pairs, and the semiquaver turn of
  bars 2 and 4. S13.3 predicted a thin ornament, not a refusal, so this was a surprise and a stop.
- **Understanding.** A diminution fills a PLAIN note's span. A note already shorter than the fill's value, or off
  its grid (a dotted quaver), is figuration already, and Bach's written-out repeats leave the figured notes of a
  tune as they are (the 989 aria: the fill keeps each plain note inside its span, S1 fact 4).
- **Cure** (`cantus_ornament`). A tune note that is a whole number of quavers, starting on the quaver grid, is
  filled as before. Any other note stands as written, and counts as the tune's own for the run's free-quaver
  test. Refused, as a fault with its fix named: a note that IS a whole number of quavers but starts off the
  quaver grid (a span the fill cannot seat).
- **Byte-neutral on Scarborough.** Every Scarborough note is a whole number of quavers on the grid, so its
  ornament takes the old path note for note. The screen (S13.4) is re-run.
- **Revised prediction for variations 5-6 of "Non più andrai".** Each crotchet becomes a tune note plus one
  off-beat quaver (passing, or a neighbour round a repeat). Every dotted pair and semiquaver stands. No run: no
  tune note is held past a beat.
- **Screen re-run:** Scarborough and invention/duetto 1000-1003 still byte-identical, all 9.

### 13.6 The confirming compose (seed 1000): 2 checker errors, a follow-on fault -- HARD STOP

- **Confirmed:**
  - 50 bars, 731 notes.
  - The trace: every variation opens `I I ii ii` (S13.3). The six skeletons are `I I ii ii` + `I I I vi`,
    `I I V I`, `I I V vi`, `I vi V I`, `V I I I`, `I I I I`.
- **The errors.** Both are `literal_repeat`, the hard 3-in-a-row gate, and both fall in the ORNAMENTED variations:
  bars 34-35 (bass, variation 5) and bars 42-43 (top, variation 6). Both sit on the tune's bars 2-3.
- **Cause.** Mozart repeats one cell three times there: D (crotchet), F (dotted quaver), F (semiquaver). It has
  two distinct pitches, so the gate reads it as an oscillation and spares it (`_HARD_OSCILLATION_MAX_DISTINCT`).
  That is why the plain variations pass. The fill turns each crotchet D into D-E. Because the fill is a pure
  function of the notes around it, every copy of the cell gets the same E, and the cell becomes D E F F three
  times: three distinct pitches, a FIGURE rut, which the operator's 3-in-a-row rule refuses.
- **Why it is a stop, not a patch.** It is a follow-on fault of the ornament meeting this tune. Scarborough
  repeats no cell. Any cure is a design choice about how a diminution treats a tune's own literal repetition,
  and the obvious ones are knobs: skip the fill there, or perturb one copy until the gate is quiet.
- **The design question (for the operator).**
  1. **(recommended) A repeated cell takes a different fill each time.** Bach's written-out repeats vary their
     figuration. The off-beat of a crotchet whose context repeats the previous copy's takes the next fill in a
     fixed order: passing, lower neighbour, upper neighbour. Deterministic, a rule of the ornament, not of the
     gate. Needs a corpus check of how often the 989 aria repeats a fill.
  2. **A figured tune is not ornamented.** Variations 5-6 keep the tune plain over the walk. That cures it, but
     it also takes away the last variation's identity for every figured tune.
- **He chose 1 (2026-10-06): "Vary each repeat".**

### 13.7 A repeated cell takes a different fill (`cantus_ornament`)

- **The rule.** An off-beat filler's CONTEXT is three things:
  - the tune note it decorates (pitch and length);
  - the tune note after it;
  - its place inside the note.

  When the same context was filled within a bar before, it takes the NEXT fill in a fixed order: the default
  (`_between`: passing, or the neighbour round a repeat), then the lower neighbour, then the upper neighbour,
  duplicates dropped. Further away, it starts again from the default.
- **What it does to Mozart's bars 2-3.** The three copies of D F F fill as E, C, E. Copies 1 and 3 match, but no
  three in a row do, which is what the 3-in-a-row rule refuses.
- **Why a bar.** The rule is about a figure heard AGAIN, inside the span the gate's hard loop measures (one bar
  at least). A recurrence after a bar or more is a new phrase, not a rut.
- **Prediction.**
  - Bars 34-35 and 42-43 lose their loop: 0 checker errors.
  - Variations 1-4 are byte-identical to S13.6's compose: the ornament touches only 5-6.
  - Scarborough is byte-identical IF no tune note of it recurs, with the same next note, within a bar. That is
    unmeasured, so the screen decides it. If it moves, the approved 013 would move, and that is his ear's to
    approve before anything lands.

### 13.8 The compose (seed 1000): error-clean; Bob NOT FIT

- **Confirmed:**
  - 0 checker errors, 18 warnings.
  - Bars 1-32 byte-identical to S13.6; only variations 5-6 moved.
  - The screen is byte-identical again, all 9 including Scarborough: no Scarborough tune note recurs with its next
    note inside a bar.
- **Bob (blind): NOT FIT.** Three faults:
  1. **Bars 19-24 (variation 3, the syncopated walk): the bass shadows the tune in octaves on the beats** ("one
     line with an echo underneath"). **New with this tune, not inherited.** The checker warns 10 beat octaves or
     parallels here against Scarborough's 3.
     - The syncopated walk ties a note over every beat the tune strikes, and the tie must be a tone of that
       beat's chord (`cantus_ties`).
     - Scarborough holds its notes, so few beats are struck. Mozart's tune strikes EVERY beat, and with three
       chord tones the tie lands on the tune's own pitch class about a third of the time.
     - The cure is a Form-wide rule, "a walk note sounding on a beat does not double the tune's note there"
       (the joint's `AreaGrid.avoid`, S12.7). It would move Scarborough's variations too, so the approved 013,
       and that needs his ear.
  2. **Never leaves C major: one frame of I and V six times.** This is the Form (one key, the tune stated whole,
     his ruling) and the tune (Mozart's first period does not modulate). Bob called the same thing a minor note
     on Scarborough (S12.8). Every 989 variation ends in A (S12.2), but no corpus measure yet shows whether
     Bach's variations modulate WITHIN the statement. So this fault is not discounted.
  3. **Lines circling in place** (medium confidence): the right hand in bars 10-11, 26-27, 31-32 and 33-40; the
     left hand in bars 21-22 and 41-48. This is the walk's register band against a tune with a narrow compass.
- **Bob's refusal ends this compose as an audition.** The tune route itself (S13.2-S13.7) is byte-neutral
  infrastructure, and the stop is the operator's.

### 13.9 His ear overrides Bob (2026-10-06): APPROVED

- He asked to audition despite the refusal ("let me audition").
- His verdict: "it's a lovely parody, publish, commit, merge, ff, prune".
- Published with video from `serenda-wt\_prompts\nonpiu_partite.brief.yaml`, seed 1000, crotchet 120.
- Bob's three faults stay on the record (S13.8) as open items for his ear, not as faults to cure:
  - the octaves in bars 19-24;
  - one key throughout;
  - lines circling in place.
